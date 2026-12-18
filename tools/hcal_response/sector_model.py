"""Connected DES-032/046 sector fixtures. Lengths in mm, angles in radians."""
import itertools
import json
import math
import sys

from coupled_geometry import PAIRS, ROOT

LAR = ROOT / "tools/lar_calorimeter"
sys.path.insert(0, str(LAR))
import compact_prototype
import services

WORK = ROOT / "build/sector"
OUT = ROOT / "docs/validation/service-sector"
KINDS = ("ordinary", "barrel", "endcap")
BUS, BEND, CLEAR = 3039.5, 400., 20.
START = {"barrel": 2547., "endcap": BUS-BEND}
CONFIG = compact_prototype.configs(LAR / "gap400-prototype.json")[-1]
STATIONS = services.budget(CONFIG)["stations"]


def bundle(source, utility):
    def line(name, diameter):
        return dict(source=source, name=name, radius_mm=diameter/2)

    loom = 2*math.sqrt(STATIONS[source]["cable_packed_area_mm2"]/math.pi)
    lines = [line("N2-in", 80), line("water-in", 25), line("loom", loom),
             line("water-out", 25), line("N2-out", 80)]
    if utility:
        lines[1:1] = [line("LAr-1", 100), line("LAr-2", 100)]
        lines[-1:-1] = [line("LAr-3", 100), line("LAr-4", 100)]
    return lines


def separation(a, b, gap):
    distance = a["radius_mm"]+b["radius_mm"]+gap
    if a["source"] == b["source"]:
        return 2*math.asin(distance/(2*START[a["source"]]))
    # At endcap u the barrel route is already at or beyond BUS.
    return math.asin(distance/BUS)


def routes(kind, gap=4.):
    if kind not in KINDS or gap < 0:
        raise ValueError("Invalid bundle or spacing")
    primary = "endcap" if kind == "endcap" else "barrel"
    other = "barrel" if primary == "endcap" else "endcap"
    a, b = bundle(primary, kind != "ordinary"), bundle(other, False)
    ordered = []
    for i, line in enumerate(a):
        ordered.append(line)
        if len(a) == 5 or i % 2 == 0:
            ordered.append(b.pop(0))
    for i, line in enumerate(ordered):
        line["phi_rad"] = max((p["phi_rad"]+separation(p, line, gap)
                               for p in ordered[:i]), default=0.)
    # Centre the span at the smallest radii to keep all in the same sector.
    edges = [p["phi_rad"]+sign*math.asin(p["radius_mm"]/START[p["source"]])
             for p in ordered for sign in (-1, 1)]
    for p in ordered:
        p["phi_rad"] -= (min(edges)+max(edges))/2
    return ordered


def packing(kind, lines):
    width = 700 if kind == "ordinary" else 1100
    def distance(a, b):
        angle = abs(a["phi_rad"]-b["phi_rad"])
        d = (BUS*math.sin(angle) if a["source"] != b["source"]
             else 2*START[a["source"]]*math.sin(angle/2))
        return d-a["radius_mm"]-b["radius_mm"]

    return dict(width_mm=width, occupied_mm2=sum(
        s[("utility" if kind == k else "ordinary")+"_occupied_area_mm2"]
        for k, s in STATIONS.items()),
        pair_min_mm=min(distance(a, b) for a, b in itertools.combinations(lines, 2)),
        bus_edge_mm=min(BUS*math.sin(width/(2*BUS)-abs(p["phi_rad"]))-p["radius_mm"]
                        for p in lines),
        sector_edge_mm=min(START[p["source"]]*math.sin(math.pi/16-abs(p["phi_rad"]))
                           - p["radius_mm"] for p in lines))


def window(half, back, width, depth=120, setback=300, radius=50):
    # The collector corner lies inside the quarter circle. Protect its
    # distance to the *inside* skin, and the endcap to the outside skin.
    reach = math.sqrt((BEND-radius-CLEAR)**2-(BUS+BEND-3130)**2)
    low = max(CLEAR, back-setback+BEND+CLEAR-half, depth-reach)
    high = width-BEND-radius-CLEAR
    t = max(low, (low+high)/2)
    return dict(min_mm=low, max_mm=high, slack_mm=high-low, start_mm=t,
                collector_clear_mm=BEND-math.hypot(BUS+BEND-3130, max(0, depth-t))-radius,
                face_clear_mm=width-t-BEND-radius,
                between_bends_mm=half+t-(back-setback+BEND))


def point(piece, fraction):
    """u, r and tangent angle from the outward signed longitudinal axis."""
    u, r, a = piece["start"]
    delta = fraction*piece["turn"]
    if delta == 0:
        d = fraction*piece["length_mm"]
        return u+d*math.cos(a), r+d*math.sin(a), a
    signed = math.copysign(BEND, delta)
    return (u+signed*(math.sin(a+delta)-math.sin(a)),
            r+signed*(math.cos(a)-math.cos(a+delta)), a+delta)


def path(source, back, turn_u):
    pieces = []
    def add(length=0., turn=0.):
        start = point(pieces[-1], 1) if pieces else origin
        span = abs(turn)*BEND if turn else length
        if span <= 0:
            raise ValueError("Nonpositive route segment")
        pieces.append(dict(start=start, length_mm=span, turn=turn))

    if source == "barrel":
        origin = (3000., START[source], 0.)
        theta = math.acos(1-(BUS-origin[1])/(2*BEND))
        add(100.)
        add(turn=theta)
        add(turn=-theta)
    else:
        origin = (back-300., START[source], math.pi/2)
        add(turn=-math.pi/2)
    add(turn_u-point(pieces[-1], 1)[0])
    add(turn=math.pi/2)
    add(5950.-BUS-BEND)
    return pieces


def case(pair, width, depth):
    gap, half = PAIRS[pair]
    back = 4100+gap+1160
    cfg = dict(CONFIG, front_service_gap_mm=gap, endcap_warm_front_z_mm=4100+gap,
               endcap_warm_back_z_mm=back, hcal_barrel_half_z_mm=half,
               hcal_endcap_front_z_mm=half+width, rear_service_gap_mm=width)
    services.budget(cfg)
    win = window(half, back, width, depth)
    paths = {s: path(s, back, half+win["start_mm"]) for s in START}
    lengths = {s: sum(p["length_mm"] for p in pieces) for s, pieces in paths.items()}
    # Two N2 lines from each source per co-located station, per signed end.
    length = 2*sum(lengths.values())
    return dict(pair=pair, width_mm=width, H_mm=half, rear_mm=back, gap_mm=gap,
                HCAL_front_mm=half+width, saved_full_length_mm=2*(9350-half-width-2590),
                window=win, motion_and_access_slack_mm=win["slack_mm"]-50,
                depth_slack_mm={str(d): window(half, back, width, d)["slack_mm"]
                                for d in (120, 160, 200)},
                length_mm=lengths, N2_station_steel_kg=length*math.pi*19*7.84e-6,
                N2_station_core_kg=length*math.pi*81*.02e-6), paths


def rounded(x):
    if isinstance(x, dict):
        return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(i) for i in x]
    return round(x, 6) if isinstance(x, float) else x


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")


def assemble():
    import sector_hcal
    import sector_ports

    if (CONFIG["actual_bend_radii_mm"] != {"80": 400, "100": 400}
            or [CONFIG[k] for k in ("external_route_radius_mm", "installation_clearance_mm",
                "nitrogen_pipe_radius_mm", "nitrogen_external_jacket_od_mm",
                "warm_water_external_od_mm", "lar_utility_external_od_mm",
                "barrel_utility_sector", "endcap_utility_sector")] != [BUS, CLEAR, 2547, 80, 25, 100, 0, 8]):
        raise ValueError("Update the fixture for revised source dimensions")
    stations, hardware, summaries, cases = {}, {}, {}, {}
    for kind in KINDS:
        lines = routes(kind)
        screen = packing(kind, lines)
        if (screen["pair_min_mm"] < 4-1e-8 or screen["sector_edge_mm"] < CLEAR
                or screen["bus_edge_mm"] < 0 or screen["occupied_mm2"] > screen["width_mm"]*140):
            raise ValueError(f"Station packing failed for {kind}")
        stations[kind] = dict(lines=lines, packing=screen, ports=sector_ports.build(lines))
    for half in sorted({PAIRS[p][1] for p in "CDE"}):
        h = hardware[half] = sector_hcal.build(half)
        summaries[half] = {k: h[k] for k in ("depth_mm", "rows", "counts", "checks")}
        summaries[half]["heat_flow"] = {k: v for k, v in h["heat_flow"].items()
                                       if k != "layer_header_operating_scenarios"}
    paths = {}
    for pair in "CDE":
        for width in (500, 550, 600):
            key = f"{pair}-{width}"
            cases[key], paths[key] = case(pair, width, hardware[PAIRS[pair][1]]["depth_mm"])
    # For the largest endcap jacket, simultaneous side-corner and
    # rear-support clearance impose incompatible bounds on setback.
    minimum = max(BEND-u-math.sqrt((BEND-50-CLEAR)**2-(r-START["endcap"])**2)
                  for r, u in zip(sector_ports.RADII["endcap"][1:], (-150, -100, 0)))
    result = dict(corner_minimum_setback_mm=minimum, plate_maximum_setback_mm=360-50-CLEAR,
                  status="Isolated PROTOTYPE / unresolved cold and hydraulic interfaces",
                  coincident_utility_mm2=sum(s["utility_occupied_area_mm2"] for s in STATIONS.values()),
                  cable_counts={s: v["cable_counts_per_station"] for s, v in STATIONS.items()},
                  stations=stations, HCAL=summaries, cases=cases)
    return result, paths, hardware


if __name__ == "__main__":
    result, paths, hardware = assemble()
    write(OUT/"results.json", rounded(result))
    write(WORK/"routes.json", dict(paths=paths, stations=result["stations"]))
    for half, h in hardware.items():
        write(WORK/f"hcal-{half}.json", h)
