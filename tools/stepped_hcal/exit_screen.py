"""HCAL Barrel service alternatives. Positive |z|–R sector face, lengths in mm."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"docs/validation/stepped-hcal"


def screen():
    base = json.loads((OUT.parent/"service-sector/results.json").read_text())["cases"]["E-600"]
    c = json.loads((ROOT/"tools/hcal_response/config.json").read_text())
    b = c["barrel"]
    h, end = base["H_mm"], base["HCAL_front_mm"]
    ri, ro = b["front_apothem_mm"], c["endcap"]["outer_apothem_mm"]
    w = base["window"]
    if (h, end, ri, ro, w["min_mm"], w["max_mm"], w["start_mm"]) != (5740, 6340, 3130, 5710, 40, 130, 85):
        raise ValueError("Review E/600 dimensions")
    bend, bus, radius, allowance, depth = 400, 3039.5, 50, 20, 120
    reserved = radius+allowance
    stress = w["slack_mm"]-base["motion_and_access_slack_mm"]
    turn = h+w["start_mm"]
    radial = turn+bend
    # Inserting a tangent between two parts of one quarter circle
    # translates the exit by the tangent vector. Keep the original R limit.
    slopes = []
    for angle in (45, 53):
        tangent = math.tan(math.radians(angle))
        slopes.append(dict(degrees_from_beam=angle, full_axial_run_mm=(ro-ri)/tangent,
                           to_handoff_axial_run_mm=bend+(5950-bus-bend)/tangent,
                           stressed_tangent_length_mm=(w["slack_mm"]-stress)/math.cos(math.radians(angle)),
                           fixed_turn_radial_gain_mm=(end-reserved-radial)*tangent,
                           stressed_radial_gain_mm=(w["slack_mm"]-stress)*tangent))
    pitch = c["steel_mm"]+12+c["installation_gap_mm"]
    row = 240+b["row_gap_mm"]
    inner = math.ceil((bus+bend-ri)/pitch)
    transition = ri+inner*pitch
    if (c["layers"], pitch, row, stress) != (60, 43, 260, 50):
        raise ValueError("Review layer, row and access assumptions")
    trials = []
    for extra in (0, 1, 2):
        face = h+extra*row
        # For R >= transition >= bus+bend the closest route is the
        # straight radial leg. At lower R retain the original corner test.
        lower = max(w["min_mm"], face+depth+reserved-bend-h)
        upper = end-reserved-bend-h
        trials.append(dict(extra_rows_per_end=extra, outer_half_z_mm=face, outer_gap_mm=end-face,
                           collector_end_mm=face+depth, min_turn_offset_mm=lower,
                           max_turn_offset_mm=upper, stressed_slack_mm=upper-lower-stress,
                           fixed_turn_outer_clearance_mm=radial-radius-face-depth))
    return dict(status="Analytic envelope study only", angles=slopes, trials=trials,
                first_extended_layer=inner, extended_layers=c["layers"]-inner, transition_mm=transition,
                bend_end_radius_mm=bus+bend, turn_mm=turn, radial_leg_mm=radial, h_mm=h,
                endcap_mm=end, bus_mm=bus, bore_mm=ri, outer_mm=ro, radius_mm=radius, bend_mm=bend,
                collector_mm=depth, inner_clearance_mm=w["collector_clear_mm"],
                endcap_clearance_mm=w["face_clear_mm"], access_test_mm=stress)


if __name__ == "__main__":
    (OUT/"exit.json").write_text(json.dumps(screen(), indent=2, allow_nan=False)+"\n")
