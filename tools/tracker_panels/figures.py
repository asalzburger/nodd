"""Draw the exact fixture and native material scan from the saved records."""
from collections import defaultdict
from html import escape
import json
import math
import subprocess
from model import CFG, OUT, ROOT, at, route

INK, DARK, GRID = "#152f46", "#456074", "#d7e1e8"
TEAL, PURPLE, RED, GOLD = "#00736e", "#6d458d", "#a83e17", "#b67724"
EM, HAD = "#efedab", "#f3d4ad"


class Figure:
    def __init__(self, h, title, subtitle):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1640" height="{h}" '
                      f'viewBox="0 0 1640 {h}"><title>{escape(title)}</title>'
                      '<rect width="100%" height="100%" fill="white"/>'
                      '<g font-family="Helvetica,Arial,sans-serif">']
        self.text(58, 57, title, 36, INK, 700)
        self.text(1582, 54, "TRACKER    /    PASSIVE PROTOTYPE", 19, TEAL, 700, "end")
        self.text(58, 98, subtitle, 23, DARK)

    def text(self, x, y, msg, size=18, color=INK, weight=400, anchor="start"):
        self.items.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                          f'text-anchor="{anchor}" fill="{color}">{escape(str(msg))}</text>')

    def rect(self, x, y, w, h, color, edge="none"):
        self.items.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
                          f'fill="{color}" stroke="{edge}"/>')

    def line(self, pts, color=GRID, width=1):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.items.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                          f'stroke-width="{width}" stroke-linejoin="round"/>')

    def save(self, name):
        dest = OUT/(name+".svg")
        dest.write_text("\n".join(self.items)+"\n</g></svg>\n")
        subprocess.run(["rsvg-convert", "-o", dest.with_suffix(".png"), dest], check=True)


def layout(report):
    d = json.loads((ROOT/"docs/layouts/LAYOUT-002-ADR014.json").read_text())
    f = Figure(1255, "Signal panels and tracker exits",
               "Fourteen slots per end pass through the 400 mm warm ECAL gap. Utility sectors 0 and 8 stay open.")
    scale, zero, floor = .096, 820, 766

    def x(z):
        return zero+z*scale

    def y(r):
        return floor-r*scale

    def band(a, b, lo, hi, color, edge="none"):
        f.rect(x(min(a, b)), y(hi), abs(b-a)*scale, (hi-lo)*scale, color, edge)

    f.text(62, 149, "R [mm]", 18, DARK)
    for r in range(0, 6001, 1000):
        f.line([(100, y(r)), (1540, y(r))])
        f.text(86, y(r)+6, r, 17, DARK, anchor="end")
    for z in range(-7000, 7001, 1000):
        f.line([(x(z), y(6200)), (x(z), floor)])
        f.text(x(z), floor+25, z, 17, DARK, anchor="middle")
    f.text(1540, floor+51, "z [mm]", 18, DARK, anchor="end")
    for j, (name, color) in enumerate([("ECAL", EM), ("HCAL", HAD), ("Solenoid", "#cfd4db"),
                                        ("Panel", GOLD), ("Redistribution", PURPLE), ("Signal bundle", TEAL)]):
        q = 265+j*204
        f.rect(q, 133, 21, 15, color)
        f.text(q+30, 148, name)
    for s in (-1, 1):
        for k in ("ecal_barrel", "ecal_endcap", "collar", "forward_core"):
            e = d["envelopes"][k]
            band(*(s*u for u in e["u_mm"]), *e["radial_mm"], EM if k.startswith("ecal") else "#97c9ee")
        rows = d["barrel_r_h_mm"]
        for (r, h), hi in zip(rows, [j[0] for j in rows[1:]]+[5720]):
            band(0, s*h, r, hi, HAD, "#e6bb86")
        band(s*6340, s*7500, 300, 5710, HAD)
        for u, r in d["plates_u_r_mm"]:
            band(s*u, s*(u+43), 300, r, HAD)
        band(0, s*3850, 1240, 1640, "#cfd4db")
        band(s*3510, s*3570, 620, 1170, PURPLE)
        band(s*3600, s*3700, 760, 940, GOLD)
        points = [(x(s*3570), y(850))]+[(x(s*u), y(r)) for seg in route(CFG)
                 for u, r in (at(seg, j/48) for j in range(49))]
        f.line(points, TEAL, scale*90)
        f.text(x(s*6225), y(5950)-14, "R5950", 17, TEAL, 700, "middle")
        f.text(x(s*2700), y(4300), "HCAL Barrel", 23, INK, 700, "middle")
        f.text(x(s*2100), y(2100), "ECAL Barrel", 21, INK, 700, "middle")
    f.text(100, 816, "Equal scales   ·   HCAL apothems   ·   Endcaps cropped at |z| = 7500   ·   Context envelopes shown separately from the fixture", 17, DARK)
    f.text(65, 869, "From three handoffs to one panel", 25, INK, 700)
    f.text(864, 869, "End view at R850", 25, INK, 700)
    # Upstream detail at the same radial and longitudinal scale.
    X = lambda u: 278+(u-3270)*.50
    Y = lambda r: 1194-(r-600)*.46
    for k, name in (("long", "Long strips"), ("short", "Short strips"), ("pixel", "Pixels")):
        lo, hi, u, *_ = CFG["handoff_ru_deg"][k]
        mid = Y((lo+hi)/2)
        f.text(65, mid+5, name, 17, INK, 700)
        f.text(268, mid+5, f"u{u}", 16, DARK, anchor="end")
        f.line([(X(3270), mid), (X(u), mid)], "#839aab", 4)
        f.rect(X(u), Y(hi), X(3510)-X(u), Y(lo)-Y(hi), TEAL)
    f.rect(X(3510), Y(1170), 30, Y(620)-Y(1170), PURPLE)
    f.rect(X(3600), Y(940), 50, Y(760)-Y(940), "#fff2d9", GOLD)
    f.rect(X(3570), Y(895), X(3810)-X(3570), Y(805)-Y(895), TEAL)
    f.rect(X(3650)-2, Y(940), 4, Y(760)-Y(940), GOLD)
    f.text(475, 921, "Shared annulus", 19, PURPLE, 700)
    f.text(475, 946, "R620–1170  /  u3510–3570", 17, DARK)
    f.line([(X(3540), 929), (464, 929)], PURPLE, 2)
    f.text(530, 990, "Passive face", 18, GOLD, 700)
    f.text(530, 1014, "R760–940  /  u3650", 17, DARK)
    f.line([(X(3650), Y(940)), (X(3650), 998), (519, 998)], GOLD, 2)
    f.text(566, Y(850)+6, "To R150 bend", 18, TEAL, 700)
    f.text(64, 1230, "Positive end   ·   u = |z| in mm   ·   Feed sectors projected into one section", 17, DARK)
    cx, cy, sc = 1040, 1057, .150
    for k in range(16):
        a = k*math.tau/16
        f.line([(cx+sc*r*math.cos(a),cy-sc*r*math.sin(a)) for r in (550, 1010)], GRID, 1)
        if k in (0, 8):
            f.text(cx+sc*1040*math.cos(a), cy+5, k, 18, RED, 700, "middle")
    for slot in report["signed"]["1"]["slots"]:
        phi = slot["phi_deg"]
        f.items.append(f'<g transform="translate({cx},{cy}) rotate({-phi})">')
        f.rect(760*sc, -120*sc, 180*sc, 240*sc, "#fae7c7", GOLD)
        f.items.append(f'<circle cx="{850*sc}" cy="0" r="{45*sc}" fill="{TEAL}"/></g>')
    f.text(1230, 948, "22.5° minimum pitch", 20, INK, 700)
    f.text(1230, 987, "Each face is 240 mm tangential", 18, DARK)
    f.text(1230, 1014, "by 180 mm radial.", 18, DARK)
    f.text(1230, 1064, "The 470 mm offset is measured", 18, DARK)
    f.text(1230, 1091, "along the R3039.5 side lane.", 18, DARK)
    f.text(1230, 1140, "The annulus models material.", 18, PURPLE, 700)
    f.text(1230, 1167, "Cable crossovers remain open.", 18, DARK)
    f.save("layout")


def material(report):
    f = Figure(1030, "Added material along rays from the IP",
               "Passive fixture only   ·   144,000 straight rays   ·   Each map cell shows the largest radiation depth in a 5° slice.")
    ticks = [0, .01, .025, .05, .1, .2, .4]
    colors = ["#f0f4f7", "#c4dfed", "#80c7cd", "#329699", "#196578", "#654583", "#a63340", "#e06c2f"]
    labels = ["0", "0–1", "1–2.5", "2.5–5", "5–10", "10–20", "20–40", ">40"]
    f.text(66, 149, "Depth [% X₀]", 18, INK, 700)
    for i, (label, color) in enumerate(zip(labels, colors)):
        x = 260+i*160
        f.rect(x, 132, 29, 19, color)
        f.text(x+40, 149, label, 18)
    for sign, left, heading in (("-1", 99, "Negative z"), ("1", 897, "Positive z")):
        scan = report["directional"][sign]
        profiles = scan["profiles"]
        f.text(left, 212, heading, 24, INK, 700)
        f.text(left+645, 212, f'Sampled peak  {100*scan["peak_X0_eta_phi_deg"][0]:.1f}% X₀', 20, RED, 700, "end")
        top, w, h = 239, 645, 395
        dx, dy = w/200, h/72
        paths = defaultdict(list)
        f.rect(left, top, w, h, colors[0])
        for j in range(72):
            prev = 0
            for i, row in enumerate(profiles+[None]):
                ix = sum(row[3][j] > v for v in ticks) if row else 0
                if ix != prev:
                    if prev:
                        paths[prev].append(f"M{left+start*dx:.2f} {top+(71-j)*dy:.2f}h{(i-start)*dx:.2f}v{dy:.2f}h{-(i-start)*dx:.2f}Z")
                    start, prev = i, ix
        for index, shapes in paths.items():
            f.items.append(f'<path fill="{colors[index]}" shape-rendering="crispEdges" d="{"".join(shapes)}"/>')
        for j in range(5):
            y = top+h-j*h/4
            f.text(left-12, y+5, f"{90*j}°", 16, DARK, anchor="end")
        for i in range(6):
            x = left+w*i/5
            f.text(x, top+h+25, f"{.8+.4*i:.1f}", 16, DARK, anchor="middle")
            f.text(x, 954, f"{.8+.4*i:.1f}", 16, DARK, anchor="middle")
        f.text(left+645, 681, "|η|", 17, DARK, anchor="end")
        f.text(left, 724, "Mean over 360 azimuths", 20, INK, 700)
        f.text(left+445, 724, "X / X₀", 19, TEAL, 700)
        f.text(left+552, 724, "X / λᵢ", 19, RED, 700)
        for j in range(5):
            y = 930-44*j
            f.line([(left, y), (left+w, y)])
            f.text(left-12, y+5, f"{5*j}%", 16, DARK, anchor="end")
        for index, color in ((1, TEAL), (2, RED)):
            f.line([(left+dx*(i+.5), 930-880*r[index]) for i,r in enumerate(profiles)], color, 3)
        f.text(left+645, 973, "|η|", 17, DARK, anchor="end")
    f.text(64, 1003, "DD4hep and ROOT geometry   ·   Native effective mixtures include internal air. World air, the tracker and calorimeters are excluded.", 18, DARK)
    f.save("material")


if __name__ == "__main__":
    report = json.loads((OUT/"results.json").read_text())
    layout(report)
    material(report)
