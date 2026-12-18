"""Matched TGeo paths and compact angle summaries. See the reproduction note."""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools/combined_calo"))
from reduce import read
from scan import GRID, PHI, SPECIAL, FIELDS, sha

BASE = ROOT/"build/combined/F1"
STEP = ROOT/"build/stepped/F1"
OUT = ROOT/"docs/validation/stepped-hcal"


def load(path):
    return json.loads(path.read_text())


def calculate():
    control = load(OUT.parent/"combined-calo/results.json")["cases"]["F1"]
    if sha(BASE/"rays.dat") != control["rays_sha256"]:
        raise ValueError("Different F1 reference scan")
    manifest = load(STEP/"manifest.json")
    for filename, digest in manifest["sha256"].items():
        if sha(ROOT/filename) != digest or control["sha256"].get(filename, digest) != digest:
            raise ValueError(filename)
    old, new = [read(p/"rays.dat", GRID, len(FIELDS)) for p in (BASE, STEP)]
    delta = new-old
    if np.max(np.abs(delta[:, np.array(GRID) >= 1.02])) > 1.e-7:
        raise ValueError("Changes outside the short barrel")
    regular = delta[:, :, :len(PHI)]
    if np.max(abs(regular[:, :, :, [2, 3, 4, 5, 6, 8, 9]])) > 1.e-7 or np.min(regular) < -1.e-7:
        raise ValueError("Unexpected regular control residual")
    bad = np.argwhere(np.abs(delta[:, :, :, 2]) > 1.e-7)
    exceptions = [dict(eta=(-1 if i == 0 else 1)*GRID[j], phi_deg=(PHI+SPECIAL)[k],
                       before_X0=float(old[i,j,k,2]), after_X0=float(new[i,j,k,2]))
                  for i, j, k in bad]
    if any(p["phi_deg"] != 11.25 or abs(p["eta"]) not in (.5, .84) for p in exceptions):
        raise ValueError(exceptions)
    baseline, nearby = [np.loadtxt(p/"nearby.dat") for p in (BASE, STEP)]
    coords = [[s, e, 11.25+d] for s in (-1, 1) for e in (.5, .84) for d in (-.01, -.001, .001, .01)]
    if any(not np.array_equal(v[:, :3], coords) or not np.isfinite(v).all() for v in (baseline, nearby)):
        raise ValueError("Wrong seam probes")
    extra = nearby[:,5]-baseline[:,5]
    counts = load(STEP/"readback.json")
    if {k:v for k,v in counts.items() if k != "HCALBarrelStepHits"} != control["readback"]:
        raise ValueError("Readback control differs")
    path_metrics = []
    for j, eta in enumerate(GRID):
        if eta > 1.06:
            break
        q = regular[:, j, :, :]
        path_metrics.append(dict(eta=eta, median_added_X0=float(np.median(q[:,:,0])),
                                 median_added_lambda=float(np.median(q[:,:,1])),
                                 median_added_scintillator_mm=float(np.median(q[:,:,7])),
                                 min_added_lambda=float(q[:,:,1].min()),
                                 max_added_lambda=float(q[:,:,1].max())))
    summary = dict(status="DRAFT / PROTOTYPE", geometry=load(STEP/"step.json"),
                   native=load(STEP/"audit.json"), readback=counts, overlaps=load(STEP/"overlaps.json"),
                   sha256=manifest["sha256"], scans={str((p/f).relative_to(ROOT)): sha(p/f)
                       for f in ("rays.dat", "nearby.dat") for p in (BASE, STEP)},
                   rays_per_geometry=int(np.prod(old.shape[:3])), regular_phi=len(PHI),
                   special_phi_deg=SPECIAL, exceptions=exceptions, nearby_probes=len(nearby),
                   nearby_max_abs_ecal_X0_change=float(np.max(abs(extra))),
                   nearby_min_ecal_X0=float(np.min(nearby[:,5])), profiles=path_metrics)
    if summary["overlaps"]["findings"]:
        raise ValueError("Overlaps in the selected layout")
    (OUT/"results.json").write_text(json.dumps(summary, allow_nan=False, indent=2)+"\n")
    print(path_metrics[0], exceptions, summary["nearby_max_abs_ecal_X0_change"])
    return summary, regular


if __name__ == "__main__":
    calculate()
