"""Reduce the isolated PROTOTYPE scans and render common-scale comparisons."""
import json

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

from coupled_svg import save_svg
from coupled_scan import FIELDS, ETA, PHI, SPECIAL, PAIRS, OUT, WORK, model

FIG = OUT / "figures"
N = len(PHI)
Y = np.asarray(ETA)
INK, MUTED, GRID = "#172c42", "#486078", "#dce4eb"
COLORS = ["#20384f", "#bd4382", "#1378b5", "#008575", "#d45a0a"]
LABELS = ["Reference", "ECAL shift", "45 rows", "660 mm pair", "Compact"]
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": GRID, "axes.titleweight": "bold", "axes.titlecolor": INK})
# From independent finite-plate intersections in protocol.md, rounded to 1 µm or better.
STEEL = {6260: [1827.767901, 2651.572534, 2779.826350, 515.964529],
         6000: [1827.767901, 2412.490138, 2569.154409, 333.842379],
         5740: [1827.767901, 2193.963808, 2358.504295, 151.720230]}


def read(tag, mode="scan"):
    phis = PHI + SPECIAL if mode == "scan" else PHI
    path = WORK / tag / (mode + ".txt")
    raw = np.loadtxt(path).reshape(len(ETA), len(phis), 2 + len(FIELDS))
    assert np.isfinite(raw).all() and (raw[:, :, 2:] >= 0).all()
    assert (raw[:, :, 0] == Y[:, None]).all() and (raw[:, :, 1] == phis).all()
    return np.moveaxis(raw[:, :, 2:], -1, 0)


def components():
    info, data = {}, {}
    for tag in sorted({f"e{g}" for g, _ in PAIRS.values()} | {f"h{h}" for _, h in PAIRS.values()}):
        base = WORK / tag
        ec = tag.startswith("e")
        xml = base / "combined" if ec else base
        receipt = json.loads((base / "run.json").read_text())
        assert receipt["compact"] == model.sha(xml / "detector.xml")
        assert receipt["materials"] == model.sha(xml / "materials.xml")
        assert receipt["scan_sha256"] == model.sha(base / "scan.txt")
        if receipt["reference_check"]:
            assert receipt["reference_check"]["max_abs_difference"] < 1e-6
        q = read(tag)
        if ec:
            receipt["passive_max_X0_regular"] = {
                name: float(q[k, :, :N].max()) for k, name in enumerate(FIELDS[5:], 5)}
            assert (q[7] <= q[0] - q[3] + 1e-9).all()
            assert (q[3] + q[5] + q[6] <= q[0] + 1e-9).all() and q[3].max() > 25
        else:
            pos = [ETA.index(x) for x in (0., .94, 1.3, 4.)]
            np.testing.assert_allclose(q[4, pos, N], STEEL[int(tag[1:])], rtol=0, atol=1e-5)
            inv = json.loads((base / "inventory.json").read_text())
            receipt["inventory"] = dict(rows=inv["rows"], tiles=inv["counts"]["sensitive_tiles"],
                                        powered_channels=inv["counts"]["powered_channels"],
                                        steel_t=inv["material_totals"]["Steel235"]["mass_g"]/1e6,
                                        local_service_budgets=inv["local_service_budgets"])
        data[tag] = {"scan": q}
        receipt["stress_sha256"] = {}
        for mode in (["minus", "plus"] if ec else ["minus", "plus", "turn"]):
            data[tag][mode] = read(tag, mode)
            receipt["stress_sha256"][mode] = model.sha(base / (mode + ".txt"))
        info[tag] = receipt
    return info, data


def flags(e, h):
    # Independent visual screening flags. Neither cut is an acceptance requirement.
    return (e[3] < 25).astype(int) + 2 * (h[1] < 10).astype(int)


def summary(e, h):
    f = flags(e, h)
    joint = f == 3
    blind = (e[2] == 0) & (h[2] == 0)
    return dict(directions=int(f.size), joint_count=int(joint.sum()),
                first_joint_abs_eta=float(np.abs(Y)[joint.any(axis=1)].min()),
                joint_at_abs_eta_le_3=int(joint[np.abs(Y) <= 3].sum()),
                both_zero_active_count=int(blind.sum()),
                first_both_zero_abs_eta=float(np.abs(Y)[blind.any(axis=1)].min()),
                min_sampling_X0_abs_eta_le_3=float(e[3, np.abs(Y) <= 3].min()),
                last_active_ecal_abs_eta=float(np.abs(Y)[(e[2] > 0).any(axis=1)].max()),
                median_pair_lambda_090_104=float(np.median((e[1]+h[1])[(abs(Y)>=.90)&(abs(Y)<=1.04)])))


def compare():
    info, data = components()
    report = dict(scope="Geometric depth only. No shower, field, connected services or forward insert.",
                  inputs="7221ea21b2c928ea45f8720045b4397e2154e8f4", components=info,
                  sources={p.name: model.sha(p) for p in model.ROOT.glob("tools/hcal_response/coupled_*.py")},
                  software=dict(numpy=np.__version__, matplotlib=mpl.__version__),
                  grid=dict(eta_first=-4, eta_last=4, step=.02, phi_centres_deg="(i+0.5)*360/97, i=0..96",
                            special_deg=SPECIAL, flags="ECAL sampling <25 X0 and HCAL total <10 nuclear lengths",
                            weighting="one count per signed eta and global phi point, specials separate"),
                  layouts={})
    pairs = {}
    for label, (g, half) in PAIRS.items():
        ec, hc = data[f"e{g}"], data[f"h{half}"]
        e, h = ec["scan"], hc["scan"]
        pairs[label] = (e, h)
        result = dict(gap_mm=g, half_mm=half, modes={}, phi_medians={})
        report["layouts"][label] = result
        for mode in ("scan", "minus", "plus", "turn"):
            a = ec["scan" if mode == "turn" else mode][:, :, :N]
            b = hc[mode][:, :, :N]
            result["modes"][mode] = summary(a, b)
        for eta in (.94, 1.30, 1.40, 1.60, 3.20, 3.80, 4.):
            i = ETA.index(eta)
            result["phi_medians"][str(eta)] = {
                k: float(np.median(x[i, :N])) for k, x in
                [("sampling_X0", e[3]), ("LAr_mm", e[2]), ("scint_mm", h[2]),
                 ("HCAL_lambda", h[1]), ("pair_lambda", e[1]+h[1])]}
        i = ETA.index(.94)
        result["eta094_phi10"] = dict(steel_mm=h[4, i, N], scint_mm=h[2, i, N],
                                        pair_lambda=e[1, i, N]+h[1, i, N])
        result["eta094_seam_scint_mm"] = {str(phi): h[2, i, N+j] for j, phi in enumerate(SPECIAL)}
    (OUT / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return pairs


def header(fig, title, description):
    fig.text(.035, .964, title, fontsize=20, weight="bold", va="top")
    fig.text(.035, .917, description, fontsize=11, color=MUTED, va="top")
    fig.text(.967, .959, "nODD    /    PROTOTYPE", weight="bold", ha="right", color="#007373")


def save(fig, name):
    fig.savefig(FIG / (name + ".png"), dpi=155, facecolor="white")
    save_svg(fig, FIG / (name + ".svg"))
    plt.close(fig)


def atlas(pairs, name, title, subtitle, fields):
    fig, axes = plt.subplots(5, 3, figsize=(15, 10.6))
    fig.subplots_adjust(left=.136, right=.967, top=.795, bottom=.098, wspace=.105, hspace=.14)
    header(fig, title, subtitle)
    for i, (label, (e, h)) in enumerate(pairs.items()):
        y = np.mean(axes[i, 0].get_position().intervaly)
        gap, half = PAIRS[label]
        fig.text(.035, y+.02, f"{label}   {LABELS[i]}", weight="bold", fontsize=11)
        fig.text(.035, y-.006, f"{gap} mm gap", color=MUTED)
        fig.text(.035, y-.026, f"{47 - (6260-half)//130} HCAL rows", color=MUTED)
        for k, (heading, get, upper, cmap) in enumerate(fields):
            ax = axes[i, k]
            v = get(e, h)[:, :N]
            assert v.max() <= upper
            im = ax.imshow(v.T, origin="lower", aspect="auto", extent=(-4.01, 4.01, 0, 360),
                           interpolation="nearest", vmin=0, vmax=upper, cmap=cmap)
            ax.set_yticks([0, 180, 360])
            ax.set_xticks(range(-4, 5))
            ax.tick_params(length=2, labelsize=8, labelbottom=i == 4, labelleft=k == 0)
            if i == 0:
                pos = ax.get_position()
                fig.text(pos.x0, .858, heading, fontsize=12, weight="bold")
                bar = fig.colorbar(im, cax=fig.add_axes([pos.x0, .834, pos.width, .011]),
                                   orientation="horizontal")
                bar.ax.tick_params(labelsize=8, length=2, pad=2)
            if i == 4:
                ax.set_xlabel("Signed pseudorapidity  η")
    fig.text(.035, .02, "Vertical axis   φ (degrees)     •     401 × 97 IP directions per layout     •     "
             "Same scale down each column     •     Separate seam probes excluded", color=MUTED)
    save(fig, name)


def forward(pairs):
    fig, axes = plt.subplots(5, 2, figsize=(13, 9.5))
    fig.subplots_adjust(left=.17, right=.96, top=.79, bottom=.103, wspace=.09, hspace=.16)
    header(fig, "Where both calorimeters lose depth",
           "Forward detail   /   Each point compares ECAL sampling material with the full HCAL path on the same ray.")
    palette = ["#e6edf1", "#f5c15f", "#529bd3", "#802752"]
    labels = ["Neither flag", "ECAL only  < 25 X₀", "HCAL only  < 10 λᵢ", "Both flags"]
    fig.legend(handles=[Patch(color=c, label=t) for c, t in zip(palette, labels)], loc="upper left",
               bbox_to_anchor=(.026, .885), ncol=4, frameon=False, fontsize=11)
    for i, (label, (e, h)) in enumerate(pairs.items()):
        y = np.mean(axes[i, 0].get_position().intervaly)
        fig.text(.034, y, label+"   "+LABELS[i], weight="bold", va="center")
        for j, ax in enumerate(axes[i]):
            ax.imshow(flags(e, h)[:, :N].T, cmap=mpl.colors.ListedColormap(palette),
                      origin="lower", extent=(-4.01, 4.01, 0, 360), vmin=-.5, vmax=3.5,
                      aspect="auto", interpolation="nearest")
            ax.set_xlim((3, 4.01) if j else (-4.01, -3))
            ax.set_yticks([0, 180, 360])
            ax.tick_params(labelleft=j == 0, labelbottom=i == 4, length=2, labelsize=9)
            if i == 4:
                ax.set_xlabel("Signed pseudorapidity  η")
            if i == 0:
                ax.set_title(["Negative end", "Positive end"][j], loc="left", fontsize=11)
    fig.text(.035, .022, "Vertical axis   φ (degrees)     •     Diagnostic thresholds only     •     "
             "No forward calorimeter, collar or external service material", color=MUTED)
    save(fig, "forward")


def profiles(pairs):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.4))
    fig.subplots_adjust(left=.08, right=.965, top=.79, bottom=.11, wspace=.16, hspace=.34)
    header(fig, "How shortening changes the two transitions",
           "Medians over 97 global azimuths at each positive η. Curves with identical component geometry are grouped.")
    panels = [
        ("ECAL barrel–endcap overlap", "Sampling depth  [X₀]", (1.18, 1.82),
         lambda e, h: e[3], ["A", "B/C/E", "D"]),
        ("HCAL transition", "ECAL + HCAL  [λᵢ]", (.76, 1.18),
         lambda e, h: e[1]+h[1], ["A/B", "C/D", "E"]),
        ("ECAL inner aperture", "Sensitive LAr  [mm]", (2.95, 3.40),
         lambda e, h: e[2], ["A", "B/C/E", "D"]),
        ("HCAL inner aperture", "Sensitive scintillator  [mm]", (3.35, 4.),
         lambda e, h: h[2], ["A/B", "C/D", "E"])]
    for ax, (title, unit, limits, f, groups) in zip(axes.flat, panels):
        select = (Y >= limits[0] - .02) & (Y <= limits[1] + .02)
        for i, group in enumerate(groups):
            v = f(*pairs[group[0]])[select, :N]
            for key in group.split("/")[1:]:
                np.testing.assert_allclose(f(*pairs[key])[select, :N], v, atol=1e-6, rtol=0)
            ax.plot(Y[select], np.median(v, axis=1), color=[COLORS[0], COLORS[2], COLORS[4]][i],
                    label=group, lw=2.1, ls=["-", "--", "-."][i], marker="o", ms=3)
        ax.set(xlim=limits, xlabel="Pseudorapidity  η", ylabel=unit)
        ax.grid(color=GRID, lw=.7)
        ax.set_title(title, loc="left", pad=10, fontsize=12)
        ax.legend(ncol=3, fontsize=9, framealpha=.93, loc="best", handlelength=2)
    fig.text(.035, .026, "A  Reference     /     B  ECAL shift     /     C  400 mm, 45 rows     /     "
             "D  660 mm, 45 rows     /     E  400 mm, 43 rows                Geometry only", color=MUTED)
    save(fig, "profiles")


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    pairs = compare()
    atlas(pairs, "depth", "Sensitive path and joint interaction depth",
          "Only sensitive volumes contribute to the first two columns. The last column includes active and passive material.",
          [("ECAL  /  liquid argon  [mm]", lambda e, h: e[2], 800, "viridis"),
           ("HCAL  /  scintillator  [mm]", lambda e, h: h[2], 220, "inferno"),
           ("ECAL + HCAL  /  nuclear lengths  [λᵢ]", lambda e, h: e[1]+h[1], 24, "cividis")])
    atlas(pairs, "material", "Radiation lengths along the same directions",
          "ECAL sampling includes the electrodes and absorbers. The total columns also include local structures, baths and services.",
          [("ECAL  /  sampling  [X₀]", lambda e, h: e[3], 70, "viridis"),
           ("ECAL  /  all material  [X₀]", lambda e, h: e[0], 70, "viridis"),
           ("HCAL  /  all material  [X₀]", lambda e, h: h[0], 200, "cividis")])
    atlas(pairs, "interaction", "Interaction lengths and combined radiation depth",
          "All instrumented and passive material inside each native component. World material is excluded.",
          [("ECAL  /  nuclear lengths  [λᵢ]", lambda e, h: e[1], 5, "viridis"),
           ("HCAL  /  nuclear lengths  [λᵢ]", lambda e, h: h[1], 20, "cividis"),
           ("ECAL + HCAL  /  radiation  [X₀]", lambda e, h: e[0]+h[0], 260, "magma")])
    atlas(pairs, "passive", "What a ray crosses in the ECAL",
          "The upstream integral overlaps the first two categories. White indicates no sampling intersection in the last column.",
          [("Vessel walls and supports  [X₀]", lambda e, h: e[5], 6, "viridis"),
           ("Local boards and cooling  [X₀]", lambda e, h: e[6], .8, "magma"),
           ("Before the first sampling piece  [X₀]",
            lambda e, h: np.ma.masked_where(e[3] == 0, e[7]), 6, "cividis")])
    forward(pairs)
    profiles(pairs)
