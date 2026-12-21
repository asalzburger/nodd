"""Check the direction grid, masks, paired identities and archived material maps."""
import json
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

    def test_figures(self):
        for name,svg in figures.render(OUT).items():
            self.assertEqual(svg,(OUT/(name+".svg")).read_text())
            self.assertTrue(ElementTree.fromstring(svg).tag.endswith("}svg"))
            with (OUT/(name+".png")).open("rb") as f:
                self.assertEqual(f.read(8),b"\x89PNG\r\n\x1a\n")
