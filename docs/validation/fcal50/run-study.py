#!/usr/bin/env python3
"""Exact FCAL50 native command recipe. Run with software/env/run.sh python3 -B.

All outputs are new directories under ignored build/fcal-response. Failed attempts
are retained; use --job to select an unstarted job. No source or library is built
or changed here. Production requires the separate native and protocol gates.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
TRANSPORT=ROOT/'software/analysis/fcal_response/transport.py'
PROTOCOL=ROOT/'docs/validation/fcal50/protocol.json'
BASE=ROOT/'build/fcal-response'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage',choices=['controls','production'],required=True)
    p.add_argument('--job',help='One exact job label from --list')
    p.add_argument('--list',action='store_true')
    a=p.parse_args();contract=json.loads(PROTOCOL.read_text());jobs=[]
    for species in ('electron','pion'):
        if a.stage=='controls':
            control=contract['controls']['serial_mt']
            for threads in control['threads']:
                jobs.append(dict(name=f'{species}-serial{threads}',species=species,role='control',fixed=False,
                    events=control['events_per_particle'],seed=control['transport_seeds'][species],threads=threads,cut=.7))
            control=contract['controls']['range_cut']
            for cut in control['range_cuts_mm']:
                jobs.append(dict(name=f'{species}-cut{cut:g}',species=species,role='control',fixed=True,
                    events=control['events_per_particle_per_cut'],seed=control['transport_seeds'][species],threads=12,cut=cut))
        else:
            for role in ('angular','calibration','validation'):
                c=contract['angular']if role=='angular'else contract['fixed'][role]
                jobs.append(dict(name=f'{species}-{role}',species=species,role=role,fixed=role!='angular',
                    events=c['events_per_particle'],input_seed=c['input_seed'],seed=c['transport_seeds'][species],threads=12,cut=.7))
    if a.list:
        print(json.dumps(jobs,indent=2));return
    if a.job:
        jobs=[j for j in jobs if j['name']==a.job]
        if len(jobs)!=1:raise ValueError('Unknown job')
    native=json.loads((BASE/'native-geometry-final.json').read_text())
    direction=json.loads((BASE/'direction-final/direction.json').read_text())
    if native['status']!='PASS'or direction['status']!='PASS':raise ValueError('Native gates absent')
    def command(parts):
        print('COMMAND '+json.dumps([str(x)for x in parts]),flush=True)
        subprocess.run([str(x)for x in parts],cwd=ROOT,check=True)
    for j in jobs:
        sample=BASE/((j['species']+'-serial-v2-input')if 'serial'in j['name']else (j['species']+'-cut-input')if '-cut'in j['name']else (j['name']+'-input'))
        run=BASE/(j['name']+('-v2-run'if 'serial'in j['name']else '-run'))
        shared_second=j['name'].endswith('serial12')or j['name'].endswith('cut0.07')
        prepare=[sys.executable,'-B',TRANSPORT,'prepare','--geometry',BASE/'geometry-final','--output',sample,
                 '--particle',j['species'],'--sample-role',j['role'],'--events',j['events'],
                 '--input-seed',j.get('input_seed',contract['angular']['input_seed']),'--protocol',PROTOCOL]
        if j['fixed']:
            prepare+=['--fixed-eta',contract['fixed']['eta'],'--fixed-phi',contract['fixed']['phi_rad'],
                      '--direction-receipt',BASE/'direction-final/direction.json']
        if not shared_second:command(prepare)
        elif not (sample/'sample.json').is_file():raise ValueError('First paired input missing')
        command([sys.executable,'-B',TRANSPORT,'run','--sample',sample,'--output',run,
                 '--geometry-library',BASE/'factories/libnODDFCALResponsePrototype.dylib',
                 '--audit-library',BASE/'audit/libnODDFCALResponseAudit.dylib','--events',j['events'],
                 '--threads',j['threads'],'--seed',j['seed'],'--range-cut-mm',j['cut'],
                 '--max-step-mm',contract['transport']['max_active_charged_step_mm'],
                 '--reserve-gib',contract['transport']['reserve_gib']])
        command([sys.executable,'-B',TRANSPORT,'audit','--sample',sample,'--run',run])
        if j['name'].endswith('serial12'):
            command([sys.executable,'-B',TRANSPORT,'compare','--first',BASE/(j['species']+'-serial1-v2-run'),
                     '--second',run,'--output',BASE/(j['species']+'-serial-mt.json')])
        print('COMPLETED '+j['name'],flush=True)

if __name__=='__main__':main()
