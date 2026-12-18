"""ENTRY-PORT analytical screen; mm, positive u=|z|, no geometry/file writes.

Pinned basis b8cadbebf69add0d3610b13c658b5e63f7542478. Hardware coordinates
follow barrel_services.py with the restored gap400 bank radii and ten columns.
Contacts use a conservative 1-Lipschitz arc subdivision, not point sampling.
"""
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/hcal_response"))
import sector_model as service
import sector_ports as original

REVISION = "b8cadbebf69add0d3610b13c658b5e63f7542478"
CASES = (3100, 3660, 3700)


def path(first):
    """Translate the inlet and S only; retain the common exit at u5825."""
    if first not in CASES:
        raise ValueError("Unsupported first-bend control")
    pieces = service.path("barrel", 5660, 5825)
    shift = first - 3100
    for p in pieces[:4]:
        u, r, a = p["start"]
        p["start"] = (u + shift, r, a)
    pieces[3]["length_mm"] -= shift
    return pieces


def _box_distance(point, box):
    return math.sqrt(sum(max(lo-v, 0., v-hi)**2
                         for v, (lo, hi) in zip(point, box)))


def _contact(pieces, phi, radius, box):
    """Any touch or unresolved interval at 0.001 mm is blocked."""
    c, s = math.cos(phi), math.sin(phi)
    for p in pieces:
        stack = [(0., 1.)]
        while stack:
            lo, hi = stack.pop()
            mid = (lo+hi)/2
            u, r, _ = service.point(p, mid)
            distance = _box_distance((r*c, r*s, u), box)
            half = (hi-lo)*p["length_mm"]/2
            if distance-half > radius:
                continue
            if distance <= radius or 2*half <= .001:
                return True
            stack.extend(((lo, mid), (mid, hi)))
    return False


def _corner_distance(pieces, u, r):
    """Exact distance to finite straight/circular centreline segments."""
    best = math.inf
    for p in pieces:
        u0, r0, angle = p["start"]
        candidates = [0., 1.]
        if not p["turn"]:
            t = ((u-u0)*math.cos(angle)+(r-r0)*math.sin(angle))/p["length_mm"]
            candidates.append(max(0., min(1., t)))
        else:
            signed = math.copysign(400., p["turn"])
            cu, cr = u0-signed*math.sin(angle), r0+signed*math.cos(angle)
            a = math.atan2((u-cu)/signed, (cr-r)/signed)
            for k in range(-2, 3):
                t = (a+2*k*math.pi-angle)/p["turn"]
                if 0 <= t <= 1:
                    candidates.append(t)
        for t in candidates:
            x, y, _ = service.point(p, t)
            best = min(best, math.hypot(u-x, r-y))
    return best


def _boards():
    for bank, inner in enumerate((2365., 2410., 2455.)):
        for col in range(10):
            y = 80*(col-4.5)
            for row in range(15):
                z = -3500+500*row
                yield f"bank{bank}_col{col}_row{row}", ((inner,inner+35),(y-37.5,y+37.5),(z-175,z+175)), False
        for col, y in enumerate((-190., 190.)):
            yield f"end_bank{bank}_col{col}", ((inner,inner+35),(y-175,y+175),(3926.1,4001.1)), True


def station(first, kind):
    pieces = path(first)
    lines = [x for x in service.routes(kind) if x["source"] == "barrel"]
    a = max(x["radius_mm"] for x in lines)
    hits, end_hits = set(), set()
    # Include neighbouring stations; more distant grids cannot approach the route.
    for name, box, end in _boards():
        if box[2][1] < first-100-a:
            continue
        for offset in (-1, 0, 1):
            for line in lines:
                if _contact(pieces, line["phi_rad"]-offset*math.pi/8,
                            line["radius_mm"], box):
                    (end_hits if end else hits).add(f"station{offset}:{name}")
    # Every launch remains inside the finite u5..3905 OD20 branch span;
    # thereafter both r and u increase, so the launch is the closest approach.
    pipe_hits = {}
    for line in lines:
        branches = [i for i in range(-24,24)
                    if 2*2547*abs(math.sin((line["phi_rad"]-i*math.pi/24)/2))
                    <= line["radius_mm"]+10]
        if branches:
            pipe_hits[line["name"]] = branches
    windows = original._windows("barrel", a)
    for entry in windows.values():
        entry["u_mm"] = [x+first-3100 for x in entry["u_mm"]]
    corners = {name: _corner_distance(pieces,u,r)-a for name,u,r in (
        ("cold_end",4017.2,2590), ("vacuum_end",4021,2639),
        ("warm_end_inner",4070,2639), ("warm_end_outer",4100,2641.7))}
    row = 13 if first == 3100 else 14
    return dict(route_count=len(lines), max_radius_mm=a, windows=windows,
                boards_hit=len(hits), board_ids=sorted(hits),
                end_bath_boards_hit=len(end_hits), end_bath_board_ids=sorted(end_hits),
                pipes_hit=pipe_hits, rings_hit=[],
                ring_radial_clearance_lower_bound_mm=2547-a-2475,
                corner_skin_mm=corners,
                corner_below_20=[k for k,v in corners.items() if v < 20],
                start_wall_margin_mm=2560-2547-a,
                bare_N2_wall_margin_mm=3,
                recommended_retired_slots=[f"bank2_col{i}_row{row}" for i in range(10)],
                positive_row=row, mirrored_negative_row=14-row,
                boards_installed_per_station=231, retirement_is_proposed=True,
                boards_remaining_per_station=221, capacity_channels_per_station=113152,
                required_channels_per_station=93750,
                capacity_is_only_a_count_bound=True)


def report():
    cases = {}
    for first in CASES:
        pieces = path(first)
        join = service.point(pieces[2],1)[0]
        cases[str(first)] = dict(first_bend_u_mm=first, launch_u_mm=first-100,
            S_end_u_mm=join, beyond_warm_end_mm=join-4100,
            full_jacket_transition_u_mm=first+math.sqrt(400**2-(2947-2711.7)**2),
            stations={kind:station(first,kind) for kind in service.KINDS})
    return dict(status="DRAFT / analytical port reservation; no holes or hardware removed",
                input_revision=REVISION, selected_first_bend_mm=3660,
                scope="One station per signed end; mirrored local azimuths; restored fixed hardware",
                contact_tolerance_arc_mm=.001, cases=cases,
                OD100_vacuum_corner_max_first_bend_for_20_mm=
                    4021-math.sqrt(470**2-308**2),
                unchanged_endcap_ports="Existing rear-port support clearance remains 10 mm for OD100",
                limitations=["No seals, nozzles, welds, bellows, headers or reinforcement allocated",
                    "Wet hardware contacts use actual jackets without a positioning allowance",
                    "Wall windows are projected unions, not single slots or wall cuts",
                    "Tracker sweep and collector supports require integrated azimuthal checks",
                    "No native navigation, thermal, hydraulic, pressure or shower qualification"])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, allow_nan=False))
