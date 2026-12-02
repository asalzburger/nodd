#!/usr/bin/env python3
"""Retain compact run-level evidence, never events/cells or raw logs."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'build/fcal-response'

def sha(p):
    with p.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def load(p):return json.loads(p.read_text())

def main():
    output={'schema_version':1,'scope':'Selected run-level receipts; raw event/hit/observer/map/log files remain local and ignored.',
            'runs':{},'serial_mt':{},'excluded_attempts':[
                'Initial material-table and DDSim callback probes failed; retained locally.',
                'Batch handoff cleanup interrupted first electron-validation attempt before any completed receipt/readback; retained as electron-validation-interrupted-run. Full rerun uses identical input and seed; no selection/tuning.',
                'Initial electron24 serial/MT separately dated manifests failed strict source identity despite identical saved rows; successful v2 pair uses one manifest.']}
    for species in ('electron','pion'):
        for name in ('angular','calibration','validation','cut0.7','cut0.07','serial1-v2','serial12-v2'):
            label=species+'-'+name;path=BASE/(label+'-run');r=load(path/'receipt.json');q=load(path/'readback.json')
            assert q['status']=='PASS'and r['exit_code']==0 and not r['disk_abort']
            assert sha(path/'receipt.json')==q['receipt_sha256']and sha(path/'event-summary.jsonl')==q['event_summary_sha256']
            assert q['auditor_matches_launch_source']and r['producers_unchanged']and r['libraries_unchanged']
            keys=('events','seed','threads','range_cut_mm','max_step_mm','sample_sha256','sample_role','particle','pdg',
                  'expected_sha256','protocol_sha256','source_revision','source_state','producer_sha256',
                  'started_at','ended_at','wall_seconds','cpu_seconds','output_bytes','log_sha256','physics_policy')
            row={k:r[k]for k in keys};row['library_sha256']={Path(k).name:v for k,v in r['library_sha256'].items()}
            row['source_receipt_sha256']=sha(path/'receipt.json');row['source_readback_sha256']=sha(path/'readback.json')
            keys=('saved_hits','maximum_input_errors','maximum_saved_position_error_mm','maximum_energy_closure_GeV',
                  'internal_event_seed_audit','event_summary_sha256','root_sha256','worker_audit_sha256','observer_sha256')
            row['readback']={k:q[k]for k in keys};row['worker_events']={str(w['thread_id']):w['events']for w in q['workers']}
            row['worker_policy_scope']='Every worker verified actual active-region cuts, maximum step, Birks0, density2.2, zero field and absence of optical production; detailed policies remain hash-bound in local readback.'
            row['sample']={k:q['sample'][k]for k in ('events','pdg','mass_GeV','energy_GeV','energy_definition','input_seed','distributions','geometry_export_sha256','geometry_source_sha256','source_revision','producer_sha256')}
            output['runs'][label]=row
        proof=BASE/(species+'-serial-mt.json');j=load(proof);assert j['status']=='PASS'and not j['mismatched_events']
        output['serial_mt'][species]=dict(j,source_sha256=sha(proof))
    config=ROOT/'tools/forward_calorimeter/inputs.json';half_width=load(config)['module']['half_seam_half_angle_deg']
    zeros={'scope':'Post-run descriptive zero/seam association only; no event selection, crack efficiency or geometry change.',
           'seam_centres_deg':[-90,90],'seam_half_width_deg':half_width,'geometry_input_sha256':sha(config),'cohorts':{}}
    for species in ('electron','pion'):
        path=BASE/(species+'-angular-run');rows=[json.loads(line)for line in(path/'event-summary.jsonl').read_text().splitlines()]
        counts={f'{a}/{b}':0 for a in ('inside','outside')for b in ('zero','positive')}
        assert sha(config)==output['runs'][species+'-angular']['sample']['geometry_source_sha256']['tools/forward_calorimeter/inputs.json']
        for row in rows:
            distance=min(abs((math.degrees(row['phi'])-centre+180)%360-180)for centre in (-90,90))
            counts[('inside'if distance<half_width else'outside')+'/'+('zero'if row['signal_GeV']==0 else'positive')]+=1
        zeros['cohorts'][species]=dict(counts=counts,event_summary_sha256=load(path/'readback.json')['event_summary_sha256'])
    (ROOT/'docs/validation/fcal50/controls/zero-seams.json').write_text(json.dumps(zeros,indent=2)+'\n')
    path=ROOT/'docs/validation/fcal50/controls/runs.json' ;path.write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print('Curated14complete run receipts and2exact serial/MT comparisons:',path)

if __name__=='__main__':main()
