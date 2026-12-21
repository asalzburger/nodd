"""Check the published pilot and replay both figures without the native stack."""
import math
import unittest
from xml.etree import ElementTree

import figures
from native import systems
from pilot import GIB, POINTS, SEED, primaries
from results import VIEWS


class ReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = figures.read(figures.OUT/"results.json")
        cls.panels = figures.read(figures.OUT/"projections.json")

    def test_main_samples(self):
        self.assertEqual(self.data["systems"], systems("C"))
        # macOS and Linux libm can differ by a few last bits in asinh,
        # cosh and trigonometric projections. The discrete grid is exact.
        for row, (name, eta, phi) in zip(self.data["points"], POINTS, strict=True):
            self.assertEqual([row[0],row[2]], [name,phi])
            self.assertAlmostEqual(row[1], eta, delta=4*math.ulp(eta))
        self.assertEqual(set(self.data["cases"]), set("ABC"))
        for case, sample in self.data["cases"].items():
            run = sample["run"]
            self.assertEqual((run["case"],run["events"],run["workers"],run["seed"]),
                             (case,128,4,SEED))
            self.assertEqual(sample["overlaps"]["findings"], [])
            self.assertEqual(dict(sample["maps"]["counts"]),
                             {s["id"]:s["count"] for s in systems(case)})
            collections = sample["collections"]
            self.assertEqual(set(collections), {s["readout"] for s in systems(case)})
            self.assertEqual(sample["hits"], sum(c["hits"] for c in collections.values()))
            for name,c in collections.items():
                points = sample["events_with_hits_by_point"][name]
                self.assertEqual(len(points), len(POINTS))
                self.assertTrue(all(0<=n<=8 for n in points))
                self.assertEqual(sum(points), c["events_with_hits"])
                self.assertGreater(c["hits"], 0)
                self.assertEqual(c["step_flags"], 0)

    def test_replays_and_reserve(self):
        controls = self.data["controls"]
        self.assertEqual(set(controls), {"control","serial","replay"})
        for label, c in controls.items():
            n = 128 if label=="control" else 16
            self.assertEqual(c["matched_saved_fingerprints"], n)
            self.assertEqual(c["run"]["events"], n)
            main = self.data["cases"][c["run"]["case"]]
            self.assertEqual(c["run"]["compact"], main["run"]["compact"])
        for s in [*controls.values(), *self.data["cases"].values()]:
            self.assertEqual(s["run"]["exit_code"], 0)
            self.assertGreaterEqual(s["run"]["minimum_free"], s["run"]["reserve"])
            self.assertEqual(s["run"]["reserve"], 20*GIB)
            self.assertGreater(s["samples"], 1)
            self.assertGreater(s["root_bytes"], 0)

    def test_hcal_winding(self):
        audit = figures.read(figures.OUT/"winding.json")
        self.assertEqual(audit["by_system"], {"13":97, "16":56})
        self.assertEqual(audit["matched_solids"], 153)
        self.assertEqual(audit["before"]["reorderings"], 153)
        self.assertEqual(audit["after"]["reorderings"], 0)
        self.assertEqual(audit["native_diagnostics"], dict.fromkeys("ABC",0))
        groups = {"joint/"+k:v for k,v in self.data["cases"].items()}
        groups.update({k+"/"+v["run"]["case"]:v for k,v in self.data["controls"].items()})
        self.assertEqual(set(audit["runs"]), set(groups))
        for k,sample in groups.items():
            self.assertEqual(audit["runs"][k]["matched"], sample["run"]["events"])
            self.assertEqual(sample["messages"]["TGeoArb8::ComputeTwist"], 0)
            self.assertEqual(sample["messages"]["reordered_vertices"], 0)
            self.assertIn(audit["after"]["library_sha256"], sample["run"]["sha256"].values())

    def test_displays(self):
        reference = primaries()
        for view, idx in zip(self.panels, VIEWS, strict=True):
            actual, expected = view["primary"], reference[idx]
            self.assertEqual(actual.keys(), expected.keys())
            for key, value in expected.items():
                if key in {"eta","px","py","pz","momentum_GeV"}:
                    self.assertAlmostEqual(actual[key], value, delta=8*math.ulp(value))
                else:
                    self.assertEqual(actual[key], value)
        for panel in self.panels:
            self.assertTrue(0 < len(panel["bins"]) <= panel["hits"]-panel["outside"])
            for sid,z,r,energy in panel["bins"]:
                self.assertIn(sid, figures.SYSTEMS)
                self.assertTrue(0<z<8500 and 0<r<6000 and z%10==r%10==5)
                self.assertGreaterEqual(energy, 0)
        for name, svg in (("events", figures.events(self.panels)),
                          ("coverage", figures.coverage(self.data))):
            self.assertEqual(svg, (figures.OUT/(name+".svg")).read_text())
            self.assertTrue(ElementTree.fromstring(svg).tag.endswith("}svg"))
            with (figures.OUT/(name+".png")).open("rb") as f:
                self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
