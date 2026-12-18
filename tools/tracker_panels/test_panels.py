"""Offline regression tests against the committed interface and native receipts."""
import copy
import json
import math
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import CFG, OUT, ROOT, at, build, length, route, sha
from validate import ecal_services, envelope


class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts, cls.result = build()
        cls.receipt = json.loads((OUT/"results.json").read_text())

    def test_replay(self):
        for k, v in self.result.items():
            self.assertEqual(v, self.receipt[k], k)
        for name, digest in self.receipt["source_sha256"].items():
            self.assertEqual(sha(ROOT/name), digest, name)

    def test_all_parts(self):
        self.assertEqual(len(self.parts), 392)
        self.assertEqual(len({p["name"] for p in self.parts}), len(self.parts))
        self.assertEqual(sum(p["group"] == "panel" for p in self.parts), 28*3)
        self.assertEqual(sum(p["shape"]["kind"] == "torus" for p in self.parts), 28*3)
        for p in self.parts:
            for i, axis in enumerate(p["axes"]):
                self.assertAlmostEqual(math.hypot(*axis), 1)
                for other in p["axes"][i+1:]:
                    self.assertAlmostEqual(sum(a*b for a, b in zip(axis, other)), 0)
            self.assertEqual(p["side"], math.copysign(1, p["xyz"][2]))

    def test_trajectories(self):
        segments = route(CFG)
        self.assertEqual(at(segments[0], 0), (3700, 850))
        self.assertEqual(at(segments[-1], 1), (6225, 5950))
        self.assertAlmostEqual(sum(map(length, segments)), 7324.557428756427)
        for a, b in zip(segments, segments[1:]):
            self.assertLess(math.dist(at(a, 1), at(b, 0)), 1e-9)
            def tangent(q, t0, t1):
                return tuple((b-a)/((t1-t0)*length(q)) for a, b in zip(at(q, t0), at(q, t1)))
            self.assertLess(math.dist(tangent(a, 1-1e-6, 1), tangent(b, 0, 1e-6)), 2e-6)

    def test_clearances_and_negative_controls(self):
        self.assertEqual(ecal_services(), self.receipt["ecal_services"])
        self.assertGreater(ecal_services()["minimum_lower_mm"], 0)
        self.assertLess(ecal_services(dict(CFG, slots=[0, 8]))["minimum_lower_mm"], 0)
        lower = envelope()
        self.assertEqual(lower, self.receipt["clearance_lower_mm"])
        self.assertGreaterEqual(min(lower.values()), 25)
        self.assertLess(envelope(dict(CFG, crossing_u_mm=4450))["ecal_endcap"], 0)
        bad = copy.deepcopy(CFG)
        bad["slots"][0] = 0
        with self.assertRaisesRegex(ValueError, "utility"):
            build(bad)
        with self.assertRaisesRegex(ValueError, "slot load"):
            build(dict(CFG, bore_mm=60))

    def test_signed_inventory(self):
        for sign, pixel in (("-1", 5328), ("1", 5396)):
            end = self.result["signed"][sign]
            ref = end["inherited"]
            self.assertEqual(end["counts"], dict(short=792, long=604, pixel=pixel))
            self.assertEqual(len(end["slots"]), 14)
            for name, n in end["counts"].items():
                counts = [row["counts"][name] for row in end["slots"]]
                self.assertEqual(sum(counts), n)
                self.assertLessEqual(max(counts)-min(counts), 1)
            self.assertAlmostEqual(max(row["demand_mm2"] for row in end["slots"]), ref["demand_mm2"])
            self.assertLess(ref["demand_mm2"], ref["capacity_mm2"])
            self.assertGreater(ref["doubled_pixel_mm2"], ref["capacity_mm2"])
            self.assertGreater(min(ref["pixel_utilization"]), 1)
            self.assertAlmostEqual(end["mass_kg"]["onward"], ref["all_signals_kg"])
            self.assertAlmostEqual(end["total_kg"], self.receipt["native"]["nonair_kg"][sign])
            self.assertAlmostEqual(end["mass_kg"]["panel"], self.result["panel"]["kg_per_end"])

    def test_native_receipt(self):
        native = self.receipt["native"]
        self.assertEqual(native["overlaps"], [])
        self.assertEqual(native["placements"], 392)
        self.assertEqual(native["probes"], 1842)
        self.assertLess(abs(native["native_panel_percent_X0"]-self.result["panel"]["hit_percent_X0"]), .001)
        for sign, scan in self.receipt["directional"].items():
            self.assertEqual(scan["rays"], 72000)
            self.assertEqual(len(scan["profiles"]), 200)
            for i, (eta, x, lam, bins) in enumerate(scan["profiles"]):
                self.assertEqual(len(bins), 72)
                self.assertAlmostEqual(eta, int(sign)*(.805+.01*i))
                self.assertGreaterEqual(min([x, lam]+bins), 0.)
                self.assertLessEqual(x, max(bins)+1e-6)
            self.assertAlmostEqual(max(max(row[3]) for row in scan["profiles"]),
                                   scan["peak_X0_eta_phi_deg"][0], delta=1e-6)

    def test_vector_and_raster(self):
        for name in ("material", "layout"):
            svg = ET.parse(OUT/(name+".svg")).getroot()
            self.assertEqual(svg.get("width"), "1640")
            self.assertIsNone(svg.find(".//{*}image"))
            self.assertEqual((OUT/(name+".png")).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
