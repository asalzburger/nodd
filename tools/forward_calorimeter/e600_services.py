"""E600 forward interface arithmetic; no native geometry or installed hardware.

See docs/validation/e600-forward/interfaces.md for proposed choices before code.
Uses the same local forward geometry module as the native scans.
"""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REVISION = 'a145c72383c5091dc8860cdd1d386523de29aaf6'


def _overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def _thermal(config):
    t = config['thermal']
    pixels = 16 * config['readout']['sectors'] * 6
    out = {}
    for label in ('nominal', 'stress'):
        heat = (pixels * (t[label + '_pixel_current_a'] * t['nominal_bias_v']
                         + t[label + '_fe_per_pixel_w'])
                + t[label + '_control_per_end_w']) / t['conversion_efficiency']
        out[label] = dict(heat_W_per_end=heat,
            ideal_water_kg_s_per_end=heat / (t['coolant_cp_j_per_kg_k'] * t['coolant_rise_k']))
    return out


def build(collar_summary=None):
    c = json.loads((ROOT / 'tools/forward_calorimeter/inputs.json').read_text())
    service = json.loads((ROOT / 'docs/validation/service-sector/results.json').read_text())
    if collar_summary is None:
        import e600_collar
        collar_summary = e600_collar.summary()
    if c['collar']['thermal']['pipe_radius_mm'] != 444 or c['thermal']['pipe_radius_mm'] != 284:
        raise ValueError('Changed source cooling takeoffs; re-review E600 routes')
    cases = {}
    definitions = [('F0', None, None, None),
                   ('F1', [3950., 4390.], 450., 444.),
                   ('F2', [4350., 4790.], 281., 275.),
                   ('F3', [4400., 4840.], 450., 444.)]
    for name, body, outer, takeoff in definitions:
        pocket = name == 'F3'
        ecal = ([dict(u_mm=[4500., 4910.], inner_radius_mm=470.),
                 dict(u_mm=[4910., 5660.], inner_radius_mm=301.)] if pocket else
                [dict(u_mm=[4500., 5660.], inner_radius_mm=301.)])
        route = None
        collector = None
        if body:
            collector = [body[1], body[1] + 50]
            if takeoff > 294:
                points = [[takeoff, collector[0] + 7], [takeoff - 18, collector[0] + 25],
                          [312., collector[0] + 25], [294., collector[0] + 43]]
                straight = takeoff - 294 - 36
                route = dict(kind='two18mm_quarter_elbows_plus_radial_straight',
                    centreline_ru_mm=points, radial_straight_mm=straight,
                    swept_r_mm=[291., takeoff + 3], swept_u_mm=[collector[0] + 4, collector[1] - 4],
                    historical435_route_connected=False, takeoff_mismatch_mm=takeoff - 435)
            else:
                shift = 294 - takeoff
                angle = math.acos(1 - shift / 36)
                advance = 36 * math.sin(angle)
                margin = (50 - advance - 6) / 2
                route = dict(kind='two18mm_radius_partial_arc_S', angle_deg=math.degrees(angle),
                    axial_centreline_advance_mm=advance, axial_face_margin_mm=margin,
                    full_quarter_turn_radial_straight_mm=shift - 36,
                    full_quarter_turn_status='FAIL negative radial straight',
                    centreline_endpoints_ru_mm=[[takeoff, collector[0] + margin + 3],
                                               [294., collector[1] - margin - 3]],
                    swept_r_mm=[takeoff - 3, 297.],
                    swept_u_mm=[collector[0] + margin, collector[1] - margin])
            route.update(OD_ID_mm=[6., 4.], neck_centre_radius_mm=294.,
                         neck_outer_envelope_mm=298., status='Proposed independent coolant sweeps; native fittings absent')
        body_clashes = []
        collector_clashes = []
        for zone in ecal:
            if body and outer > zone['inner_radius_mm'] and _overlap(body, zone['u_mm']):
                body_clashes.append(dict(zone=zone, axial_overlap_mm=_overlap(body, zone['u_mm'])))
            if route and route['swept_r_mm'][1] > zone['inner_radius_mm'] and _overlap(route['swept_u_mm'], zone['u_mm']):
                collector_clashes.append(dict(zone=zone, axial_overlap_mm=_overlap(route['swept_u_mm'], zone['u_mm'])))
        keys = []
        # Core sockets and collar exclusions are independent, unmaterialised.
        mount_specs = [('core', [290., 295.], [[4850., 4900.], [6600., 6650.]])]
        if body is not None:
            mount_specs.append(('collar', [outer, outer + 5],
                                [[body[0], body[0] + 50], [body[1] - 50, body[1]]]))
        for component, radial, intervals in mount_specs:
            for phi in (0, 90, 180, 270):
                for interval in intervals:
                    corner = math.hypot(radial[1], 5)
                    keys.append(dict(component=component, phi_deg=phi, radial_mm=radial,
                        tangential_width_mm=10., u_mm=interval, outer_corner_mm=corner,
                        status='Unmaterialised mounting exclusion; no load capacity'))
        lines = []
        for component, radius in [('core', 284.)] + ([] if body is None else [('collar', 294.)]):
            for role, phi, size in [('coolant_supply', 11.25, 6.), ('coolant_return', 191.25, 6.),
                                    ('purge', 101.25, 4.), ('electrical_square', 56.25, 6.)]:
                lines.append(dict(component=component, role=role, radius_mm=radius,
                    phi_deg=phi, size_mm=size, material_status='Service envelope only'))
        first = 4850. if body is None else body[0]
        angular_gaps = []
        for key in keys:
            for line in lines:
                delta = abs((key['phi_deg'] - line['phi_deg'] + 180) % 360 - 180)
                key_half = math.degrees(math.atan2(5, key['radial_mm'][0]))
                bound = line['size_mm'] / (math.sqrt(2) if line['role'] == 'electrical_square' else 2)
                line_half = math.degrees(math.asin(bound / line['radius_mm']))
                angular_gaps.append(delta - key_half - line_half)
        if min(angular_gaps) <= 0:
            raise ValueError('Proposed mount/service azimuths intersect')
        cases[name] = dict(body_u_mm=body, body_outer_radius_mm=outer, collector_u_mm=collector,
            collar_takeoff_radius_mm=takeoff, collector_route=route, ecal_zones=ecal,
            normal_ecal_body_overlap_mm=0. if body is None or outer <= 301 else _overlap(body, [4500., 5660.]),
            body_clashes=body_clashes, collector_clashes=collector_clashes,
            selected_envelope_screen='PASS' if not body_clashes and not collector_clashes else 'FAIL',
            tracker_sensitive_axial_clearance_mm=first - 3128.1,
            solenoid_allocation_axial_clearance_mm=first - 3850.,
            body_to_ecal_front_mm=None if body is None else 4500. - body[1],
            collector_to_ecal_front_mm=None if collector is None else 4500. - collector[1],
            core_front_minus_collector_back_mm=None if collector is None else 4850. - collector[1],
            mount_exclusions=keys, distinct_service_lines=lines,
            minimum_mount_service_angular_gap_deg=min(angular_gaps),
            forward_status='Missing collar control' if name == 'F0' else 'Conditional geometry only; coverage/optical/engineering gate open')
        cases[name]['signed_ends'] = [dict(side=side,
            placement_rotation=[[1, 0, 0], [0, side, 0], [0, 0, side]],
            determinant=1,
            body_global_z_mm=None if body is None else sorted(side * u for u in body),
            collector_global_z_mm=None if collector is None else sorted(side * u for u in collector),
            core_global_z_mm=sorted(side * u for u in [4850., 6650.]),
            service_phi_deg=[side * line['phi_deg'] for line in lines],
            receiving_global_z_mm=sorted(side * u for u in [8980., 9130.]))
            for side in (-1, 1)]
    sources = ['tools/forward_calorimeter/inputs.json', 'tools/forward_calorimeter/model.py',
               'docs/validation/service-sector/results.json',
               'docs/layouts/tracker-baseline-des043.json', 'docs/layouts/LAYOUT-002-restored.json',
               'docs/validation/DES-039/geometry.json', 'tools/forward_calorimeter/e600_collar.py']
    result = dict(schema_version=1, status='DRAFT / isolated E600 interface screen', source_revision=REVISION,
        source_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
        frame='Both ends: global z=side*u, side=+-1, u=abs(z), R cylindrical; dimensions mm',
        signed_ends=[-1, 1], cases=cases,
        E600=dict(HCAL_front_back_u_mm=[6340., 8930.], rear_handoff_u_mm=[8980., 9130.],
            receiving_radius_mm=5950., sector_evidence=service['cases']['E-600']),
        machine=dict(configured_pipe_outer_radius_mm=27.8, configured_pipe_end_u_mm=4000.,
            hypothetical_continuation_u_mm=[4000., 9130.], aperture_mm=50.,
            shield_support_sensitivity=[dict(additional_radial_mm=v, outer_radius_mm=27.8 + v,
                clearance_mm=50 - 27.8 - v, status='PASS envelope only' if 27.8 + v <= 50 else 'FAIL aperture')
                for v in (0., 10., 20., 25.)],
            shielding_material=None, beam_heat_W=None, downstream_machine_approval=None),
        rear_allocations=[dict(owner='collar_coolant', u_mm=[8990., 9032.], phi_deg=[11.25, 191.25]),
                          dict(owner='core_coolant', u_mm=[9050., 9092.], phi_deg=[11.25, 191.25]),
                          dict(owner='collar_purge_and_electrical', u_mm=[9100., 9108.], phi_deg=[101.25, 56.25]),
                          dict(owner='core_purge_and_electrical', u_mm=[9112., 9120.], phi_deg=[101.25, 56.25])],
        clearances_mm=dict(core_to_ecal=11., core_to_hcal=10., neck_to_ecal=3., neck_to_hcal=2.,
            neck_tube_to_core=1., distinct_same_phi_coolant_tubes=4.,
            collar_electrical_to_neck=298 - math.hypot(297, 3),
            core_mount_to_hcal=300 - math.hypot(295, 5),
            rear_band_separations=[18., 8., 4.], last_band_to_plane_end=10.),
        partial_loads=dict(core_mass_kg=4840.20024681, full_collar_mass_kg=1105.16708096,
            core_gravity_kN=4840.20024681 * 9.81 / 1000,
            full_collar_gravity_kN=1105.16708096 * 9.81 / 1000,
            narrow_collar_mass_kg=collar_summary['narrow']['inventory']['partial_mass_per_end_kg'],
            narrow_collar_gravity_kN=collar_summary['narrow']['inventory']['partial_mass_per_end_kg'] * 9.81 / 1000,
            provenance='Retained DES039 core/full inventory; rebuilt E600 narrow inventory; no mount rating or full installed mass'),
        thermal_per_component_per_end=_thermal(c),
        narrow_collar_thermal=collar_summary['narrow']['thermal'],
        thermal_reference_scope='Core/full-collar96tower reference; narrow collar thermal ledger rebuilt separately',
        unknowns=['No downstream machine pipe/shielding or beam-heat design.',
            'Mount keys are exclusions; capacities, common frame, reinforcement and motions unknown.',
            'F2 has a rebuilt local inventory but unqualified electronics/optics/collector; F3 needs pressure/vacuum pocket design.',
            'Corrected cooling paths are geometric sweeps, no native tees, seals or hydraulic rating.',
            'Sector evidence does not qualify combined forward services or optical/shower coverage.'])
    json.dumps(result, allow_nan=False)
    return result
