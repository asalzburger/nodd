"""Paired HCAL interface screen, all dimensions in mm. No native dependencies."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT/"build/stepped/F1"
WORK = ROOT/"build/paired/F1"
OUT = ROOT/"docs/validation/hcal-interface"
COS = math.cos(math.pi/16)
PLATE_U = [6340-43*k for k in (4, 3, 2, 1)]
CENTRE = 3039.5+400
INNER, OUTER = 400-50-20, 400+50+20


def endcap_limit(u, turn):
    """Maximum apothem inside the low-R part of the outside turn envelope."""
    dx = u-turn
    if not 0 < dx < OUTER:
        raise ValueError("Face outside the curved part of the envelope")
    return (CENTRE-math.sqrt(OUTER**2-dx**2))*COS


def clearances(turn, split, half, radii):
    """Skin distances to the OD100 route, before the 20 mm allowance."""
    inner = 350-math.hypot(CENTRE-3130, max(0, 5860-turn))
    outer = 350-math.hypot(max(0, CENTRE-split), max(0, half+120-turn))
    return dict(inner_barrel=inner, outer_barrel=outer, full_endcap=6340-turn-450,
                plates=[math.hypot(u-turn, CENTRE-a/COS)-450
                        for u, a in zip(PLATE_U, radii, strict=True)])


def candidate(first, rows, latest=5870):
    if not 0 <= first < 60 or rows not in (0, 1, 2):
        raise ValueError("Invalid barrel partition")
    split = 3130+first*43
    half = 5740+rows*260
    # Clamp radial distance to zero for all points above the bend centre.
    earliest = max(5780., half+120-math.sqrt(INNER**2-max(0, CENTRE-split)**2))
    return dict(first=first, split_mm=split, rows=rows, half_mm=half,
                earliest_mm=earliest, latest_mm=latest, residual_mm=latest-earliest-50)


def solve(tight=False):
    base = json.loads((OUT.parent/"stepped-hcal/exit.json").read_text())
    if [base[k] for k in ("h_mm","endcap_mm","bus_mm","bend_mm","radius_mm",
                           "collector_mm","access_test_mm","turn_mm")] != [5740,6340,3039.5,400,50,120,50,5825]:
        raise ValueError("Parent service screen changed")
    options = [candidate(k, n) for n in (1, 2) for k in range(60)]
    feasible = [p for p in options if p["residual_mm"] >= 0]
    # At each barrel split the largest monotone terraces compatible with the
    # full remaining turn range are obtained analytically at its upper end.
    best = max(feasible, key=lambda p: (p["rows"],p["residual_mm"],-p["first"]))
    if tight:
        # Alternative priority: maximum barrel coverage and only the required
        # access window. Recover any rounding margin from the actual corners.
        best = min(feasible, key=lambda p: p["first"])
        latest = best["earliest_mm"]+50
        caps = [10*math.floor(endcap_limit(u,latest)/10) for u in PLATE_U]
        latest = min(5870, *(u-math.sqrt(OUTER**2-(CENTRE-a/COS)**2)
                              for u,a in zip(PLATE_U,caps,strict=True)))
        best = candidate(best["first"],best["rows"],latest)
    lo, hi = best["earliest_mm"], best["latest_mm"]
    limits = [endcap_limit(u, hi) for u in PLATE_U]
    radii = [10*math.floor(r/10+1.e-10) for r in limits]
    nominal = base["turn_mm"]
    if not lo <= nominal <= hi or sorted(radii) != radii:
        raise ValueError("Wrong turn or terrace ordering")
    checks = {}
    for turn in (lo, nominal, hi):
        distances = clearances(turn, best["split_mm"], best["half_mm"], radii)
        if min(distances["inner_barrel"], distances["outer_barrel"],
               distances["full_endcap"], *distances["plates"]) < 20-1e-9:
            raise ValueError(distances)
        checks[f"{turn:.6f}".rstrip("0").rstrip(".")] = distances
    return dict(selected=best, plates_u_mm=PLATE_U, apothems_mm=radii,
                continuous_limit_mm=limits, turn_mm=nominal, skin_mm=checks,
                exactly_50_apothems_mm=[10*math.floor(endcap_limit(u, lo+50)/10) for u in PLATE_U],
                full_advance_residual_mm=PLATE_U[-1]-OUTER-lo-50,
                barrel_options=len(options), feasible=len(feasible),
                controls=[candidate(0,0),candidate(4,1),candidate(5,1),
                          candidate(7,1),candidate(8,1),candidate(8,2)])


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
