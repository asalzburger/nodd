"""Sector-face half-lengths and analytic bounds, in mm."""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/"build/paired/F1"
OUT = ROOT/"docs/validation/hcal-gradual"
WORK = ROOT/"build/gradual-study"
CASES = ("retain", "gradual")
SHORT = [2662]+list(range(2690,3120,43))
LONG = list(range(3130,5710,43))
JOIN = 3100+2*math.sqrt(400**2-153.75**2)
SPLICE = 2947-330*153.75/400


def read(path):
    return json.loads(path.read_text())


SELECTION = read(ROOT/"detector/config/combined-calorimeter-baseline.json")


def selected_cases(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--both", action="store_true", help="also reproduce the rejected comparison")
    args = parser.parse_args(argv)
    return CASES if args.both else (SELECTION["case"],)


def bound(r):
    # Min u of the protected tube at radius r, less the collector.
    # The lower and upper offset arcs meet at the same normal.
    if 2662 <= r <= SPLICE:
        return 3100+math.sqrt(330**2-(2947-r)**2)-120
    if SPLICE < r <= 3109.5:
        return JOIN-math.sqrt(470**2-(r-2639.5)**2)-120
    if 3130 <= r <= 5720:
        return 5790+math.sqrt(330**2-max(0,3439.5-r)**2)-120
    raise ValueError(r)


def profile(case):
    if case not in CASES:
        raise ValueError(case)
    short = [10*math.floor(bound(r)/10) for r in SHORT]
    if case == "retain":
        # Reach the first layer accepting a complete new row pair at k=5.
        long = [5740,5790,5840,5890,5940,5960,5970,5980]+[6000]*52
    else:
        long = [short[-1]+260*k for k in range(1,10)]+[5960,5980]+[6000]*49
    faces = short+long
    if faces != sorted(faces) or any(h>bound(r) for r,h in zip(SHORT+LONG,faces,strict=True)):
        raise ValueError("Profile violates bend limit")
    return {16:short,13:long}


def route_model():
    # The forward scanner and HCAL exporters each import a local model.py.
    import sys
    sys.path.insert(0,str(ROOT/"tools/hcal_response"))
    sys.modules.pop("model",None)
    import sector_model
    return sector_model


def samples():
    """Independent distance check to both complete routes, swept exit positions."""
    service = route_model()
    if (service.BUS,service.BEND,service.CLEAR) != (3039.5,400,20):
        raise ValueError("Service model changed")
    # For increasing H with R, clearance is least at the earliest exit.
    # Each layer occupies u<=H+120, R>=front. Its lower front bounds
    # the distance from below even at azimuths away from its normal.
    for source in ("barrel","endcap"):
        path = service.path(source,5660,5790)
        for p in path:
            n = math.ceil(p["length_mm"]/.1)
            for i in range(n+1):
                u,r,_ = service.point(p,i/n)
                yield u,r


def screen(case):
    import numpy as np
    prof = profile(case)
    x,y = np.asarray(list(samples())).T
    rows=[]
    for system,fronts in [(16,SHORT),(13,LONG)]:
        for j,(r,h) in enumerate(zip(fronts,prof[system],strict=True)):
            # Conservative outward extension of the band (covers vertices).
            skin = np.hypot(np.maximum(x-h-120,0),np.maximum(r-y,0)).min()-50
            if skin<20-1e-8:
                raise ValueError((j,r,h,skin))
            rows.append(dict(system=system,layer=j,r_mm=r,h_mm=h,
                             max_h_mm=bound(r),sampled_skin_mm=float(skin)))
    return rows
