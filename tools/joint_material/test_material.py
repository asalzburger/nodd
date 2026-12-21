"""Check the direction grid, masks, paired identities and archived material maps."""
import json
from hashlib import sha256
from pathlib import Path
import unittest
from xml.etree import ElementTree

import numpy as np

import figures
from campaign import N, TARGETS, grid
from reduce import M, OUT, ROLES, binned, paired


class MaterialTest(unittest.TestCase):
    def test_grid(self):
        u=grid("production")
        self.assertEqual(len(u),1000000+2*len(TARGETS)+404)
        self.assertTrue(np.allclose(np.linalg.norm(u,axis=1),1,rtol=0,atol=1e-15))
        x=u[:M].reshape(N,N,3)
        np.testing.assert_array_equal(x[::-1,:,:2],x[:,:,:2])
        np.testing.assert_array_equal(x[::-1,:,2],-x[:,:,2])
        eta=np.arcsinh(x[:,0,2]/np.hypot(x[:,0,0],x[:,0,1]))
        np.testing.assert_allclose(eta,np.arange(N)*.01-4.995,rtol=0,atol=4e-15)
        np.testing.assert_array_equal(u[M:],grid("targets"))

    def test_mask(self):
        ok=np.zeros(M,dtype=bool)
        ok[:2]=True
        values=np.zeros(M)
        values[1]=6
        values[9]=100
        self.assertEqual(binned(values,mask=ok)[0,0],3)
        self.assertEqual(binned(values,mask=ok)[0,1],-1)
        self.assertEqual(binned(values,how="max")[0,0],100)
        self.assertEqual(binned(values)[0,0],1.06)

    def test_matched_residuals(self):
        a=np.zeros((3,42))
        a[0,30]=10
        b=a.copy()
        b[1,30]=11
        b[:,24]=1
        b[0,26]=.3
        b[1,26]=2
        data=paired(a,b,b[:,24:26],np.zeros((3,2)))
        self.assertEqual(data["entry_changes"],1)
        self.assertEqual(data["common"],1)
        self.assertEqual(data["pre_above_1e_6"],1)
        self.assertEqual(data["detector_above_1e_6"],0)
        self.assertEqual(data["pre_X0"]["mean"],.3)

    def test_receipts(self):
        report=json.loads((OUT/"results.json").read_text())
        self.assertEqual(set(report["cases"]),set("ABC"))
        self.assertEqual(set(report["controls"]),set("AC"))
        for case,s in report["cases"].items():
            r=s["run"]
            self.assertEqual(r["events"],M+2*len(TARGETS)+404)
            self.assertEqual(s["scan"]["roles"],ROLES)
            self.assertEqual(s["regular"]["first_ecal"]+s["regular"]["missing"],M)
            self.assertEqual(sum(v for k,v in s["scan"]["placements"]),498352 if case=="A" else 545034)
            self.assertEqual(s["scan"]["logical_counts"][5],392 if case=="C" else 0)
            self.assertEqual(r["exit_code"],0)
            self.assertFalse(any(r["messages"].values()))
            self.assertGreaterEqual(r["minimum_free"],r["reserve"])
            self.assertLess(s["max_path_error_mm"],1e-4)
            self.assertLess(s["max_wall_error_mm"],1e-5)
            self.assertLess(max(s["ownership_max"]),1e-8)
        self.assertEqual(len({q["run"]["sha256"]["directions.bin"] for q in report["cases"].values()}),1)
        for c in report["controls"].values():
            self.assertEqual(c["matched"],2*len(TARGETS)+404)
        maps=json.loads((OUT/"maps.json").read_text())
        counts=np.array(maps["atlas"]["entries"])
        self.assertEqual(int(counts.sum()),report["cases"]["C"]["regular"]["first_ecal"])
        self.assertTrue(np.array_equal(counts==0,np.array(maps["atlas"]["before_X0"])==-1))

    def test_source_and_control_identity(self):
        report=json.loads((OUT/"results.json").read_text())
        receipts=[s["run"] for group in ["cases","controls"] for s in report[group].values()]
        for name in ["campaign.py","Scan.cpp","CMakeLists.txt"]:
            digest=sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            self.assertEqual({r["sha256"][name] for r in receipts},{digest})
        self.assertEqual(len({r["sha256"]["nodd-material"] for r in receipts}),1)
        for case,control in report["controls"].items():
            self.assertEqual(control["run"]["threads"],1)
            self.assertEqual(control["run"]["region"],case=="C")
            for key in ["compact","libraries","datasets","geant4"]:
                self.assertEqual(control["run"][key],report["cases"][case]["run"][key])
        for v in report["cases"].values():
            self.assertEqual(v["scan"]["carrier_roots"],124)
            self.assertEqual(v["run"]["threads"],14)

    def test_coverage_and_profiles(self):
        d=json.loads((OUT/"maps.json").read_text())
        report=json.loads((OUT/"results.json").read_text())
        c=report["cases"]["C"]["regular"]
        self.assertEqual(d["crossings"]["ecal"],d["atlas"]["entries"])
        for key,values in d["crossings"].items():
            a=np.array(values)
            self.assertEqual(a.shape,(100,100))
            self.assertTrue(((a>=0)&(a<=100)).all())
            if key=="fcal":
                self.assertEqual(int(a.sum()),c["sensitive_directions"]["15"])
        for case,s in d["upstream"].items():
            counts=np.array(s["count"])
            data=report["cases"][case]["regular"]
            self.assertEqual(int(counts.sum()),data["first_ecal"])
            self.assertTrue(np.array_equal(counts==0,np.array(s["mean_X0"])==-1))
            self.assertAlmostEqual(np.average(s["mean_X0"],weights=counts),data["before_X0"]["mean"],delta=6e-6)
        for role,values in d["mean"].items():
            self.assertEqual(np.shape(values),(2,200))
            for i in range(2):
                self.assertAlmostEqual(np.mean(values[i]),c["material"][role][i]["mean"],delta=6e-6)

    def test_material_closure(self):
        report=json.loads((OUT/"results.json").read_text())
        for pair in ("B-A","C-B"):
            deltas=report["pairs"][pair]
            self.assertEqual(deltas["common"],650000)
            self.assertEqual(deltas["entry_changes"],0)
            self.assertEqual(deltas["pre_above_1e_6"],0)
            self.assertEqual(deltas["detector_above_1e_6"],0)
            self.assertEqual(report["navigation_differences"][pair]["calo_mask"],0)
            self.assertEqual(report["navigation_differences"][pair]["thin_mask"],0)
        for case in report["cases"].values():
            coverage=case["regular"]["coverage"]
            self.assertEqual(sum(b["n"] for b in coverage["bands"]),M)
            self.assertEqual(sum(b["below_one"] for b in coverage["bands"]),824)
            self.assertEqual(coverage["below_one_phi_deg"],[89.82,90.18,269.82,270.18])
            self.assertEqual(coverage["below_one_missed"],coverage["below_one"])

    def test_target_order(self):
        targets=json.loads((OUT/"targets.json").read_text())
        self.assertEqual(len(targets["points"]),2*len(TARGETS))
        for i,(name,eta,phi) in enumerate(TARGETS):
            for j,sign in enumerate((1,-1)):
                p=targets["points"][2*i+j]
                self.assertEqual(p["name"],name)
                self.assertAlmostEqual(p["eta"],sign*eta,places=12)
                self.assertAlmostEqual(p["phi_deg"],phi,places=12)
                a,b,c=p["upstream_X0"]
                if c is None:
                    self.assertIsNone(p["signals_before_X0"])
                    self.assertIsNone(a)
                    self.assertIsNone(b)
                else:
                    self.assertAlmostEqual(c-b,p["signals_before_X0"],delta=1e-6)
        for key,name,col in [("hcal_lambda","sector","hcal_lambda"),("fcal_X0","seam","fcal_X0")]:
            curves=targets["seams"][key]
            self.assertEqual(np.shape(curves),(2,101))
            centres=[p[col] for p in targets["points"] if p["name"]==name]
            np.testing.assert_allclose(np.array(curves)[:,50],centres,rtol=0,atol=6e-6)

    def test_figures(self):
        for name,svg in figures.render(OUT).items():
            self.assertEqual(svg,(OUT/(name+".svg")).read_text())
            self.assertTrue(ElementTree.fromstring(svg).tag.endswith("}svg"))
            with (OUT/(name+".png")).open("rb") as f:
                self.assertEqual(f.read(8),b"\x89PNG\r\n\x1a\n")
