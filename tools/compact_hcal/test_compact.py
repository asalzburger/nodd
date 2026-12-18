"""Standard-library regressions on the calculation, geometry and reduced receipts."""
import math
import unittest
import xml.etree.ElementTree as ET

from layout import OUT, ROOT, ROOT_LAMBDA, G4_LAMBDA, profile, read
from build import model
from joints import OFFSETS, group, quarter


class CompactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = profile()
        cls.data = read(OUT/"results.json")
        cls.cases = cls.data["cases"]
        cls.new = cls.cases["stagger"]

    def test_arithmetic_and_native_depth(self):
        self.assertEqual(self.p,self.data["profile"])
        for length in (ROOT_LAMBDA,G4_LAMBDA):
            self.assertLess(45*30/length,8)
            self.assertGreaterEqual(46*30/length,8)
        for key,counts in (("control",(64,60)),("aligned",(58,46)),("stagger",(58,46))):
            rows = self.cases[key]["normal"]["controls"]
            self.assertEqual({(q["side"],q["r_mm"]) for q in rows},
                             {(s,r) for s in (-1,1) for r in (1200,4500)})
            for q in rows:
                expected = counts[int(q["r_mm"]==4500)]*30
                self.assertAlmostEqual(q["steel_mm"],expected,places=5)
                self.assertAlmostEqual(q["lambda_steel"],expected/ROOT_LAMBDA,places=6)

    def test_envelopes(self):
        p = self.p
        self.assertEqual(p["plates_u_mm"],list(range(5800,6316,43)))
        self.assertEqual(p["rear_mm"],5800+58*43+10)
        self.assertEqual(p["rear_gap_mm"],120+20)
        self.assertEqual(min(p["jacket_clearance_mm"])>=20,True)
        lo,turn,hi = p["turn_mm"]
        self.assertEqual((hi-lo-50,turn,6316-hi-450),(6,5825,20))
        self.assertEqual(p["receiving_band_mm"],[p["rear_mm"]+50,p["rear_mm"]+200])
        self.assertEqual(p["coolant_far_mm"],max(p["coolant_turns_mm"])+18+3)
        self.assertEqual(p["cut_mm"],14*43+24)
        self.assertEqual(set(self.data["unchanged_xml"]),{"10","11","13","16"})

    def test_split_clearance_and_phase(self):
        helper = model.endcap_helpers()
        phases = sorted((i%4*22.5+OFFSETS[group(i)])%90 for i in range(16))
        self.assertEqual(phases,[(k+.5)*5.625 for k in range(16)])
        self.assertLess(2*math.degrees(math.asin(10/310)),5.625)
        for a in [310,5690]+[r-20 for r in self.p["apothems_mm"]]:
            for angle in OFFSETS:
                c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
                poly = quarter(helper,a,angle)
                self.assertGreater(helper.polygon_area(poly),0)
                for x,y in poly:
                    self.assertGreaterEqual(min(c*x+s*y,c*y-s*x),10-1e-8)
                    for k in range(16):
                        self.assertLessEqual(x*math.cos(math.pi*k/8)+y*math.sin(math.pi*k/8),a+1e-8)

    def test_seams_are_not_averaged_away(self):
        for name,n in (("control",0),("aligned",358),("stagger",0)):
            result = self.cases[name]
            self.assertEqual(result["rows"],45210)
            self.assertEqual(result["regular_through_3"]["count"],16758)
            self.assertEqual(result["regular_through_3"]["below"],n)
            self.assertEqual(result["special_through_3"][1]["min_lambda"],0)
        self.assertEqual(self.new["cuts"]["rays"],38528)
        self.assertEqual(self.new["cuts"]["below"],0)
        self.assertLess(self.new["regular_through_3"]["worst_delta"]["value"],-3)

    def test_inventory_and_probes(self):
        ledger,audit = self.new["ledger"],self.new["audit"]
        self.assertEqual(ledger["old_carriers"]-ledger["removed"],ledger["kept"])
        self.assertEqual(ledger["kept"]+ledger["added"],90112)
        self.assertEqual(ledger["channels"],90112*72)
        self.assertEqual(audit["probes"],ledger["added"]+50*32)
        self.assertEqual(audit["all_probes"],sum(self.new["readback"].values()))
        self.assertEqual((audit["water"],audit["fibres"]),(40,94272))
        self.assertAlmostEqual(sum(ledger["mass_g"].values())/1000,audit["endcap"]["total_kg"],places=4)
        self.assertEqual([q["layer"] for q in ledger["plates"]],self.p["layers"])

    def test_joint_world(self):
        plain,joint = self.new["overlaps"],self.new["joint"]["overlap"]
        self.assertEqual(joint["nodes"]-plain["nodes"],393)
        for r in (plain,joint,self.cases["aligned"]["overlaps"]):
            self.assertEqual(r["tolerance_mm"],.001)
            self.assertEqual(r["findings"],[])

    def test_figures_and_selector(self):
        for name in ("layout","depth"):
            self.assertTrue(ET.parse(OUT/(name+".svg")).getroot().tag.endswith("svg"))
            self.assertEqual((OUT/(name+".png")).read_bytes()[:8],b"\x89PNG\r\n\x1a\n")
        select = read(ROOT/"detector/config/combined-calorimeter-baseline.json")
        self.assertEqual(select["sha256"]["detector.xml"],self.cases["control"]["compact_sha256"])


if __name__=="__main__":
    unittest.main()
