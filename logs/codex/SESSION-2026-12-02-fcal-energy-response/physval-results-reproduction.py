"""Independent offline FCAL result assessment; writes compact checks only.
No production analysis statistical routines are imported or called.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,math,statistics,subprocess,sys,time
import numpy as np
ROOT=Path('/Users/salzburg/Documents/ChatGPT/agentic-detector/nodd-fcal-response')
OUT=Path('/private/tmp/fcal-physval-results-20261202')
REV='8ded943521b0315ab81b5e527008a1b44eb18410'
BASE=ROOT/'build/fcal-response';DOC=OUT/'docs/validation/fcal50'
def read(p):return json.loads(Path(p).read_text())
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(name):return subprocess.check_output(['git','show',REV+':'+name],cwd=ROOT)
S=read(DOC/'summary.json');P=read(DOC/'protocol.json');R=read(DOC/'controls/runs.json');Z=read(DOC/'controls/zero-seams.json')
checks={'revision':REV,'runtime':{'python':sys.version.split()[0],'numpy':np.__version__},'provenance':{},'species':{},'maximum_numeric_differences':{}}
started=time.monotonic();errors={}
def close(actual,wanted,label,atol=1e-13,rtol=2e-10):
 a,b=np.asarray(actual,dtype=float),np.asarray(wanted,dtype=float)
 assert a.shape==b.shape,(label,a.shape,b.shape)
 assert np.all(np.isfinite(a))and np.all(np.isfinite(b)),label
 diff=float(np.max(np.abs(a-b)))if a.size else 0.
 errors[label.split('/')[0]]=max(errors.get(label.split('/')[0],0.),diff)
 assert np.allclose(a,b,atol=atol,rtol=rtol),(label,diff)
def percentile(x,probabilities):
 ordered=np.sort(np.asarray(x,dtype=float),axis=0);position=np.asarray(probabilities)*(len(ordered)-1)
 lo=np.floor(position).astype(int);hi=np.ceil(position).astype(int);fraction=position-lo
 return ordered[lo]*(1-fraction.reshape((-1,)+(1,)*(ordered.ndim-1)))+ordered[hi]*fraction.reshape((-1,)+(1,)*(ordered.ndim-1))
def moments(x):
 values=[float(v)for v in x];n=len(values)
 if not n:return {'events':0,'mean':None,'sample_sd':None,'cv':None,'zeros':0,'quantiles':None}
 mean=statistics.mean(values);sd=statistics.stdev(values)if n>1 else None
 q=percentile(values,[0,.02,.16,.5,.84,.98,1])
 return {'events':n,'mean':mean,'sample_sd':sd,'cv':sd/mean if sd is not None and mean>0 else None,'zeros':values.count(0.),'quantiles':dict(zip(('q00','q02','q16','q50','q84','q98','q100'),q))}
def check_moments(x,stored,label):
 actual=moments(x)
 for k in ('events','zeros'):assert actual[k]==stored[k],(label,k)
 for k in ('mean','sample_sd','cv'):
  if actual[k]is None:assert stored[k]is None,(label,k)
  else:close(actual[k],stored[k],label)
 if actual['quantiles']is not None:close(list(actual['quantiles'].values()),list(stored['quantiles'].values()),label)
 return actual
def check_hist(x,h,label):
 counts,edges=np.histogram(x,bins=np.asarray(h['edges']))
 assert counts.tolist()==h['counts']and int(counts.sum())==len(x),(label,'histogram')
 assert h['underflow']==h['overflow']==0,(label,'flows')
 if len(x):assert min(x)>=edges[0]and max(x)<=edges[-1]
def check_interval(draws,stored,label):
 assert stored['undefined_draws']==0 and stored['valid_draws']==1000,label
 close(percentile(draws,[.025,.975]),stored['ci95'],label)
def check_cov(draws,stored,label):
 mean=np.sum(draws,axis=0)/len(draws);centered=draws-mean
 cov=centered.T@centered/(len(draws)-1)
 close(cov,stored['matrix'],label,atol=1e-14,rtol=2e-8)
 assert stored['draws']==1000 and not any(stored['undefined_by_variable'])and stored['reason']is None
 assert np.max(np.abs(cov-cov.T))<1e-13
 eigen=np.linalg.eigvalsh(cov);assert eigen.min()>-1e-12
 return {'shape':list(cov.shape),'minimum_eigenvalue':float(eigen.min()),'maximum_abs_difference':float(np.max(np.abs(cov-np.asarray(stored['matrix']))))}
# Read all fourteen complete audited ledgers and bind actual source/input bytes.
cohorts={};truth={};receipts={};proofs={};nativehits=0;allproducers=set();alllibs=set();allgeometry=set();allprotocol=set();allgeometrysources=set();maximum_truth_errors={'energy_GeV':0.,'eta':0.,'phi':0.};closure={'population':0.,'side':0.,'tower':0.}
for name,curated in R['runs'].items():
 path=BASE/(name+'-run');receipt=read(path/'receipt.json');proof=read(path/'readback.json');receipts[name]=receipt;proofs[name]=proof
 assert sha(path/'receipt.json')==curated['source_receipt_sha256']==proof['receipt_sha256']
 assert sha(path/'readback.json')==curated['source_readback_sha256']
 assert proof['status']=='PASS'and receipt['exit_code']==0 and not receipt['disk_abort']and receipt['producers_unchanged']and receipt['libraries_unchanged']
 assert sha(path/'event-summary.jsonl')==proof['event_summary_sha256']==curated['readback']['event_summary_sha256']
 assert sha(path/'transport.log')==receipt['log_sha256']==curated['log_sha256']
 assert proof['auditor_matches_launch_source']and proof['audit_sha256']==receipt['runner_sha256']
 rows=sorted((json.loads(line)for line in(path/'event-summary.jsonl').read_text().splitlines()),key=lambda r:r['event']);cohorts[name]=rows
 assert len(rows)==receipt['events']==curated['events']==proof['events']
 assert [r['event']for r in rows]==list(range(len(rows)))
 command=receipt['command'];sampledir=Path(command[command.index('--inputFiles')+1]).parent;sample=read(sampledir/'sample.json')
 assert sha(sampledir/'sample.json')==receipt['sample_sha256']==proof['sample_sha256']
 assert proof['sample']==sample
 for fn,digest in sample['hashes'].items():assert sha(sampledir/fn)==digest,(name,fn)
 for fn,digest in sample['geometry_source_sha256'].items():assert hashlib.sha256(blob(fn)).hexdigest()==digest==sha(ROOT/fn),(name,fn)
 for fn,digest in receipt['producer_sha256'].items():assert hashlib.sha256(blob(fn)).hexdigest()==digest==sha(ROOT/fn),(name,fn)
 for fn,digest in receipt['library_sha256'].items():assert sha(fn)==digest
 assert receipt['expected_sha256']==sample['expected_sha256']==proof['expected_sha256']==S['expected_sha256']
 assert receipt['protocol_sha256']==sample['protocol_sha256']==proof['protocol_sha256']==sha(DOC/'protocol.json')==S['protocol_sha256']
 assert sample['energy_GeV']==50. and sample['mass_GeV']==P['particles'][sample['particle']]['mass_GeV']and sample['pdg']==P['particles'][sample['particle']]['pdg']
 assert sample['events']==len(rows)and receipt['skip']==0
 t=sorted((json.loads(line)for line in(sampledir/'truth-input.jsonl').read_text().splitlines()),key=lambda r:r['event']);truth[name]=t
 assert len(t)==len(rows)and [r['event']for r in t]==list(range(len(t)))
 fixed=sample['distributions']['fixed'];role=sample['sample_role'];sp=sample['particle']
 if '-serial'in name:seed=P['controls']['serial_mt']['transport_seeds'][sp];assert receipt['threads']in P['controls']['serial_mt']['threads']
 elif '-cut'in name:seed=P['controls']['range_cut']['transport_seeds'][sp];assert len(rows)==200
 else:seed=P['angular']['transport_seeds'][sp]if role=='angular'else P['fixed'][role]['transport_seeds'][sp]
 assert receipt['seed']==seed and receipt['max_step_mm']==5. and command[command.index('--physics.list')+1]=='FTFP_BERT'
 assert receipt['range_cut_mm']==(.07 if '-cut0.07'in name else .7)
 if fixed is not None:assert fixed=={'eta':4.2,'phi_rad':math.pi/8}and sample['input_seed']is None
 else:assert sample['input_seed']==P['angular']['input_seed']
 for r,u in zip(rows,t):
  assert r['pdg']==u['pdg']==sample['pdg']
  assert all(math.isfinite(r[k])for k in ('energy_GeV','eta','phi','sensitive_energy_GeV'))
  assert r['sensitive_energy_GeV']==r['signal_GeV']and r['sensitive_energy_GeV']>=0
  for key in maximum_truth_errors:maximum_truth_errors[key]=max(maximum_truth_errors[key],abs(r[key]-u[key]))
  assert abs(u['energy_GeV']-50.)<1e-12 and abs(r['energy_GeV']-50.)<1e-7 and abs(r['eta']-u['eta'])<1e-10 and abs(r['phi']-u['phi'])<1e-10
  if fixed:assert u['eta']==4.2 and u['phi']==math.pi/8
  else:assert 3.8<=abs(u['eta'])<=5. and -math.pi<=u['phi']<math.pi
  assert math.isclose(math.sqrt(math.fsum(v*v for v in u['momentum_GeV'])+u['mass_GeV']**2),50.,rel_tol=0,abs_tol=1e-12)
  for field,keys,label in [('by_population_GeV',{'L','S'},'population'),('by_side_GeV',{'positive','negative'},'side')]:
   values=r[field];assert set(values)==keys and all(math.isfinite(v)and v>=0 for v in values.values())
   error=abs(math.fsum(values.values())-r['sensitive_energy_GeV']);closure[label]=max(closure[label],error)
   assert math.isclose(math.fsum(values.values()),r['sensitive_energy_GeV'],rel_tol=1e-7,abs_tol=1e-10)
  error=abs(math.fsum(r['by_tower_GeV'].values())-r['sensitive_energy_GeV']);closure['tower']=max(closure['tower'],error)
  assert all(math.isfinite(v)and v>=0 for v in r['by_tower_GeV'].values())and error<1e-7
  assert type(r['begin_event_rng_seed'])is int and type(r['end_event_rng_seed'])is int
 for worker in proof['workers']:
  assert worker['status']=='complete'and worker['maps_initialized_serially']and worker['maximum_abs_magnetic_field_tesla']==0 and not worker['optical_production_processes']
  for v in worker['sensitive_fcal']:
   assert v['Birks_mm_per_MeV']==0 and v['density_g_cm3']==2.2 and v['max_step_mm']==5.
   assert v['region_cuts_mm']==[receipt['range_cut_mm']]*4
 for fn,digest in proof['worker_audit_sha256'].items():assert sha(path/'audit'/fn)==digest
 assert len(proof['workers'])==receipt['threads']and sum(w['events']for w in proof['workers'])==len(rows)
 assert receipt['physics_policy']==proof['physics_policy']
 policy=receipt['physics_policy'];assert policy['list']=='FTFP_BERT'and policy['added_detector_time_window']is None and policy['neutron_tracking_cut']['observed']and policy['neutron_tracking_cut']['time_limit_ns']==10000. and policy['neutron_tracking_cut']['kinetic_energy_cut_MeV']==0.
 assert proof['maps_audit']['status']=='PASS'and proof['maps_audit']['native_contexts_checked']==48648 and proof['converted_solids_audit']['status']=='PASS'
 allproducers.add(json.dumps(receipt['producer_sha256'],sort_keys=True));alllibs.add(json.dumps(receipt['library_sha256'],sort_keys=True));allgeometry.add(receipt['expected_sha256']);allprotocol.add(receipt['protocol_sha256']);allgeometrysources.add(json.dumps(sample['geometry_source_sha256'],sort_keys=True));nativehits+=proof['saved_hits']
 if '-serial'not in name:
  identity=S['models'][sp]['inputs'][role]if role!='control'else S['models'][sp]['cut_sensitivity']['inputs'][int('-cut0.07'in name)]
  assert identity['receipt_sha256']==sha(path/'receipt.json')and identity['readback_sha256']==sha(path/'readback.json')and identity['event_summary_sha256']==sha(path/'event-summary.jsonl')
  directions=[[u['event'],u['eta'],u['phi']]for u in t];directionhash=hashlib.sha256(json.dumps(directions,separators=(',',':'),allow_nan=False).encode()).hexdigest()
  assert directionhash==identity['input_direction_sha256']
assert len(allproducers)==len(alllibs)==len(allgeometry)==len(allprotocol)==len(allgeometrysources)==1
checks['provenance']={'complete_readbacks':len(cohorts),'production_events':sum(len(r)for n,r in cohorts.items()if '-serial'not in n and '-cut'not in n),'control_events':sum(len(r)for n,r in cohorts.items()if '-serial'in n or '-cut'in n),'reported_saved_hits_all_runs':nativehits,'common_transport_producers':4,'common_libraries':2,'common_geometry':next(iter(allgeometry)),'common_protocol':next(iter(allprotocol)),'generated_saved_maximum_truth_difference':maximum_truth_errors,'maximum_sum_closure_GeV':closure,'all_local_manifest_input_and_worker_hashes_match':True,'all_pinned_geometry_and_transport_source_hashes_match':True}
print('Provenance and full ledger populations PASS',flush=True)
# All 10k generated angular directions agree exactly; saved reconstructions need not.
directions=lambda rows:[(r['event'],r['eta'],r['phi'])for r in rows]
assert directions(truth['electron-angular'])==directions(truth['pion-angular'])
checks['provenance']['shared_angular_generated_directions_exact']=10000
checks['provenance']['saved_direction_roundoff_rows']=sum((a['eta'],a['phi'])!=(b['eta'],b['phi'])for a,b in zip(cohorts['electron-angular'],cohorts['pion-angular']))
for sp in ('electron','pion'):
 first=sp+'-serial1-v2';second=sp+'-serial12-v2'
 assert receipts[first]['sample_sha256']==receipts[second]['sample_sha256']and directions(truth[first])==directions(truth[second])
 assert all(a['cells_sha256']==b['cells_sha256']for a,b in zip(cohorts[first],cohorts[second]))
 assert directions(truth[sp+'-cut0.7'])==directions(truth[sp+'-cut0.07'])
checks['provenance']['serial_mt_exact_saved_cell_bit_fingerprints']='24/24 for both species'
# Verify nominal statistics and independently rebuild all thousand resamples.
for si,sp in enumerate(('electron','pion')):
 model=S['models'][sp];rows=cohorts[sp+'-angular'];x=np.array([r['sensitive_energy_GeV']for r in rows]);eta=np.array([r['eta']for r in rows]);phi=np.array([r['phi']for r in rows]);angular=model['angular']
 check_moments(x,angular['raw_GeV'],'angular_moments/'+sp);check_moments(x/50,angular['response'],'angular_moments/'+sp);check_hist(x,angular['histogram'],'angular_histogram/'+sp)
 groups=[];labels=[];bin_count_ranges={}
 for axis,coordinate in [('abs_eta',abs(eta)),('phi',phi)]:
  bins=angular['projections'][axis]['bins'];counts=[]
  for j,b in enumerate(bins):
   mask=(coordinate>=b['low'])&(coordinate<b['high']);mask|=(coordinate==b['high'])if j==14 else False;groups.append(np.where(mask)[0]);counts.append(int(mask.sum()))
   check_moments(x[mask],b['raw_GeV'],'angular_moments/'+sp);check_moments(x[mask]/50,b['response'],'angular_moments/'+sp);check_hist(x[mask],b['raw_histogram'],'angular_histogram/'+sp)
   labels.append(f'{axis}.mean_response[{j}]')
  assert sum(counts)==10000;bin_count_ranges[axis]=[min(counts),max(counts)]
 labels +=[f'{axis}.cv[{j}]'for axis in ('abs_eta','phi')for j in range(15)]
 assert labels==angular['joint_covariance']['labels'];draws=np.empty((1000,60));rng=np.random.default_rng(P['analysis']['seed']+100*si)
 # Weighted multiplicities produce the ordinary whole-primary bootstrap;
 # centered weighted squares avoid the author's E[x*x]-E[x]^2 implementation.
 for b in range(1000):
  weights=np.bincount(rng.integers(10000,size=10000),minlength=10000)
  for j,index in enumerate(groups):
   w=weights[index];v=x[index]/50.;n=int(w.sum());mean=np.dot(w,v)/n;sd=math.sqrt(np.dot(w,(v-mean)**2)/(n-1))
   draws[b,j]=mean;draws[b,j+30]=sd/mean
 for j in range(30):
  b=angular['projections']['abs_eta'if j<15 else'phi']['bins'][j%15]
  check_interval(draws[:,j],b['mean_response_bootstrap'],'angular_CI/'+sp);check_interval(draws[:,j+30],b['cv_bootstrap'],'angular_CI/'+sp)
 covcheck=check_cov(draws,angular['joint_covariance'],'angular_covariance/'+sp)
 for sign in (-1,1):
  take=np.sign(eta)==sign;check_moments(x[take],angular['primary_side_controls'][str(sign)]['raw_GeV'],'angular_moments/'+sp);check_moments(x[take]/50,angular['primary_side_controls'][str(sign)]['response'],'angular_moments/'+sp)
 for population in ('L','S'):check_moments([r['by_population_GeV'][population]for r in rows],model['angular_population_raw_GeV'][population],'angular_moments/'+sp)
 # Reproduce descriptive zero/seam contingency from the complete generated directions.
 contingency={k:0 for k in ('inside/zero','inside/positive','outside/zero','outside/positive')}
 for u,value in zip(truth[sp+'-angular'],x):
  degree=math.degrees(u['phi']);inside=min(abs(degree-c)for c in Z['seam_centres_deg'])<=Z['seam_half_width_deg']
  contingency[('inside'if inside else'outside')+('/zero'if value==0 else'/positive')]+=1
 assert contingency==Z['cohorts'][sp]['counts']and Z['cohorts'][sp]['event_summary_sha256']==sha(BASE/(sp+'-angular-run')/'event-summary.jsonl')
 cal=np.array([r['sensitive_energy_GeV']for r in cohorts[sp+'-calibration']]);val=np.array([r['sensitive_energy_GeV']for r in cohorts[sp+'-validation']]);fixed=model['fixed'];f=statistics.mean(cal)/50.;corrected=val/(50.*f)
 for data,key in [(cal,'calibration_raw_GeV'),(val,'raw_GeV'),(val/50,'R'),(corrected,'T')]:check_moments(data,fixed[key],'fixed_moments/'+sp)
 for data,key in [(val,'raw_GeV'),(val/50,'R'),(corrected,'T')]:check_hist(data,fixed['distributions'][key],'fixed_histogram/'+sp)
 mean,sd=statistics.mean(val),statistics.stdev(val);nominal=[f,mean,sd,mean/50,sd/50,sd/mean,mean/(50*f),sd/(50*f),sd/mean]
 assert fixed['calibration_events']==2000 and fixed['evaluation_events']==10000
 rng=np.random.default_rng(P['analysis']['seed']+100*si+1);draws=np.empty((1000,9))
 for b in range(1000):
  c=cal[rng.integers(len(cal),size=len(cal))];v=val[rng.integers(len(val),size=len(val))]
  fraction=math.fsum(c)/(len(c)*50.);mean=math.fsum(v)/len(v);sd=math.sqrt(float(np.sum((v-mean)**2))/(len(v)-1))
  draws[b]=[fraction,mean,sd,mean/50.,sd/50.,sd/mean,mean/(50*fraction),sd/(50*fraction),sd/mean]
 for j,(key,stat)in enumerate(fixed['statistics'].items()):close(nominal[j],stat['value'],'fixed_moments/'+sp);check_interval(draws[:,j],stat,'fixed_CI/'+sp)
 fixedcov=check_cov(draws,fixed['joint_covariance'],'fixed_covariance/'+sp);assert math.isclose(fixed['R']['cv'],fixed['T']['cv'],rel_tol=1e-14)
 lower=np.array([r['sensitive_energy_GeV']for r in cohorts[sp+'-cut0.07']]);baseline=np.array([r['sensitive_energy_GeV']for r in cohorts[sp+'-cut0.7']]);cut=model['cut_sensitivity']
 check_moments(baseline,cut['baseline_raw_GeV'],'cut_moments/'+sp);check_moments(lower,cut['lower_cut_raw_GeV'],'cut_moments/'+sp)
 def metrics(a,b):
  ma,mb=statistics.mean(a),statistics.mean(b);return[mb-ma,mb/ma-1,statistics.stdev(b)/mb-statistics.stdev(a)/ma]
 nominal=metrics(baseline,lower);rng=np.random.default_rng(P['controls']['range_cut']['bootstrap_seed']+100*si);draws=[]
 for _ in range(1000):
  idx=rng.integers(200,size=200);draws.append(metrics(baseline[idx],lower[idx]))
 draws=np.array(draws)
 for j,(key,stat)in enumerate(cut['statistics'].items()):close(nominal[j],stat['value'],'cut_moments/'+sp);check_interval(draws[:,j],stat,'cut_CI/'+sp)
 checks['species'][sp]={'angular_bins':30,'angular_bin_count_ranges':bin_count_ranges,'angular_covariance':covcheck,'angular_CI_estimates':60,'fixed_statistics_and_CIs':9,'fixed_covariance':fixedcov,'cut_statistics_and_CIs':3,'bootstrap_draws_each':1000,'fixed_raw_mean_GeV':fixed['raw_GeV']['mean'],'fixed_raw_cv':fixed['raw_GeV']['cv'],'fixed_effective_fraction':f,'held_out_scaled_mean':fixed['T']['mean'],'cut_relative_mean_change':cut['statistics']['relative_mean_change'],'zero_seam_contingency':contingency}
 print(sp+' all statistics/bootstrap/covariance PASS',flush=True)
# Actual within/cross-cohort seed audit, without persisting seed values.
production={sp+'/'+role:cohorts[sp+'-'+role]for sp in ('electron','pion')for role in ('angular','calibration','validation')};seedresult={'cohorts':{},'cross_cohort_end_seed_intersections':{}};endsets={}
for name,rows in production.items():
 seedresult['cohorts'][name]={}
 for field in ('begin_event_rng_seed','end_event_rng_seed'):
  counts=Counter(r[field]for r in rows);assert max(counts.values())==1
  seedresult['cohorts'][name][field]={'events':len(rows),'unique':len(counts),'repeats':{}}
 endsets[name]={r['end_event_rng_seed']for r in rows}
for i,left in enumerate(production):
 for right in list(production)[i+1:]:assert not endsets[left]&endsets[right];seedresult['cross_cohort_end_seed_intersections'][left+' / '+right]={'count':0,'values':[]}
assert seedresult['cohorts']==S['internal_seed_audit']['cohorts']and seedresult['cross_cohort_end_seed_intersections']==S['internal_seed_audit']['cross_cohort_end_seed_intersections']
checks['internal_seed_observations']={'production_events':44000,'within_cohort_begin_repeats':0,'within_cohort_end_repeats':0,'cross_cohort_end_intersection_pairs':15,'intersections':0,'scope':'Observed getSeed only; no full random-state independence proof'}
# Interrupted attempt is excluded wholly, with identical prepared input and seed.
interrupted=BASE/'electron-validation-interrupted-run';initial=read(interrupted/'started.json');final=receipts['electron-validation']
for key in ('events','seed','sample_sha256','producer_sha256','library_sha256','protocol_sha256'):assert initial[key]==final[key]
assert not(interrupted/'receipt.json').exists()and not(interrupted/'readback.json').exists()and(interrupted/'events.root').exists()and(interrupted/'interruption.json').exists()
checks['interrupted_attempt']={'partial_retained':True,'completed_receipt_or_readback':False,'full_rerun_same_input_seed_sources_libraries':True,'included_events':0}
# Exact pinned render manifests/exports. Do not regenerate/rewrite any repository artifact.
render=read(DOC/'figures/render.json');assert render['summary_sha256']==sha(DOC/'summary.json')and render['plotter_sha256']==sha(OUT/'software/analysis/fcal_response/analyze.py')
for item in render['exports']:assert hashlib.sha256(blob('docs/validation/fcal50/figures/'+item['file'])).hexdigest()==item['sha256']
checks['render']={'pinned_export_hashes_match':len(render['exports']),'summary_and_plotter_bindings_match':True,'replay':'Coordinator independently reports byte-identical replay; not repeated in this review'}
checks['maximum_numeric_differences']=errors;checks['elapsed_seconds']=time.monotonic()-started;checks['status']='PASS';(OUT/'checks.json').write_text(json.dumps(checks,indent=2,allow_nan=False)+'\n')
print(json.dumps(checks,indent=2))
