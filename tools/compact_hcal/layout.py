"""Compact-z study. All lengths in mm."""
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"docs/validation/compact-hcal"
BASE = ROOT/"build/gradual-study/retain/F1"
STUDY = ROOT/"build/compact-z"
JOINTS = os.environ.get("NODD_HCAL_JOINTS", "stagger")
if JOINTS not in ("aligned", "stagger"):
    raise ValueError(JOINTS)
WORK = (STUDY if JOINTS=="aligned" else STUDY/"stagger")/"F1"
REVISION = "fb6f1be60f59cf6ced66a00810ce5448c43adbfc"
ROOT_LAMBDA = 171.928151
G4_LAMBDA = 170.194699


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")


def profile():
    old = read(ROOT/"docs/validation/hcal-interface/results.json")["selected"]["source"]["profile"]
    turns = old["selected"]
    lo, hi = turns["earliest_mm"], turns["latest_mm"]
    u0 = old["plates_u_mm"][0] - 8*43
    shift = min(u0-5660-140, hi-lo-50, hi-old["turn_mm"])
    n = math.ceil(8*max(ROOT_LAMBDA,G4_LAMBDA)/30)
    if n != 46 or shift != 24:
        raise ValueError("Revisit hardware and addressing")
    full = 6340-shift
    us = [full-43*i for i in range(12,0,-1)]
    radii = [2800]*8+old["apothems_mm"]
    latest = hi-shift
    # Signed jacket margin to each outer corner on the outside of the bend.
    # Before the turn the nearest protected boundary is the axial bus.
    gaps = [math.hypot(max(0,u-latest),3439.5-a/math.cos(math.pi/16))-450
            for u,a in zip(us,radii,strict=True)]
    if min(gaps+[full-latest-450]) < 20-1e-8 or latest-lo < 50:
        raise ValueError("Service sweep")
    rear = full+n*43+10
    cut = 8930-rear
    return dict(full_layers=n, shift_mm=shift, plates_u_mm=us, apothems_mm=radii,
                layers=list(range(46,54))+list(range(60,64)), full_front_mm=full,
                rear_mm=rear, cut_mm=cut, turn_mm=[lo,old["turn_mm"],latest],
                jacket_clearance_mm=gaps, rear_gap_mm=us[0]-5660,
                coolant_turns_mm=[8993-cut,9053-cut], coolant_far_mm=9074-cut,
                receiving_band_mm=[8980-cut,9130-cut],
                depth={str(k):[30*k/l for l in (ROOT_LAMBDA,G4_LAMBDA)]
                       for k in (45,46,58,60,64)})
