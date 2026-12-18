"""Independent analytic F1/F0 combined-calorimeter envelopes and ownership.

No native imports. This checks the frozen prototype contract, not new XML bytes.
"""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_REVISION = '24a6e0b15c5ae0bc3c536766c73390105e459973'


def check(world_half_xyz_mm=(13000., 13000., 20000.)):
    """Return both cases and failed adverse controls, with finite JSON values."""
    world = [float(v) for v in world_half_xyz_mm]
    if len(world) != 3 or any(not math.isfinite(v) or v <= 0 for v in world):
        raise ValueError('Three finite positive navigation half lengths required')
    c = json.loads((ROOT / 'tools/hcal_response/config.json').read_text())
    if (c['layers'], c['barrel']['front_apothem_mm'], c['barrel']['outer_apothem_mm'],
        c['endcap']['inner_apothem_mm'], c['endcap']['outer_apothem_mm']) != (60, 3130, 5720, 300, 5710):
        raise ValueError('Reviewed HCAL radii/layer contract changed')
    service = json.loads((ROOT / 'docs/validation/service-sector/results.json').read_text())['cases']['E-600']
    if (service['H_mm'], service['HCAL_front_mm'], service['width_mm']) != (5740, 6340, 600):
        raise ValueError('E600 contract changed')
    corner = c['barrel']['outer_apothem_mm'] / math.cos(math.pi / c['sectors'])
    core_end = 9053. + 18
    collar_end = 8993. + 18
    axial_bound = core_end + 3
    radial_bound = max(corner, 5950. + 3)
    containment = [world[0] - radial_bound, world[1] - radial_bound, world[2] - axial_bound]
    cases = {}
    for case in ('F0', 'F1'):
        collar = case == 'F1'
        envelopes = dict(
            ecal_barrel=dict(radial_mm=[1700., 2641.7], u_mm=[0., 4100.]),
            ecal_endcap=dict(radial_mm=[301., 2949.], u_mm=[4500., 5660.]),
            hcal_barrel=dict(apothem_mm=[3130., 5720.], corner_radius_mm=corner, u_mm=[0., 5740.]),
            hcal_endcap=dict(apothem_mm=[300., 5710.], u_mm=[6340., 8930.]),
            forward_core=dict(radial_mm=[50., 290.], u_mm=[4850., 6650.]),
            core_coolant=dict(neck_radial_mm=[281., 287.], radial_end_mm=5950.,
                             turn_start_u_mm=9053., radial_leg_u_mm=core_end, far_face_u_mm=core_end + 3))
        if collar:
            envelopes.update(collar=dict(radial_mm=[50., 450.], u_mm=[3950., 4390.]),
                collector=dict(radial_mm=[291., 447.], allocation_u_mm=[4390., 4440.],
                               physical_tube_u_mm=[4390., 4436.]),
                collar_coolant=dict(neck_radial_mm=[291., 297.], turn_start_u_mm=8993.,
                                   radial_leg_u_mm=collar_end, far_face_u_mm=collar_end + 3))
        signed = []
        for sign in (-1, 1):
            signed.append(dict(sign=sign, rotation=[[1, 0, 0], [0, sign, 0], [0, 0, sign]],
                determinant=1, core_z_mm=sorted(sign * u for u in [4850., 6650.]),
                collar_z_mm=None if not collar else sorted(sign * u for u in [3950., 4390.]),
                hcal_endcap_z_mm=sorted(sign * u for u in [6340., 8930.]),
                coolant_phi_deg=[sign * 11.25, sign * 191.25]))
        cases[case] = dict(envelopes=envelopes, signed_ends=signed,
            containment_status='PASS' if min(containment) > 0 else 'FAIL',
            collar_and_its_services_included=collar,
            inherited_core_identity='Identical in F0/F1; native source binding required')
    clear = dict(ecal_warm_gap=400., sampling_axial_separation=700.,
        barrel_ecal_to_hcal=3130. - 2641.7, endcap_ecal_to_hcal_barrel=3130. - 2949.,
        ecal_rear_to_hcal_barrel=5740. - 5660., ecal_rear_to_hcal_front=6340. - 5660.,
        hcal_radial_exit=600., collar_body_to_ecal_front=4500. - 4390.,
        collar_collector_to_ecal_front=4500. - 4440.,
        core_to_ecal=301. - 290., core_to_hcal=300. - 290.,
        collar_tube_to_ecal=301. - 297., collar_tube_to_hcal=300. - 297.,
        neck_reservation_to_ecal=301. - 298., neck_reservation_to_hcal=300. - 298.,
        core_collar_tube_separation=294. - 284. - 6.,
        collar_to_conditional_solenoid=3950. - 3850.,
        core_radial_leg_after_hcal_back=core_end - 8930.,
        core_tube_far_face_after_hcal_back=axial_bound - 8930.)
    adverse = [dict(id='old9000_world', clearance_mm=9000. - axial_bound, status='FAIL'),
        dict(id='pipe_plus25_shield', clearance_mm=50. - 27.8 - 25., status='FAIL'),
        dict(id='HCAL_bore296', clearance_mm=296. - 297., status='FAIL'),
        dict(id='collector_shift_plus65', clearance_mm=4500. - 4440. - 65., status='FAIL'),
        dict(id='historical_collar', positive_overlap_mm=4840. - 4500., status='FAIL')]
    ownership = dict(ecal_local_solids='Included once, unchanged in both cases',
        ecal_external_services='Omitted; no cuts through intact cryostat',
        hcal_local_branches='Included once; no duplication by service reservations',
        hcal_external_fixture='Omitted: series joins, bores, headers, trunk, supports/access',
        forward_core_and_cooling='Included identically in F0/F1',
        collar_and_cooling='Included only in F1', purge_electrical_receivers_mounts='Omitted',
        tracker_pipe_magnet_field_shielding_muon='Omitted',
        world_medium='Must be frozen and verified after all factories; standalone FCAL sets its mother material')
    paths = ['docs/decisions/ADR-012-e600-f1-calorimeters.md',
        'tools/hcal_response/e600_export.py', 'tools/hcal_response/config.json',
        'tools/forward_calorimeter/e600_native.py', 'tools/fcal_response/export.py',
        'prototypes/fcal_response/FCAL.cpp', 'docs/validation/service-sector/results.json']
    result = dict(schema_version=1, status='Analytic prototype interface screen; no native acceptance',
        source_revision=SOURCE_REVISION, proposed_navigation_world_half_xyz_mm=world,
        world_conservative_radial_bound_mm=radial_bound, world_axial_bound_mm=axial_bound,
        world_margin_xyz_mm=containment, receiving_allocation_u_mm=[8980., 9130.],
        receiving_allocation_world_axial_margin_mm=world[2] - 9130.,
        cases=cases, nominal_clearances_mm=clear, adverse_controls=adverse, ownership=ownership,
        source_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths},
        identifier_contract=dict(ecal=[10, 11], hcal=[13, 14], prototype_forward=15,
            historical_forward_system10_collision=True, native_mapping_check='Pending separate combined validation'),
        limitations=['Enclosing surfaces are conservative, not exact native overlap checks.',
            'No downstream pipe, shielding, frame, field or installed receiving capacity.',
            'Services omitted in both cases remain physical/response limitations.',
            'World-medium, constituent material and identifier binding require actual combined checks.'])
    if min(clear.values()) <= 0:
        raise ValueError('Frozen nominal spatial contract failed')
    json.dumps(result, allow_nan=False)
    return result
