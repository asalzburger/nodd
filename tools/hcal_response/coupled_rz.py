"""Draw the DES-032/046 PROTOTYPE dimensional comparison. All inputs in mm.

The ECAL/HCAL envelopes mirror in z. The drawing projects nominal sampling
intervals and service reservations, without azimuthal seams or occupancy.
The collar options are unsigned placement tests from the interface note.
"""
import json
import math
import re

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter

from coupled_svg import save_svg
from coupled_geometry import PAIRS, OUT
import model


ROOT = model.ROOT
FIGURES = OUT / "figures"
SOURCE = ROOT / "docs/layouts/LAYOUT-002-DES046-gap400.json"
LAYOUT = json.loads(SOURCE.read_text())
B, E, H = (LAYOUT[k] for k in ("barrel", "endcaps", "hcal"))
ROUTE = LAYOUT["route_reservation"]
LANE = ROUTE["lanes"]["utility"]
END = B["warm_half_z_mm"]
WIDTH = LAYOUT["services"]["rear_gap_mm"]
DEPTH = H["endcap_back_mm"] - H["endcap_front_mm"]
PITCH = H["steel_mm"] + H["carrier_mm"] + H["installation_gap_mm"]
CFG = json.loads(model.CONFIG.read_text())
NAMES = ["Reference dimensions", "Translation control", "Intermediate HCAL",
         "Intermediate pair", "First compact pair"]
# README.md fixed subsystem colours. The pale fills indicate substructure.
EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
WARM, CASSETTE, COLLECTOR = "#f5f5c1", "#ffe0bd", "#d7ecff"
INK, MUTED, GRID = "#172c42", "#486078", "#dce4eb"
TEAL, SPACE, CLASH = "#007373", "#d0f1eb", "#ab2655"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.labelcolor": MUTED, "axes.edgecolor": GRID,
                     "hatch.linewidth": .7, "axes.linewidth": .8})


def positions(gap, half):
    front = END + gap
    back = front + E["warm_back_z_mm"] - E["warm_front_z_mm"]
    return front, back, half + WIDTH, half + WIDTH + DEPTH


def validate():
    """Cross-check every tabulated coordinate, row count and derived interval."""
    text = (ROOT / "docs/design/inputs/DES-032-reduced-gap-development-plan.md").read_text()
    config = json.loads(model.CONFIG.read_text())
    assert list(PAIRS) == list("ABCDE")
    assert H["layers"] * PITCH + H["back_cover_mm"] == DEPTH
    assert H["outer_mm"] - H["front_mm"] == DEPTH
    assert H["front_mm"] == config["barrel"]["front_apothem_mm"]
    assert H["layers"] == config["layers"] and H["steel_mm"] == config["steel_mm"]
    assert H["outer_mm"] == config["barrel"]["outer_apothem_mm"]
    assert H["endcap_inner_mm"] == config["endcap"]["inner_apothem_mm"]
    assert H["endcap_outer_mm"] == config["endcap"]["outer_apothem_mm"]
    assert WIDTH == 500 and H["layers"] == 60
    assert H["front_mm"] - LANE["outer_radius_mm"] == 20.5
    assert LANE["inner_radius_mm"] - E["warm_outer_radius_mm"] == 20.5
    rows = {}
    for code, name in zip(PAIRS, NAMES):
        gap, half = PAIRS[code]
        front, back, hfront, hback = positions(gap, half)
        line = next(s for s in text.splitlines() if s.startswith("|") and name in s)
        config["barrel"]["half_z_mm"] = half
        config["endcap"].update(front_abs_z_mm=hfront, back_abs_z_mm=hback)
        assert model.validate_config(config) == DEPTH
        counts = {len(layer["rows_mm"]) for layer in model.barrel_layout(config)}
        assert len(counts) == 1
        rows[code] = counts.pop()
        assert [int(v) for v in re.findall(r"\d+", line)] == [
            gap, front, back, half, hfront, hback, rows[code],
            hfront - back, 2 * (H["endcap_back_mm"] - hback)]
    return rows


def box(ax, x, x2, y, y2, fill, edge="none", lw=.8, **kw):
    ax.add_patch(Rectangle((x, y), x2 - x, y2 - y, facecolor=fill,
                           edgecolor=edge, linewidth=lw, **kw))


def setup(ax, xlim, ylim, xticks, yticks, metres=False):
    ax.set(xlim=xlim, ylim=ylim, xticks=xticks, yticks=yticks)
    if metres:
        fmt = FuncFormatter(lambda x, _: f"{x/1000:g}")
        ax.xaxis.set_major_formatter(fmt)
        ax.yaxis.set_major_formatter(fmt)
    ax.set_axisbelow(True)
    ax.grid(color=GRID, linewidth=.55)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9, length=3)


def heading(fig, name, title, subtitle):
    fig.text(.058, .968, "nODD   /   PROTOTYPE     •     " + name, fontsize=10,
             color=TEAL, weight="bold")
    fig.text(.058, .933, title, fontsize=22, weight="bold")
    fig.text(.058, .908, subtitle, fontsize=11.5, color=MUTED)


def key(fig, items, y):
    fig.legend(handles=items, loc="center left", bbox_to_anchor=(.058, y),
               frameon=False, borderaxespad=0, borderpad=0, ncols=len(items),
               handlelength=1.6, handletextpad=.5, columnspacing=1.65, fontsize=10)


def finish(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.savefig(path, dpi=170, facecolor="white")
    save_svg(fig, path.with_suffix(".svg"))
    plt.close(fig)
    print(name, path.stat().st_size, "bytes")


def section(ax, gap, half):
    front, back, hfront, hback = positions(gap, half)
    # Open windows are nominal allocations. Keep the ECAL gap and HCAL exit separate.
    box(ax, END, front, B["inner_radius_mm"], B["outer_radius_mm"], SPACE, TEAL, .65)
    box(ax, half, hfront, H["front_mm"], H["outer_mm"], SPACE, TEAL, .65)
    box(ax, 0, END, B["inner_radius_mm"], B["outer_radius_mm"], WARM, INK)
    box(ax, 0, B["active_half_z_mm"], B["sampling_inner_radius_mm"],
        B["sampling_outer_radius_mm"], EC)
    box(ax, front, back, E["warm_inner_radius_mm"], E["warm_outer_radius_mm"], WARM, INK)
    for r0, r1 in E["wheels_mm"]:
        shift = front - E["warm_front_z_mm"]
        box(ax, E["sampling_front_z_mm"] + shift, E["sampling_back_z_mm"] + shift, r0, r1, EC)
    # Project the 60 nominal layer intervals over the useful face. Endcap quarter
    # gaps, individual tiles, guides and other local hardware are not resolved.
    box(ax, 0, half, H["front_mm"], H["outer_mm"], CASSETTE)
    box(ax, hfront, hback, H["endcap_inner_mm"], H["endcap_outer_mm"], CASSETTE)
    for i in range(H["layers"]):
        r = H["front_mm"] + i * PITCH
        z = hfront + i * PITCH
        box(ax, 0, half - CFG["barrel"]["end_flange_mm"], r, r + H["steel_mm"], HC)
        box(ax, z, z + H["steel_mm"], H["endcap_inner_mm"] + CFG["endcap"]["inner_frame_mm"],
            H["endcap_outer_mm"] - CFG["endcap"]["outer_frame_mm"], HC)
    box(ax, 0, half, H["front_mm"], H["outer_mm"], "none", INK)
    box(ax, hfront, hback, H["endcap_inner_mm"], H["endcap_outer_mm"], "none", INK)
    for x, y, label in ((END + gap / 2, 2330, gap), (half + WIDTH / 2, 4460, WIDTH)):
        ax.text(x, y, str(label), color=TEAL, fontsize=9, weight="bold",
                rotation=90, va="center", ha="center")
    # The same IP rays in every panel connect the envelope view to the depth scan.
    for eta in (.94, 1.55):
        limit = min(9600, 5900 * math.sinh(eta))
        ax.plot([0, limit], [0, limit / math.sinh(eta)], color=INK, lw=1.15,
                ls=(0, (5, 3)), alpha=.9)
        z = 1100 if eta < 1 else 2450
        r = z / math.sinh(eta) + (265 if eta < 1 else -220)
        ax.text(z, r, f"|η| = {eta}", fontsize=8.5,
                rotation=math.degrees(math.atan(1 / math.sinh(eta))), va="center", ha="center",
                bbox=dict(facecolor="white", alpha=.9, pad=1, edgecolor="none"))


def overlay(ax):
    # Three unique longitudinal placements per subsystem. The row letters
    # identify equal positions, not separate superimposed active layers.
    styles = ["solid", (0, (5, 2)), (0, (1, 1))]
    box(ax, 0, END, B["inner_radius_mm"], B["outer_radius_mm"], WARM, INK)
    box(ax, 0, B["active_half_z_mm"], B["sampling_inner_radius_mm"],
        B["sampling_outer_radius_mm"], EC)
    for i, code in enumerate("ADE"):
        gap, half = PAIRS[code]
        front, back, hfront, hback = positions(gap, half)
        box(ax, front, back, E["warm_inner_radius_mm"], E["warm_outer_radius_mm"],
            "none", EC, 2, ls=styles[i])
        box(ax, hfront, hback, H["endcap_inner_mm"], H["endcap_outer_mm"],
            "none", HC, 1.8, ls=styles[i])
        box(ax, 0, half, H["front_mm"], H["outer_mm"], "none", HC, 1.8, ls=styles[i])
    ax.text(390, 5100, "ECAL endcap        HCAL barrel + cap", weight="bold", fontsize=9.3)
    for i, (e, h) in enumerate([("A", "A B"), ("D", "C D"), ("B C E", "E")]):
        y = 4620 - 490 * i
        ax.plot([390, 950], [y, y], color=INK, lw=2, ls=styles[i])
        ax.text(1120, y, e, va="center", fontsize=10)
        ax.text(3200, y, h, va="center", fontsize=10)
    ax.text(360, 960, "A → E   /   inward per side", weight="bold", fontsize=10)
    ax.text(360, 490, "ECAL   600 mm      HCAL   520 mm", color=MUTED, fontsize=10)


def layouts(rows):
    fig = plt.figure(figsize=(14, 18))
    heading(fig, "01    /    COUPLED CALORIMETERS",
            "Five barrel–endcap layouts on one scale",
            "Both ends share these envelopes. HCAL radii are face apothems. The dashed rays start at the interaction point.")
    key(fig, [Patch(fc=EC, label="ECAL sampling"), Patch(fc=WARM, ec=INK, label="ECAL warm envelope"),
              Patch(fc=HC, label="HCAL steel"), Patch(fc=CASSETTE, ec=INK, label="HCAL remaining envelope"),
              Patch(fc=SPACE, ec=TEAL, label="Warm gap / radial exit  [mm]")], .877)
    for i, code in enumerate([*PAIRS, None]):
        x, y = .058 + .483 * (i % 2), .619 - .269 * (i // 2)
        ax = fig.add_axes([x, y, .423, .423 * 14 / 18 * 6000 / 9600])
        ax.set_aspect("equal")
        setup(ax, (0, 9600), (0, 6000), range(0, 9600, 1000), range(0, 6001, 1500), True)
        ax.set(xlabel="|z|  [m]", ylabel="R  [m]")
        if code:
            gap, half = PAIRS[code]
            front, back, hf, hb = positions(gap, half)
            section(ax, gap, half)
            name = f"{code}    {NAMES[i]}"
            desc = f"{rows[code]} rows    ·    ECAL {front}–{back}    ·    HCAL {hf}–{hb} mm"
        else:
            overlay(ax)
            name = "Overlay    /    Moving boundaries"
            desc = "Line styles group the three positions of each subsystem."
        ax.text(0, 1.124, name, transform=ax.transAxes, fontsize=13, weight="bold")
        ax.text(0, 1.046, desc, transform=ax.transAxes, fontsize=9.6, color=MUTED)
    fig.text(.058, .025, "Endcap intervals above each plot are in mm. The 60 steel bands show nominal pitches. Seams, local hardware and external routes are omitted.",
             fontsize=10, color=MUTED)
    finish(fig, "layouts.png")


def corridor(ax, gap, half, last):
    front, back, hfront, _ = positions(gap, half)
    setup(ax, (2750, 7100), (2350, 3450), range(3000, 7100, 500), [2500, 2949, 3130])
    ax.tick_params(labelbottom=last, bottom=last)
    box(ax, 2750, END, 2350, B["outer_radius_mm"], EC, INK)
    box(ax, front, back, 2350, E["warm_outer_radius_mm"], EC, INK)
    box(ax, 2750, half, H["front_mm"], 3450, HC, INK)
    box(ax, hfront, 7100, 2350, 3450, HC, INK)
    n0, n1 = ROUTE["side_neck_band_abs_z_mm"]
    box(ax, n0, n1, *ROUTE["radial_single_jacket_bounds_mm"],
        "none", TEAL, 1.1, hatch="///")
    box(ax, n1, half, LANE["inner_radius_mm"], LANE["outer_radius_mm"], SPACE, TEAL)
    box(ax, half, hfront, LANE["inner_radius_mm"], 3450, SPACE, TEAL)
    ax.text((front + back) / 2, 2600, "ECAL endcap", ha="center", weight="bold", fontsize=9)
    ax.text((END + front) / 2, 2460, f"{gap}", ha="center", weight="bold", fontsize=9)
    ax.text(half + WIDTH / 2, 3220, "500", ha="center", weight="bold", color=TEAL, fontsize=9)
    if last:
        ax.set_xlabel("|z|  [mm]")


def forward(ax, gap, trial):
    """Plot amended DES-039 body + collector separately from the common core."""
    front = END + gap
    setup(ax, (3800, 5380), (0, 560), [4000, 4400, 4800, 5200], [0, 150, 301, 450])
    ax.set_xlabel("|z|  [mm]")
    box(ax, front, 5380, E["warm_inner_radius_mm"], 560, EC, INK)
    box(ax, 4850, 5380, 50, 290, FC, INK)
    box(ax, 4400, 4840, 50, 450, FC, INK)
    box(ax, 4840, 4890, 290, 450, COLLECTOR, INK)
    box(ax, 4890, 5380, 290, 298, COLLECTOR, INK, .4)
    if front < 4890:
        box(ax, front, 4890, E["warm_inner_radius_mm"], 450, "#ffdae4", CLASH, hatch="////")
        ax.axvline(4840, ymin=301 / 560, ymax=450 / 560, color=INK, lw=.7)
        # A shifted package has a new transfer point. No route is assumed.
        box(ax, trial, trial + 440, 50, 450, "none", TEAL, 1.7, ls="--")
        box(ax, trial + 440, trial + 490, 290, 450, "none", TEAL, 1.7, ls="--")
        assert front - (trial + 490) == 60
    ax.text(4520 if gap == 660 else 4620, 157, "Collar", ha="center", fontsize=9, weight="bold")
    ax.text(5115, 157, "Core", ha="center", fontsize=9, weight="bold")


def interfaces():
    fig = plt.figure(figsize=(14, 15))
    heading(fig, "02    /    SERVICE AND FORWARD INTERFACES",
            "Every layout leaves 500 mm for the outward turn",
            "The rear interval runs from the ECAL rear to the HCAL front. External routes and FCAL are absent from the material scan.")
    key(fig, [Patch(fc=EC, label="ECAL warm envelope"), Patch(fc=HC, label="HCAL envelope"),
              Patch(fc="white", ec=TEAL, hatch="///", label="Side neck under study"),
              Patch(fc=SPACE, ec=TEAL, label="Bus lane and outward exit")], .873)
    fig.text(.081, .837, "Common side route trial    /    R [mm]", fontsize=12, weight="bold")
    fig.text(.731, .837, "Offset + exit = rear interval", fontsize=12, weight="bold")
    for i, (code, (gap, half)) in enumerate(PAIRS.items()):
        y = .745 - .086 * i
        ax = fig.add_axes([.081, y, .62, .073])
        corridor(ax, gap, half, i == 4)
        fig.text(.02, y + .031, code, fontsize=16, weight="bold")
        _, back, hfront, _ = positions(gap, half)
        fig.text(.731, y + .048, f"{half - back}  +  {WIDTH}  =  {hfront - back} mm",
                 fontsize=12.5, weight="bold", color=TEAL)
        fig.text(.731, y + .026, f"Exit at |z| = {half}–{hfront} mm", fontsize=10)
        fig.text(.731, y + .007, f"Warm gap {gap} mm", fontsize=10, color=MUTED)
    fig.text(.058, .349, "The 140 mm lane spans R 2969.5–3109.5, with 20.5 mm on either face. A uses the same trial here. Its original lane is 150 mm at R 3029.",
             color=MUTED, fontsize=10)
    fig.text(.058, .329, "The neck crosses boards and support rings. The 490 mm elbow estimate leaves 10 mm in the exit before shared routing and access checks.",
             color=MUTED, fontsize=10)
    fig.text(.058, .279, "Forward collar    /    Three distinct ECAL front positions", fontsize=15, weight="bold")
    key(fig, [Patch(fc=FC, ec=INK, label="FCAL collar and core"), Patch(fc=COLLECTOR, ec=INK, label="Collector and neck"),
              Patch(fc="#ffdae4", ec=CLASH, hatch="////", label="ECAL overlap"),
              Patch(fc="white", ec=TEAL, ls="--", lw=1.5, label="Shifted collar and collector")], .249)
    for i, (codes, trial) in enumerate([("A", 4400), ("B C E", 3950), ("D", 4210)]):
        x = .069 + .31 * i
        gap = PAIRS[codes[0]][0]
        front = END + gap
        ax = fig.add_axes([x, .096, .265, .115])
        forward(ax, gap, trial)
        if i == 0:
            ax.set_ylabel("R  [mm]")
        fig.text(x, .218, f"{codes}    /    Warm front {front} mm", fontsize=10.5, weight="bold")
        label = ("210 mm clear" if i == 0 else
                 f"{4840 - front} mm body + 50 mm collector clash")
        fig.text(x, .050, label, fontsize=9.8, color=CLASH if i else TEAL, weight="bold")
        fig.text(x, .032, f"Trial |z| with collector {trial}–{trial + 490} mm", fontsize=9.4, color=MUTED)
    fig.text(.058, .009, "The core stays fixed. A shifted collector needs a new service connection. Beam pipe, tracker, support and installation clearances remain open.",
             fontsize=9.8, color=MUTED)
    finish(fig, "interfaces.png")


if __name__ == "__main__":
    layouts(validate())
    interfaces()
