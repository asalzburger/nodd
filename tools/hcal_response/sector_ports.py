"""DES-032/033 isolated port screen. Dimensions in mm, angles in radians.

See docs/validation/service-sector/ports.md. No volume or material is edited.
The cold hardware is fixed to the restored gap400 prototype and its translations.
"""
import math

# Boundaries of the actual concentric side shells in the two geometry builders.
WALLS = ("cold", "vacuum", "warm")
RADII = {"barrel": (2560, 2590, 2639, 2641.7), "endcap": (2800, 2850, 2899, 2949)}
BEND = 400.
START = 2639.5
N2 = 2547.


def _windows(source, a, setback=300):
    """Extrema over the full thickness, including flat launch-face clipping."""
    limits = RADII[source]
    out = {}
    for wall, low, high in zip(WALLS, limits, limits[1:]):
        if source == "barrel":
            # The 100 mm straight inlet already occupies a shell if it
            # extends to that shell at the launch radius (before the bend).
            u0 = 3000 if low <= N2+a else 3100 + math.sqrt((BEND-a)**2 - (N2+BEND-low)**2)
            u1 = 3100 + math.sqrt((BEND+a)**2 - (N2+BEND-high)**2)
        else:
            u0 = BEND-setback - math.sqrt((BEND+a)**2 - (low-START)**2)
            u1 = BEND-setback - math.sqrt((BEND-a)**2 - (high-START)**2)
        out[wall] = dict(r_mm=[low, high], u_mm=[u0, u1],
                         half_angle_rad=math.asin(a/low))
    return out


def _rear(a, setback):
    # All three corners lie inside the quadrant. A negative value means the
    # projected jacket reaches past the corner, no longer a pure side exit.
    margins = {wall: BEND-a-math.hypot(r-START, BEND-setback-u)
               for wall, r, u in zip(WALLS, RADII["endcap"][1:], (-150, -100, 0))}
    return dict(corner_clearance_mm=margins, support_clearance_mm=360-setback-a,
                rear_faces_hit=[wall for wall, v in margins.items() if v <= 0])


def _end_pipe(delta, a, setback):
    """Arc versus finite flat-ended OD20 nitrogen cylinder at local u=-219.

    In the pipe frame x is radial along the tube and y is tangential. Both
    x and |y| increase with arc parameter. Bound the closest point on each
    interval, bisecting any ambiguity to 0.001 mm of arc. Treat touches and
    unresolved intervals as collisions. Only the three local branches can be
    close enough. The axial continuation lies beyond all pipes radially.
    """
    c, s = math.cos(delta), abs(math.sin(delta))

    def point(t):
        r = START + BEND*math.sin(t)
        return r*c, r*s, BEND-setback-BEND*math.cos(t) + 219

    def bound(lo, hi):
        # x exceeds the pipe's small-radius end (420) throughout.
        return math.hypot(max(0, lo[0]-2775),
                          max(0, math.hypot(lo[1], max(0, lo[2], -hi[2]))-10))

    intervals = [(0., math.pi/2)]
    while intervals:
        left, right = intervals.pop()
        if bound(point(left), point(right)) > a:
            continue
        mid = (left+right)/2
        p = point(mid)
        if bound(p, p) <= a or BEND*(right-left) < .001:
            return True
        intervals.extend(((left, mid), (mid, right)))
    return False


def _barrel_boards(phi, a):
    # Row 13 contains the u3000..3100 approach. Every point in this
    # flat grid lies inside R2547, so the minimum transverse distance is at
    # launch. The next row starts at u3325, already clear radially.
    x, y = N2*math.cos(phi), N2*math.sin(phi)
    for bank, r in enumerate((2365, 2410, 2455)):
        for col in range(10):
            tangent = 80*(col-4.5)
            if math.hypot(max(0, r-x, x-r-35), max(0, abs(y-tangent)-37.5)) <= a:
                yield f"bank{bank}_col{col}_row13"


def _pipes(lines, source, setback=300):
    hits = {}
    for line in lines:
        a, phi = line["radius_mm"], line["phi_rad"]
        branches = []
        for index in (-1, 0, 1):
            delta = abs(phi-index*math.pi/24)
            if source == "barrel":
                # The launch disk is inside the old u=5..3905 pipe span.
                hit = 2*N2*math.sin(delta/2) <= a+10
            else:
                hit = _end_pipe(delta, a, setback)
            if hit:
                branches.append(index)
        if branches:
            hits[line["name"]] = branches
    return hits


def _section(lines, source):
    a = max(line["radius_mm"] for line in lines)
    barrel = source == "barrel"
    boards = set()
    if barrel:
        for line in lines:
            boards.update(_barrel_boards(line["phi_rad"], line["radius_mm"]))
        # Three banks, ten columns, seven rows per end + split central row
        # + two end boards per bank. Retire one complete bank-row per end.
        initial, retired, demand = 7*30 + 15 + 6, 10, 3000000//32
        extras = dict(bare_N2_wall_margin_mm=2560-N2-10,
                      board_solid_volume_replaced_mm3=retired*(348*73*(1.6+.105+5)+8*20*20),
                      start_wall_margin_mm=2560-N2-a,
                      ring_radial_margin_mm=N2-a-2475,
                      next_row_radial_margin_mm=N2+BEND-math.sqrt(
                          (BEND+a)**2-225**2)-math.hypot(2490, 397.5))
    else:
        initial, retired, demand = 3*sum((1, 3, 5, 6, 8, 10)), 0, 650000//16
        extras = _rear(a, 300)
        extras.update(board_radial_margin_mm=START-math.hypot(2535, 397.5),
                      control_275=dict(**_rear(a, 275), windows=_windows(source, a, 275),
                                        pipes_hit=_pipes(lines, source, 275)))
    remaining = initial-retired
    return dict(route_count=len(lines), windows=_windows(source, a),
                max_radius_mm=a, boards_hit=len(boards), board_ids=sorted(boards),
                rings_hit=[], pipes_hit=_pipes(lines, source),
                boards_remaining_per_station=remaining, capacity_channels_per_station=512*remaining,
                required_channels_per_station=demand, capacity_ok=512*remaining >= demand,
                **extras)


def build(routes):
    """Screen one station per end. Local angles are relative to its centre."""
    groups = {source: [] for source in RADII}
    for line in routes:
        if (line["source"] not in groups or not 0 < line["radius_mm"] <= 50
                or not abs(line["phi_rad"]) <= math.pi/16):
            raise ValueError("Port screen requires local routes of diameter ≤100 mm")
        groups[line["source"]].append(line)
    if not all(groups.values()):
        raise ValueError("Both ECAL sources are required")
    return {source: _section(lines, source) for source, lines in groups.items()}
