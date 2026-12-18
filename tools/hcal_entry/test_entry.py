"""Offline checks, including a fresh export of both short Barrel layouts."""
import json
import unittest
import xml.etree.ElementTree as ET

from entry import OUT, ROOT, lengths, profile, read
from extend import barrel, ex, inventory, model
from screen import layers
from routes import summary
from ports import report


def export_short(h):
    # Build the real carrier templates without a prior DD4hep installation.
    doc = ET.Element("lccdd")
    det = ET.SubElement(ET.SubElement(doc,"detectors"),"detector",id="16",root_template="BarrelRoot")
    c = read(model.CONFIG)
    c["layers"] = len(h)
    c["barrel"].update(front_apothem_mm=2647,outer_apothem_mm=3130,half_z_mm=3140)
    ex.carrier(det,"BarrelCarrier",model.unit_zero())
    widths = {q["unit"]:q["width_mm"] for l in model.barrel_layout(c) for q in l["edges"]}
    for uid,width in widths.items():
        ex.carrier(det,f"BarrelEdgeU{uid}",model.edge_unit(width),uid)
    change,points = barrel(det,16,h)
    poses,units = inventory(doc,16)
    return change,points,poses,units


class EntryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = read(OUT/"results.json")

    def test_all_pairs_and_existing_poses(self):
        original,_,old,_ = export_short(profile("retain")[16])
        change,points,new,units = export_short(lengths())
        self.assertTrue(all(new.get(k)==v for k,v in old.items()))
        added = new.keys()-old.keys()
        self.assertEqual(16*len(added),3200)
        self.assertEqual(16*sum(units[new[k][0]] for k in added),170112)
        self.assertEqual(len(set(p[0] for p in points)),3648)
        self.assertAlmostEqual(change["delta_kg"]-original["delta_kg"],self.d["keys"]["delta_kg"])
        self.assertEqual([r["rows"] for r in change["changes"]],[27]*6+[29]*5)

    def test_layer_bounds(self):
        expected = self.d["screen"]["layers"]
        for q,r in zip(layers(),expected,strict=True):
            self.assertEqual(q["new_mm"]-q["old_mm"],560)
            self.assertTrue(all(r[k]==v for k,v in q.items()))
            self.assertGreaterEqual(r["em_skin_lower_mm"],20)
            self.assertGreaterEqual(r["tracker_skin_mm"],20)
        self.assertEqual(sum(r["new_rows"]-r["old_rows"] for r in expected),48)
        self.assertEqual(self.d["screen"]["pairs_per_end"],2352)
        self.assertGreater(self.d["screen"]["min_angular_residual_mm"],84)

    def test_routes_and_hardware(self):
        # Allow sub-nanometre libm differences between platforms.
        def rounded(obj):
            return json.loads(json.dumps(obj),parse_float=lambda x:round(float(x),9))
        self.assertEqual(rounded(report()),rounded(self.d["ports"]))
        self.assertEqual(rounded(summary()),rounded(self.d["routes"]))
        self.assertEqual(self.d["routes"]["pieces"],1512)
        self.assertAlmostEqual(self.d["routes"]["barrel_join_u_mm"],4398.54163728)

    def test_receipts(self):
        d = self.d
        parent = read(ROOT/"docs/validation/compact-hcal/results.json")["cases"]["stagger"]
        self.assertEqual(d["parent_sha256"],parent["compact_sha256"])
        self.assertEqual(d["tracker_inputs"],parent["joint"]["inputs"])
        self.assertEqual(d["normal"],parent["normal"])
        for r in (d["overlaps"],d["overlay"]):
            self.assertEqual(r["findings"],[])
            self.assertEqual(r["tolerance_mm"],.001)
        self.assertEqual(d["overlay"]["nodes"]-d["overlaps"]["nodes"],1512+392+2)
        self.assertEqual(d["audit"]["16"]["carriers"],20576)
        self.assertEqual(sum(d["readback"].values()),6387)

    def test_matched_paths_and_seams(self):
        p = self.d["paths"]
        self.assertEqual((p["rays"],p["regular"]),(45210,40278))
        self.assertEqual(p["active_mm"]["signed_gains"],[512,383])
        self.assertEqual(p["steel_lambda"]["signed_gains"],[404,404])
        for measure in ("active_mm","steel_lambda"):
            r = p[measure]
            self.assertEqual(r["decreased"],0)
            self.assertEqual(r["special_max_abs"][1::3],[0,0])
            self.assertGreater(r["peak_mean"],0)
        self.assertGreater(p["minimum_regular_steel_through_3"],8)
        self.assertEqual(self.d["fine"]["rays"],4976)
        self.assertEqual(self.d["fine"]["steel_mm"]["delta_at_10"][0],
                         self.d["fine"]["steel_mm"]["delta_at_10"][1])

    def test_plot_pairs(self):
        for name in ("entry","layout","paths"):
            self.assertTrue(ET.parse(OUT/(name+".svg")).getroot().tag.endswith("svg"))
            self.assertEqual((OUT/(name+".png")).read_bytes()[:8],b"\x89PNG\r\n\x1a\n")


if __name__=="__main__":
    unittest.main()
