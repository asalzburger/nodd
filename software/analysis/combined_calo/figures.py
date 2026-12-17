"""Replot from committed matched-pilot bins only."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools/hcal_response"))
from coupled_svg import save_svg
from reduce import FIELDS, OUT, TAGS, load
from transport import MIRROR_POINTS

INK, GREY = "#172c42", "#dce4eb"
EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.edgecolor": GREY, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "xtick.color": INK, "ytick.color": INK})


def save(fig, name):
    fig.savefig(OUT/(name+".png"), facecolor="white", dpi=165)
    save_svg(fig, OUT/(name+".svg"))
    plt.close(fig)


def legend(fig):
    handles = [Line2D([], [], marker=m, mfc=c, mec=INK, ls="none", markersize=8)
               for m, c in [("o", "white"), ("s", INK)]]
    fig.legend(handles, ["F0  without collar", "F1  with collar"], loc="upper right",
               ncol=2, frameon=False, bbox_to_anchor=(.97, .986), columnspacing=1.2)


def compare(ax, keys, labels, field, color, title, unit):
    for tag, offset, marker in zip(TAGS, (-.12, .12), ("o", "s")):
        v = np.array([d[tag]["mean_se"][FIELDS.index(field)] for d in keys])
        ax.errorbar(np.arange(len(keys))+offset, v[:, 0]*unit, yerr=v[:, 1]*unit,
                    fmt=marker, ms=7, mec=INK, mfc="white" if tag == "F0" else color,
                    capsize=3, ecolor=INK, elinewidth=1.2, clip_on=False)
    ax.set_xlim(-.5, len(keys)-.5)
    ax.set_xticks(range(len(keys)), labels)
    ax.set_ylim(bottom=min(0., ax.get_ylim()[0]))
    ax.grid(axis="y", color=GREY, zorder=-1)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", pad=11)


def transition(bins):
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.1))
    fig.subplots_adjust(left=.064, right=.977, bottom=.16, top=.795, wspace=.25, hspace=.48)
    fig.text(.06, .935, "The collar and the 90° seam", size=18, weight="bold")
    fig.text(.06, .876, "50 GeV   /   |η| = 3.40   /   raw energy deposited in each sensitive medium   /   global φ on the horizontal axis")
    legend(fig)
    for i, (pdg, label) in enumerate([(11, "Electrons"), (22, "Photons"), (-211, "Negative pions")]):
        keys = [bins[k, 50, pdg] for k in ("bridge", "near", "seam")]
        for j, (field, color, detector) in enumerate([("silica", FC, "FCAL silica"), ("scintillator", HC, "HCAL scintillator")]):
            compare(axes[j, i], keys, ["10°", "90.21°", "90°"], field, color,
                    label+"   ·   "+detector, 1000)
            if i == 0:
                axes[j, i].set_ylabel("Mean deposit [MeV]")
    fig.text(.06, .067, "Each marker represents 24 showers, split equally between the two ends. Bars show one statistical standard error.")
    fig.text(.06, .031, "FCAL includes core and collar. The vertical scales vary by panel. A silica deposit alone does not predict the optical signal.")
    save(fig, "seam")


def angular(bins):
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.1))
    fig.subplots_adjust(left=.07, right=.97, bottom=.175, top=.795, wspace=.21, hspace=.56)
    fig.text(.065, .93, "Energy sharing at 50 GeV", size=18, weight="bold")
    fig.text(.065, .875, "Pointing controls at global φ = 10°   /   absolute η on the horizontal axis   /   separate scales for each observable")
    legend(fig)
    for ax, (pdg, field, color, title, scale) in zip(axes.flat, [
            (11, "LAr", EC, "Electrons   ·   ECAL liquid argon [GeV]", 1),
            (11, "silica", FC, "Electrons   ·   FCAL silica [MeV]", 1000),
            (-211, "scintillator", HC, "Negative pions   ·   HCAL scintillator [GeV]", 1),
            (-211, "escape_kinetic", "#94bdb5", "Negative pions   ·   kinetic energy leaving world [GeV]", 1)]):
        keys = [bins[k, 50, pdg] for k in ("bulk", "exit", "shoulder", "endcap", "inner", "bridge", "outer", "core", "aperture")]
        compare(ax, keys, ["0.30", "0.94", "1.65", "2.50", "3.20", "3.40", "3.60", "4.00", "5.00"],
                field, color, title, scale)
    fig.text(.065, .079, "Means ± one statistical standard error. Each point represents 12 showers per end. The horizontal spacing is categorical.")
    fig.text(.065, .039, "The air world extends to ±13 m transversely and ±20 m axially. Escape is scored at this boundary, beyond the calorimeters.")
    save(fig, "angular")


def signed(bins):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), sharey=True)
    fig.subplots_adjust(left=.076, right=.98, top=.715, bottom=.26, wspace=.08)
    fig.text(.068, .89, "Two ends at the same global azimuth", size=18, weight="bold")
    fig.text(.068, .80, "50 GeV electrons   /   core and collar silica   /   global φ = 10°   /   absolute η on the horizontal axis")
    for ax, tag, title in zip(axes, TAGS, ("F0   ·   no collar", "F1   ·   with collar")):
        rows = [bins[k, 50, 11][tag] for k in ("inner", "bridge", "outer", "core", "aperture")]
        idx = FIELDS.index("silica")
        for sign, label, dx, marker, color in [(0, "−z end", -.09, "o", INK), (1, "+z end", .09, "s", FC)]:
            ax.errorbar(np.arange(len(rows))+dx, [r["means_by_sign"][sign][idx]*1000 for r in rows],
                        yerr=[r["se_by_sign"][sign][idx]*1000 for r in rows], label=label,
                        fmt=marker, ms=7, mec=INK, mfc=color, ecolor=INK, capsize=3, elinewidth=1.2)
        ax.set_xticks(range(5), ["3.20", "3.40", "3.60", "4.00", "5.00"])
        ax.set_xlim(-.45, 4.45)
        ax.set_ylim(bottom=-5)
        ax.set_title(title, loc="left", pad=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GREY)
    axes[0].set_ylabel("Mean silica deposit [MeV]")
    fig.legend(*axes[1].get_legend_handles_labels(), frameon=False, loc="upper right", ncol=2, bbox_to_anchor=(.97, .965))
    fig.text(.068, .12, "Means ± one statistical standard error from 12 showers per marker. The negative end is rotated by 180° about x.")
    fig.text(.068, .063, "The same global φ samples different local azimuths. The separate mirrored scan compares equivalent positions.")
    save(fig, "ends")


def mirrored(rows):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), sharey=True)
    fig.subplots_adjust(left=.076, right=.98, top=.715, bottom=.26, wspace=.08)
    fig.text(.068, .89, "Matching the local azimuth", size=18, weight="bold")
    fig.text(.068, .80, "F1   /   50 GeV electrons   /   separate mirrored sample   /   absolute η on the horizontal axis")
    for ax, phi, label in zip(axes, (-10, 10), ("−10°", "+10°")):
        points = [next(r for r in rows if r["point"] == k and r["local_phi_deg"] == phi)
                  for k in MIRROR_POINTS]
        for tag, end, dx, marker, color in [("negative", "−z end", -.09, "o", INK), ("positive", "+z end", .09, "s", FC)]:
            ax.errorbar(np.arange(len(points))+dx, [r[tag]["mean_MeV"] for r in points],
                        yerr=[r[tag]["se_MeV"] for r in points], label=end, fmt=marker, ms=7,
                        mec=INK, mfc=color, ecolor=INK, capsize=3, elinewidth=1.2)
        ax.set_xticks(range(5), ["3.20", "3.40", "3.60", "4.00", "5.00"])
        ax.set_xlim(-.45, 4.45)
        ax.set_ylim(bottom=0)
        ax.set_title("Local φ = "+label, loc="left", pad=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GREY)
    axes[0].set_ylabel("Mean silica deposit [MeV]")
    fig.legend(*axes[1].get_legend_handles_labels(), frameon=False, loc="upper right", ncol=2, bbox_to_anchor=(.97, .965))
    fig.text(.068, .12, "Each marker shows a mean ± one statistical standard error from 12 showers. Both core and collar silica are included.")
    fig.text(.068, .063, "Opposite global azimuths select the same local direction. Compare the two ends within a panel, then compare panels.")
    save(fig, "mirror")


if __name__ == "__main__":
    bins = {(r["point"], r["energy"], r["pdg"]): r for r in load(OUT/"bins.json")}
    transition(bins)
    angular(bins)
    signed(bins)
    mirrored(load(OUT/'mirror.json')['comparisons'])
