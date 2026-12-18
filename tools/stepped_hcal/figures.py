"""Side-by-side R–Z comparison and signed differential material maps."""
import json
import subprocess
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch, Polygon
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import numpy as np

from results import ROOT, OUT, calculate

sys.path.append(str(ROOT/"tools/hcal_response"))
from coupled_svg import save_svg

EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
INK, PURPLE, TEAL, GRID = "#172d43", "#624090", "#007672", "#d6e0e8"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "xtick.color": INK, "ytick.color": INK})


def save(fig, name):
    fig.savefig(OUT/(name+".png"), dpi=165, facecolor="white")
    save_svg(fig, OUT/(name+".svg"))
    plt.close(fig)


def rect(ax, x, end, y, top, color, edge=INK, **kwargs):
    ax.add_patch(Rectangle((x, y), end-x, top-y, fc=color, ec=edge, lw=.65, **kwargs))


def text(ax, x, y, label, color=INK, **kwargs):
    ax.text(x, y, label, ha="center", va="center", color=color, **kwargs)


def barrel(ax, h, r, front):
    # One technology and one outline. System boundaries only enter readout.
    outline = [(0, r), (h, r), (h, front), (5740, front), (5740, 5720), (0, 5720)]
    ax.add_patch(Polygon(outline, closed=True, fc=HC, ec=INK, lw=.65))


def layout(report):
    route = json.loads(subprocess.check_output([sys.executable, "-B",
        ROOT/"tools/combined_calo/barrel_gap.py"]))
    g = report["geometry"]
    screen = g["screen"]
    h, r = screen["half_z_mm"], screen["selected"]["front_mm"]
    b, e, outer = route["barrel_mm"], route["endcap_mm"], route["face_mm"]
    fig = plt.figure(figsize=(13, 8.4))
    fig.text(.074, .945, "HCAL Barrel   /   Radial clearance", fontsize=21, weight="bold")
    fig.text(.074, .904, "E/600  ·  F1     /     Longitudinal section through a sector face     /     Mirrored at z = 0     /     Prototype", fontsize=11)
    for i, title in enumerate(("Original profile", "Selected profile")):
        ax = fig.add_axes([.074+i*.475, .55, .407, .284])
        ax.set_title(title, loc="left", pad=10)
        for x, end, lo, hi, col in [(0,4100,1700,b,EC), (4500,5660,301,e,EC),
                (6340,8930,300,5710,HC),
                (3950,4390,50,450,FC), (4850,6650,50,290,FC)]:
            rect(ax, x, end, lo, hi, col)
        barrel(ax, h, r if i else outer, outer)
        text(ax, 2800, 4430, "HCAL Barrel", "white", weight="bold")
        text(ax, 7600, 3190, "HCAL\nEndcap", "white", weight="bold")
        text(ax, 2020, 2160, "ECAL barrel", weight="bold")
        if not i:
            text(ax, 1540, 2880, "488.3 mm", weight="bold", fontsize=9)
        text(ax, 6030, 4260, "600 mm", rotation=90, fontsize=9)
        ax.set(xlim=(0,9000), ylim=(0,6000), xticks=range(0,9001,1500),
               yticks=range(0,6001,1500), xlabel="|z|  [mm]")
        if i == 0:
            ax.set_ylabel("R  [mm]")
    ax = fig.add_axes([.074, .164, .884, .26])
    ax.set_title("Selected profile    /    enlarged radial scale", loc="left", pad=10)
    for x, end, lo, hi, col in [(0,4100,2200,b,EC), (4500,5660,2200,e,EC),
            (6340,8930,2200,3500,HC)]:
        rect(ax, x, end, lo, hi, col)
    barrel(ax, h, r, outer)
    rect(ax, h, screen["reservation_end_mm"], r, outer, "#f2edf8", PURPLE, hatch="///")
    rect(ax, *route["bus_u_mm"], *route["lane_mm"], "#ece5f7", PURPLE, ls=":")
    for key, points in route["routes"].items():
        xy = np.asarray(points)
        if key == "endcap":
            xy = xy[xy[:,0] <= route["bus_u_mm"][1]]
        ax.plot(*xy.T, color=PURPLE, ls="--", lw=2)
    text(ax, 1540, 3130, "HCAL Barrel", "white", weight="bold", fontsize=14)
    text(ax, 1540, 2920, "71 layers centrally    /    60 at the ends", "white")
    text(ax, 1540, 2470, "ECAL warm vessel", weight="bold")
    text(ax, 5070, 2700, "ECAL\nendcap", weight="bold")
    text(ax, 6480, 2880, "HCAL Endcap", "white", weight="bold", rotation=90)
    for x, y, x0, y0, label in [(750,(b+r)/2,1020,2550,"20.3 mm air gap"),
            (3200,3000,3500,3270,"120 mm reserved"), (5010,3050,4930,3270,"140 mm lane")]:
        ax.annotate(label, (x,y), (x0,y0), ha="center", va="center", weight="bold",
                    color=INK if x < 1000 else "white", arrowprops=dict(arrowstyle="->", color=INK))
    ax.set(xlim=(0,6600), ylim=(2390,3400), xticks=[0,1000,2000,h,4100,4500,5660,6340],
           yticks=[2400,b,e,outer,3400], yticklabels=["2400","2641.7","2949","3130","3400"],
           ylabel="R  [mm]", xlabel="|z|  [mm]")
    fig.legend(handles=[Patch(fc=EC,label="ECAL"),Patch(fc=HC,label="HCAL"),
        Patch(fc=FC,label="FCAL"),
        Patch(fc="#f2edf8",ec=PURPLE,hatch="///",label="HCAL service reservation"),
        Line2D([],[],ls="--",color=PURPLE,label="Proposed ECAL routes")],
        loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(.51,.045))
    fig.text(.074,.023,"The service overlays add no material. The gap is measured at the nearest flat face and increases toward sector corners.", fontsize=10)
    save(fig, "layout")


def maps(report, regular):
    fig = plt.figure(figsize=(12.5, 7.8))
    fig.text(.088,.938,"Where the extra sampling ends", fontsize=20, weight="bold")
    fig.text(.088,.894,"Selected minus original E/600 + F1    /    IP rays at 49 regular azimuths    /    Same materials and scoring in both scans", fontsize=11)
    count = len(report["profiles"])
    for i, (index, label, vmax, color) in enumerate([(1,"Added interaction lengths",3.1,"viridis"),
                                                      (7,"Added scintillator path  [mm]",46,"magma")]):
        ax = fig.add_axes([.088,.571-i*.341,.786,.24])
        values = np.concatenate((regular[0,1:count,:,index][::-1], regular[1,:count,:,index]))
        image = ax.imshow(values.T, origin="lower", aspect="auto", interpolation="nearest",
                          extent=(-1.07,1.07,0,360), vmin=0, vmax=vmax, cmap=color)
        fig.colorbar(image, cax=fig.add_axes([.89,.571-i*.341,.014,.24]))
        ax.set_title(("A    " if i == 0 else "B    ")+label, loc="left", pad=9)
        ax.set(yticks=[0,90,180,270,360], ylabel="φ  [degrees]", xticks=np.arange(-1,1.01,.2))
        for sign in (-1,1):
            ax.axvline(sign*np.arcsinh(3140/2662), color="white", ls="--", lw=1.15)
        if i:
            ax.set_xlabel("Signed pseudorapidity η")
    fig.text(.088,.122,"Dashed lines mark the last line of sight to the step at a sector face. Near the shoulder, rays cross only part of the stack.", fontsize=10)
    fig.text(.088,.083,"The exact seam probes are separate. Four rays at φ = 11.25° changed ECAL path. All 16 nearby controls agreed.", fontsize=10)
    fig.text(.088,.044,"DD4hep / ROOT   ·   Geometry only   ·   12 m path limit   ·   No shower response or external service material", fontsize=10, color=TEAL)
    save(fig, "paths")


def exit_view():
    from exit_screen import screen
    d = screen()
    fig = plt.figure(figsize=(13, 7.6))
    fig.text(.062,.928,"HCAL Barrel   /   Service exit options", fontsize=20, weight="bold")
    fig.text(.062,.876,"E/600 + F1    /    Equal scales on each panel    /    Clearance study only    /    Both ends mirrored", fontsize=11)
    h, end, ri = d["h_mm"], d["endcap_mm"], d["bore_mm"]
    ax = fig.add_axes([.06,.227,.386,.552])
    ax.set_title("Full-depth diagonal", loc="left", pad=12)
    rect(ax, 5000, h, ri, 5720, HC)
    rect(ax, end, 9000, 300, d["outer_mm"], HC)
    start = (h+end)/2
    for angle, color, line in zip(d["angles"], (INK, PURPLE), ("--", "-")):
        u = start+angle["full_axial_run_mm"]
        ax.plot([start,u],[ri,d["outer_mm"]], color=color, lw=2.5, ls=line)
        text(ax,u,5850,str(angle["degrees_from_beam"])+"°", color, weight="bold")
    text(ax, 5420, 4370, "HCAL Barrel", "white", rotation=90, weight="bold")
    text(ax, 8010, 3680, "HCAL Endcap", "white", weight="bold")
    text(ax, start, 4350, "600 mm", rotation=90, weight="bold")
    ax.set(xlim=(5200,8920),ylim=(2900,6010),xlabel="|z|  [mm]",ylabel="R  [mm]",
           xticks=[5740,6340,7000,8000,8800],yticks=[3130,4000,5000,5710])
    ax.set_aspect("equal")
    ax = fig.add_axes([.546,.227,.398,.552])
    ax.set_title("Local extension after the bend", loc="left", pad=12)
    case = d["trials"][1]
    r, face = d["transition_mm"], case["outer_half_z_mm"]
    rect(ax, 5000, h, ri, 4200, HC)
    rect(ax, end, 7000, 300, 4200, HC)
    rect(ax, h, face, r, 4200, "#ffcf9d", HC, hatch="///")
    for x, lo, hi in [(h,ri,r),(face,r,4200)]:
        rect(ax, x, x+d["collector_mm"], lo, hi, "#e1d9f0", PURPLE, ls=":")
    theta = np.linspace(0, np.pi/2, 180)
    z = np.r_[5300, d["turn_mm"]+d["bend_mm"]*np.sin(theta), d["radial_leg_mm"]]
    y = np.r_[d["bus_mm"], d["bend_end_radius_mm"]-d["bend_mm"]*np.cos(theta), 4200]
    # Line width in points follows the equal scale of the R–Z axes.
    ax.set(xlim=(5400,6590), ylim=(2860,3850), xlabel="|z|  [mm]",ylabel="R  [mm]",
           xticks=[5500,h,6000,end,6550], yticks=[3039.5,3130,3300,r,3650,3800])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    ax.set_aspect("equal")
    fig.canvas.draw()
    width = 2*d["radius_mm"]*ax.get_window_extent().width/1190*72/fig.dpi
    ax.plot(z,y,color="#b4deda",lw=width,solid_capstyle="butt")
    ax.plot(z,y,color=TEAL,lw=1.6,ls="--")
    text(ax,5570,3540,"HCAL\nBarrel","white",weight="bold")
    text(ax,6465,3360,"HCAL Endcap","white",weight="bold",rotation=90)
    text(ax,5870,3650,"+260 mm",weight="bold",bbox=dict(fc="#ffcf9d", ec="none",pad=2))
    text(ax,6060,3650,"120 mm",PURPLE,rotation=90,fontsize=9)
    text(ax,5880,2940,"OD100 envelope    ·    400 mm bend",TEAL,weight="bold",fontsize=9)
    fig.legend(handles=[Patch(fc=HC,label="HCAL"), Patch(fc="#ffcf9d",ec=HC,hatch="///",label="Trial extra row"),
        Patch(fc="#e1d9f0",ec=PURPLE,label="Collector reservation"),Patch(fc="#b4deda",ec=TEAL,label="ECAL service envelope")],
        loc="lower center", ncol=4, frameon=False,bbox_to_anchor=(.5,.083))
    fig.text(.062,.047,"Left  ·  Trial lines start at the window midpoint. Both would cut through the present endcap.     Right  ·  The original service turn stays in place.",fontsize=9.5)
    save(fig,"exit")


if __name__ == "__main__":
    exit_view()
    report, regular = calculate()
    layout(report)
    maps(report, regular)
