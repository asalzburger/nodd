"""Reduce the two native path scans against the selected ADR-013 geometry."""
import json
import sys
import numpy as np

from profile_hcal import BASE, CASES, OUT, ROOT, WORK, read, screen

sys.path.insert(0,str(ROOT/"tools/combined_calo"))
from reduce import read as paths
from scan import FIELDS, GRID, PHI, SPECIAL, sha


def calculate():
    reference = read(OUT.parent/"hcal-interface/results.json")["selected"]
    if any(sha(BASE/n)!=reference["sha256"][n] for n in ("detector.xml","rays.dat")):
        raise ValueError("Wrong baseline")
    parent = paths(BASE/"rays.dat",GRID,len(FIELDS))
    report = dict(source="8b217d9b79cbbb8256718abc890a1a1fd3805ac6",
                  parent_rays_sha256=sha(BASE/"rays.dat"),rays=int(np.prod(parent.shape[:3])),
                  regular_phi=len(PHI),diagnostic_phi=SPECIAL)
    curves = {}
    for case in CASES:
        folder = WORK/case/"F1"
        manifest = read(folder/"manifest.json")
        for path,digest in manifest["sha256"].items():
            if sha(ROOT/path)!=digest:
                raise ValueError(path)
        row = {k:read(folder/(k+".json")) for k in ("overlaps","changes","audit","keys","readback")}
        if row["overlaps"]["findings"] or row["keys"]["sha256"]!=sha(folder/"detector.xml"):
            raise ValueError("Invalid geometry receipt")
        row["layers"] = screen(case)
        for item in row["layers"]:
            key = str(item["system"])
            if manifest["interfaces"]["gradual_half_lengths_mm"][key][item["layer"]]!=item["h_mm"]:
                raise ValueError(item)
        diff = paths(folder/"rays.dat",GRID,len(FIELDS))-parent
        delta = diff[:,:,:len(PHI)]
        unchanged = float(np.max(abs(delta[...,[2,3,4,5,6,8,9,10,11,12]])))
        if unchanged>1e-7:
            raise ValueError("Upstream difference on regular grid")
        row["exceptions"] = [dict(eta=GRID[j]*(-1 if s==0 else 1),phi=(PHI+SPECIAL)[k],
                                  delta_ecal_X0=float(diff[s,j,k,2]))
                             for s,j,k in np.argwhere(abs(diff[...,2])>1e-7)]
        coords = np.array([(s,k/100,p+d) for s in (-1,1) for k in range(0,162,2)
                           for p in (11.25,191.25) for d in (-.001,.001)])
        before,after = [np.loadtxt(f/"grade-offsets.dat") for f in (BASE,folder)]
        if any(not np.array_equal(v[:,:3],coords) or not np.isfinite(v).all() for v in (before,after)):
            raise ValueError("Wrong off-seam grid")
        offset = float(np.max(abs(before[:,5]-after[:,5])))
        if offset>1.e-7 or any(e["phi"] not in (11.25,191.25) or abs(e["eta"])>1.6
                               for e in row["exceptions"]):
            raise ValueError("Unexpected ECAL change")
        row["nearby"] = dict(entries=len(before),max_ecal_X0_change=offset,
                             sha256=sha(folder/"grade-offsets.dat"),parent_sha256=sha(BASE/"grade-offsets.dat"))
        row["regular_control_max_abs"] = unchanged
        row["rays_sha256"] = sha(folder/"rays.dat")
        row["delta"] = {k:sum(v[k] for v in row["changes"].values())
                        for k in ("channels","carriers","delta_kg")}
        curves[case] = {}
        for field in (1,7):
            d = delta[...,field]
            med = np.median(d,axis=(0,2))
            key = FIELDS[field]
            curves[case][key] = med
            row[key] = dict(increase=int((d>1e-7).sum()),decrease=int((d< -1e-7).sum()),
                            minimum=float(d.min()),maximum=float(d.max()),
                            median_profile={str(e):float(m) for e,m in zip(GRID,med,strict=True)
                                            if .7<=e<=1.6})
        report[case] = row
        print(case,row["delta"],len(row["exceptions"]))
        for key in ("lambda","scintillator_mm"):
            r = row[key]
            p = r["median_profile"]
            print(key,r["increase"],r["decrease"],r["minimum"],r["maximum"],
                  min(p.items(),key=lambda q:q[1]),max(p.items(),key=lambda q:q[1]))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"results.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report,curves


if __name__=="__main__":
    calculate()
