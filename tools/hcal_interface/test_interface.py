"""Offline contract checks for the isolated six-system E/600 F1 geometry."""
import json
import math
import sys
import unittest
import xml.etree.ElementTree as ET

from faces import OUT, ROOT, PLATE_U, candidate, solve

sys.path.insert(0, str(ROOT/"tools/hcal_response"))
from model import encode, decode

REPORT = json.loads((OUT/"results.json").read_text())
CASES = [REPORT["selected"], REPORT["tight"]]


class Interface(unittest.TestCase):
    def test_working_baseline(self):
        selection = json.loads((ROOT/"detector/config/combined-calorimeter-baseline.json").read_text())
        self.assertEqual((selection["configuration"], selection["forward"], selection["case"]),
                         ("E/600", "F1", "selected"))
        self.assertEqual(selection["arguments"], [])
        self.assertEqual(selection["exporter"], "tools/hcal_interface/compact.py")
        self.assertEqual(selection["output"], "build/paired/F1")
        self.assertTrue((ROOT/selection["decision"]).is_file())
        self.assertEqual(ROOT/selection["evidence"], OUT/"results.json")
        self.assertEqual(set(selection["sha256"]), {"detector.xml", "materials.xml", "source.json"})
        for name, digest in selection["sha256"].items():
            self.assertEqual(digest, CASES[0]["sha256"][name])
        self.assertNotEqual(selection["sha256"]["detector.xml"], CASES[1]["sha256"]["detector.xml"])

    def test_barrel_bounds(self):
        src = solve()
        self.assertEqual((src["barrel_options"],src["feasible"]), (120,55))
        self.assertEqual(candidate(8,1),src["selected"])
        self.assertEqual(src["selected"]["residual_mm"],30)
        self.assertLess(candidate(4,1)["residual_mm"],0)
        self.assertTrue(all(candidate(k,2)["residual_mm"] <= -230 for k in range(60)))
        self.assertEqual(src["full_advance_residual_mm"],-13)
        self.assertAlmostEqual(solve(True)["selected"]["residual_mm"],.647116,places=5)

    def test_polygon_corners_and_turn_range(self):
        for i, row in enumerate(CASES):
            p = row["source"]["profile"]
            self.assertEqual(solve(bool(i)),p)
            limits = p["selected"]
            for u,a in zip(PLATE_U,p["apothems_mm"],strict=True):
                def distance(r):
                    return math.hypot(u-limits["latest_mm"],3439.5-r/math.cos(math.pi/16))
                self.assertGreaterEqual(distance(a),470-1.e-8)
                self.assertLess(distance(a+10),470)
            for j in range(101):
                t = limits["earliest_mm"]+j*(limits["latest_mm"]-limits["earliest_mm"])/100
                self.assertLessEqual(math.hypot(309.5,max(0,5860-t)),330)
                self.assertLessEqual(math.hypot(max(0,3439.5-limits["split_mm"]),6120-t),330+1.e-8)
                self.assertGreaterEqual(6340-t,470)

    def test_endcap_periods(self):
        for row in CASES:
            cap = row["source"]["additions"]["14"]
            plates = cap["plates"]
            self.assertEqual([p["front_mm"] for p in plates],list(range(6168,6340,43)))
            self.assertEqual([p["layer"] for p in plates],list(range(60,64)))
            self.assertEqual([p["outer_mm"] for p in plates],row["source"]["profile"]["apothems_mm"])
            self.assertEqual(2*sum(p["carriers_per_side"] for p in plates),cap["carriers"])
            self.assertEqual(72*cap["carriers"],cap["channels"])
        self.assertEqual(decode(encode(14,2,15,63,4095))["layer"],63)
        with self.assertRaises(ValueError):
            encode(14,2,15,64,0)

    def test_native_checks(self):
        self.assertEqual(CASES[0]["addresses"]["digest"],CASES[1]["addresses"]["digest"])
        for row in CASES:
            a, b, ov = row["audit"],row["addresses"],row["overlaps"]
            self.assertEqual(ov["findings"],[])
            self.assertEqual(ov["tolerance_mm"],.001)
            self.assertEqual(ov["mothers"],10743)
            self.assertEqual(b["preserved_carriers"],356496)
            self.assertEqual(b["detector_sha256"],row["sha256"]["detector.xml"])
            self.assertEqual(a["parent_probes"],2714)
            self.assertEqual(a["new_probes"],row["changes"]["carriers"])
            self.assertEqual(a["all_probes"],sum(row["readback"].values()))
            self.assertEqual(len(row["readback"]),6)
            for key, v in row["source"]["additions"].items():
                self.assertAlmostEqual(a[key]["added_kg"],v["total_kg"],places=3)
                self.assertEqual(b["extra_channels"][key],v["channels"])

    def test_loads(self):
        for row, mass, channels in zip(CASES,[271670.586,281702.929],[723072,751680],strict=True):
            self.assertAlmostEqual(row["changes"]["total_kg"],mass,places=3)
            self.assertEqual(row["changes"]["channels"],channels)

    def test_sampling(self):
        self.assertEqual(REPORT["rays"],45210)
        for i,row in enumerate(CASES):
            p = {e["eta"]:e for e in row["profile"]}
            self.assertEqual(p[1.30]["rays_with_more_scintillator"],[0,78][i])
            self.assertGreater(p[1.30]["median_added_lambda"],.40)
            for j in range(132,143,2):
                self.assertEqual(p[j/100]["rays_with_more_scintillator"],0)
            self.assertLess(row["upstream_max_abs"],1.e-7)
            self.assertEqual(row["nearby_count"],80)
            self.assertEqual(row["nearby_max_ecal_X0_change"],0)
            self.assertEqual(len(row["exceptions"]),[4,2][i])

    def test_figures(self):
        for stem in ("layout","paths"):
            svg = ET.parse(OUT/(stem+".svg"))
            self.assertIsNone(svg.find(".//{*}image"))
            self.assertIsNotNone(svg.find(".//{*}path"))
            self.assertTrue((OUT/(stem+".png")).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
