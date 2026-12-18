"""Offline regression checks for the recorded ADR-012 native run."""
import json
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

from assemble import ROOT, SYSTEMS, merge
from interfaces import check


class Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT/"docs/validation/combined-calo"
        cls.report = json.loads((cls.path/"results.json").read_text())
        cls.a, cls.b = (cls.report["cases"][k] for k in ("F0", "F1"))

    def test_recipe_conflict(self):
        root, table = ET.Element("materials"), {}
        def add(density):
            merge(root, table, ET.fromstring(f'<material name="Aluminium"><D value="{density}"/></material>'))
        add(2.699)
        add(2.699)
        self.assertEqual(len(root), 1)
        with self.assertRaises(ValueError):
            add(2.700)

    def test_boundaries(self):
        self.assertEqual(check(), self.report["interfaces"])
        self.assertTrue(all(t["status"] == "FAIL" for t in check()["adverse_controls"]))
        self.assertEqual(check([13000, 13000, 9000])["world_margin_xyz_mm"][2], -74)
        with self.assertRaises(ValueError):
            check([13000, 13000, float("nan")])

    def test_systems(self):
        self.assertEqual(self.report["systems"], {name: list(row) for name, row in SYSTEMS.items()})
        self.assertEqual({s for s, _ in SYSTEMS.values()}, {10, 11, 13, 14, 15})
        for case, count in [(self.a, 48648), (self.b, 94272)]:
            self.assertEqual(case["overlaps"]["findings"], [])
            self.assertLess(case["forward_material_max_error_g"], 1.e-4)
            self.assertEqual(case["audit"]["15"]["physical_sensitive"], count)
            self.assertEqual(set(case["readback"]), {r for _, r in SYSTEMS.values()})
            self.assertGreater(min(case["readback"].values()), 0)
        for key in ("10", "11", "13", "14"):
            self.assertEqual(self.a["audit"][key], self.b["audit"][key])
        self.assertAlmostEqual(self.report["forward_mass_increment_kg"], 2232.744325, places=5)

    def test_sampling_and_silica_are_distinct(self):
        for case in (self.a, self.b):
            self.assertEqual(case["rays"], 45210)
            self.assertGreater(case["regular_medians"]["0.3"][2], 0)
            self.assertLess(max(case["max_abs_control_residual"].values()), 1e-7)
        self.assertEqual((self.a["no_sampling"], self.b["no_sampling"]), (3332, 0))
        self.assertEqual((self.b["crossing_silica"], self.b["bridge_rays"]), (446, 3332))
        self.assertEqual(self.b["seam_missing"], 68)
        self.assertGreater(self.b["regular_medians"]["3.4"][4], 28)
        self.assertEqual(self.b["regular_medians"]["3.4"][5], 0)

    def test_barrel_service_projection(self):
        gap = json.loads(subprocess.check_output(
            [sys.executable, "-B", ROOT/"tools/combined_calo/barrel_gap.py"]))
        lo, hi = gap["lane_mm"]
        self.assertAlmostEqual(gap["face_mm"] - gap["barrel_mm"], 488.3)
        self.assertEqual([lo-gap["endcap_mm"], hi-lo, gap["face_mm"]-hi], [20.5, 140, 20.5])
        self.assertEqual(gap["neck_mm"], [3000, 4000])
        self.assertAlmostEqual(gap["bus_u_mm"][0], 3838.5416373)
        self.assertEqual(gap["bus_u_mm"][1], 5825)
        for path in gap["routes"].values():
            self.assertIn([5825, 3039.5], path)
            self.assertEqual(path[-1], [6225, 5950])
        # The figure uses the existing air-world simulation in both cases.
        self.assertIn("Omitted", self.report["interfaces"]["ownership"]["ecal_external_services"])

    def test_figure_pairs(self):
        for name in ("overview", "material"):
            svg = ET.parse(self.path/(name+".svg"))
            self.assertIsNone(svg.find(".//{*}image"))
            self.assertTrue((self.path/(name+".png")).read_bytes().startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
