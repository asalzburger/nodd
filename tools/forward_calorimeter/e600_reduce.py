"""Common-ray composition and independent checks for the E/600 forward study."""
import json
import math
from pathlib import Path

import numpy as np

import model
import e600_collar
from e600_scan import ETA, OUT, PHI, SPECIAL, TAGS, WORK

OPTIONS = ("F0", "F1", "F2", "F3")
# (r0, r1, u0, u1) in mm. Exclusive Al pieces inside the F3 replacement box.
WALL = ((470, 495, 4500, 4910), (495, 569, 4500, 4525),
        (544, 569, 4575, 4985), (301, 495, 4910, 4935),
        (301, 326, 4935, 5010), (375, 569, 4985, 5010))


def closure():
    """Return length through replacement aluminium for each absolute eta."""
    sh = np.sinh(ETA)
    return sum(np.maximum(0, np.minimum(b, r1*sh)-np.maximum(a, r0*sh))
               for r0, r1, a, b in WALL)/np.tanh(ETA)


def load():
    scans, records = {}, {}
    grid = np.array([(s, e, p) for s in (-1, 1) for e in ETA for p in PHI+SPECIAL])
    for key in TAGS:
        record = json.loads((WORK/(key+".json")).read_text())
        path = WORK/(key+".dat")
        if record["sha256"] != model.sha(path) or record["rays"] != len(grid):
            raise ValueError(f"Stale scan {key}")
        v = np.loadtxt(path)
        if not np.array_equal(grid, v[:, :3]) or not np.isfinite(v).all():
            raise ValueError(f"Inconsistent signed coordinates in {key}")
        if np.any(v[:, 3:] < 0) or np.any(v[:, 5] > v[:, 3]+1.e-7):
            raise ValueError(f"Incorrect material partition in {key}")
        scans[key] = v[:, 3:].reshape(2, len(ETA), -1, 7)
        records[key] = record
    return scans, records


def combine(scans):
    base, had, core = (scans[k] for k in ("ecal", "hcal", "core"))
    if (base[..., 4:7] > base[..., :3]+1.e-7).any():
        raise ValueError("ECAL subtraction exceeds the original")
    al = model.load_config()["materials"]["aluminium"]
    thickness = closure()[None, :, None]
    for key in OPTIONS:
        ec = base[..., :3].copy()
        if key == "F3":
            ec -= base[..., 4:7]
            ec[..., 0] += thickness/al["x0_mm"]
            ec[..., 1] += thickness/al["lambda_nuclear_mm"]
        # Each F1–F3 file already contains the core in its TOTAL columns.
        # Sampling and silica columns refer to the selected component alone.
        fc = core if key == "F0" else scans[key]
        collar = np.zeros_like(fc[..., 2]) if key == "F0" else fc[..., 2]
        silica = core[..., 3] + (0 if key == "F0" else fc[..., 3])
        yield key, dict(total_X0=ec[..., 0]+had[..., 0]+fc[..., 0],
                        total_lambda=ec[..., 1]+had[..., 1]+fc[..., 1],
                        EM_X0=ec[..., 2]+collar+core[..., 2], ECAL_X0=ec[..., 2],
                        collar_X0=collar, core_X0=core[..., 2], silica_mm=silica)


def spans(mask):
    indices = np.flatnonzero(mask)
    return [[ETA[g[0]], ETA[g[-1]]] for g in np.split(indices, np.where(np.diff(indices)>1)[0]+1)
            if g.size]


def stats(fields):
    a = {k: v[..., :len(PHI)] for k, v in fields.items()}
    med = {k: np.median(v, axis=(0, 2)) for k, v in a.items()}
    seam = fields["EM_X0"][:, :, len(PHI)+SPECIAL.index(90.)]
    band = (np.array(ETA) >= 3.2) & (np.array(ETA) <= 3.6)
    bridge = (np.array(ETA) >= 3.25) & (np.array(ETA) <= 3.58)
    special = [2.9, 3., 3.1, 3.2, 3.25, 3.3, 3.4, 3.5, 3.55, 3.6, 3.8, 4., 4.95, 5., 5.2]
    return dict(no_EM_all_rays=spans(np.max(a["EM_X0"], axis=(0, 2)) < 1.e-7),
                seam_no_EM_both_ends=spans(np.max(seam, axis=0) < 1.e-7),
                median_below_20_X0=spans(med["EM_X0"] < 20),
                transition_min_median_X0=min(med["EM_X0"][band]),
                transition_no_EM_rays=int(np.sum(a["EM_X0"][:, band, :] < 1.e-7)),
                bridge_no_silica_rays=int(np.sum(a["silica_mm"][:, bridge, :] < 1.e-7)),
                bridge_rays=a["silica_mm"][:, bridge, :].size,
                transition_rays=a["EM_X0"][:, band, :].size,
                median={str(eta): {k: float(value[ETA.index(eta)]) for k, value in med.items()}
                        for eta in special},
                per_end_no_EM=[int(np.sum(side < 1.e-7)) for side in a["EM_X0"]])


def rounded(x):
    if isinstance(x, dict):
        return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v) for v in x]
    return round(float(x), 6) if isinstance(x, (float, np.floating)) else x


def report():
    import e600_services
    scans, records = load()
    lost = scans["ecal"][..., 6][:, :, :len(PHI)]
    script = Path(__file__).resolve().parent
    sources = [script/n for n in ("model.py", "native.py", "inputs.json", "e600_collar.py",
                                  "e600_scan.py", "e600_native.py", "e600_services.py",
                                  "e600_reduce.py", "../hcal_response/e600_export.py")]
    data = dict(status="PROTOTYPE, no physics acceptance", source_revision="a145c72383c5091dc8860cdd1d386523de29aaf6",
                inputs={str(p.resolve().relative_to(model.ROOT)): model.sha(p) for p in sources},
                grid=dict(eta_min=ETA[0], eta_max=ETA[-1], step=.01, azimuths=len(PHI),
                          signs=[-1, 1], additional_phi_deg=SPECIAL),
                scans=records, collar=e600_collar.summary(), services=e600_services.build(),
                pocket=dict(wall_r0_r1_u0_u1_mm=WALL, lost_sampling_X0_max=lost.max(),
                            lost_sampling_X0_peak_median=np.median(lost, axis=(0, 2)).max(),
                            affected_eta=spans(lost.max(axis=(0, 2))>1.e-7)),
                options={k: stats(v) for k, v in combine(scans)})
    return rounded(data)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"results.json").write_text(json.dumps(report(), indent=2, allow_nan=False)+"\n")
