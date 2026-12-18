"""Standard-library regressions for the connected C/D/E sector study."""
import json
import math
import unittest
from xml.etree import ElementTree as ET

import sector_model as m


class Sector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result, cls.paths, cls.hardware = m.assemble()

    def test_receipt(self):
        self.assertEqual(m.rounded(self.result), json.loads((m.OUT/"results.json").read_text()))
        self.assertEqual(len(self.paths), 9)

    def test_exit(self):
        for name, c in self.result["cases"].items():
            gap = c["width_mm"]
            expected = gap - (490 if name.startswith("C") else 510)
            w = c["window"]
            self.assertEqual(w["slack_mm"], expected)
            self.assertEqual(c["motion_and_access_slack_mm"], expected-50)
            self.assertGreaterEqual(w["collector_clear_mm"], 20)
            self.assertEqual(w["face_clear_mm"] < 20, expected < 0)
            self.assertEqual(c["saved_full_length_mm"], 2*(9350-c["HCAL_front_mm"]-2590))
            self.assertLess(c["depth_slack_mm"]["200"], expected)
            for source, parts in self.paths[name].items():
                for a, b in zip(parts, parts[1:]):
                    self.assertEqual(m.point(a, 1), b["start"])
                self.assertTrue(all(p["length_mm"] > 0 for p in parts))
                u, r, theta = m.point(parts[-1], 1)
                self.assertAlmostEqual(r, 5950)
                self.assertAlmostEqual(u, c["H_mm"]+w["start_mm"]+400)
                self.assertAlmostEqual(theta, math.pi/2)
                self.assertAlmostEqual(parts[0]["start"][1], m.START[source])

    def test_interventions(self):
        self.assertGreater(self.result["coincident_utility_mm2"], 1100*140)
        self.assertGreater(self.result["corner_minimum_setback_mm"], self.result["plate_maximum_setback_mm"])
        for k, hits in zip(m.KINDS, (0, 6, 3)):
            data = self.result["stations"][k]
            self.assertAlmostEqual(data["packing"]["pair_min_mm"], 4)
            self.assertEqual(data["ports"]["barrel"]["boards_hit"], hits)
            self.assertTrue(all(s["capacity_ok"] for s in data["ports"].values()))
            bad = m.routes(k)
            bad[0]["phi_rad"] = bad[1]["phi_rad"]
            self.assertLess(m.packing(k, bad)["pair_min_mm"], 0)
        e = self.result["stations"]["endcap"]["ports"]["endcap"]
        self.assertEqual(e["support_clearance_mm"], 10)
        self.assertLess(min(e["control_275"]["corner_clearance_mm"].values()), 4)

    def test_collector(self):
        for half, h in self.hardware.items():
            self.assertEqual(h["rows"], 45 if half == 6000 else 43)
            self.assertEqual(h["counts"]["ports_both_ends"], 1246)
            self.assertEqual(h["counts"]["direct_trunk_feeds_per_end"], 22)
            self.assertEqual(h["depth_mm"], 120)
            self.assertFalse(h["checks"]["box_pipe_conflicts"] or h["checks"]["box_box_conflicts"])
            self.assertGreater(h["heat_flow"]["maximum_series_branch_pressure_example_bar"][2][0], 20)

    def test_native_receipt(self):
        native = json.loads((m.OUT/"native.json").read_text())
        self.assertEqual(native["flagged_overlaps"], 0)
        self.assertEqual((native["segments"], native["successful_probes"]), (3420, 13500))
        for key, c in self.result["cases"].items():
            for i, material in enumerate(("steel", "core")):
                self.assertAlmostEqual(native["six_station_steel_core_kg"][key][i],
                                       6*c[f"N2_station_{material}_kg"], places=6)

    def test_vector_pairs(self):
        for name in ("routes", "stations", "collector", "comparison", "exits"):
            base = m.OUT/"figures"/name
            svg = ET.parse(base.with_suffix(".svg"))
            self.assertFalse(svg.findall(".//{*}image"))
            self.assertTrue(svg.findall(".//{*}path"))
            self.assertEqual(base.with_suffix(".png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
