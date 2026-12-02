"""Prospective DES039 reference and half-pitch neighbourhood; no shower inputs."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ETA, PHI = 4.2, math.pi/8


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


def source_model():
    spec=importlib.util.spec_from_file_location('fcal_design', ROOT/'tools/forward_calorimeter/model.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def prepare(args):
    geometry=Path(args.geometry);expected=json.loads((geometry/'expected.json').read_text())
    for name,digest in expected['export_sha256'].items():
        if sha(geometry/name)!=digest:raise ValueError('Changed exported geometry')
    module=source_model();model=module.build();front=expected['front_abs_z_mm']+model['zones_mm']['sampling'][0]
    x,y=front*math.cos(PHI)/math.sinh(ETA),front*math.sin(PHI)/math.sinh(ETA)
    rays=[];analytical=[]
    for dx in (-1.5,0.,1.5):
        for dy in (-1.5,0.,1.5):
            radius=math.hypot(x+dx,y+dy);eta=math.asinh(front/radius);phi=math.atan2(y+dy,x+dx)
            direction=[math.cos(phi)/math.cosh(eta),math.sin(phi)/math.cosh(eta),math.tanh(eta)]
            name=f'front_dx{dx:g}_dy{dy:g}'
            result=module.ray_sample(model,eta,phi,front,1)
            populations={}
            for pop,label in [(0,'L'),(1,'S')]:
                subset={**model,'fibres':[f for f in model['fibres']if f['population']==pop]}
                q=module.ray_sample(subset,eta,phi,front,1)
                populations[label]=dict(quartz_mm=q['paths_mm']['fused_silica'],crossings=q['fibre_core_crossings'])
            length=model['zones_mm']['sampling'][1]-model['zones_mm']['sampling'][0]
            margin=min(front/math.sinh(eta)-55.,270.-(front+length)/math.sinh(eta))
            if margin<=0 or any(v['crossings']<1 for v in populations.values()):
                raise ValueError('Reference neighbourhood lost full annular depth or one fibre population')
            rays.append(dict(name=name,origin_mm=[0.,0.,0.],direction=direction,eta=eta,phi_rad=phi))
            analytical.append(dict(name=name,eta=eta,phi_rad=phi,front_offsets_mm=[dx,dy],
                                   annular_margin_mm=margin,source=result,populations=populations))
    negative=dict(name='negative_Rxpi_central',origin_mm=[0.,0.,0.],
                  direction=[math.cos(PHI)/math.cosh(ETA),-math.sin(PHI)/math.cosh(ETA),-math.tanh(ETA)],
                  eta=-ETA,phi_rad=-PHI)
    rays.append(negative)
    neg=module.ray_sample(model,ETA,-PHI,front,-1)
    analytical.append(dict(name=negative['name'],eta=-ETA,phi_rad=-PHI,source=neg))
    out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    save(out/'rays.json',dict(rays=rays))
    save(out/'analytic.json',dict(status='ANALYTIC_PASS; native confirmation required',
         winner=dict(eta=ETA,phi_rad=PHI),expected_sha256=sha(geometry/'expected.json'),
         geometry_export_sha256=expected['export_sha256'],geometry_source_sha256=expected['source_sha256'],
         selector_sha256=sha(__file__),rays=analytical,
         selection='CaloTech representative full-depth L/S path, prospectively frozen before showers; not response optimization'))
    print(json.dumps(dict(analytic=str(out/'analytic.json'),rays=str(out/'rays.json'),probes=len(rays))))


def confirm(args):
    analytic=json.loads(Path(args.analytic).read_text());native=json.loads(Path(args.native).read_text())
    full=json.loads(Path(args.full_native).read_text());expected=json.loads((Path(args.geometry)/'expected.json').read_text())
    expected_sha=sha(Path(args.geometry)/'expected.json');library_sha=sha(args.library)
    for report in (native,full):
        if report['status']!='PASS' or report['errors'] or report['expected_sha256']!=expected_sha or report['library_sha256']!=library_sha:
            raise ValueError('Missing or mismatched successful native geometry binding')
    if not full['overlap_checks_performed'] or full['overlaps'] or full['sensitive_ids_checked']!=expected['raw_sensitive_ids']:
        raise ValueError('Full physical ID/overlap gate did not pass')
    if analytic['expected_sha256']!=expected_sha or analytic['selector_sha256']!=sha(__file__):
        raise ValueError('Changed prospective selector/geometry')
    observed={r['name']:r for r in native['rays']}
    result=[]
    for ray in analytic['rays']:
        row=observed[ray['name']]
        if row['errors']:raise ValueError('Failed native reference ray')
        residual={k:row['source_sampling_paths_mm'][k]-v for k,v in ray['source']['paths_mm'].items()}
        if any(abs(v)>1e-4 for v in residual.values()):raise ValueError('Analytic/native sampling paths disagree')
        if row['sensitive_crossings']!=ray['source']['fibre_core_crossings']:
            raise ValueError('Native/analytic core counts differ')
        if 'populations'in ray:
            for key,wanted in ray['populations'].items():
                if abs(row['quartz_paths_mm_by_population'][key]-wanted['quartz_mm'])>1e-4:
                    raise ValueError('Native long/short path mismatch')
        result.append(dict(name=ray['name'],eta=ray['eta'],phi_rad=ray['phi_rad'],
                           source_sampling_paths_mm=row['source_sampling_paths_mm'],
                           quartz_paths_mm_by_population=row['quartz_paths_mm_by_population'],
                           sensitive_crossings=row['sensitive_crossings'],residual_mm=residual,errors=[]))
    save(args.output,dict(status='PASS',winner=analytic['winner'],expected_sha256=expected_sha,
         geometry_export_sha256=expected['export_sha256'],geometry_source_sha256=expected['source_sha256'],
         selector_sha256=sha(__file__),analytic_sha256=sha(args.analytic),geometry_library_sha256=library_sha,
         native_confirmation=dict(status='PASS',rays=result,library_sha256=library_sha,
                                  native_report_sha256=sha(args.native),full_native_report_sha256=sha(args.full_native)),
         selection=analytic['selection'],scope='Geometry only; no shower response was inspected for this selection'))
    print('Native-confirmed FCAL reference and all10geometry probes: PASS')


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('prepare');q.add_argument('--geometry',type=Path,required=True);q.add_argument('--output',type=Path,required=True);q.set_defaults(fn=prepare)
    q=sub.add_parser('confirm')
    for name in ('analytic','native','full-native','geometry','library','output'):q.add_argument('--'+name,type=Path,required=True)
    q.set_defaults(fn=confirm);a=p.parse_args();a.fn(a)

if __name__=='__main__':main()
