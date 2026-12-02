import math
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

if __name__=='__main__':unittest.main()
