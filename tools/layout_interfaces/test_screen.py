"""Offline issue 174 regression tests."""
import json
import math
import unittest
import xml.etree.ElementTree as ET

from screen import calculate, clearance, delta, OUT, path, ROOT


class LayoutStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = calculate()

    def test_replay(self):
        expected = json.loads((OUT/"results.json").read_text())

        def check(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(), b.keys())
                for key in a:
                    check(a[key],b[key])
            elif isinstance(a,list):
                for v,w in zip(a,b,strict=True):
                    check(v,w)
            elif isinstance(a,float):
                self.assertAlmostEqual(a,b,places=7)
            else:
                self.assertEqual(a,b)
        check(self.d,expected)

    def test_inventory_and_load_control(self):
        for sign,n in [("-1",5328),("1",5396)]:
            end = self.d["signed"][sign]
            self.assertEqual((end["short"],end["long"],end["pixel_equivalents"]), (792,604,n))
            self.assertLess(end["cells_used"],end["cells_available"])
            self.assertLess(end["demand_mm2"],end["capacity_mm2"])
            self.assertGreater(end["doubled_pixel_mm2"],end["capacity_mm2"])
            self.assertGreater(min(end["pixel_utilization"]),1)
            self.assertGreater(end["all_signals_kg"],end["strip_only_kg"])

    def test_face_and_area_units(self):
        p = self.d["panel"]
        self.assertAlmostEqual(p["kg_per_end"],3.53965248)
        self.assertAlmostEqual(p["hit_percent_X0"],2.06774197)
        self.assertLess(p["annulus_percent_X0"],p["hit_percent_X0"])
        self.assertLess(p["maximum_corner_mm"],1000)
        self.assertGreater(p["minimum_half_pitch_mm"],120)

    def test_bend_control(self):
        # Directly sample the distance to the upstream warm corner.
        for bend in (150,400):
            r = 3039.5-bend
            arc = [(4300+bend-bend*math.cos(i*math.pi/20000),
                    r+bend*math.sin(i*math.pi/20000)) for i in range(10001)]
            distance = min(math.hypot(u-4400,v-2949) for u,v in arc)
            # A curve passing through the warm volume has negative signed clearance.
            if any(u >= 4400 and v <= 2949 for u,v in arc):
                distance = -distance
            self.assertAlmostEqual(clearance(4400,bend),distance-65,places=4)
        self.assertLess(clearance(4400,400),0)
        self.assertGreater(clearance(4400,150),0)
        self.assertGreater(min(self.d["route"]["ordinary_slot_mm"]),0)
        self.assertLess(self.d["route"]["utility_slot_mm"],0)

    def test_step_bounds(self):
        m = self.d["magenta"]
        self.assertEqual(m["periods"],8)
        self.assertTrue(m["residual_mm"]-43 < 140 <= m["residual_mm"])
        self.assertAlmostEqual(m["gross_steel_t_per_end"],46.46911162)
        self.assertEqual([m["rigid_max_mm"],m["full_sweep_max_mm"]],[30,0])
        self.assertEqual(self.d["cyan"]["rigid_max_mm"],40)

    def test_paths(self):
        self.assertEqual(path(0,4100,4500,1700,2600),0)
        self.assertAlmostEqual(path(math.asinh(2),100,300,0,400),100*math.sqrt(5))
        self.assertLess(delta(1.861,"cyan"),-104)
        self.assertLess(delta(3.718,"magenta"),-344)
        for name in ("extra","extra_corner"):
            self.assertEqual(self.d["paths"][name]["loss_bins"],0)
        self.assertEqual(self.d["paths"]["cyan"]["loss_bins"],147)

    def test_published_vectors(self):
        for name in ("interfaces","paths"):
            tree = ET.parse(OUT/(name+".svg"))
            self.assertIsNone(tree.find(".//{*}image"))
            self.assertIsNotNone(tree.find(".//{*}path"))
            self.assertTrue((OUT/(name+".png")).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertTrue((ROOT/"docs/design/inputs/DES-003-layout-174.md").exists())


if __name__ == "__main__":
    unittest.main()
