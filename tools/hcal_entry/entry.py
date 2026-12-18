"""Unselected 3660 mm service entry and longer HCAL Barrel. Lengths in mm."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools/hcal_gradual"))
from profile_hcal import SHORT, JOIN, read, profile, bound

BASE = ROOT/"build/compact-z/stagger/F1"
OUT = ROOT/"docs/validation/hcal-entry"
WORK = ROOT/"build/entry/F1"
BEND = 3660
SHIFT = BEND-3100
REFERENCE = "6a2cc67a11e26253ee2dd287b1dbb0300320ca62"


def lengths():
    before = profile("retain")[16]
    result = [h+SHIFT for h in before]
    if any(h>bound(r)+SHIFT for r,h in zip(SHORT,result,strict=True)):
        raise ValueError("Bend clearance")
    return result
