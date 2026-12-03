import math
import copy
import hashlib
import json
import tempfile
from pathlib import Path
import unittest
import numpy as np
import analyze

class FCALAnalysisTests(unittest.TestCase):
    def test_inclusive_zeros_tails_and_scale_invariance(self):
        v=np.array([0.,1.,1.,100.]);a=analyze.moments(v);b=analyze.moments(v*11)
        self.assertEqual(a['zeros'],1);self.assertEqual(a['events'],4);self.assertEqual(a['quantiles']['q100'],100.)
        self.assertAlmostEqual(a['cv'],b['cv']);self.assertAlmostEqual(b['sample_sd'],11*a['sample_sd'])

    def test_signed_sides_and_full_phi_have_no_folding(self):
        eta=np.array([3.8,-4.2,5.,-5.]);phi=np.array([-math.pi,-1.,1.,math.pi-1e-12]);cats=analyze.categories(eta,phi)
        self.assertEqual(cats['abs_eta'].tolist(),[0,5,14,14]);self.assertEqual(cats['phi'][0],0);self.assertEqual(cats['phi'][-1],14)
        with self.assertRaises(ValueError):analyze.categories(eta,np.array([math.pi]*4))

    def test_every_projection_keeps_population(self):
        eta=np.linspace(3.8,5,1500);eta[::2]*=-1;phi=np.linspace(-math.pi,math.pi,1500,endpoint=False);signal=np.linspace(.1,1.,1500)
        result=analyze.angular_summary(signal,eta,phi,20,3)
        for x in result['projections'].values():self.assertEqual(sum(b['raw_GeV']['events']for b in x['bins']),1500)
        self.assertEqual(sum(x['raw_GeV']['events']for x in result['primary_side_controls'].values()),1500)
        cov=np.array(result['joint_covariance']['matrix']);self.assertEqual(cov.shape,(60,60));self.assertLess(np.max(np.abs(cov-cov.T)),1e-12)

    def test_histogram_keeps_zero_and_extreme_tail(self):
        h=analyze.histogram([0,0,.01,1000.],4);self.assertEqual(sum(h['counts']),4);self.assertEqual(h['underflow']+h['overflow'],0)

    def test_held_out_scale_does_not_recenter(self):
        cal=np.array([.8,1.,1.2]*100);val=np.array([0.,.9,1.,1.1,2.]*200)
        result=analyze.fixed_summary(cal,val,40,7)
        self.assertAlmostEqual(result['statistics']['effective_fraction']['value'],.02)
        self.assertAlmostEqual(result['T']['mean'],val.mean())
        self.assertAlmostEqual(result['T']['cv'],result['R']['cv']);self.assertEqual(result['T']['zeros'],200)
        labels=result['joint_covariance']['labels'];matrix=np.array(result['joint_covariance']['matrix'])
        i,j=labels.index('cv_R'),labels.index('cv_T');self.assertTrue(np.allclose(matrix[i],matrix[j],rtol=1e-12,atol=1e-16))

    def test_calibration_uncertainty_is_shared_refitted_scale(self):
        cal=np.array([.5,1.,1.5]*10);val=np.ones(100)
        result=analyze.fixed_summary(cal,val,100,10)
        self.assertGreater(result['statistics']['mean_T']['ci95'][1]-result['statistics']['mean_T']['ci95'][0],0)
        self.assertEqual(result['statistics']['cv_T']['ci95'],[0.,0.])

    def test_undefined_estimates_are_not_silently_deleted(self):
        q=analyze.interval([1.,np.nan,2.]);self.assertIsNone(q['ci95']);self.assertEqual(q['undefined_draws'],1)
        c=analyze.covariance([[1.,0.],[2.,np.nan]],['a','b']);self.assertIsNone(c['matrix']);self.assertEqual(c['undefined_by_variable'],[0,1])

    def test_invalid_energy_and_zero_calibration_rejected(self):
        for v in ([1.,-1.],[1.,np.nan],[np.inf]):
            with self.assertRaises(ValueError):analyze.moments(v)
        with self.assertRaises(ValueError):analyze.fixed_summary([0.,0.],[1.,1.],10)


    def binding_fixture(self):
        contract=json.loads((Path(__file__).resolve().parents[3]/'docs/validation/fcal50/protocol.json').read_text())
        sample=dict(sample_role='angular',particle='electron',pdg=11,events=10000,protocol_sha256='a'*64,
                    energy_GeV=50.,energy_definition='primary total energy',mass_GeV=.00051099895,
                    expected_sha256='b'*64,input_seed=20261202,
                    distributions={'abs_eta':[3.8,5.],'sign':'equal probability','phi_rad':[-math.pi,math.pi],'fixed':None})
        digest=hashlib.sha256((json.dumps(sample,indent=2)+'\n').encode()).hexdigest()
        receipt=dict(sample,producers_unchanged=True,libraries_unchanged=True,sample_sha256=digest,
                     library_sha256={'g':'c'*64,'a':'d'*64},producer_sha256={str(i):'e'*64 for i in range(4)},
                     seed=12202601,threads=12,range_cut_mm=.7,max_step_mm=5.,skip=0,
                     command=['ddsim','--physics.list','FTFP_BERT'])
        proof=dict(sample,sample=sample,sample_sha256=digest,auditor_matches_launch_source=True,
                   workers=[{'events':10000}]+[{'events':0}for _ in range(11)])
        return receipt,proof,contract

    def test_exact_cohort_binding_accepts_and_rejects_wrong_policy(self):
        r,p,c=self.binding_fixture()
        analyze.validate_binding(r,p,c,'a'*64,'electron','angular',10000)
        for key,value in [('seed',5),('threads',1),('range_cut_mm',.07),('skip',1),('max_step_mm',10),('sample_role','validation'),('protocol_sha256','f'*64),('libraries_unchanged',False)]:
            changed=copy.deepcopy(r);changed[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):
                analyze.validate_binding(changed,p,c,'a'*64,'electron','angular',10000)

    def test_coherent_wrong_input_distribution_rejected(self):
        r,p,c=self.binding_fixture();p['sample']['distributions']['abs_eta']=[4.,5.]
        digest=hashlib.sha256((json.dumps(p['sample'],indent=2)+'\n').encode()).hexdigest()
        r['sample_sha256']=p['sample_sha256']=digest
        with self.assertRaises(ValueError):analyze.validate_binding(r,p,c,'a'*64,'electron','angular',10000)

    def test_seed_collision_gate_retains_every_event(self):
        cohorts={'a':[{'begin_event_rng_seed':1,'end_event_rng_seed':4},{'begin_event_rng_seed':2,'end_event_rng_seed':4}],
                 'b':[{'begin_event_rng_seed':3,'end_event_rng_seed':4}]}
        result=analyze.internal_seed_summary(cohorts)
        self.assertEqual(result['inference_gate'],'REVIEW_REQUIRED')
        self.assertEqual(result['cohorts']['a']['end_event_rng_seed']['repeats'],{'4':2})
        self.assertEqual(result['cross_cohort_end_seed_intersections']['a / b']['count'],1)
        self.assertEqual(len(cohorts['a']),2)

    def test_cut_control_paired_scale_shift(self):
        base=np.array([0.,.1,.2,.7]*50);lower=base*1.1
        q=analyze.cut_summary(base,lower,50,19)['statistics']
        self.assertAlmostEqual(q['relative_mean_change']['value'],.1)
        self.assertTrue(np.allclose(q['relative_mean_change']['ci95'],[.1,.1]))
        self.assertAlmostEqual(q['lower_minus_baseline_cv']['value'],0.)
        with self.assertRaises(ValueError):analyze.cut_summary(base,lower[:-1])

    def test_shared_generated_directions_bind_bytes_and_keep_exact_phase(self):
        with tempfile.TemporaryDirectory()as directory:
            source=Path(directory)/'truth-input.jsonl'
            rows=[dict(event=0,eta=4.2,phi=.2),dict(event=1,eta=-4.4,phi=-2.)]
            source.write_text(''.join(json.dumps(r)+'\n'for r in rows))
            receipt={'command':['ddsim','--inputFiles',str(source.with_name('particles.HEPEvt'))]}
            sample={'events':2,'hashes':{'truth-input.jsonl':analyze.sha(source)}}
            first=analyze.input_direction_fingerprint(receipt,sample)
            # Particle-specific momentum/PDG may differ; exact input directions remain equal.
            for r in rows:r['pdg']=-211
            source.write_text(''.join(json.dumps(r)+'\n'for r in rows));sample['hashes']['truth-input.jsonl']=analyze.sha(source)
            self.assertEqual(first,analyze.input_direction_fingerprint(receipt,sample))
            rows[0]['phi']+=1e-12;source.write_text(''.join(json.dumps(r)+'\n'for r in rows))
            with self.assertRaises(ValueError):analyze.input_direction_fingerprint(receipt,sample)
            sample['hashes']['truth-input.jsonl']=analyze.sha(source)
            self.assertNotEqual(first,analyze.input_direction_fingerprint(receipt,sample))

if __name__=='__main__':unittest.main()
