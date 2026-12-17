"""Isolated last-row HCAL connection fixture; no native/installed service claim.

Design choices and physical limits: docs/validation/service-sector/hcal.md.
Coordinates are [tangential x, radial apothem r, outward abs(z) u], in mm.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import model
from edge_units import column_count

SOURCE_REVISION = 'c938c9a2625ad4adee386809ff17a74e418e9537'
DEPTH_MM = 120.0
HEADER_OD_MM, HEADER_ID_MM = 12.0, 10.0
TRUNK_OD_MM, TRUNK_ID_MM = 90.0, 80.0
FLANGE_HOLE_MM = 6.0


def _heat(config, boards, tiles):
    e, s = config['electronics'], config['services']
    lv = (boards * e['powered_channels'] * e['W_per_powered_channel']
          + boards * e['support_W_per_module'] + e['shared_interface_W']) / s['converter_efficiency']
    return [lv + tiles * s['bias_V'] * current for current in
            [s['nominal_current_A_per_device']] + s['stress_current_A_per_device']]


def _edge(width, config):
    """Exact source PCB-centre algebra, without rebuilding all physical templates."""
    n, pitch = column_count(width)
    columns = [n] if n <= 6 else [6, n - 6]
    cursor = -width / 2 + 1
    axes = []
    for nc in columns:
        axes.append(cursor + (nc * pitch + 4) / 2)
        cursor += nc * pitch + 6
    if not math.isclose(cursor - 2, width / 2 - 1, abs_tol=1e-8):
        raise ValueError('Source edge width closure')
    return dict(axes=axes, boards=len(columns), tiles=6 * n,
                heat_W=_heat(config, len(columns), 6 * n))


def _flow(heat, diameter_mm, config):
    s = config['services']
    mass = heat / (s['water_cp_J_kg_K'] * s['water_rise_K'])
    area = math.pi * (diameter_mm / 1000) ** 2 / 4
    return dict(heat_W=heat, ideal_water_kg_s=mass,
                velocity_m_s=mass / (1000 * area))


def _segment_box_clearance(route, box):
    """Conservative capsule-to-box clearance for the axis-aligned fixture."""
    a, b = route['points_xru_mm']
    distance2 = 0.0
    for low, high, x, y in zip((v[0] for v in box['bounds_xru_mm']),
                               (v[1] for v in box['bounds_xru_mm']), a, b):
        lo, hi = min(x, y), max(x, y)
        separation = max(0.0, low - hi, lo - high)
        distance2 += separation ** 2
    return math.sqrt(distance2) - route['outer_diameter_mm'] / 2


def build(half):
    """Return both ends, all60 layers, reservations and adverse series hydraulics.

    Supply is at the negative end and return at the positive end. Header/trunk
    intersections are intentional graph junctions, not overlap-free native tees.
    """
    half = float(half)
    if not math.isfinite(half) or half <= 0:
        raise ValueError('Finite positive HCAL half length required')
    c = json.loads(model.CONFIG.read_text())
    c['barrel']['half_z_mm'] = half
    c['endcap']['front_abs_z_mm'] = half + 500
    c['endcap']['back_abs_z_mm'] = half + 500 + 2590
    model.validate_config(c)
    layers = model.barrel_layout(c)
    common, _ = model.common()
    unit_config = common['config']
    common_axes = sorted({p['centre_mm'][0] for p in common['services']['cooling_handoffs']})
    if common_axes != [-93, 93]:
        raise ValueError('Common cooling axes changed')
    if any(p['centre_mm'][2] != 8.5 or abs(p['centre_mm'][1]) != 120
           or p['outer_radius_mm'] != 1 for p in common['services']['cooling_handoffs']):
        raise ValueError('Common cooling handoff contract changed')
    common_heat = [p['total_heat_W'] for p in common['budgets']['power_scenarios']]
    tan = math.tan(math.pi / c['sectors'])
    geometry = dict(boxes=[], routes=[], flange=dict(
        radial_apothem_mm=[3130, 5720], abs_u_mm=[half - 20, half],
        sector_half_angle_deg=11.25, original_material='Aluminium',
        bore_diameter_mm=FLANGE_HOLE_MM,
        status='Proposed cutouts in the retained20mm flange; reinforcement unqualified'))
    result_layers, ports, branches = [], [], []
    row_heat = [0.0] * 3
    counts = dict(common_cassettes_last_row=0, edge_cassettes_last_row=0,
                  cooling_branches=0, boards_last_row=0, tiles_last_row=0,
                  direct_trunk_feeds_per_end=0)
    minimum_axis_pitch = math.inf
    minimum_bore_face_clearance = math.inf
    minimum_header_face_clearance = math.inf
    min_last_to_flange = math.inf
    for layer in layers:
        index = layer['layer']
        radius = layer['carrier_front_mm'] + 8.5
        units = []
        for number, x in enumerate(layer['columns_mm']):
            units.append(dict(id=f'L{index}-common{number}', kind='common',
                              x=x + layer['tangent_phase_mm'], axes=common_axes,
                              boards=2, tiles=72, heat_W=common_heat))
        for edge in layer['edges']:
            unit = _edge(edge['width_mm'], unit_config)
            units.append(dict(unit, id=f'L{index}-edge{edge["side"]}',
                              kind='edge', x=edge['center_x_mm'],
                              width_mm=edge['width_mm']))
        axes = sorted(unit['x'] + x for unit in units for x in unit['axes'])
        minimum_axis_pitch = min(minimum_axis_pitch,
                                 min(b - a for a, b in zip(axes, axes[1:])))
        minimum_bore_face_clearance = min(minimum_bore_face_clearance,
            min((radius - FLANGE_HOLE_MM / 2) * tan - abs(x) - FLANGE_HOLE_MM / 2
                for x in axes))
        header_x = [axes[0] - 10, axes[-1] + 10]
        minimum_header_face_clearance = min(minimum_header_face_clearance,
            (radius - HEADER_OD_MM / 2) * tan - max(abs(x) for x in header_x))
        heat = [sum(unit['heat_W'][i] for unit in units) for i in range(3)]
        row_heat = [a + b for a, b in zip(row_heat, heat)]
        nrows = len(layer['rows_mm'])
        counts['common_cassettes_last_row'] += sum(u['kind'] == 'common' for u in units)
        counts['edge_cassettes_last_row'] += 2
        counts['boards_last_row'] += len(axes)
        counts['tiles_last_row'] += sum(u['tiles'] for u in units)
        counts['cooling_branches'] += len(axes)
        result_layers.append(dict(layer=index, radial_axis_mm=radius,
            rows=nrows, row_centres_mm=layer['rows_mm'],
            axial_phase_mm=layer['axial_phase_mm'], cassette_axes=units,
            last_row_heat_W=heat, collector_x_mm=header_x))
        for unit in units:
            for branch_index, xlocal in enumerate(unit['axes']):
                x = unit['x'] + xlocal
                bid = f'{unit["id"]}-b{branch_index}'
                direct = abs(x) < TRUNK_OD_MM / 2
                counts['direct_trunk_feeds_per_end'] += int(direct)
                per_branch_heat = [value * nrows / unit['boards'] for value in unit['heat_W']]
                flow = [_flow(q, 1.6, unit_config) for q in per_branch_heat]
                # Direct branches stop at the trunk surface on both ends.
                endpoint = half + 65 - (math.sqrt((TRUNK_OD_MM / 2) ** 2 - x ** 2)
                                             if direct else 0)
                length_m = 2 * endpoint / 1000
                for value in flow:
                    dynamic = (length_m / .0016) * 1000 * value['velocity_m_s'] ** 2 / 2
                    value.update(length_m=length_m, L_over_D_dynamic_Pa=dynamic,
                                 hypothetical_Darcy_002_005_bar=[.02 * dynamic / 1e5,
                                                                .05 * dynamic / 1e5])
                branches.append(dict(id=bid, layer=index, x_mm=x, radius_mm=radius,
                    series_rows=nrows, interior_row_join_count=nrows - 1,
                    interior_join_length_mm=20, source_tube_OD_ID_mm=[2, 1.6],
                    operating_scenarios=flow))
                for end in (-1, 1):
                    row = layer['rows_mm'][0 if end < 0 else -1]
                    global_z = row + layer['axial_phase_mm'] + end * 120
                    u = end * global_z
                    min_last_to_flange = min(min_last_to_flange, half - 20 - u)
                    pid = f'{bid}-end{end}'
                    point = [x, radius, u]
                    ports.append(dict(id=pid, branch=bid, layer=index, end=end,
                        role='supply_inlet' if end < 0 else 'return_outlet',
                        source_local_xyz_mm=[xlocal, end * 120, 8.5],
                        source_cassette_global_z_mm=row + layer['axial_phase_mm'],
                        point_xru_mm=point, outward_direction_xru=[0, 0, 1],
                        flange_bore_centre_xru_mm=[x, radius, half - 10]))
                    target = (f'radial-trunk-end{end}' if direct
                              else f'L{index}-header-end{end}')
                    geometry['routes'].append(dict(id=pid, role='branch_continuation',
                        end=end, source_port=pid, target_port=target,
                        direct_compound_manifold_feed=direct,
                        points_xru_mm=[point, [x, radius, endpoint]],
                        outer_diameter_mm=2, inner_diameter_mm=1.6,
                        material_status='New continuation; no installed material/mass claim'))
        for end in (-1, 1):
            geometry['routes'].append(dict(id=f'L{index}-header-end{end}',
                role='layer_header', end=end,
                points_xru_mm=[[header_x[0], radius, half + 65],
                               [header_x[1], radius, half + 65]],
                outer_diameter_mm=HEADER_OD_MM, inner_diameter_mm=HEADER_ID_MM,
                target_port=f'radial-trunk-end{end}',
                material_status='Geometric reservation; wall material/rating/tee unselected'))
            # Put connector/access and support feet between real branch axes.
            right = (axes[-2] + axes[-1]) / 2
            left = (axes[0] + axes[1]) / 2
            boxes = [('connector', [[right - 20, right + 20], [radius - 10, radius + 10],
                                    [half + 5, half + 25]]),
                     ('access', [[right - 40, right + 40], [radius - 18, radius + 18],
                                 [half + 80, half + 115]]),
                     ('support', [[left - 10, left + 10], [radius - 8, radius + 8],
                                  [half + 110, half + 120]])]
            for role, bounds in boxes:
                geometry['boxes'].append(dict(id=f'L{index}-{role}-end{end}', end=end,
                    role=role, bounds_xru_mm=bounds,
                    material_status='Empty reservation; no invented installed material'))
    for end in (-1, 1):
        geometry['routes'].append(dict(id=f'radial-trunk-end{end}', end=end,
            role='radial_trunk', points_xru_mm=[[0, 3130, half + 65], [0, 5950, half + 65]],
            outer_diameter_mm=TRUNK_OD_MM, inner_diameter_mm=TRUNK_ID_MM,
            material_status='Representative reservation; pipe material/rating unselected'))
    rows = len(layers[0]['rows_mm'])
    sector_heat = [q * rows for q in row_heat]
    sector_flow = [_flow(q, TRUNK_ID_MM, unit_config) for q in sector_heat]
    header_flow = [[_flow(q * rows, HEADER_ID_MM, unit_config) for q in layer['last_row_heat_W']]
                   for layer in result_layers]
    if len(ports) != 2 * counts['cooling_branches'] or len({p['id'] for p in ports}) != len(ports):
        raise ValueError('Port count/identity failure')
    if minimum_axis_pitch <= FLANGE_HOLE_MM or minimum_bore_face_clearance <= 0:
        raise ValueError('Proposed flange holes fail spacing/sector face')
    if minimum_header_face_clearance <= 0 or min_last_to_flange < -1e-8:
        raise ValueError('Header/last-row geometric screen failed')
    minimum_box_pipe_clearance = math.inf
    box_pipe_conflicts = []
    box_box_conflicts = []
    for i, box in enumerate(geometry['boxes']):
        for route in geometry['routes']:
            if route['end'] != box['end']:
                continue
            gap = _segment_box_clearance(route, box)
            minimum_box_pipe_clearance = min(minimum_box_pipe_clearance, gap)
            if gap < -1e-8:
                box_pipe_conflicts.append([box['id'], route['id'], gap])
        for other in geometry['boxes'][i + 1:]:
            if box['end'] != other['end']:
                continue
            if all(min(a[1], b[1]) - max(a[0], b[0]) > 1e-8
                   for a, b in zip(box['bounds_xru_mm'], other['bounds_xru_mm'])):
                box_box_conflicts.append([box['id'], other['id']])
    if box_pipe_conflicts or box_box_conflicts:
        raise ValueError('Reservation clashes: ' + str((box_pipe_conflicts[:3], box_box_conflicts[:3])))
    source_paths = ['tools/hcal_response/model.py', 'tools/hcal_response/edge_units.py',
                    'tools/hcal_response/config.json', 'tools/hcal_readout/readout.py',
                    'tools/hcal_readout/config.json', 'docs/validation/DES-036/budgets.json',
                    'tools/pixel_barrel_dd4hep/materials.py', 'detector/config/elements.json']
    source_sha = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in source_paths}
    result = dict(schema_version=1, status='DRAFT / isolated reservation PROTOTYPE',
        source_revision=SOURCE_REVISION, source_sha256=source_sha, half_z_mm=half,
        depth_mm=DEPTH_MM, pipe_depth_mm=110.0,
        frame=dict(coordinates=['tangential_x', 'radial_apothem_r', 'outward_abs_z_u'], units='mm',
                   ends='negative supply; positive return; geometry shown in each outward frame'),
        topology='One axial series chain per layer/column/PCB, supply negative / return positive',
        rows=rows, layers=result_layers, ports=ports, series_branches=branches,
        geometry=geometry, counts=dict(counts, ports_both_ends=len(ports),
            row_join_connections=(rows - 1) * counts['cooling_branches']),
        heat_flow=dict(last_row_heat_W=row_heat, full_sector_heat_W=sector_heat,
            full_sector_operating_scenarios=sector_flow,
            layer_header_operating_scenarios=header_flow,
            cp_J_kg_K=unit_config['services']['water_cp_J_kg_K'],
            rise_K=unit_config['services']['water_rise_K'],
            water_density_kg_m3=1000, Darcy_factor_examples=[.02, .05],
            maximum_series_branch_pressure_example_bar=[
                [max(b['operating_scenarios'][i]['hypothetical_Darcy_002_005_bar'][j]
                     for b in branches) for j in range(2)] for i in range(3)]),
        checks=dict(layer_count=len(layers), minimum_branch_axis_pitch_mm=minimum_axis_pitch,
            minimum_bore_sector_face_clearance_mm=minimum_bore_face_clearance,
            minimum_header_sector_face_clearance_mm=minimum_header_face_clearance,
            minimum_cassette_to_flange_mm=min_last_to_flange,
            radial_header_pitch_clearance_mm=43 - HEADER_OD_MM,
            flange_hole_radial_clearance_mm=(FLANGE_HOLE_MM - 2) / 2,
            minimum_box_pipe_capsule_clearance_mm=minimum_box_pipe_clearance,
            box_pipe_conflicts=box_pipe_conflicts, box_box_conflicts=box_box_conflicts,
            compound_manifold_status='Headers/trunk form an intended compound manifold; native tees unconstructed',
            source_geometry_screen='PASS',
            hydraulic_status='UNQUALIFIED; retain high series pressure examples; no component rating'),
        limitations=['No native solids/tees, sealed fitting, overlap or mass proof.',
            '120mm is a proposed support/access fixture; not a qualified minimum.',
            'Pressure examples are hypothetical Darcy-factor arithmetic, without minor losses.',
            'Series topology needs hydraulic down-selection; same-end circuits not established.',
            'Electrical routes, flange reinforcement and plate/frame supports remain open.',
            'No endcap services or ECAL/receiving/magnet/muon joint fit established.'])
    json.dumps(result, allow_nan=False)
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--half', type=float, default=6000)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    content = json.dumps(build(args.half), indent=2, allow_nan=False) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content)
    else:
        print(content, end='')
