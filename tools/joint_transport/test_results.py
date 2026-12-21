"""Check the published pilot and replay both figures without the native stack."""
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
        self.assertEqual(self.data["points"], [list(p) for p in POINTS])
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

    def test_displays(self):
        self.assertEqual([p["primary"] for p in self.panels], [primaries()[i] for i in VIEWS])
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
