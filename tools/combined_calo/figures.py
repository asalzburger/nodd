"""Paired vector and raster figures for ADR-012."""
import json
import subprocess
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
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


PURPLE, LANE = "#594194", "#e5dff6"


def draw_routes(ax, gap, *, detail=False):
    lw = 2.1 if detail else 1.15
    start, turn = gap["bus_u_mm"]
    lo, hi = gap["lane_mm"]
    ax.add_patch(Rectangle((start, lo), turn-start, hi-lo, fc=LANE,
                           ec=PURPLE, lw=.7, ls=":", zorder=2))
    for name, points in gap["routes"].items():
        # Endcap and barrel routes overlap in projection beyond the rear bend.
        xy = np.asarray(points)
        if name == "endcap":
            xy = xy[xy[:, 0] <= turn]
        ax.plot(*xy.T, color=PURPLE, ls="--", lw=lw, zorder=3)
        if detail:
            ax.scatter(*xy[0], marker="o", fc="white", ec=PURPLE, s=24, zorder=4)


def barrel_detail(fig, gap):
    ax = fig.add_axes([.087, .154, .868, .223])
    ax.set_title("C    Barrel service space   ·   proposed routes projected from separate azimuths",
                 loc="left", pad=12)
    b, e, h = gap["barrel_mm"], gap["endcap_mm"], gap["face_mm"]
    lo, hi = gap["lane_mm"]
    left, right = gap["neck_mm"]
    for u, v, r, out, color in [(0, 4100, 2200, b, EC), (4500, 5660, 2200, e, EC),
                                (0, 5740, h, 3800, HC), (6340, 8930, 2200, 3800, HC)]:
        ax.add_patch(Rectangle((u, r), v-u, out-r, fc=color, ec=INK, lw=.6))
    ax.add_patch(Rectangle((left, b), right-left, h-b, facecolor="#f4f1fb",
                           edgecolor=PURPLE, lw=.8, ls=":"))
    draw_routes(ax, gap, detail=True)
    ax.set(xlim=(0, 6600), ylim=(2400, 3410), ylabel="R or apothem  [mm]", xlabel="|z|  [mm]",
           xticks=[0, 1000, 2000, 3000, 4000, 4500, 5660, 6340],
           yticks=[b, e, h], yticklabels=[f"{b:g}", f"{e:g}", f"{h:g}"])
    def label(u, r, text, color=INK, **kw):
        ax.text(u, r, text, ha="center", va="center", color=color, **kw)
    label(1460, 3270, "HCAL barrel   ·   inner face", "white", weight="bold")
    label(1500, 2520, "ECAL barrel   ·   warm vessel", weight="bold")
    label(5000, 2660, "ECAL\nendcap", weight="bold")
    label(6480, 2900, "HCAL endcap", "white", weight="bold", rotation=90)
    ax.annotate("", (310, h), (310, b), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2,
                                                        shrinkA=0, shrinkB=0))
    label(1550, 2965, f"{h-b:.1f} mm   ·   air in DD4hep", weight="bold", fontsize=12)
    label(1550, 2805, "No continuous fill assigned")
    for u, r, title in [((left+right)/2, h-65, f"Port zone   ·   {left}–{right}"),
                        (4930, hi-10, f"{hi-lo:g} mm service lane")]:
        ax.annotate(title, (u, r), (u, 3280), ha="center", color="white", weight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1))
    label(5980, 2600, "600 mm\nexit", weight="bold")
    ax.annotate("Barrel\nroute", (3520, 2850), (4240, 2770), color=PURPLE, ha="center",
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1))
    ax.annotate("Endcap\nroute", (5475, 2920), (5980, 2840), color=PURPLE, ha="center",
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1))
    fig.text(.087, .082, f"Beside the ECAL endcap, the {h-e:g} mm gap allows {lo-e:g} mm + "
             f"a {hi-lo:g} mm lane (R{lo:g}–{hi:g}) + {h-hi:g} mm. There are 16 stations per end.")
    fig.text(.087, .05, "Dashed routes reserve space for nitrogen, liquid argon at utility stations, warm water, power, controls and data fibres.",
             color=PURPLE)
    fig.text(.087, .022, "Port openings and supports still need design. The DD4hep material totals exclude the proposed external services.")


def overview(arrays):
    gap = json.loads(subprocess.check_output(
        [sys.executable, "-B", ROOT/"tools/combined_calo/barrel_gap.py"]))
    fig = plt.figure(figsize=(12, 10.8))
    fig.text(.07, .95, "E/600 with the full upstream collar", size=19, weight="bold")
    fig.text(.07, .918, "DD4hep prototype   /   F0 omits the collar and its coolant")
    ax = fig.add_axes([.07, .545, .48, .312])
    ax.set_title("A    R–Z envelopes  ·  both ends", loc="left", pad=12)
    for lo, hi, r, upper, color, label in [
            (0, 4100, 1700, 2641.7, EC, "ECAL"), (4500, 5660, 301, 2949, EC, "ECAL"),
            (0, 5740, 3130, 5720, HC, "HCAL barrel"), (6340, 8930, 300, 5710, HC, "HCAL\nendcap"),
            (4850, 6650, 50, 290, FC, ""), (3950, 4390, 50, 450, FC, "")]:
        ax.add_patch(Rectangle((lo, r), hi-lo, upper-r, fc=color, ec=INK, lw=.6))
        ax.text((lo+hi)/2, (r+upper)/2, label, va="center", ha="center", weight="bold",
                color="white" if color == HC else INK, rotation=90 if lo == 4500 else 0)
    draw_routes(ax, gap)
    ax.text(1450, 2885, f"{gap['face_mm']-gap['barrel_mm']:.1f} mm   ·   see C", va="center", ha="center", weight="bold", size=9)
    ax.plot([4390, 4440, 4440, 9011, 9011], [444, 444, 294, 294, 5950], color=TEAL, lw=1.4)
    ax.plot([6650, 9071, 9071], [284, 284, 5950], color=TEAL, lw=1.1)
    for lo, hi, y in ((4100, 4500, 2240), (5740, 6340, 4540)):
        ax.annotate("", (lo, y), (hi, y), arrowprops=dict(arrowstyle="<->", color=INK, shrinkA=0, shrinkB=0))
        ax.text((lo+hi)/2, y+140, str(hi-lo), ha="center", va="bottom", weight="bold", rotation=90)
    for name, u, r, x, y in [("F1 collar", 4150, 220, 2650, 750), ("Core", 5790, 160, 6010, 1200)]:
        ax.annotate(name, (u, r), (x, y), ha="center", arrowprops=dict(arrowstyle="->", color=INK))
    ax.set(xlim=(0, 9480), ylim=(0, 6200), xlabel="|z|  [mm]", ylabel="R or HCAL apothem  [mm]")
    ax = fig.add_axes([.627, .545, .338, .312])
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
    fig.legend(handles=[Patch(fc=c, label=k) for c, k in [(EC, "ECAL"), (HC, "HCAL"), (FC, "FCAL")]],
               loc="upper right", bbox_to_anchor=(.974, .978), ncol=3, frameon=False)
    fig.text(.07, .473, "A    Teal shows forward coolant. Purple dashes show proposed ECAL routes. The central barrel gap is air.")
    fig.text(.07, .447, "B    The shaded band contains 4,018 regular rays. Sampling includes absorber and does not establish hit efficiency.")
    barrel_detail(fig, gap)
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
