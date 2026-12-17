"""Offline E600 receipt, hardware and adverse-control regressions."""
import json
import math
import unittest
import xml.etree.ElementTree as ET

import e600_collar
import e600_services
from e600_scan import ETA, OUT, PHI, SPECIAL, TAGS
import model


class ForwardE600(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((OUT/"results.json").read_text())
        cls.c = e600_collar.summary()
        cls.s = e600_services.build(cls.c)

    def test_inputs_and_scan(self):
        for path, digest in {**self.r["inputs"], **self.r["services"]["source_sha256"]}.items():
            self.assertEqual(model.sha(model.ROOT/path), digest, path)
        self.assertEqual(set(TAGS), set(self.r["scans"]))
        for k, v in self.r["scans"].items():
            self.assertEqual(v["rays"], 2*len(ETA)*(len(PHI)+len(SPECIAL)))
            if k not in ("ecal", "hcal"):
                self.assertEqual(v["overlaps"], 0)
                self.assertLess(v["reference_residual_max"], 1.e-5)
                self.assertEqual(v["coolant_probes"], {"core": 12, "F2": 36}.get(k, 40))

    def test_hardware(self):
        for name, n in (("full", 22812), ("narrow", 8140)):
            inv = self.c[name]["inventory"]
            self.assertEqual(inv["fibres_per_end"], n)
            self.assertEqual(inv["optical_channels_per_end"], 96)
            self.assertAlmostEqual(inv["partial_mass_per_end_kg"],
                                   self.r["collar"][name]["inventory"]["partial_mass_per_end_kg"], places=5)
            self.assertGreater(min(self.c[name]["clearances_mm"].values()), 0)
        self.assertLess(self.s["machine"]["shield_support_sensitivity"][-1]["clearance_mm"], 0)
        self.assertEqual(self.s["E600"]["HCAL_front_back_u_mm"], [6340, 8930])

    def test_tails(self):
        cases = self.s["cases"]
        self.assertEqual(cases["F3"]["normal_ecal_body_overlap_mm"], 340)
        self.assertEqual(cases["F1"]["collector_route"]["takeoff_mismatch_mm"], 9)
        self.assertEqual(cases["F2"]["collector_route"]["full_quarter_turn_radial_straight_mm"], -17)
        self.assertEqual(self.s["rear_allocations"][0]["owner"], "collar_coolant")
        for k, case in cases.items():
            self.assertEqual(case["selected_envelope_screen"], "PASS")
            self.assertEqual([s["side"] for s in case["signed_ends"]], [-1, 1])
            self.assertEqual(self.r["services"]["cases"][k]["body_u_mm"], case["body_u_mm"])

    def test_pocket(self):
        pieces = self.r["pocket"]["wall_r0_r1_u0_u1_mm"]
        for i, (a, b, c, d) in enumerate(pieces):
            self.assertTrue(301 <= a < b <= 569 and 4500 <= c < d <= 5010)
            self.assertTrue(a >= 470 or c >= 4910)
            for x, y, u, v in pieces[:i]:
                self.assertTrue(min(b, y) <= max(a, x) or min(d, v) <= max(c, u))
        self.assertGreater(self.r["pocket"]["lost_sampling_X0_peak_median"], 21)

    def test_transition(self):
        self.assertTrue(3.24 < math.asinh(5260/410) < 3.25)
        self.assertTrue(3.50 < math.asinh(4360/261) < 3.51)
        self.assertTrue(3.58 < math.asinh(4870/270) < 3.59)
        for k, n in zip(("F0", "F1", "F2", "F3"), (34, 0, 26, 0)):
            result = self.r["options"][k]
            self.assertEqual(result["transition_no_EM_rays"], 2*len(PHI)*n)
            self.assertEqual(result["seam_no_EM_both_ends"], [[3.25, 5.4]])
        self.assertEqual(self.r["options"]["F1"]["median"]["5.0"]["collar_X0"], 0)
        self.assertIn([2.84, 3.02], self.r["options"]["F3"]["median_below_20_X0"])

    def test_artwork(self):
        for name in ("coverage", "layouts", "material", "coolant"):
            p = OUT/"figures"/name
            root = ET.parse(p.with_suffix(".svg"))
            self.assertTrue(root.findall(".//{*}path"))
            self.assertFalse(root.findall(".//{*}image"))
            self.assertEqual(p.with_suffix(".png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
