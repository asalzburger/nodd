"""Reduce signed native scans, retaining the independent #167 control."""
import json

import numpy as np

from scan import ETA, FIELDS, GRID, PHI, ROOT, SPECIAL, WORK, sha

OUT = ROOT/"docs/validation/combined-calo"
REF = ROOT/"build/e600"
TOL = 1.e-7


def read(path, grid, columns):
    a = np.loadtxt(path)
    coordinates = np.array([(s, e, p) for s in (-1, 1) for e in grid for p in PHI+SPECIAL])
    if a.shape != (len(coordinates), columns+3) or not np.array_equal(a[:, :3], coordinates):
        raise ValueError(f"Grid mismatch in {path}")
    if not np.isfinite(a).all() or np.min(a[:, 3:]) < 0:
        raise ValueError(f"Invalid scan in {path}")
    return a[:, 3:].reshape(2, len(grid), len(PHI+SPECIAL), columns)


def maximum(a):
    return float(np.max(np.abs(a)))


def compare(a, e, h, core, fc, collar):
    forward = a[:, -len(ETA):]
    diff = forward[..., :2]-forward[..., 8:10]-e[..., :2]-h[..., :2]
    ref = forward[..., 11:13]-fc[..., :2]
    silica = forward[..., 5]-forward[..., 10]-core[..., 3]
    mask = forward[..., 2:5].sum(-1) < TOL
    previous = e[..., 2]+core[..., 2]+(fc[..., 2] if collar else 0.)
    residuals = dict(central_X0=maximum(diff[..., 0]), central_lambda=maximum(diff[..., 1]),
                     forward_reference_X0=maximum(ref[..., 0]), forward_reference_lambda=maximum(ref[..., 1]),
                     blade_X0=maximum(forward[..., 2]-e[..., 2]), core_silica_mm=maximum(silica),
                     collar_silica_mm=maximum(forward[..., 10]-(fc[..., 3] if collar else 0.)))
    if max(residuals.values()) > TOL or np.any(mask != (previous < TOL)):
        raise ValueError(residuals)
    if not collar and np.any(forward[..., 4]):
        raise ValueError("Unexpected F0 collar")
    native = forward[..., 8:10]-fc[..., :2]
    return dict(max_abs_control_residual=residuals,
                native_minus_reference_max_abs=dict(X0=maximum(native[..., 0]),
                                                   interaction_lengths=maximum(native[..., 1])))


def summarize(a):
    regular = a[:, :, :len(PHI)]
    em = a[..., 2:5].sum(-1)
    band = (np.array(GRID) >= 3.2) & (np.array(GRID) <= 3.6)
    bridge = (np.array(GRID) >= 3.25) & (np.array(GRID) <= 3.58)
    selected = em[:, band, :len(PHI)]
    silica = regular[:, bridge, :, 5]
    seam = em[:, bridge, len(PHI)+SPECIAL.index(90.)]
    return dict(transition_rays=selected.size, no_sampling=int((selected < TOL).sum()),
                transition_median_X0_lambda=np.median(regular[:, band, :, :2], axis=(0, 1, 2)).tolist(),
                bridge_rays=silica.size, crossing_silica=int((silica >= TOL).sum()),
                seam_rays=seam.size, seam_missing=int((seam < TOL).sum()),
                regular_medians={str(eta): np.median(regular[:, GRID.index(eta), :, :8],
                                 axis=(0, 1)).tolist() for eta in (.3, .94, 1.2, 2., 3.2, 3.4, 3.6, 4., 5.)})


def reduce():
    refs = {k: read(REF/(k+".dat"), ETA, 7) for k in ("ecal", "hcal", "core", "F1")}
    records, arrays = {}, {}
    for tag in ("F0", "F1"):
        folder = WORK/tag
        a = arrays[tag] = read(folder/"rays.dat", GRID, len(FIELDS))
        matched = compare(a, refs["ecal"], refs["hcal"], refs["core"],
                          refs["F1" if tag == "F1" else "core"], tag == "F1")
        data = {key: json.loads((folder/(key+".json")).read_text())
                for key in ("manifest", "overlaps", "audit", "readback", "lengths")}
        manifest = data.pop("manifest")
        if data["overlaps"]["findings"] or len(data["readback"]) != 5 or min(data["readback"].values()) < 1:
            raise ValueError(tag)
        records[tag] = dict(**data, **matched, **summarize(a), rays=a[..., 0].size,
                            sha256=manifest["sha256"], rays_sha256=sha(folder/"rays.dat"))
    control, test = records["F0"], records["F1"]
    for k in ("10", "11", "13", "14"):
        if control["audit"][k] != test["audit"][k]:
            raise ValueError("Shared inventory changed")
    for key in ("core_sampling_X0", "lar_mm", "scintillator_mm"):
        index = FIELDS.index(key)
        if maximum(arrays["F0"][..., index]-arrays["F1"][..., index]) > TOL:
            raise ValueError("Shared path changed: "+key)
    if (control["no_sampling"], test["no_sampling"], test["crossing_silica"],
            test["seam_missing"]) != (3332, 0, 446, 68):
        raise ValueError("Review changed coverage against #167")
    report = dict(status="Prototype geometry only", systems=manifest["systems"],
                  interfaces=manifest["interfaces"], cases=records,
                  grid=dict(absolute_eta=[[0, 2.58, .02], [2.6, 5.4, .01]], signs=[-1, 1],
                            regular_phi_deg=PHI, separate_probes_deg=SPECIAL, columns=FIELDS),
                  reference_sha256={k: sha(REF/(k+".dat")) for k in refs},
                  forward_mass_increment_kg=test["audit"]["15"]["total_kg"]-control["audit"]["15"]["total_kg"])
    (OUT/"results.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    return arrays


if __name__ == "__main__":
    reduce()
