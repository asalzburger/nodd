"""DES-039 E600 PROTOTYPE. Per-end collar ledgers, no production changes.

See docs/validation/e600-forward/collar.md for the proposed dimensions.
Use ray_sample with each option's sampling front, never the package front.
"""
from collections import Counter
import math

import model


def narrow():
    """Rebuild the narrow annulus, fibre population and readout from scratch."""
    c = model.collar_config(model.load_config())
    c["layouts"]["LAYOUT-002"].update(package_front_abs_z_mm=4350., original_back_abs_z_mm=4790.)
    c["module"].update(outer_radius_mm=281., sampling_outer_radius_mm=261.,
                       sampling_shell_inner_mm=269., rear_shell_inner_mm=279.,
                       rear_cover_outer_mm=271.)
    c["readout"].update(radial_edges_mm=[55., 125., 195., 261.],
                        cartridge_radius_rows_mm=[95., 128., 161., 194., 227., 260.])
    c["thermal"]["pipe_radius_mm"] = 275.
    return model.build(c)


def _collector(c):
    """Bound the two finite-radius opposing elbows inside one 50 mm collector."""
    a = model.load_config()["collar"]
    t = c["thermal"]
    tube = t["pipe_outer_diameter_mm"]/2
    start, end = t["pipe_radius_mm"], a["neck_pipe_center_radius_mm"]
    bend = a["radial_bend_radius_mm"]
    shift = abs(end-start)
    angle = math.acos(max(0., 1-shift/(2*bend)))
    straight = max(0., shift-2*bend)
    drift = 2*bend*math.sin(angle)
    thickness = a["collector_abs_z_mm"][1]-a["collector_abs_z_mm"][0]
    spare = (thickness-drift)/2-tube
    if spare <= 0 or end+tube >= a["neck_outer_radius_mm"]:
        raise ValueError("Coolant elbow or outlet outside collector allocation")
    return dict(centre_radii_mm=[start, end], bend_radius_mm=bend, turn_deg=math.degrees(angle),
                radial_straight_mm=straight, axial_drift_mm=drift, axial_face_margin_mm=spare,
                tube_r_mm=[min(start, end)-tube, max(start, end)+tube],
                path_in_collector_mm=thickness-drift+2*bend*angle+straight)


def _ledger(body):
    c = body["config"]
    m, r, t = c["module"], c["readout"], c["thermal"]
    inv, routes, thermal = model.inventory(body), model.routing(body), model.thermal(body)
    volumes = inv["volumes_mm3"]
    sample = sum(volumes[k] for k in ("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap"))
    if not math.isclose(sample, inv["sampling_envelope_volume_mm3"], rel_tol=1e-12):
        raise ValueError("Sampling volume does not close")
    # Bound every buffered fibre endpoint within its assigned physical pixel.
    pixels = Counter()
    margin = math.inf
    for f in body["fibres"]:
        ch = body["channels"][f["channel"]]
        x, y = model.fibre_endpoint(body, f)
        x, y = x-ch["x_mm"], y-ch["y_mm"]
        co, si = math.cos(ch["phi_rad"]), math.sin(ch["phi_rad"])
        p = f["pixel"]
        dx = x*co+y*si-(p%4-1.5)*r["pixel_pitch_mm"]
        dy = -x*si+y*co-(p//4-1.5)*r["pixel_pitch_mm"]
        margin = min(margin, r["pixel_side_mm"]/2-max(abs(dx), abs(dy))-c["fibres"]["buffer_outer_radius_mm"])
        pixels[(ch["channel"], p)] += 1
    if margin <= 0 or max(pixels.values()) > r["ferrule_grid_per_side"]**2:
        raise ValueError("Ferrule capacity or endpoint failure")
    corner = max(math.hypot(x, y) for ch in body["channels"] for x, y in ch["vertices_mm"])
    rows = r["cartridge_radius_rows_mm"]
    pipe, radius = t["pipe_radius_mm"], t["pipe_outer_diameter_mm"]/2
    limits = dict(pixel_edge_mm=margin, cartridge_shell_mm=m["rear_shell_inner_mm"]-corner,
                  row_gap_mm=min(b-a for a, b in zip(rows, rows[1:]))-r["cartridge_side_mm"],
                  pipe_to_cover_mm=pipe-radius-m["rear_cover_outer_mm"],
                  pipe_to_shell_mm=m["rear_shell_inner_mm"]-pipe-radius)
    if min(limits.values()) <= 0:
        raise ValueError("Insufficient local component clearance")
    return dict(outer_radius_mm=m["outer_radius_mm"], radial_edges_mm=r["radial_edges_mm"],
                cartridge_rows_mm=rows, clearances_mm=limits, peak_fibres_per_pixel=max(pixels.values()),
                inventory={k: v for k, v in inv.items() if k != "claim"},
                routing={k: v for k, v in routes.items() if k != "claim"},
                thermal={k: v for k, v in thermal.items() if k != "claim"},
                collector=_collector(c))


def summary():
    """F1/F3 share a full collar. Only F2 changes its local hardware."""
    return {"full": _ledger(model.build(model.collar_config(model.load_config()))),
            "narrow": _ledger(narrow())}
