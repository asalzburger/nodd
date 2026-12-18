"""Render the isolated service-sector comparison as SVG and PNG."""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Patch, Rectangle
import numpy as np

from coupled_svg import save_svg
from sector_model import WORK, BUS, KINDS, OUT, case, packing, point, routes

INK, TEAL, BLUE, RED = "#172c42", "#007373", "#4055a0", "#ae3540"
ECAL, HCAL = "#cccc00", "#cc6600"
GREY = "#d9e1e8"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": GREY, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.titleweight": "bold"})


def heading(fig, title, detail):
    fig.text(.065, .93, title, fontsize=18, weight="bold")
    fig.text(.065, .88, "PROTOTYPE    /    "+detail, fontsize=10)


def save(fig, name):
    folder = OUT/"figures"
    folder.mkdir(parents=True, exist_ok=True)
    save_svg(fig, folder/f"{name}.svg")
    fig.savefig(folder/f"{name}.png", dpi=175, facecolor="white")
    plt.close(fig)


def layouts():
    fig, axes = plt.subplots(3, 1, figsize=(12, 9))
    fig.subplots_adjust(left=.093, right=.965, top=.81, bottom=.09, hspace=.43)
    heading(fig, "Two ECAL takeoffs share one exit past the HCAL",
            "550 mm exit   /   R–Z projection in mm   /   separate azimuths overlap in projection")
    labels = ["ECAL warm envelope", "HCAL", "HCAL collector zone", "Barrel path", "Endcap path"]
    fig.legend([Patch(color=c) for c in (ECAL, HCAL, INK, BLUE, TEAL)], labels,
               loc="center", bbox_to_anchor=(.51, .844), ncol=5, frameon=False)
    for ax, pair in zip(axes, "CDE"):
        row, paths = case(pair, 550, 120)
        h, back = row["H_mm"], row["rear_mm"]
        def box(u, r, length, height, color):
            ax.add_patch(Rectangle((u, r), length, height, fc=color, lw=0))
        box(2800, 2200, 1300, 441.7, ECAL)
        box(back-1160, 2200, 1160, 749, ECAL)
        box(2800, 3130, h-2800, 600, HCAL)
        box(h, 3130, 120, 600, INK)
        box(h+550, 2200, 1500, 1600, HCAL)
        box(3900, 2969.5, h-3900, 140, GREY)
        for i, (source, path) in enumerate(paths.items()):
            u, r, _ = np.array([point(p, t) for p in path for t in np.linspace(0, 1, 80)]).T
            ax.plot(u, r, color=(BLUE, TEAL)[i], lw=(3.7, 2)[i], ls=("-", "--")[i])
            ax.scatter(u[0], r[0], fc="white", edgecolor=(BLUE, TEAL)[i], zorder=5, s=28)
        ax.text(2880, 3400, f"{pair}   /   {row['gap_mm']} mm gap     H = {h}", weight="bold", color="white")
        ax.text(back-580, 2500, f"rear {back}", ha="center")
        ax.annotate("to R5950", (h+row["window"]["start_mm"]+400, 3530),
                    (h+136, 3450), fontsize=8, arrowprops=dict(arrowstyle="->", color=INK))
        ax.set(xlim=(2800, 6900), ylim=(2370, 3600), yticks=[2500, 3000, 3500], ylabel="R [mm]")
    axes[-1].set_xlabel("Outward coordinate  |z|  [mm]")
    save(fig, "routes")


def matrix():
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.3))
    fig.subplots_adjust(left=.065, right=.98, top=.73, bottom=.21, wspace=.21)
    heading(fig, "Where does the exit bend fit?",
            "Signed axial budget in mm   /   120 mm collector zone   /   negative values fail")
    for ax, (key, title) in zip(axes, [("base", "Nominal turn"), ("access", "With 50 mm extra demand"),
                                      ("length", "Full length saved vs A")]):
        ax.set_title(title, pad=12, fontsize=12)
        for i, pair in enumerate("CDE"):
            for j, w in enumerate((500, 550, 600)):
                x = case(pair, w, 120)[0]
                value = dict(base=x["window"]["slack_mm"], access=x["motion_and_access_slack_mm"],
                             length=x["saved_full_length_mm"])[key]
                color = BLUE if key == "length" else (TEAL if value >= 0 else RED)
                ax.add_patch(Rectangle((j-.48, i-.48), .96, .96, fc=color))
                ax.text(j, i, f"{value:+.0f}", fontsize=17, weight="bold", ha="center",
                        va="center", color="white")
        ax.set(xlim=(-.5, 2.5), ylim=(2.5, -.5), xticks=range(3), xticklabels=[500, 550, 600],
               yticks=range(3), yticklabels=list("CDE"), xlabel="Exit width [mm]")
        ax.tick_params(length=0, pad=6)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(.065, .042, "Extra demand assumes 10 mm relative motion and 40 mm withdrawal.  "
             "Cold ports and hydraulics remain open for every case.", fontsize=10)
    save(fig, "comparison")


def lanes():
    fig, axes = plt.subplots(3, 1, figsize=(12, 7.8))
    fig.subplots_adjust(left=.085, right=.96, top=.78, bottom=.09, hspace=.68)
    heading(fig, "Separate utility stations keep the two bundles apart",
            "Transverse slice at R3039.5   /   local circular envelopes in mm   /   4 mm minimum line gap")
    fig.legend([Patch(color=c) for c in (BLUE, TEAL)], ["Barrel source", "Endcap source"],
               loc="center", bbox_to_anchor=(.21, .828), ncol=2, frameon=False)
    fig.text(.415, .818, "N   nitrogen       W   warm water       C   cable loom       L   liquid argon")
    for ax, k, title in zip(axes, KINDS, ("14 ordinary stations", "Sector 0   /   barrel utility",
                                          "Sector 8   /   endcap utility")):
        lines = routes(k)
        data = packing(k, lines)
        width = data["width_mm"]
        angles = np.linspace(-width/(2*BUS), width/(2*BUS), 100)
        for r in (BUS-70, BUS+70):
            ax.plot(r*np.sin(angles), r*np.cos(angles)-BUS, color=INK)
        for a in (angles[0], angles[-1]):
            r = np.array([BUS-70, BUS+70])
            ax.plot(r*np.sin(a), r*np.cos(a)-BUS, color=INK)
        for line in lines:
            p = line["phi_rad"]
            x, y = BUS*math.sin(p), BUS*(math.cos(p)-1)
            ax.add_patch(Circle((x, y), line["radius_mm"],
                                fc=BLUE if line["source"] == "barrel" else TEAL))
            ax.text(x, y, line["name"][0].upper(), ha="center", va="center", color="white", fontsize=7)
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_title(f"{width} × 140    /    {100*data['occupied_mm2']/(width*140):.1f}% packed area",
                     loc="right", fontsize=10)
        ax.set(xlim=(-580, 580), ylim=(-138, 86), yticks=[-100, 0], ylabel="Δr [mm]", aspect="equal")
    axes[-1].set_xlabel("Tangential position [mm]")
    save(fig, "stations")


def exits():
    fig, axes = plt.subplots(3, 3, figsize=(11, 9))
    fig.subplots_adjust(left=.08, right=.98, top=.8, bottom=.08, hspace=.37, wspace=.18)
    heading(fig, "Exit clearance at the HCAL shoulder",
            "OD100 envelope projected into R–Z   /   true aspect ratio   /   common 400 mm bend")
    fig.legend([Patch(color=c) for c in (ECAL, HCAL, INK, TEAL, RED)],
               ["ECAL", "HCAL", "120 mm collector zone", "Fits turn budget", "Shortfall"],
               loc="center", bbox_to_anchor=(.5, .843), ncol=5, frameon=False)
    for i, pair in enumerate("CDE"):
        for j, w in enumerate((500, 550, 600)):
            ax = axes[i, j]
            rec, paths = case(pair, w, 120)
            h, back = rec["H_mm"], rec["rear_mm"]
            for x, y, dx, dy, c in [(-1500, 2400, back-h+1500, 549, ECAL),
                                    (-500, 3130, 500, 600, HCAL), (0, 3130, 120, 600, INK),
                                    (w, 2400, 300, 1500, HCAL)]:
                ax.add_patch(Rectangle((x, y), dx, dy, fc=c, lw=0))
            win = rec["window"]
            color = TEAL if win["slack_mm"] >= 0 else RED
            u, r, a = np.array([point(p, t) for p in paths["endcap"]
                                for t in np.linspace(0, 1, 80)]).T
            # Only the arc and first 120 mm of the long radial leg are in view.
            x, y = u-h, r
            dx, dy = -50*np.sin(a), 50*np.cos(a)
            ax.fill(np.r_[x+dx, (x-dx)[::-1]], np.r_[y+dy, (y-dy)[::-1]], color=color, lw=0)
            ax.plot(x, y, color="white", lw=.8, ls="--")
            ax.set_title(f"{pair}   /   {w} mm     {win['slack_mm']:+.0f} mm budget", fontsize=10, color=color)
            ax.set(xlim=(-430, 690), ylim=(2800, 3575), xticks=[-300, 0, 300, 600],
                   yticks=[2900, 3130, 3500], aspect="equal")
            if i == 2:
                ax.set_xlabel("|z| − H  [mm]")
            if j == 0:
                ax.set_ylabel("R [mm]")
    save(fig, "exits")


def collector():
    import json
    h = json.loads((WORK/"hcal-6000.json").read_text())
    fig, axes = plt.subplots(2, 1, figsize=(12, 7.5))
    fig.subplots_adjust(left=.105, right=.965, top=.775, bottom=.1, hspace=.42)
    heading(fig, "From the last HCAL cassette to the radial trunk",
            "C and D   /   layer 0 at apothem 3168.5 mm   /   tangential section through branch axes")
    colors = dict(connector="#8061a3", access="#8bbadd", support=INK)
    fig.legend([Patch(color=c) for c in [HCAL, TEAL, BLUE, *colors.values()]],
               ["Flange", "OD2 branch", "Header and trunk", "Connector", "Access", "Support"],
               loc="center", bbox_to_anchor=(.51, .828), ncol=6, frameon=False)
    for side, ax in zip((-1, 1), axes):
        ax.axhspan(-20, 0, color=HCAL, lw=0)
        for route in h["geometry"]["routes"]:
            if route["end"] != side:
                continue
            (x, r, u), (x1, _, u1) = route["points_xru_mm"]
            d = route["outer_diameter_mm"]
            if route["role"] == "radial_trunk":
                ax.add_patch(Circle((x, u-6000), d/2, fc=BLUE))
            elif r == h["layers"][0]["radial_axis_mm"]:
                if route["role"] == "layer_header":
                    ax.add_patch(Rectangle((x, u-6000-d/2), x1-x, d, fc=BLUE))
                else:
                    ax.add_patch(Rectangle((x-3, -20), 6, 20, fc="white"))
                    ax.add_patch(Rectangle((x-d/2, u-6000), d, u1-u, fc=TEAL))
                    ax.scatter([x], [u-6000], s=18, fc=TEAL)
        for b in h["geometry"]["boxes"]:
            if b["end"] == side and b["id"].startswith("L0-"):
                (x, x1), _, (u, u1) = b["bounds_xru_mm"]
                ax.add_patch(Rectangle((x, u-6000), x1-x, u1-u, fc=colors[b["role"]]))
        ax.set_title("Supply   /   negative end" if side < 0 else "Return   /   positive end",
                     loc="left", fontsize=11)
        ax.set(xlim=(-660, 660), ylim=(-245, 138), ylabel="|z| − H  [mm]", yticks=[-220, -100, 0, 65, 120])
    axes[-1].set_xlabel("Tangential position [mm]    /    vertical scale enlarged")
    save(fig, "collector")


if __name__ == "__main__":
    collector()
    exits()
    layouts()
    matrix()
    lanes()
