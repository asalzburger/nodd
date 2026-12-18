"""Paired PNG / standalone SVG output from the E600 scan files."""
import math
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
import numpy as np

from e600_reduce import OPTIONS, WALL, combine, load
from e600_scan import OUT, ETA, PHI, SPECIAL, FRONT
import model

sys.path.append(str(model.ROOT/"tools/hcal_response"))
from coupled_svg import save_svg

INK, GREY, TEAL, RED = "#172c42", "#dce4eb", "#007373", "#ab2655"
EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
NAMES = ["F0   No collar", "F1   Upstream", "F2   Narrow", "F3   ECAL pocket"]
COLORS = ["#637284", TEAL, RED, "#5947a7"]
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.edgecolor": GREY, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "xtick.color": INK, "ytick.color": INK})


def title(fig, heading, sub):
    fig.text(.075, .941, heading, fontsize=18, weight="bold")
    fig.text(.075, .896, "E / 600 mm    •    PROTOTYPE    •    "+sub)


def save(fig, name):
    folder = OUT/"figures"
    folder.mkdir(parents=True, exist_ok=True)
    save_svg(fig, folder/f"{name}.svg")
    fig.savefig(folder/f"{name}.png", facecolor="white", dpi=165)
    plt.close(fig)


def collar_line(key):
    r = 275 if key == "F2" else 444
    s = np.sign(294-r)
    a = math.acos(max(0, 1-abs(294-r)/36))
    t = np.linspace(0, a, 60)
    x, y = 18*np.sin(t), 18*(1-np.cos(t))
    base = FRONT[key]+465
    return (np.r_[base-25, base-x[-1]+x, base+x[-1]-x[::-1], 5400],
            np.r_[r, r+s*y, 294-s*y[::-1], 294])


def layouts():
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.4))
    fig.subplots_adjust(left=.074, right=.97, top=.75, bottom=.11, hspace=.43, wspace=.20)
    title(fig, "Three ways to fit a forward collar", "R–Z envelope detail in mm, cropped at the core")
    fig.legend([Patch(fc=c) for c in [EC, FC, "#286693", TEAL, INK]],
               ["ECAL envelope", "FCAL housing", "FCAL sampling", "Collar coolant", "F3 aluminium"],
               ncol=5, loc="center", bbox_to_anchor=(.49, .837), frameon=False)
    for ax, k, name in zip(axes.flat, OPTIONS, NAMES):
        def box(lo, hi, r0, r1, color):
            ax.add_patch(Rectangle((lo, r0), hi-lo, r1-r0, fc=color, lw=0))
        box(4500, 5400, 301, 700, EC)
        if k == "F3":
            box(4500, 5010, 301, 569, "white")
            for r0, r1, lo, hi in WALL:
                box(lo, hi, r0, r1, INK)
        box(4850, 5400, 50, 290, FC)
        box(4870, 5400, 55, 270, "#286693")
        ax.text(5060, 156, "Core", color="white", ha="center", weight="bold")
        if k != "F0":
            u = FRONT[k]
            outer = 281 if k == "F2" else 450
            box(u, u+440, 50, outer, FC)
            box(u+10, u+110, 55, outer-20, "#286693")
            ax.plot(*collar_line(k), color=TEAL, lw=2)
            ax.text(u+262, 157, "Collar", ha="center", weight="bold")
        ax.plot([3800, 4000], [27.8]*2, color=INK)
        ax.plot([4000, 5400], [27.8]*2, ls=":", color=INK)
        ax.text(5145, 479, "ECAL", weight="bold", ha="center")
        ax.set_title(name, loc="left")
        ax.set(xlim=(3800, 5300), ylim=(0, 610), yticks=[50, 301, 450, 569],
               xticks=[3950, 4200, 4500, 4850, 5100], ylabel="R [mm]")
    fig.text(.075, .033, "Outward distance |z| [mm]     /     Dotted line extends the R27.8 pipe beyond |z| = 4000 as a clearance test.")
    save(fig, "layouts")


def profiles(fields):
    fig, axes = plt.subplots(2, 1, figsize=(12.5, 8.7), height_ratios=[1.35, 1])
    fig.subplots_adjust(left=.095, right=.965, top=.794, bottom=.103, hspace=.39)
    title(fig, "Where electromagnetic sampling disappears",
          "Median of 49 azimuths at each end    /    sampling depth in radiation lengths")
    fig.legend([Patch(fc=c) for c in COLORS], NAMES, ncol=4, loc="center",
               bbox_to_anchor=(.5, .85), frameon=False)
    ax, bx = axes
    for a in axes:
        a.set_axisbelow(True)
        a.grid(color=GREY, lw=.75)
    ax.axvspan(3.25, 3.50, color="#fce8ef")
    for i in [3, 2, 0, 1]:
        f = fields[OPTIONS[i]]
        mid = np.median(f["EM_X0"][:, :, :len(PHI)], axis=(0, 2))
        ax.plot(ETA, mid, color=COLORS[i], lw=2.3, ls=["--", "-", ":", "-."][i])
    ax.set(xlim=(2.75, 3.62), ylim=(-3, 78), ylabel="ECAL + collar + core  [X₀]")
    ax.text(3.375, 61, "F0 and F2 have no EM sampling", ha="center", color=RED, weight="bold")
    ax.set_title("Transition detail", loc="left")
    ax.axhline(20, color=INK, ls=":", lw=.9)
    ax.text(2.76, 21.5, "20 X₀ test level", fontsize=9)
    f1 = fields["F1"]
    med = np.median(f1["EM_X0"][:, :, :len(PHI)], axis=(0, 2))
    seam = f1["EM_X0"][1, :, len(PHI)+SPECIAL.index(90.)]
    bx.plot(ETA, med, color=TEAL, lw=2.3, label="F1 regular grid")
    bx.plot(ETA, seam, color=RED, lw=2, ls="--", label="F1 aligned seam at φ = 90°, +z")
    bx.set(xlim=(2.6, 5.4), ylim=(-10, 410), ylabel="Sampling depth [X₀]", xlabel="Absolute pseudorapidity  |η|")
    bx.legend(loc="upper left", frameon=False)
    bx.set_title("Full forward range   /   F1 seam stress test", loc="left")
    save(fig, "coverage")


def maps(fields):
    fig, axes = plt.subplots(4, 3, figsize=(13.6, 9.5))
    title(fig, "Material across both forward transitions",
          "Each panel stacks two ends. Within each half φ runs from 0° to 360° going up.")
    fig.subplots_adjust(left=.1, right=.975, top=.794, bottom=.135, hspace=.18, wspace=.12)
    for j, (name, label, upper) in enumerate([("EM_X0", "EM sampling [X₀]", 40),
                                              ("total_X0", "All modelled material [X₀]", 400),
                                              ("total_lambda", "All modelled material [λᵢ]", 16)]):
        axes[0, j].set_title(label, fontsize=12, pad=10)
        for i, k in enumerate(OPTIONS):
            ax = axes[i, j]
            z = np.concatenate(fields[k][name][:, :, :len(PHI)].transpose(0, 2, 1))
            im = ax.imshow(z, extent=[2.595, 5.405, -1, 1], origin="lower", interpolation="nearest",
                           aspect="auto", cmap=plt.get_cmap("viridis", 32), vmin=0, vmax=upper)
            ax.axhline(0, lw=.6, color="white")
            ax.set(xticks=[2.6, 3.2, 3.6, 4.2, 4.8, 5.4], yticks=[-.5, .5],
                   yticklabels=["−z", "+z"] if j == 0 else [])
            ax.tick_params(length=0, labelbottom=i == 3, pad=5)
            if j == 0:
                ax.set_ylabel(NAMES[i], fontsize=10, weight="bold")
        p = axes[-1, j].get_position()
        bar = fig.add_axes([p.x0, .062, p.width, .014])
        fig.colorbar(im, cax=bar, orientation="horizontal", extend="max", ticks=np.linspace(0, upper, 5))
    fig.text(.075, .853, "Horizontal axis    |η|     •     unsmoothed 0.01 steps    •    colour saturates above each scale    •    seam probes excluded")
    save(fig, "material")


def services():
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.4), width_ratios=[1.15, 1, 1.1])
    fig.subplots_adjust(left=.068, right=.975, top=.723, bottom=.195, wspace=.31)
    title(fig, "A separate coolant path for each package",
          "R–Z sections in mm    /    line widths are schematic    /    both ends")
    fig.legend([Patch(fc=c) for c in (TEAL, INK, FC, HC, EC)],
               ["Collar coolant", "Core coolant", "FCAL", "HCAL", "ECAL"],
               loc="center", bbox_to_anchor=(.5, .82), ncol=5, frameon=False)
    for ax, k, low, high in zip(axes[:2], ("F1", "F2"), (280, 265), (465, 313)):
        end = FRONT[k]+440
        ax.add_patch(Rectangle((-10, low), 10, (450 if k == "F1" else 281)-low, fc=FC))
        if k == "F2":
            ax.axhspan(301, high, color=EC)
            ax.add_patch(Rectangle((60, low), 10, 290-low, fc=FC))
        x, y = collar_line(k)
        ax.plot(np.r_[-10, x-end], np.r_[y[0], y], color=TEAL, lw=3)
        ax.set(xlim=(-8, 68), ylim=(low, high), xlabel="Distance from collar rear [mm]",
               yticks=[294, 350, 400, 444] if k == "F1" else [275, 281, 294, 301])
        ax.axvline(50, ls=":", color=INK, lw=1)
    axes[0].set_title("F1 and F3   /   inward turn", loc="left")
    axes[1].set_title("F2   /   outward turn", loc="left")
    axes[0].set_ylabel("R [mm]")
    ax = axes[2]
    ax.add_patch(Rectangle((8900, 300), 30, 95, fc=HC))
    t = np.linspace(0, math.pi/2, 64)
    for u, r, color in [(8993, 294, TEAL), (9053, 284, INK)]:
        x = np.r_[8900, u+18*np.sin(t), u+18]
        y = np.r_[r, r+18*(1-np.cos(t)), 400]
        ax.plot(x, y, color=color, lw=3)
    ax.axvline(8980, color=INK, ls=":", lw=1)
    ax.set(xlim=(8900, 9130), ylim=(275, 365), xticks=[8930, 8980, 9050, 9120],
           yticks=[284, 294, 315, 350], xlabel="Outward distance |z| [mm]")
    ax.set_title("Rear   /   outer line first", loc="left")
    fig.text(.07, .043, "Left and centre    Dotted line ends the 50 mm collector.       "
             "Right    The handoff begins at 8980. Both pipes continue to R5950.")
    save(fig, "coolant")


if __name__ == "__main__":
    services()
    scans, _ = load()
    fields = dict(combine(scans))
    layouts()
    profiles(fields)
    maps(fields)
