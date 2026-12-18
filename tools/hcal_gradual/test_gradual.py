"""Offline regression checks using the pinned geometry and native evidence."""
import math
import unittest
import xml.etree.ElementTree as ET

from profile_hcal import CASES, OUT, ROOT, SHORT, LONG, bound, profile, read

DATA = read(OUT/"results.json")


class Grade(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(len(SHORT),11)
        self.assertEqual(len(LONG),60)
        for name in CASES:
            p = profile(name)
            h = p[16]+p[13]
            self.assertEqual((h[0],h[-1]),(3140,6000))
            self.assertEqual(h,sorted(h))
            self.assertEqual(max(b-a for a,b in zip(h,h[1:])),2200 if name=="retain" else 260)
            for r,end,receipt in zip(SHORT+LONG,h,DATA[name]["layers"],strict=True):
                self.assertEqual((receipt["r_mm"],receipt["h_mm"]),(r,end))
                self.assertGreaterEqual(receipt["sampled_skin_mm"],20-1.e-7)
                self.assertLessEqual(end,bound(r))
                if r in SHORT:
                    self.assertGreater(end+10,bound(r))
        self.assertLess(bound(3431),6000)
        self.assertAlmostEqual(bound(3474),6000)

    def test_clearance_controls(self):
        # Moving the outer flange one layer inward or adding 1 mm to the
        # critical inner face violates the inherited tolerance.
        self.assertLess(350-math.hypot(3439.5-3431,6120-5790),20)
        x=3100+2*math.sqrt(400**2-153.75**2)
        self.assertLess(math.hypot(2905-2639.5,x-3331-120)-450,20)
        self.assertAlmostEqual(DATA["retain"]["layers"][6]["sampled_skin_mm"],20.5899,places=4)

    def test_actual_phase_and_pair_counts(self):
        for name in CASES:
            for sys,group in DATA[name]["changes"].items():
                for v in group["changes"]:
                    shift=abs([-60,-20,20,60][v["layer"]%4])
                    reach=(v["rows"]-1)*130+shift+120+80+20
                    self.assertLessEqual(reach,v["h_mm"])
                    self.assertGreater(reach+260,v["h_mm"])
                    self.assertEqual(v["rows"]%2,1)
        self.assertEqual([x["rows"] for x in DATA["retain"]["changes"]["13"]["changes"]][-3:],
                         [45,45,43])

    def test_native(self):
        for name in CASES:
            v=DATA[name]
            self.assertEqual(v["overlaps"]["tolerance_mm"],.001)
            self.assertEqual(v["overlaps"]["findings"],[])
            self.assertEqual(v["audit"]["endpoint_probes"],12896)
            self.assertEqual(len(v["readback"]),6)
            for system in ("13","16"):
                keys=v["keys"][system]
                self.assertEqual(keys["added"]-keys["removed"],v["changes"][system]["carriers"])
                self.assertAlmostEqual(v["audit"][system]["delta_kg"],v["changes"][system]["delta_kg"],places=4)
        self.assertEqual(DATA["retain"]["keys"]["13"]["removed"],0)
        self.assertEqual(DATA["retain"]["delta"]["channels"],38784)
        self.assertEqual(DATA["gradual"]["delta"]["channels"],-270528)

    def test_paths(self):
        parent=read(ROOT/"docs/validation/hcal-interface/results.json")["selected"]
        self.assertEqual(DATA["parent_rays_sha256"],parent["sha256"]["rays.dat"])
        self.assertEqual(DATA["rays"],45210)
        for name in CASES:
            v=DATA[name]
            self.assertLess(v["regular_control_max_abs"],1.e-7)
            self.assertEqual(v["nearby"]["entries"],648)
            self.assertEqual(v["nearby"]["max_ecal_X0_change"],0)
            self.assertEqual({p["phi"] for p in v["exceptions"]},{11.25,191.25})
        for k in ("lambda","scintillator_mm"):
            self.assertEqual(DATA["retain"][k]["decrease"],0)
            self.assertGreater(DATA["gradual"][k]["decrease"],0)

    def test_vector_figures(self):
        for stem in ("layout","paths"):
            doc=ET.parse(OUT/(stem+".svg"))
            self.assertIsNone(doc.find(".//{*}image"))
            self.assertIsNotNone(doc.find(".//{*}path"))
            self.assertTrue((OUT/(stem+".png")).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))


if __name__=="__main__":
    unittest.main()
