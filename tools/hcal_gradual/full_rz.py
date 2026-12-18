"""Rebuild the signed-z working layout from checked-in model receipts."""
import argparse
import hashlib
import json
from html import escape

from profile_hcal import ROOT, SELECTION, read, route_model

LAYOUT = ROOT / "docs/layouts"
INPUT = LAYOUT / "LAYOUT-002-ADR014.json"
SVG = LAYOUT / "figures/LAYOUT-002-ADR014-rz.svg"
INK, MUTED, GRID = "#162f46", "#455f73", "#d8e3ea"
HC, EC, FC, BUS, RES = "#cc6600", "#cccc00", "#99ccff", "#006d66", "#724589"


def capture():
    sources = {}

    def source(name):
        path = ROOT / name
        sources[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if path.suffix == ".json":
            return read(path)

    select = source("detector/config/combined-calorimeter-baseline.json")
    parent = source(select["parent"])
    grade = source(select["evidence"])[select["case"]]
    pair = source(parent["evidence"])[parent["case"]]["source"]["profile"]
    combined = source("docs/validation/combined-calo/results.json")
    env = combined["interfaces"]["cases"][select["forward"]]["envelopes"]
    old = source("docs/layouts/LAYOUT-002-DES046-gap400.json")
    tracker = source("docs/layouts/tracker-baseline-des043.json")["tracker"]
    if (select != SELECTION or select["case"] != "retain" or
            grade["keys"]["sha256"] != select["sha256"]["detector.xml"] or
            tracker != old["tracker"]):
        raise ValueError("Inconsistent layout inputs")
    for key, zone, fields in (
        ("ecal_barrel", "barrel", ("inner_radius_mm", "outer_radius_mm")),
        ("ecal_endcap", "endcaps", ("warm_inner_radius_mm", "warm_outer_radius_mm"))
    ):
        if env[key]["radial_mm"] != [old[zone][f] for f in fields]:
            raise ValueError(key)
    source("tools/hcal_response/sector_model.py")
    service = route_model()
    route = []
    for piece in service.path("barrel", env["ecal_endcap"]["u_mm"][1], pair["turn_mm"]):
        steps = 64 if piece["turn"] else 1
        for i in range(0 if not route else 1, steps + 1):
            route.append([round(v, 5) for v in service.point(piece, i/steps)[:2]])
    return dict(layout="LAYOUT-002", decision=select["decision"], units="mm unless suffixed",
                section="signed z, HCAL sector apothem, tracker sensitive bounds",
                sha256=sources, tracker=tracker["sensitive_groups"], beam_pipe=old["beam_pipe"],
                solenoid=old["solenoid"], ecal_sampling=[old["barrel"], old["endcaps"]],
                envelopes={k: env[k] for k in ("ecal_barrel", "ecal_endcap", "forward_core",
                                               "collar", "collector", "hcal_endcap")},
                barrel_r_h_mm=[[x["r_mm"], x["h_mm"]] for x in grade["layers"]],
                outer_mm=5720, plates_u_r_mm=list(map(list, zip(pair["plates_u_mm"],
                                                               pair["apothems_mm"], strict=True))),
                route_mm=route, turn_mm=pair["turn_mm"], bend_mm=service.BEND,
                collector_mm=120, diameter_mm=100, reserve_mm=service.CLEAR)


def render(d):
    joint = d.get("prototype")
    inner = (3300, 4700) if joint else (2900, 4300)
    end_z = 7300 if joint else 7550
    items = ['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1370" viewBox="0 0 1920 1370">',
             '<title>LAYOUT-002 · ADR-014 · Detector R–Z and two HCAL Barrel bends</title>',
             '<desc>Symmetric E/600 and F1 composite. The two enlarged views show the positive end.</desc>',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="Helvetica, Arial, sans-serif" fill="' + INK + '">']
    if joint:
        items[1:3] = [
            '<title>LAYOUT-002 · Tracker and calorimeter prototype</title>',
            '<desc>Signed R–Z composite with the compact HCAL Endcap, 3660 mm ECAL bend '
            'and tracker lanes in separate azimuths. Enlargements at positive z.</desc>']
    add = items.append

    def label(x, y, msg, size=20, anchor="start", color=INK, weight=400):
        add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{color}">{escape(msg)}</text>')

    def box(x, y, w, h, fill, stroke="none", alpha=1, width=1):
        add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'fill="{fill}" fill-opacity="{alpha}" stroke="{stroke}" stroke-width="{width}"/>')

    def line(x, y, u, v, color=GRID, width=1, dash="none"):
        add(f'<path d="M{x:.3f},{y:.3f} L{u:.3f},{v:.3f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    label(65, 53, "LAYOUT-002    /    Detector R–Z", 38, weight=700)
    if joint:
        label(1850, 50, "TRACKER + CALORIMETERS    /    PROTOTYPE    ·    #176–178", 21, "end", BUS, 700)
        label(65, 92, "The 3660 mm ECAL bend frees 560 mm at each end of the inner HCAL Barrel layers. Tracker signals cross at |z| = 4300 mm.", 24, color=MUTED)
    else:
        label(1850, 50, "ADR-014    ·    E/600    +    F1    ·    WORKING PROTOTYPE", 21, "end", BUS, 700)
        label(65, 92, "HCAL Barrel follows both cable bends. The straight service run separates the two sets of layers.", 24, color=MUTED)
    for x, name, color in [(67,"Beam pipe","#ffcc66"), (236,"Pixels","#0066cc"),
                           (363,"Short strips","#ff9933"), (556,"Long strips","#009999"),
                           (741,"3 T conditional","#999999"), (965,"ECAL",EC),
                           (1095,"HCAL",HC), (1228,"FCAL",FC), (1358,"ECAL route" if joint else "Service route",BUS),
                           (1575,"Tracker route" if joint else "Collector reserve",RES)]:
        box(x, 121, 24, 15, color)
        label(x+34, 136, name, 19)

    env = d["envelopes"]
    rows = d["barrel_r_h_mm"]
    edges = [r for r, _ in rows[1:]] + [d["outer_mm"]]

    def panel(name, left, bottom, z0, z1, r0, r1, scale, tick):
        def x(z):
            return left + (z-z0)*scale

        def y(r):
            return bottom - (r-r0)*scale

        def band(a, b, lo, hi, *args):
            box(x(min(a,b)), y(hi), abs(b-a)*scale, (hi-lo)*scale, *args)

        main = name == "overview"
        top, right = y(r1), x(z1)
        box(left, top, right-left, bottom-top, "#f7fafc", GRID)
        for r in range(((r0+99)//100)*100, r1+1, tick):
            line(left, y(r), right, y(r))
            label(left-13, y(r)+6, str(r), 17, "end", MUTED)
        for z in range(-9000 if main else z0, z1+1, tick):
            line(x(z), top, x(z), bottom, GRID if z else MUTED)
            label(x(z), bottom+24, str(z), 17, "middle", MUTED)
        label(left, top-13, "R [mm]", 17, color=MUTED)
        label(right, bottom+49, "z [mm]", 17, "end", MUTED)
        add(f'<clipPath id="{name}"><rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}"/></clipPath>')
        add(f'<g clip-path="url(#{name})">')
        if main:
            m = d["solenoid"]
            for part, lo, hi, color in [
                ("vessel", "vessel_inner", "assembly_outer_reservation", "#eef0f2"),
                ("vessel", "vessel_inner", "vessel_outer", "#cccccc"),
                ("cold", "cold_inner", "cold_outer", "#999999"),
                ("cold", "cold_inner", "winding_outer", "#71787e")
            ]:
                h = m[part+"_half_length_m"]*1000
                band(-h,h,m[lo+"_radius_m"]*1000,m[hi+("_m" if hi.endswith("reservation") else "_radius_m")]*1000,color,"#858f97")
            for g in d["tracker"]:
                color = dict(long="#009999", short="#ff9933", pixel="#0066cc")[g["component"].split("_")[0]]
                band(*(1000*g[f+"_m"] for f in ("z_min","z_max","r_min","r_max")),color,color,.7)
            pipe = d["beam_pipe"]
            h, rp = pipe["half_length_m"]*1000, pipe["display_radius_m"]*1000
            line(x(-h),y(rp),x(h),y(rp),"#ffcc66",2.5)
        for s in ((-1,1) if main else (1,)):
            for key in ("ecal_barrel","ecal_endcap","collar","forward_core"):
                e = env[key]
                a,b = e["u_mm"]
                is_em = key.startswith("ecal")
                band(s*a,s*b,*e["radial_mm"],EC if is_em else FC,"#858600" if is_em else "#336f9b",.52 if is_em else .95)
            b,e = d["ecal_sampling"]
            band(0,s*b["active_half_z_mm"],b["sampling_inner_radius_mm"],b["sampling_outer_radius_mm"],EC)
            for lo,hi in e["wheels_mm"]:
                band(s*e["sampling_front_z_mm"],s*e["sampling_back_z_mm"],lo,hi,EC)
            for (r,h),hi in zip(rows, edges, strict=True):
                band(0,s*h,r,hi,HC,"#994900",.88,.55 if main else 1.25)
                if not main:
                    band(s*h,s*(h+d["collector_mm"]),r,hi,RES,RES,.16,.8)
            end = env["hcal_endcap"]
            a,b = end["u_mm"]
            lo,hi = end["apothem_mm"]
            band(s*a,s*b,lo,hi,HC,"#994900",.88)
            for u,r in d["plates_u_r_mm"]:
                band(s*u,s*(u+43),lo,r,HC,"#994900",.88)
            coords = " ".join(f"{x(s*u):.3f},{y(r):.3f}" for u,r in d["route_mm"])
            for w,c,alpha,dash in [(d["diameter_mm"]+2*d["reserve_mm"],BUS,.19,"none"),
                                   (d["diameter_mm"],BUS,.43,"none"), (2/scale,BUS,1,"7 5")]:
                add(f'<polyline points="{coords}" stroke="{c}" stroke-width="{w*scale}" '
                    f'stroke-opacity="{alpha}" stroke-dasharray="{dash}" fill="none" stroke-linejoin="round"/>')
            if joint:
                def trace(points, color, width, dash="none"):
                    xy = " ".join(f"{x(s*u):.3f},{y(r):.3f}" for u,r in points)
                    add(f'<polyline points="{xy}" stroke="{color}" stroke-width="{width}" '
                        f'stroke-dasharray="{dash}" fill="none" stroke-linejoin="round"/>')

                trace(joint["endcap_mm"], BUS, 2.5)
                trace(joint["tracker_mm"], RES, 3.5, "9 5")
                if main:
                    lo, hi, start, stop = joint["fan_ru_mm"]
                    band(s*start, s*stop, lo, hi, RES, RES, .55)
                    u, r = joint["panel_mm"]
                    box(x(s*u)-4, y(r)-8, 8, 16, RES)
                    for path in joint["coolant_mm"]:
                        trace(path, "#255f90", 1.6)
        add('</g>')
        if main:
            for z,r,msg in [(0,4300,"HCAL Barrel"),(0,1970,"ECAL Barrel"),
                            (-end_z,3900,"HCAL Endcap"),(end_z,3900,"HCAL Endcap")]:
                if z == 0 and r == 4300:
                    box(x(z)-92,y(r)-25,184,34,"#e79440")
                label(x(z),y(r),msg,25,"middle",INK,700)
            for s in (-1,1):
                add(f'<g transform="translate({x(s*4950)},{y(1625)}) rotate(-90)">')
                label(0,7,"ECAL Endcap",19,"middle",INK,700)
                add('</g>')
            for a,b,lo,hi,tag in [(*inner,2450,3150,"A"),(5400,6800,2900,3600,"B")]:
                band(a,b,lo,hi,"none",INK,1,2)
                box(x(a),y(hi)-28,28,28,INK)
                label(x(a)+14,y(hi)-7,tag,18,"middle","white",700)
            label(x(-4300),y(570 if joint else 780),"F1",17,"middle",INK,700)
            line(x(-4300),y(505 if joint else 710),x(-4220),y(305),INK,1.5)

    panel("overview", 105, 737, -9500,9500,0,6000,.092,1000)
    label(105, 792, "Equal scales   ·   HCAL sector apothems   ·   20.3 mm central ECAL–HCAL clearance   ·   400 mm warm ECAL gap", 20, color=MUTED)
    bends = [
        (105,"A","Inner bend","11 layers     /     3,140 → 3,540 mm"),
        (1042,"B","Outer bend","5,740 → 6,000 mm     /     340 mm outer opening")
    ]
    if joint:
        bends = [(105,"A","Inner bend","11 layers     /     3,700 → 4,100 mm"),
                 (1042,"B","Outer bend","5,740 → 6,000 mm     /     316 mm outer opening")]
    for left, tag, title, detail in bends:
        label(left,839,tag+"    "+title,27,weight=700)
        label(left+756,839,detail,19,"end",MUTED)
    panel("inner",105,1250,*inner,2450,3150,.54,200)
    panel("outer",1042,1250,5400,6800,2900,3600,.54,200)
    if joint:
        label(105,1322,"Different azimuths project onto the same exit. Dashed violet shows tracker signals. Pale violet reserves 120 mm for HCAL collectors.",20,weight=700)
        label(105,1352,"Tracker sensitive bounds and conditional solenoid for context. Blue lines show F1 cooling. The wet ECAL launch remains open. Muons and toroids omitted.",19,color=MUTED)
    else:
        label(105,1322,"Positive end   ·   Half-lengths in mm   ·   400 mm bend radius   ·   100 mm cable envelope with 20 mm allowance   ·   120 mm collector reservation",20,weight=700)
        label(105,1352,"Composite of tracker sensitive bounds, conditional solenoid and combined calorimeters. Services are indicative. Muon system and toroids are outside this view.",19,color=MUTED)
    add("</g></svg>")
    return "\n".join(items)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true", help="refresh named inputs from repository records")
    args = parser.parse_args()
    if args.capture:
        INPUT.write_text(json.dumps(capture(), indent=2)+"\n")
    SVG.write_text(render(read(INPUT)))
