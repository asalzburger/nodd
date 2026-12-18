"""No DDG4 needed. Exercise paired statistics, the guard and error matching."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midpoints import check_messages, classify, compare_events
from reduce import FIELDS, LAYERS, stats_by_sign, summarize
from transport import primaries, mirror_primaries
from mirror import compare


class PilotTest(unittest.TestCase):
    def test_fixed_strata(self):
        mean, se = stats_by_sign([1., 3., 11., 13.], [-1, -1, 1, 1])
        self.assertEqual(mean, 7.)
        self.assertAlmostEqual(se, .5**.5)
        with self.assertRaises(ValueError):
            stats_by_sign([0., 1., 2.], [1, 1, -1])

    def test_pair_before_averaging(self):
        grid = primaries(2)
        def data(offset):
            return [dict(values=[i+offset]*len(FIELDS), **{k:[0.] for k in LAYERS})
                    for i in range(len(grid))]
        bins, profiles = summarize(grid, {"F0":data(0), "F1":data(5)})
        self.assertEqual((len(bins), len(profiles)), (108, 72))
        for row in bins:
            self.assertEqual(row["paired_delta_se"], [[5., 0.]]*len(FIELDS))

    def test_replay_fingerprint_and_rounding(self):
        e = dict(event=0, cells_sha256="one", layer_max_abs_GeV=1e-9, step_minus_native_GeV=[0.])
        second = dict(e, layer_max_abs_GeV=1e-9+1e-16)
        self.assertLess(compare_events([e], [second]), 1e-12)
        for update in [dict(cells_sha256="changed"), dict(layer_max_abs_GeV=2e-9),
                       dict(step_minus_native_GeV=[1.])]:
            with self.assertRaises(ValueError):
                compare_events([e], [dict(second, **update)])

    def test_mirrored_angles(self):
        sample = mirror_primaries(12)
        def event(p):
            local = p["phi_deg"] * (1 if p["eta"] > 0 else -1)
            return dict(event=p["event"], values=[.02 + local/1000]*len(FIELDS))
        events = list(map(event, sample))
        self.assertEqual(len(events), 240)
        for row in compare(sample, events):
            self.assertEqual(row["negative_minus_positive_MeV"], 0.)
            self.assertEqual(row["negative"]["global_phi_deg"], -row["local_phi_deg"])
            self.assertEqual(row["positive"]["global_phi_deg"], row["local_phi_deg"])
        with self.assertRaises(ValueError):
            compare(sample[:-1], events[:-1])

    def test_guard(self):
        r = dict(reason="Hit outside turbine wheel/depth", wheel=0, edep_MeV=.5,
                 pre_local_mm=[10, 1, 2], mid_local_mm=[9.99, 0, 2], post_local_mm=[10, -1, 2])
        self.assertAlmostEqual(classify(r, [10, 20], 3)[1], -.01)
        for x in (10, 10-1e-9, 20.5):
            with self.assertRaises(ValueError):
                classify(dict(r, mid_local_mm=[x, 0, 2]), [10, 20], 3)

    def test_message_must_match_once(self):
        msg = ("cellID: failed to access segmentation for VolumeID: 000A [10] [outside]\n"
               "G4-local: (1.000000, 2.000000, 3.000000)\nPre-step: gap SD: LArEndcaps\n")
        rec = dict(raw_volume=10, physical_volume="gap", reason="outside", mid_local_mm=[1., 2., 3.0000004])
        check_messages(msg, [rec])
        for wrong in ("", msg*2, msg.replace("gap", "other"), msg.replace("3.0", "4.0")):
            with self.assertRaises(ValueError):
                check_messages(wrong, [rec])


if __name__ == "__main__":
    unittest.main()
