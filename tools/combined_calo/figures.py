"""Paired vector and raster figures for ADR-012."""
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from reduce import GRID, OUT, PHI, ROOT, SPECIAL, reduce

sys.path.append(str(ROOT/"tools/hcal_response"))
from coupled_svg import save_svg

INK, GREY, TEAL, RED = "#172c42", "#dce4eb", "#007373", "#ab2655"
EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.edgecolor": GREY, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "xtick.color": INK, "ytick.color": INK})


def finish(fig, name):
    fig.savefig(OUT/(name+".png"), dpi=165, facecolor="white")
    save_svg(fig, OUT/(name+".svg"))
    plt.close(fig)


def overview(arrays):
    fig = plt.figure(figsize=(12, 7))
    fig.text(.065, .933, "E/600 with the full upstream collar", size=19, weight="bold")
    fig.text(.065, .89, "Combined calorimeter prototype     /     DD4hep     /     F0 removes the collar and its coolant")
    ax = fig.add_axes([.065, .22, .48, .58])
    ax.set_title("A    R–Z envelopes  ·  both ends", loc="left", pad=12)
    for lo, hi, r, upper, color, label in [
            (0, 4100, 1700, 2641.7, EC, "ECAL"), (4500, 5660, 301, 2949, EC, "ECAL"),
            (0, 5740, 3130, 5720, HC, "HCAL barrel"), (6340, 8930, 300, 5710, HC, "HCAL\nendcap"),
            (4850, 6650, 50, 290, FC, ""), (3950, 4390, 50, 450, FC, "")]:
        ax.add_patch(Rectangle((lo, r), hi-lo, upper-r, color=color, ec=INK, lw=.6))
        ax.text((lo+hi)/2, (r+upper)/2, label, va="center", ha="center", weight="bold",
                color="white" if color == HC else INK, rotation=90 if lo == 4500 else 0)
    ax.plot([4390, 4440, 4440, 9011, 9011], [444, 444, 294, 294, 5950], color=TEAL, lw=1.4)
    ax.plot([6650, 9071, 9071], [284, 284, 5950], color=TEAL, lw=1.1)
    for lo, hi, y in ((4100, 4500, 2240), (5740, 6340, 4540)):
        ax.annotate("", (lo, y), (hi, y), arrowprops=dict(arrowstyle="<->", color=INK, shrinkA=0, shrinkB=0))
        ax.text((lo+hi)/2, y+140, str(hi-lo), ha="center", va="bottom", weight="bold", rotation=90)
    for name, u, r, x, y in [("F1 collar", 4150, 220, 2650, 750), ("Core", 5790, 160, 6010, 1200)]:
        ax.annotate(name, (u, r), (x, y), ha="center", arrowprops=dict(arrowstyle="->", color=INK))
    ax.set(xlim=(0, 9480), ylim=(0, 6200), xlabel="|z|  [mm]", ylabel="R or HCAL apothem  [mm]")
    ax = fig.add_axes([.62, .22, .345, .58])
    ax.set_title("B    Forward EM sampling", loc="left", pad=12)
    ax.axvspan(3.2, 3.6, color="#e5f1f0")
    for tag, color in [("F1", TEAL), ("F0", "#607489")]:
        em = arrays[tag][..., 2:5].sum(-1)
        y = np.median(em[:, :, :len(PHI)], axis=(0, 2))
        ax.plot(GRID, y, label=tag+" median", color=color, lw=2.4, ls="--" if tag == "F0" else "-")
        if tag == "F1":
            seam = np.max(em[:, :, len(PHI)+SPECIAL.index(90.)], axis=0)
            ax.plot(GRID, seam, label="F1 at 90° · larger end", color=RED, lw=2.2, ls=":", zorder=4)
    ax.set(xlim=(3.08, 3.62), ylim=(-1, 85), xlabel="|η|", ylabel="Sampling depth  [X₀]")
    ax.legend(loc="upper center", frameon=False)
    ax.grid(axis="y", color=GREY)
    fig.text(.065, .077, "A    Coolant routes in teal are schematic. External ECAL and HCAL service reservations are omitted.")
    fig.text(.065, .043, "B    The shaded interval contains 4,018 regular rays. Finite sampling depth includes absorber and does not establish hit efficiency.")
    finish(fig, "overview")


def maps(arrays):
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5))
    fig.subplots_adjust(left=.07, right=.946, bottom=.145, top=.81, hspace=.5, wspace=.28)
    fig.text(.07, .92, "Material and active paths in the combined detector", size=18, weight="bold")
    fig.text(.07, .875, "F1   /   IP rays to 12 m   /   49 regular azimuths   /   two ends shown separately by the sign of η")
    # Every 0.02 through the full range, using the positive copy at zero.
    keep = [i for i, eta in enumerate(GRID) if round(eta*100) % 2 == 0]
    a = arrays["F1"][:, keep, :len(PHI)]
    a = np.concatenate((a[0, :0:-1], a[1]))
    for ax, title, index, cmap, limit in zip(axes.flat,
            ["Total radiation lengths  [X₀]", "Total interaction lengths  [λ]",
             "Sensitive liquid argon  [mm]", "Sensitive scintillator  [mm]"],
            [0, 1, 6, 7], ["viridis", "magma", "Blues", "Oranges"], [450, 23, 800, 220]):
        img = ax.imshow(a[..., index].T, extent=(-5.41, 5.41, 0, 360), aspect="auto", origin="lower",
                        interpolation="nearest", vmin=0, vmax=limit, cmap=cmap)
        ax.set(yticks=[0, 90, 180, 270, 360], ylabel="φ  [°]", xlabel="η")
        ax.set_title(title, loc="left")
        fig.colorbar(img, ax=ax, pad=.025, fraction=.045)
    fig.text(.07, .04, "Every 0.02 in η. World air excluded. Forward silica contributes to total material and is counted separately from LAr and scintillator.")
    finish(fig, "material")


if __name__ == "__main__":
    data = reduce()
    overview(data)
    maps(data)
