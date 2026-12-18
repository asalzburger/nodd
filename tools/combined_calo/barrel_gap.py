"""Project the existing E/600 sector study onto the combined R–Z view.

Run separately because the HCAL and forward studies each import a different
top-level model.py. No detector construction or material assignment here.
"""
import json
import sys

from interfaces import ROOT, check

sys.path.insert(0, str(ROOT/"tools/hcal_response"))
from sector_model import BUS, CONFIG, case, point, rounded


def overlay():
    envelopes = check()["cases"]["F1"]["envelopes"]
    barrel = envelopes["ecal_barrel"]
    endcap = envelopes["ecal_endcap"]
    hcal = envelopes["hcal_barrel"]
    face = hcal["apothem_mm"][0]
    height = CONFIG["ordinary_lane_mm"][1]
    lo, hi = BUS-height/2, BUS+height/2
    record, paths = case("E", 600, 120)
    study = json.loads((ROOT/"docs/validation/service-sector/results.json").read_text())
    if rounded(record) != study["cases"]["E-600"]:
        raise ValueError("E/600 sector study changed")
    if (record["H_mm"], record["HCAL_front_mm"], record["rear_mm"]) != (
            hcal["u_mm"][1], envelopes["hcal_endcap"]["u_mm"][0], endcap["u_mm"][1]):
        raise ValueError("Mismatched axial interfaces")
    neck = CONFIG["side_neck_band_abs_z_mm"]
    join = paths["barrel"][3]["start"][0]
    turn = record["H_mm"] + record["window"]["start_mm"]
    if not neck[0] <= paths["barrel"][0]["start"][0] < join <= neck[1] <= barrel["u_mm"][1]:
        raise ValueError("Barrel bend outside the pre-end band")
    if (BUS != CONFIG["external_route_radius_mm"] or height != CONFIG["utility_lane_mm"][1]
            or CONFIG["station_sectors_per_end"] != 16):
        raise ValueError("Review sector labels")
    return dict(barrel_mm=barrel["radial_mm"][1], endcap_mm=endcap["radial_mm"][1],
                face_mm=face, neck_mm=neck, lane_mm=[lo, hi], bus_u_mm=[join, turn],
                routes={source: [point(piece, i/40)[:2] for piece in pieces for i in range(41)]
                        for source, pieces in paths.items()})


if __name__ == "__main__":
    print(json.dumps(overlay(), allow_nan=False))
