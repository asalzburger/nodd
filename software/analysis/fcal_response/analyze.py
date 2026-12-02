"""Audited quartz energy deposition; this is not an optical FCAL response model."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

import numpy as np

SPECIES = ('electron', 'pion')
EDGES = {'abs_eta': np.linspace(3.8, 5., 16), 'phi': np.linspace(-math.pi, math.pi, 16)}
COLOR = '#99ccff'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def moments(values):
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError('Need finite nonnegative complete response values')
    if not len(values):
        return dict(events=0, mean=None, sample_sd=None, cv=None, zeros=0, quantiles=None)
    mean = float(values.mean())
    sd = float(values.std(ddof=1)) if len(values) > 1 else None
    return dict(events=len(values), mean=mean, sample_sd=sd,
                cv=sd / mean if sd is not None and mean > 0 else None,
                zeros=int(np.count_nonzero(values == 0)),
                quantiles=dict(zip(('q00', 'q02', 'q16', 'q50', 'q84', 'q98', 'q100'),
                                   map(float, np.quantile(values, [0, .02, .16, .5, .84, .98, 1])))))


def interval(values):
    values = np.asarray(values, dtype=float)
    invalid = int(np.count_nonzero(~np.isfinite(values)))
    return dict(ci95=None if invalid else list(map(float, np.quantile(values, [.025, .975]))),
                undefined_draws=invalid, valid_draws=len(values) - invalid)


def histogram(values, bins=80):
    values = np.asarray(values, dtype=float)
    moments(values)
    high = max(float(values.max()) * (1 + 1e-9) if len(values) else 0., 1e-9)
    edges = np.linspace(0., high, bins + 1)
    counts, edges = np.histogram(values, edges)
    if int(counts.sum()) != len(values):
        raise ValueError('Histogram loses population')
    return dict(edges=edges.tolist(), counts=counts.tolist(), underflow=0, overflow=0,
                normalization='event counts; complete population including zeros/tails')


def categories(eta, phi):
    eta, phi = np.asarray(eta, dtype=float), np.asarray(phi, dtype=float)
    if eta.shape != phi.shape or eta.ndim != 1 or not np.all(np.isfinite(eta)) or not np.all(np.isfinite(phi)):
        raise ValueError('Invalid direction arrays')
    if np.any(np.abs(eta) < 3.8) or np.any(np.abs(eta) > 5.) or np.any(phi < -math.pi) or np.any(phi >= math.pi):
        raise ValueError('Direction outside declared angular phase space')
    return {name: np.minimum(np.searchsorted(edges, values, side='right') - 1, 14)
            for (name, edges), values in zip(EDGES.items(), (np.abs(eta), phi))}


def covariance(draws, labels):
    draws = np.asarray(draws, dtype=float)
    if draws.ndim != 2 or draws.shape[1] != len(labels):
        raise ValueError('Covariance shape differs from labelled variables')
    complete = np.all(np.isfinite(draws))
    return dict(labels=labels, matrix=np.cov(draws, rowvar=False, ddof=1).tolist() if complete else None,
                reason=None if complete else 'Undefined estimates retained; no draw or pairwise deletion',
                draws=len(draws), undefined_by_variable=np.count_nonzero(~np.isfinite(draws), axis=0).tolist())


def angular_summary(signal, eta, phi, bootstrap=1000, seed=13001202):
    if bootstrap < 2:
        raise ValueError('At least two bootstrap draws required')
    signal = np.asarray(signal, dtype=float)
    raw = moments(signal)
    if signal.shape != np.asarray(eta).shape:
        raise ValueError('Signal/direction populations differ')
    cats = categories(eta, phi)
    response = signal / 50.
    rng = np.random.default_rng(seed)
    draws = np.full((bootstrap, 60), np.nan)
    for b in range(bootstrap):
        selected = rng.integers(len(signal), size=len(signal))
        values = response[selected]
        for a, axis in enumerate(EDGES):
            group = cats[axis][selected]
            count = np.bincount(group, minlength=15)
            total = np.bincount(group, weights=values, minlength=15)
            square = np.bincount(group, weights=values**2, minlength=15)
            mean = np.divide(total, count, out=np.full(15, np.nan), where=count > 0)
            variance = np.divide(square - total * mean, count - 1,
                                 out=np.full(15, np.nan), where=count > 1)
            width = np.divide(np.sqrt(np.maximum(variance, 0.)), mean,
                              out=np.full(15, np.nan), where=mean > 0)
            draws[b, 15*a:15*(a+1)] = mean
            draws[b, 30+15*a:30+15*(a+1)] = width
    projections = {}
    for a, (axis, edges) in enumerate(EDGES.items()):
        bins = []
        for i in range(15):
            take = cats[axis] == i
            bins.append(dict(low=float(edges[i]), high=float(edges[i+1]),
                             raw_GeV=moments(signal[take]), response=moments(response[take]),
                             mean_response_bootstrap=interval(draws[:, 15*a+i]),
                             cv_bootstrap=interval(draws[:, 30+15*a+i]),
                             raw_histogram=histogram(signal[take], 40)))
        assert sum(x['raw_GeV']['events'] for x in bins) == len(signal)
        projections[axis] = dict(edges=edges.tolist(), bins=bins)
    labels = [f'{axis}.mean_response[{i}]' for axis in EDGES for i in range(15)]
    labels += [f'{axis}.cv[{i}]' for axis in EDGES for i in range(15)]
    side = {str(sign): dict(raw_GeV=moments(signal[np.sign(eta) == sign]),
                           response=moments(response[np.sign(eta) == sign])) for sign in (-1, 1)}
    return dict(raw_GeV=raw, response=moments(response), histogram=histogram(signal),
                projections=projections, primary_side_controls=side,
                joint_covariance=covariance(draws, labels), bootstrap_draws=bootstrap,
                bootstrap_seed=seed, interpretation='Raw quartz deposition; full phi, no folding; pointwise intervals')


def fixed_summary(calibration, validation, bootstrap=1000, seed=13001203):
    calibration, validation = np.asarray(calibration, dtype=float), np.asarray(validation, dtype=float)
    moments(calibration)
    moments(validation)
    if bootstrap < 2 or len(calibration) < 2 or len(validation) < 2 or calibration.mean() <= 0:
        raise ValueError('Need independent nonempty calibration and validation')
    fraction = float(calibration.mean() / 50.)
    response = validation / 50.
    corrected = response / fraction
    labels = ['effective_fraction', 'mean_raw_GeV', 'sd_raw_GeV', 'mean_R', 'sd_R', 'cv_R', 'mean_T', 'sd_T', 'cv_T']
    rng = np.random.default_rng(seed)
    draws = np.full((bootstrap, len(labels)), np.nan)
    for b in range(bootstrap):
        f = float(calibration[rng.integers(len(calibration), size=len(calibration))].mean() / 50.)
        values = validation[rng.integers(len(validation), size=len(validation))]
        mean, sd = float(values.mean()), float(values.std(ddof=1))
        cv = sd / mean if mean > 0 else math.nan
        draws[b] = [f, mean, sd, mean/50., sd/50., cv,
                    mean/(50*f) if f > 0 else math.nan,
                    sd/(50*f) if f > 0 else math.nan, cv]
    nominal = [fraction, *[moments(validation)[x] for x in ('mean', 'sample_sd')],
               *[moments(response)[x] for x in ('mean', 'sample_sd', 'cv')],
               *[moments(corrected)[x] for x in ('mean', 'sample_sd', 'cv')]]
    statistics = {name: dict(value=value, **interval(draws[:, i])) for i, (name, value) in enumerate(zip(labels, nominal))}
    return dict(calibration_events=len(calibration), evaluation_events=len(validation),
                calibration_raw_GeV=moments(calibration), raw_GeV=moments(validation),
                R=moments(response), T=moments(corrected), statistics=statistics,
                distributions={'raw_GeV': histogram(validation), 'R': histogram(response), 'T': histogram(corrected)},
                joint_covariance=covariance(draws, labels), bootstrap_draws=bootstrap, bootstrap_seed=seed,
                interpretation='Effective direction/energy-specific visible fraction; held-out evaluation not recentered; CV unchanged by scale')


def load_run(path, species, role, count):
    path = Path(path).resolve()
    receipt_path, proof_path = path/'receipt.json', path/'readback.json'
    receipt, proof = json.loads(receipt_path.read_text()), json.loads(proof_path.read_text())
    ledger = path/'event-summary.jsonl'
    if proof.get('status') != 'PASS' or receipt.get('exit_code') != 0:
        raise ValueError('Need successful transport and complete native/saved readback')
    if proof.get('receipt_sha256') != sha(receipt_path) or proof.get('event_summary_sha256') != sha(ledger):
        raise ValueError('Changed audited input')
    rows = sorted((json.loads(line) for line in ledger.read_text().splitlines()), key=lambda x: x['event'])
    if len(rows) != count or [r['event'] for r in rows] != list(range(count)):
        raise ValueError('Require exact complete cohort population')
    expected_pdg = 11 if species == 'electron' else -211
    for r in rows:
        if r.get('pdg') != expected_pdg or abs(r['energy_GeV']-50.) > 1e-7:
            raise ValueError('Species/primary total energy differs')
        value = r.get('sensitive_energy_GeV', r.get('signal_GeV'))
        if value is None or not math.isfinite(value) or value < 0:
            raise ValueError('Invalid raw energy deposition')
        r['sensitive_energy_GeV'] = value
        pop = r.get('by_population_GeV')
        if pop is not None and not math.isclose(sum(pop.values()), value, rel_tol=1e-7, abs_tol=1e-10):
            raise ValueError('Long/short populations do not close to raw sum')
    identity = dict(receipt_sha256=sha(receipt_path), readback_sha256=sha(proof_path),
                    event_summary_sha256=sha(ledger), events=count, species=species, role=role,
                    geometry=receipt.get('geometry_sha256', receipt.get('sample_sha256')),
                    libraries=receipt.get('library_sha256'), source_revision=receipt.get('source_revision'),
                    policy={k:receipt.get(k) for k in ('seed','threads','range_cut_mm','max_step_mm')})
    return rows, identity, proof, receipt


def analyze(args):
    summary = dict(schema_version=1, status='PROTOTYPE / audited quartz-deposition study',
                   created_at=datetime.now(timezone.utc).isoformat(), energy_GeV=50., models={},
                   producer_sha256=sha(__file__), protocol_sha256=sha(args.protocol))
    expected_fingerprints = set()
    for i, species in enumerate(SPECIES):
        inputs = {}
        for role, count in [('angular',10000),('calibration',2000),('validation',10000)]:
            directory = getattr(args, f'{species}_{role}')
            rows, identity, proof, receipt = load_run(directory, species, role, count)
            inputs[role] = (rows, identity)
            fingerprint = proof.get('expected_sha256', receipt.get('expected_sha256'))
            if fingerprint is None:
                raise ValueError('Missing frozen physical-geometry binding in audit')
            expected_fingerprints.add(fingerprint)
        angular, calibration, validation = [inputs[r][0] for r in ('angular','calibration','validation')]
        if any(abs(r['eta']-4.2)>1e-10 or abs(r['phi']-math.pi/8)>1e-10 for r in calibration+validation):
            raise ValueError('Fixed cohort differs from prospectively frozen direction')
        seeds = [inputs[r][1]['policy']['seed'] for r in inputs]
        if None in seeds or len(set(seeds)) != 3:
            raise ValueError('Cohorts need distinct bound initial seed streams')
        signal = lambda rows: np.array([r['sensitive_energy_GeV'] for r in rows])
        populations = {str(k): moments(np.array([r['by_population_GeV'][str(k)] for r in angular]))
                       for k in ('L','S')} if all(isinstance(r.get('by_population_GeV'),dict) and set(r['by_population_GeV'])=={'L','S'} for r in angular) else None
        summary['models'][species] = dict(inputs={k:v[1] for k,v in inputs.items()},
            angular=angular_summary(signal(angular), [r['eta'] for r in angular], [r['phi'] for r in angular], args.bootstrap,args.seed+100*i),
            fixed=fixed_summary(signal(calibration),signal(validation),args.bootstrap,args.seed+100*i+1),
            angular_population_raw_GeV=populations)
    if len(expected_fingerprints)!=1:
        raise ValueError('Samples do not share one frozen physical geometry')
    summary['expected_sha256'] = expected_fingerprints.pop()
    if any((a['eta'],a['phi'])!=(b['eta'],b['phi']) for a,b in zip(
            load_run(args.electron_angular,'electron','angular',10000)[0],
            load_run(args.pion_angular,'pion','angular',10000)[0])):
        raise ValueError('Angular species cohorts do not share the declared input vectors')
    summary['limitations'] = ['Raw quartz energy is not Cherenkov light or a photoelectron/SiPM prediction.',
        'FTFP_BERT tracking policies, leakage, material and modelling systematics are outside statistical intervals.',
        'Positive-side fixed point is conditional; angular bins retain zeros/tails and use no phi folding.',
        'Historical body placement does not qualify current combined-detector or machine/service interfaces.']
    save(args.output, summary)


def plot(args):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    data=json.loads(Path(args.summary).read_text());out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'nodd-fcal50'})
    exports=[]
    def finish(fig,name):
        for suffix in ('png','pdf','svg'):
            path=out/f'{name}.{suffix}';fig.savefig(path,dpi=160,metadata={'Creator':'nODD FCAL50'} if suffix!='png'else None)
            if suffix=='svg':path.write_text('\n'.join(x.rstrip() for x in path.read_text().splitlines())+'\n')
            exports.append({'file':path.name,'sha256':sha(path)})
        plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(11.8,8),layout='constrained')
    for s,style,marker in [('electron','-','o'),('pion','--','s')]:
        label='FCAL '+('electron' if s=='electron'else r'$\pi^{-}$')
        for a,axis in enumerate(EDGES):
            bins=data['models'][s]['angular']['projections'][axis]['bins'];x=np.array([(b['low']+b['high'])/2 for b in bins]);x=np.degrees(x)if axis=='phi'else x
            for row,(key,ci_key) in enumerate([('mean','mean_response_bootstrap'),('cv','cv_bootstrap')]):
                y=np.array([b['response'][key]*100 if b['response'][key]is not None else np.nan for b in bins])
                ci=np.array([b[ci_key]['ci95']if b[ci_key]['ci95']is not None else [np.nan,np.nan]for b in bins])*100
                ax=axes[row,a];ax.plot(x,y,style,color=COLOR,marker=marker,markeredgecolor='#435467',ms=4,label=label,lw=2)
                ax.fill_between(x,ci[:,0],ci[:,1],color=COLOR,alpha=.18,hatch='//'if s=='pion'else None)
                ax.set_xlabel(r'$|\eta|$'if axis=='abs_eta'else r'Global $\phi$ [degrees]');ax.grid(alpha=.18)
                if axis=='phi':
                    for seam in (-90,90):ax.axvline(seam,color='#777777',ls=':',lw=.9)
    axes[0,0].set_ylabel('Mean quartz energy / 50 GeV [%]');axes[1,0].set_ylabel('Raw response SD / mean [%]')
    for ax in axes.flat:ax.legend(fontsize=9)
    fig.suptitle('FCAL prototype · 50 GeV total energy · 10,000 events per particle\nComplete quartz deposition, zeros and tails; pointwise 95% bootstrap intervals',fontsize=12)
    finish(fig,'angular-response')
    fig,axes=plt.subplots(2,3,figsize=(12.5,7.6),layout='constrained')
    for row,s in enumerate(SPECIES):
        fixed=data['models'][s]['fixed'];name='Electron'if s=='electron'else r'$\pi^{-}$'
        for col,key in enumerate(('raw_GeV','R','T')):
            h=fixed['distributions'][key];edges=np.array(h['edges']);ax=axes[row,col]
            ax.stairs(h['counts'],edges,fill=True,color=COLOR,edgecolor='#435467',alpha=.8,label='FCAL quartz')
            m=fixed[key];ax.text(.97,.95,f"mean {m['mean']:.6g}\nSD {m['sample_sd']:.6g}\nSD/mean {100*m['cv']:.3f}%\nzeros {m['zeros']}",ha='right',va='top',transform=ax.transAxes,fontsize=9)
            ax.set_xlabel({'raw_GeV':'Raw quartz deposited energy S [GeV]','R':'Raw response R = S / 50 GeV','T':'Scaled response T = S / (50 GeV f)'}[key]);ax.set_ylabel(name+' events');ax.grid(alpha=.15)
            if key=='T':ax.axvline(1,color='#666666',ls=':',lw=1)
            if col==0:ax.legend(loc='upper left',fontsize=8)
    fig.suptitle(r'FCAL prototype · $\eta=4.2$, $\phi=22.5^{\circ}$ · 50 GeV total energy'+'\n2,000 independent calibration + 10,000 held-out events per particle; scalar scaling preserves SD/mean',fontsize=12)
    finish(fig,'fixed-direction-response')
    fig,ax=plt.subplots(figsize=(8.4,4.7),layout='constrained')
    for s,style in [('electron','-'),('pion','--')]:
        h=data['models'][s]['fixed']['distributions']['T'];edges=np.array(h['edges']);counts=np.array(h['counts']);density=counts/(counts.sum()*np.diff(edges))
        ax.stairs(density,edges,color=COLOR,linestyle=style,lw=2,label='FCAL '+('electron'if s=='electron'else r'$\pi^{-}$'))
    ax.axvline(1,color='#666666',ls=':',lw=1);ax.set(xlabel='Held-out scaled response S / (50 GeV f)',ylabel='Probability density',title='Direction/energy-specific deposited-energy calibration\nNo Cherenkov photon, optical or electronics model');ax.legend();ax.grid(alpha=.2)
    finish(fig,'scaled-response-comparison')
    save(out/'render.json',dict(summary_sha256=sha(args.summary),plotter_sha256=sha(__file__),exports=exports))


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('analyze')
    for s in SPECIES:
        for r in ('angular','calibration','validation'):p.add_argument(f'--{s}-{r}',type=Path,required=True)
    p.add_argument('--protocol',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--bootstrap',type=int,default=1000);p.add_argument('--seed',type=int,default=13001202);p.set_defaults(fn=analyze)
    p=sub.add_parser('plot');p.add_argument('--summary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.set_defaults(fn=plot)
    args=parser.parse_args();args.fn(args)

if __name__=='__main__':main()
