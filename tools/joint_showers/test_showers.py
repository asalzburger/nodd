"""Offline checks for the fixed-angle scan and its compact evidence."""
from hashlib import sha256
import math
from pathlib import Path
import unittest
from xml.etree import ElementTree

import figures
from campaign import BLOCK, HERE, PDG, POINTS, REPEATS, SEED, pilot, primaries
from reduce import OUT, METRICS, combine, load, match, mean_se, subtract, wilson


class Design(unittest.TestCase):
    def test_primaries(self):
        rows=primaries(REPEATS)
        self.assertEqual(len(rows),3648)
        self.assertEqual(rows[:BLOCK],primaries(1))
        self.assertEqual(BLOCK,114)
        for i,r in enumerate(rows):
            self.assertEqual((r["event"],r["repeat"]),(i,i//BLOCK))
            self.assertEqual(r["pdg"],PDG[i%3])
            self.assertAlmostEqual(math.hypot(r["px"],r["py"],r["pz"],pilot.MASS[r["pdg"]]),50)
            self.assertAlmostEqual(math.asinh(r["pz"]/math.hypot(r["px"],r["py"])),r["eta"])
        self.assertEqual(len({(r["point"],r["pdg"],r["eta"]) for r in rows}),BLOCK)

    def test_angles(self):
        rows=primaries(1)
        self.assertEqual(len(POINTS),19)
        for i,(key,eta,phi) in enumerate(POINTS):
            plus,minus=rows[6*i],rows[6*i+3]
            self.assertEqual(plus["point"],key)
            self.assertEqual(plus["eta"],-minus["eta"])
            self.assertEqual(plus["phi_deg"],phi)
            self.assertAlmostEqual(minus["phi_deg"],phi if eta<3 else 360-phi)
            self.assertAlmostEqual(plus["px"],minus["px"])
            self.assertAlmostEqual(plus["py"],minus["py"]*(1 if eta<3 else -1))

    def test_uncertainty(self):
        self.assertEqual(match([1,3],[1,2]),[0,1])
        with self.assertRaises(ValueError):
            match([1],[1,2])
        self.assertAlmostEqual(mean_se([0,2])[1],1)
        self.assertEqual(combine([(2,3),(4,4)]),(3,2.5))
        self.assertEqual(subtract((2,3),(4,4)),(-2,5))
        self.assertAlmostEqual(wilson(0,32)[1],.107179198255)
        self.assertAlmostEqual(wilson(32,32)[0],1-wilson(0,32)[1])
        with self.assertRaises(ValueError):
            wilson(33,32)


class Evidence(unittest.TestCase):
    def test_receipts(self):
        d=load(OUT/"results.json")
        self.assertEqual(set(d["cases"]),set("ABC"))
        self.assertEqual(d["replayed"],BLOCK)
        for name in ("seeds.json","primaries.json","particles.HEPEvt"):
            self.assertEqual(len({r["run"]["sha256"][name] for r in d["cases"].values()}),1)
        for sample in [*d["cases"].values(),d["control"]]:
            r=sample["run"]
            self.assertEqual(r["events"],BLOCK if sample==d["control"] else BLOCK*REPEATS)
            self.assertEqual(r["events"],sample["readback"]["events"])
            self.assertEqual(r["workers"],1 if sample==d["control"] else 12)
            self.assertEqual(sample["placements"],498352 if r["case"]=="A" else 545034)
            self.assertEqual((r["seed"],r["physics"],r["cut_mm"]),(SEED,"FTFP_BERT",.7))
            self.assertEqual(r["exit_code"],0)
            self.assertFalse(any(r["diagnostics"].values()))
            self.assertGreaterEqual(r["minimum_free"],20*pilot.GIB)
            for name in ["Score.cpp","campaign.py","observe.py","CMakeLists.txt"]:
                self.assertEqual(r["sha256"][name],sha256((HERE/name).read_bytes()).hexdigest())
            self.assertEqual(sample["readback"]["verify_sha256"],sha256((HERE/"verify.py").read_bytes()).hexdigest())

    def test_bins(self):
        rows=load(OUT/"bins.json")
        self.assertEqual(len(rows),3*BLOCK)
        index={(r["case"],r["point"],r["pdg"],r["eta"]):r["metrics"] for r in rows}
        self.assertEqual(len(index),3*BLOCK)
        for r in rows:
            self.assertEqual(r["n"],REPEATS)
            self.assertIn(r["escape_over_25"],range(REPEATS+1))
            d=r["metrics"]
            self.assertEqual(set(d),set(METRICS))
            for m,s,z in d.values():
                self.assertTrue(math.isfinite(m+s) and m>=0 and s>=0 and z in range(REPEATS+1))
                self.assertEqual(m==0,z==REPEATS)
            self.assertAlmostEqual(d["calo"][0],sum(d[k][0] for k in ["ecal","hcal","fcal"]),delta=1e-7)
            self.assertAlmostEqual(d["all_deposit"][0],sum(d[k][0] for k in ["calo","signals","pipe","tracker","air_world"]),delta=1e-7)
            if r["case"]!="C":
                self.assertEqual(d["signals"][0],0)
        paired=load(OUT/"paired.json")
        self.assertEqual(len(paired),2*BLOCK)
        for r in paired:
            x,y=r["case"].split("-")
            key=r["point"],r["pdg"],r["eta"]
            for field,(delta,sd) in r["metrics"].items():
                self.assertAlmostEqual(delta,index[(x,*key)][field][0]-index[(y,*key)][field][0],delta=1e-7)
                self.assertGreaterEqual(sd,0)

    def test_contrasts(self):
        data=figures.load()
        contrasts=load(OUT/"contrasts.json")
        self.assertEqual(len(contrasts),27)
        for r in contrasts:
            for m,(effect,se) in r["metrics"].items():
                def score(point):
                    return figures.estimate(data,r["case"],point,r["pdg"],m)
                diff,err=subtract(score(r["point"]),combine([score(k) for k in r["reference"]]))
                self.assertAlmostEqual(diff,effect,delta=1e-7)
                self.assertAlmostEqual(err,se,delta=1e-7)

    def test_replay(self):
        for name,svg in figures.render().items():
            self.assertEqual(svg,(OUT/(name+".svg")).read_text())
            self.assertTrue(ElementTree.fromstring(svg).tag.endswith("}svg"))
            self.assertEqual((OUT/(name+".png")).read_bytes()[:8],b"\x89PNG\r\n\x1a\n")
