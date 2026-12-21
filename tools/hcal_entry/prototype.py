"""Draw the merged tracker and calorimeter studies without changing the selector."""
import argparse
import hashlib
import json
import math
import runpy
import sys

from entry import ROOT, read
from full_rz import INPUT, LAYOUT, render, BUS, RES, INK, MUTED, GRID
from routes import _service, full_path, stations

MANIFEST = LAYOUT/"LAYOUT-002-prototype.json"
FIG = LAYOUT/"figures"


def tracker_path(cfg):
    # model.py uses the flat module name screen, also used by hcal_entry.
    old_path = sys.path[:]
    old_screen = sys.modules.pop("screen", None)
    try:
        model = runpy.run_path(str(ROOT/"tools/tracker_panels/model.py"))
        points = [[cfg["redistribution_ru_mm"][3], cfg["panel_r_mm"]]]
        for seg in model["route"](cfg):
            n = 32 if len(seg) == 3 else 1
            for i in range(n+1):
                points.append([round(v, 5) for v in model["at"](seg, i/n)])
        return points
    finally:
        sys.path[:] = old_path
        sys.modules.pop("screen", None)
        if old_screen:
            sys.modules["screen"] = old_screen


def em_path(source):
    points = []
    for piece in full_path(source):
        n = 64 if piece["turn"] else 1
        for i in range(0 if not points else 1, n+1):
            points.append([round(v, 5) for v in _service().point(piece, i/n)[:2]])
    return points


def capture():
    sources = {}

    def source(name):
        p = ROOT/name
        sources[name] = hashlib.sha256(p.read_bytes()).hexdigest()
        if p.suffix == ".json":
            return read(p)

    d = source(INPUT.relative_to(ROOT).as_posix())
    cfg = source("tools/tracker_panels/inputs.json")
    panels = source("docs/validation/tracker-panels/results.json")
    compact = source("docs/validation/compact-hcal/results.json")
    entry = source("docs/validation/hcal-entry/results.json")
    for file in ("tools/tracker_panels/model.py", "tools/hcal_entry/routes.py",
                 "tools/hcal_response/sector_model.py"):
        source(file)
    if (entry["tracker_inputs"] != panels["compact_sha256"] or
            entry["paths"]["sha256"][0] != compact["cases"]["stagger"]["sha256"] or
            entry["routes"]["exit_turn_u_mm"] != cfg["turn_u_mm"]):
        raise ValueError("Inconsistent tracker, Endcap or exit reference")

    rows = d["barrel_r_h_mm"]
    for q in entry["screen"]["layers"]:
        row = rows[q["layer"]]
        if row != [q["front_mm"], q["old_mm"]]:
            raise ValueError("Unexpected parent layer")
        row[1] = q["new_mm"]
    p = compact["profile"]
    d["envelopes"]["hcal_endcap"]["u_mm"] = [p["full_front_mm"], p["rear_mm"]]
    d["plates_u_r_mm"] = list(zip(p["plates_u_mm"], p["apothems_mm"], strict=True))
    d["route_mm"] = em_path("barrel")
    cooling = []
    for r, u in zip((294, 284), p["coolant_turns_mm"], strict=True):
        path = [[6650, r]]
        for i in range(17):
            a = math.pi*i/32
            path.append([u+18*math.sin(a), r+18*(1-math.cos(a))])
        cooling.append(path+[[u+18, 5950]])
    d["prototype"] = dict(tracker_mm=tracker_path(cfg), endcap_mm=em_path("endcap"),
                          fan_ru_mm=cfg["redistribution_ru_mm"], coolant_mm=cooling,
                          panel_mm=[cfg["panel_u_mm"], cfg["panel_r_mm"]])
    slots = [[(q["slot"], q["phi_deg"]) for q in panels["signed"][side]["slots"]]
             for side in ("-1", "1")]
    if slots[0] != slots[1] or [i for i,_ in slots[0]] != cfg["slots"]:
        raise ValueError("Tracker azimuths differ between ends")
    manifest = dict(layout=d["layout"], selected_control=d.pop("decision"),
                    scope="Composite of #176, #177 and #178, separate from the selected control",
                    sha256=sources, barrel_r_h_mm=rows, plates_u_r_mm=d["plates_u_r_mm"],
                    full_endcap_u_mm=d["envelopes"]["hcal_endcap"]["u_mm"],
                    bend_u_mm=d["route_mm"][1][0], panel_u_r_mm=d["prototype"]["panel_mm"],
                    tracker_slot_phi_deg=slots[0], common_exit_u_r_mm=d["route_mm"][-1])
    return d, cfg, manifest


def azimuth(cfg, manifest):
    """End-on projection at the patch station and a cut along the side run."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">',
           '<title>Tracker patch stations and ECAL service lanes</title>',
           '<desc>Panel footprints at positive z and cross sections of the axial routes. '
           'Global azimuths are identical on both ends.</desc>',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<g font-family="Helvetica, Arial, sans-serif" fill="{INK}">']
    add = out.append

    def label(x, y, text, size=20, colour=INK, weight=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{colour}" '
            f'font-size="{size}" font-weight="{weight}">{text}</text>')

    def ring(x, y, r, fill="none", stroke=GRID, width=1):
        add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')

    label(58, 58, "Tracker patch panels and ECAL service lanes", 37, weight=700)
    label(1540, 55, "LAYOUT-002   /   END VIEWS", 20, BUS, 700, "end")
    label(58, 101, "Global x–y coordinates at both ends. Slots increase counterclockwise. Slot 0 is 8.86° from +x. All dimensions in mm.", 23, MUTED)
    slots = dict(manifest["tracker_slot_phi_deg"])
    bus = cfg["side_radius_mm"]
    for cx, radius, title, subtitle in [
            (416, cfg["panel_r_mm"], "A    Tracker panels", "Panel centres at |z| = 3650 and R = 850"),
            (1184, bus, "B    Service jackets", "Axial run at |z| = 5800 and R = 3039.5")]:
        cy, scale = 493, 232/radius
        label(cx-340, 165, title, 27, weight=700)
        label(cx-340, 194, subtitle, 21, MUTED)
        ring(cx, cy, 232, stroke=GRID, width=2)
        label(cx, cy-10, "14 panels" if cx == 416 else "168 ECAL lines", 25, INK, 700, "middle")
        label(cx, cy+23, "180 × 240 each" if cx == 416 else "+ 14 tracker bundles", 21, MUTED, 400, "middle")
        for i in range(16):
            phi = slots.get(i, i*22.5+math.degrees(cfg["offset_mm"]/bus))
            add(f'<g transform="translate({cx} {cy}) rotate({-phi:.6f})">')
            if i in slots:
                if cx == 416:
                    w, h = [a*scale for a in cfg["panel_face_mm"]]
                    add(f'<rect x="{232-w/2:.3f}" y="{-h/2:.3f}" width="{w:.3f}" height="{h:.3f}" '
                        f'rx="2" fill="{RES}"/>')
                else:
                    ring(232, 0, scale*cfg["jacket_mm"]/2, RES, RES)
            else:
                ring(232, 0, 10, "white", MUTED, 2)
            add('</g>')
            a = math.radians(phi)
            label(round(cx+277*math.cos(a), 2), round(cy-277*math.sin(a)+6, 2),
                  str(i), 19, RES if i in slots else MUTED, 700, "middle")
        if cx != 416:
            for _, _, a, line in stations():
                ring(cx+232*math.cos(a), cy-232*math.sin(a), scale*line["radius_mm"], BUS, BUS, .4)
    label(70, 817, "Violet    Tracker signals", 22, RES, 700)
    label(548, 817, "Teal    ECAL jackets", 22, BUS, 700)
    label(995, 817, "Open circles    Utility slots 0 and 8", 22, MUTED, 700)
    label(70, 862, "Each view has its own scale. The radial exit at |z| = 6225 preserves the azimuths. Jacket footprints show space claims only.", 21, MUTED)
    return "\n".join(out+["</g></svg>"])+"\n"


def outputs():
    d, cfg, manifest = capture()
    return {MANIFEST: json.dumps(manifest, indent=2)+"\n",
            FIG/"LAYOUT-002-prototype-rz.svg": render(d),
            FIG/"LAYOUT-002-prototype-xy.svg": azimuth(cfg, manifest)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, content in outputs().items():
        if args.check:
            if path.read_text() != content:
                raise SystemExit(f"Stale drawing input or figure {path}")
        else:
            path.write_text(content)
