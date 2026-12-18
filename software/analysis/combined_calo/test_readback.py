"""Synthetic podio-shaped records. No ROOT or simulated response required."""
import math
from types import SimpleNamespace as Obj
import unittest

if __package__:
    from . import readback as rb
else:
    import readback as rb


def fixture(event=0):
    ref = dict(event=event, pdg=22, px=1., py=0., pz=0., momentum_GeV=1.,
               energy_GeV=1., eta=0., phi_deg=360.)
    primary = Obj(getGeneratorStatus=lambda: 1, getPDG=lambda: 22, getEnergy=lambda: 1.,
                  getVertex=lambda: Obj(x=0., y=0., z=0.),
                  getMomentum=lambda: Obj(x=1., y=0., z=0.))
    frame = {name: [] for name in rb.COLLECTIONS}
    frame.update(EventHeader=[Obj(getEventNumber=lambda: event, getRunNumber=lambda: 0)],
                 MCParticles=[primary])
    audit = dict(event=event, native_hit_counts=[0]*5, native_hit_energies_GeV=[0.]*5,
                 step_energies_GeV=[0.]*5, layer_energies_GeV=[0.]*60)
    return frame, ref, audit


def hit(cell, energy=.125, x=0.):
    return Obj(getCellID=lambda: cell, getEnergy=lambda: energy,
               getPosition=lambda: Obj(x=x, y=0., z=0.))


CORE, COLLAR = 15 | 1 << 8, 15 | 2 << 8 | 1 << 10
BARREL, ENDCAP = 13 | 59 << 14, 14 | 1 << 8 | 59 << 14
CHANNELS = (
    {"LArBarrelHits": dict(descriptor="system:8,plane:11,layer:4,gap:1,theta:-12",
                           system=10, planes=2, phi_merge=2, key_set={(10, -1)}),
     "LArEndcapHits": dict(descriptor="system:8,side:2,wheel:2,plane:11,gap:1,rho:6,z:4",
                           system=11, wheel_planes=[1, 1, 1], key_set={(0, 0, 9)})},
    {name: {(0, 0, 0)} for name in rb.hcal.COLLECTIONS}, {BARREL, ENDCAP}, {CORE, COLLAR})


class ReadbackTest(unittest.TestCase):
    def test_prefix_controls(self):
        sample = [dict(event=0), dict(event=1)]
        run = dict(option="F0", events=1)
        self.assertEqual(rb.sample_prefix(sample, run, "F0"), sample[:1])
        for bad in (dict(run, option="F1"), dict(run, events=0), dict(run, events=3)):
            with self.assertRaises(ValueError):
                rb.sample_prefix(sample, bad, "F0")
        with self.assertRaises(ValueError):
            rb.sample_prefix(sample[::-1], run, "F0")

    def test_hit_fingerprint(self):
        f, ref, audit = fixture()
        f["FCALHits"] = [hit(CORE), hit(COLLAR)]
        audit["native_hit_counts"][-1] = 2
        audit["native_hit_energies_GeV"][-1] = .25

        def digest():
            return rb.summarize(f, ref, audit, CHANNELS)["cells_sha256"]

        first = digest()
        f["FCALHits"].reverse()
        self.assertEqual(first, digest())
        f["FCALHits"][0] = hit(COLLAR, x=1.)
        self.assertNotEqual(first, digest())

    def test_sort_zeros_and_step_discrepancy(self):
        a, b = fixture(1), fixture(0)
        a[2]["step_energies_GeV"][4] = .001
        rows = rb.read_events(*zip(a, b), CHANNELS)
        self.assertEqual([r["event"] for r in rows], [0, 1])
        self.assertEqual(rows[0]["saved_GeV"], [0.]*5)
        self.assertEqual(rows[1]["step_minus_native_GeV"], [0., 0., 0., 0., .001])

    def test_profiles_all_systems(self):
        frame, ref, audit = fixture()
        cells = (10 | 10 << 19 | 4095 << 24, 11 | 1 << 8 | 9 << 30, BARREL, ENDCAP, CORE)
        for name, cell in zip(rb.COLLECTIONS, cells):
            frame[name].append(hit(cell))
        frame["FCALHits"].append(hit(COLLAR, .25))
        audit.update(native_hit_counts=[1, 1, 1, 1, 2], native_hit_energies_GeV=[.125]*4 + [.375])
        audit["layer_energies_GeV"][59] = .25
        row = rb.summarize(frame, ref, audit, CHANNELS)
        self.assertEqual(row["ecal_barrel_layer_GeV"], [0.]*10 + [.125])
        self.assertEqual(row["ecal_endcap_z_GeV"], [0.]*9 + [.125])
        self.assertEqual(row["hcal_layer_GeV"], [0.]*59 + [.25])
        self.assertEqual(row["silica_GeV"], [.125, .25])
        self.assertEqual(row["step_minus_native_GeV"][-1], -.375)

    def test_events_and_kinematics(self):
        f, r, a = fixture()
        for frames, refs, native in (([f, f], [r], [a]), ([], [r], [a]), ([f], [r, r], [a]),
                                      ([f], [r], [a, a]), ([f], [r], [dict(a, event=2)])):
            with self.assertRaises(ValueError):
                rb.read_events(frames, refs, native, CHANNELS)
        for key in ("pdg", "px", "momentum_GeV", "energy_GeV", "eta", "phi_deg"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                rb.check_primary(f, dict(r, **{key: 2}))

    def test_bad_cells_and_hits(self):
        for name, cell in (("FCALHits", 15), ("LArBarrelHits", 10),
                           ("HCALBarrelHits", BARREL | 1 << 20),
                           ("HCALEndcapHits", ENDCAP | 1 << 32), ("FCALHits", BARREL)):
            with self.subTest(name=name, cell=cell), self.assertRaises(ValueError):
                rb.channel(name, cell, CHANNELS)
        for hits in ([hit(CORE), hit(CORE)], [hit(CORE, x=math.inf)], [hit(CORE, math.nan)]):
            f, r, a = fixture()
            f["FCALHits"] = hits
            with self.assertRaisesRegex(ValueError, "Duplicate or invalid hit"):
                rb.summarize(f, r, a, CHANNELS)

    def test_native_mismatches_fail(self):
        for key in ("native_hit_counts", "native_hit_energies_GeV", "layer_energies_GeV"):
            f, r, a = fixture()
            a[key][0] = 1
            with self.subTest(key=key), self.assertRaises(ValueError):
                rb.summarize(f, r, a, CHANNELS)
        with self.assertRaises(ValueError):
            rb.closure([0.], [math.nan], "test")


if __name__ == "__main__":
    unittest.main()
