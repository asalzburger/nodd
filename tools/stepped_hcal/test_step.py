"""Standard-library checks on the B screens and native receipts."""
import json
import math
import unittest
import xml.etree.ElementTree as ET

from step import ROOT, choose

OUT = ROOT/"docs/validation/stepped-hcal"


class Step(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads((OUT/"results.json").read_text())
        cls.g = cls.record["geometry"]

    def test_clearance_thresholds(self):
        self.assertEqual(choose(), self.g["screen"])
        for allowance, gap in [(0, 5.3), (5.31, 20.3), (20.3, 20.3), (20.31, 48.3)]:
            self.assertEqual(choose(allowance)["selected"]["gap_mm"], gap)
        for bad in (-1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                choose(bad)

    def test_closure(self):
        faces = self.g["faces_mm"]
        self.assertEqual(faces[0], [2662, 2677])
        self.assertEqual(sum(c-s for s, c in faces), 315)
        self.assertEqual(faces[-1][1]+12+1+10, 3130)
        for (_, c), (s, following) in zip(faces, faces[1:]):
            self.assertEqual((s-c, following-s), (13, 30))

    def test_service_corner(self):
        screen = self.g["screen"]
        self.assertEqual(screen["rows"], 23)
        self.assertEqual(11*260+60+120+80+20, screen["half_z_mm"])
        self.assertGreater(screen["bend_clearance_mm"], 20)
        self.assertLess(screen["reservation_end_mm"], screen["limit_mm"])
        self.assertGreater(screen["next_rows_end_mm"], screen["limit_mm"])

    def test_native(self):
        a = self.record["native"]
        self.assertEqual(self.record["overlaps"]["findings"], [])
        self.assertEqual(self.record["overlaps"]["tolerance_mm"], .001)
        self.assertEqual(a["channels"], 894240)
        self.assertEqual(a["unique_carriers"], sum(self.g["units"].values()))
        self.assertEqual(a["physical_sensitive"], 16928)
        self.assertEqual(self.record["readback"]["HCALBarrelStepHits"], 29)
        self.assertEqual(set(a["mass_g"]), set(self.g["mass_g"]))
        for k, v in a["mass_g"].items():
            self.assertTrue(math.isclose(v, self.g["mass_g"][k], rel_tol=2e-8, abs_tol=1e-4))

    def test_control(self):
        self.assertEqual(self.record["rays_per_geometry"], 45210)
        profiles = self.record["profiles"]
        self.assertAlmostEqual(profiles[0]["median_added_lambda"], 2.17350748547)
        self.assertTrue(all(r["min_added_lambda"] >= -1.e-7 for r in profiles))
        self.assertTrue(all(r["max_added_lambda"] == 0 for r in profiles if r["eta"] >= 1.02))
        self.assertEqual({(r["eta"],r["phi_deg"]) for r in self.record["exceptions"]},
                         {(e,11.25) for e in (-.84,-.5,.5,.84)})
        self.assertEqual(self.record["nearby_probes"], 16)
        self.assertGreater(self.record["nearby_min_ecal_X0"], 30)
        self.assertEqual(self.record["nearby_max_abs_ecal_X0_change"], 0)

    def test_artwork(self):
        for name in ("layout", "paths"):
            self.assertTrue((OUT/(name+".png")).read_bytes().startswith(b"\x89PNG"))
            self.assertFalse(ET.parse(OUT/(name+".svg")).findall(".//{*}image"))


if __name__ == "__main__":
    unittest.main()
