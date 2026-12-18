"""Retain paired finite-path summaries, control checks and native receipts."""
import json
import sys

import numpy as np

from faces import PARENT, WORK, ROOT, OUT, solve

sys.path.insert(0, str(ROOT/"tools/combined_calo"))
from reduce import read
from scan import FIELDS, GRID, PHI, SPECIAL, sha


def load(path):
    return json.loads(path.read_text())


def case(folder, before, tight):
    receipts = {k:load(folder/(k+".json")) for k in ("overlaps","readback","audit","addresses","source")}
    manifest = load(folder/"manifest.json")
    for path, digest in manifest["sha256"].items():
        if sha(ROOT/path) != digest:
            raise ValueError("Stale compact source "+path)
    if (receipts["overlaps"]["findings"] or receipts["source"]["profile"] != solve(tight)
            or receipts["addresses"]["detector_sha256"] != sha(folder/"detector.xml")
            or receipts["addresses"]["extra_probes"] != receipts["audit"]["new_probes"]):
        raise ValueError("Mismatched geometry evidence")
    after = read(folder/"rays.dat", GRID, len(FIELDS))
    delta = after-before
    regular = delta[:,:,:len(PHI)]
    other = np.max(abs(regular[:,:,:,[2,3,4,5,6,8,9,10,11,12]]))
    if other > 1.e-7 or regular.min() < -1.e-7:
        raise ValueError("Unexpected loss or upstream change on the regular grid")
    # Keep every diagnostic with inconsistent ECAL sampling, outside the summaries.
    exceptions = [dict(eta=(-1 if s == 0 else 1)*GRID[j], phi=(PHI+SPECIAL)[k],
                       parent_X0=float(before[s,j,k,2]), current_X0=float(after[s,j,k,2]))
                  for s,j,k in np.argwhere(abs(delta[:,:,:,2]) > 1.e-7)]
    if any(e["phi"] not in (11.25,191.25) for e in exceptions):
        raise ValueError("Unexpected ECAL residual")
    old, new = [np.loadtxt(p/"seam-control.dat") for p in (PARENT,folder)]
    coords = [[s,e,phi+d] for s in (-1,1) for e in (.16,.5,.84,.98,1.)
              for phi in (11.25,191.25) for d in (-.01,-.001,.001,.01)]
    if any(not np.array_equal(v[:,:3],coords) or not np.isfinite(v).all() or v[:,5].min() <= 0
           for v in (old,new)) or np.max(abs(old[:,5]-new[:,5])) > 1.e-7:
        raise ValueError("Off-seam ECAL controls changed")
    # At zero, retain both grid entries for the parent comparison.
    profile = []
    for j, eta in enumerate(GRID):
        if eta not in (0,.8,.9,.92,1.,1.1,1.2,1.26,1.28,1.3,1.32,1.34,1.36,1.38,1.4,
                        1.42,1.44,1.46,1.48,1.5,1.52,1.6,2.,3.,3.7,4.):
            continue
        values = regular[:,j]
        profile.append(dict(eta=eta, median_added_lambda=float(np.median(values[:,:,1])),
                            median_added_scintillator_mm=float(np.median(values[:,:,7])),
                            rays_with_more_scintillator=int((values[:,:,7] > 1.e-7).sum()),
                            min_total_lambda=float(after[:,j,:len(PHI),1].min())))
    additions = list(receipts["source"]["additions"].values())
    receipts.update(sha256={name:sha(folder/name) for name in
                     ("detector.xml","materials.xml","source.json","rays.dat","seam-control.dat")},
                    changes={k:sum(q[k] for q in additions) for k in ("total_kg","channels","boards","carriers")},
                    heat_W=[sum(q["local_heat_W"][i] for q in additions) for i in range(3)],
                    more_scintillator=int((regular[:,:,:,7] > 1.e-7).sum()),
                    more_depth=int((regular[:,:,:,1] > 1.e-7).sum()), upstream_max_abs=float(other), exceptions=exceptions, nearby_count=len(old),
                    nearby_max_ecal_X0_change=float(np.max(abs(old[:,5]-new[:,5]))), profile=profile)
    return receipts, regular


def calculate():
    prior = load(OUT.parent/"stepped-hcal/results.json")
    for filename in ("detector.xml","rays.dat"):
        f = PARENT/filename
        if sha(f) != {**prior["sha256"],**prior["scans"]}[str(f.relative_to(ROOT))]:
            raise ValueError("Parent receipt mismatch")
    before = read(PARENT/"rays.dat", GRID, len(FIELDS))
    result = dict(status="DRAFT / PROTOTYPE", base_revision="2b5f0b1e5f8247778511924d6ba487d93fd1ae9a",
                  rays=int(np.prod(before.shape[:3])), regular_phi=len(PHI), diagnostics= SPECIAL,
                  parent_sha256={f:sha(PARENT/f) for f in ("detector.xml","rays.dat","seam-control.dat")})
    arrays = {}
    for name,folder in (("selected",WORK),("tight",ROOT/"build/paired-tight/F1")):
        row, arrays[name] = case(folder,before,name=="tight")
        result[name] = row
        print(name,row["changes"],row["heat_W"],row["exceptions"])
    (OUT/"results.json").write_text(json.dumps(result,allow_nan=False,indent=2)+"\n")
    return result, arrays


if __name__ == "__main__":
    calculate()
