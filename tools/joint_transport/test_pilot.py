"""Offline guards for sample identity, storage, detector coverage and persistence."""
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from native import systems
from pilot import GIB, MASS, check_winding, monitor, primaries, space
from readback import channel, compare


class PilotTest(unittest.TestCase):
    def test_signed_grid(self):
        rows = primaries()
        self.assertEqual([r["event"] for r in rows],list(range(128)))
        for a,b in zip(rows[::8], rows[4::8]):
            self.assertEqual((a["point"],a["phi_deg"],a["eta"]), (b["point"],b["phi_deg"],-b["eta"]))
        for pdg,mass in MASS.items():
            group = [r for r in rows if r["pdg"]==pdg]
            self.assertEqual(len({(r["point"],r["eta"]) for r in group}),32)
            for r in group:
                self.assertAlmostEqual(math.hypot(r["px"],r["py"],r["pz"],mass),50.)
                self.assertAlmostEqual(math.asinh(r["pz"]/math.hypot(r["px"],r["py"])),r["eta"])

    def test_active_systems(self):
        a,b,c = map(systems,"ABC")
        self.assertEqual(c,b)
        self.assertEqual(len({s["readout"] for s in b}),13)
        self.assertEqual(sum(s["count"] for s in a),498352)
        self.assertEqual(sum(s["count"] for s in b)-498352,46682)
        self.assertEqual({s["id"] for s in a},{10,11,13,14,15,16})
        self.assertEqual({s["id"] for s in b if s["id"]<10},set(range(1,8)))

    def test_cell_domains(self):
        channel("PixelBarrelHits",1,(1<<63)|33,None)
        with self.assertRaises(ValueError):
            channel("PixelBarrelHits",1,2,None)
        for sid,layer in [(14,63),(16,10)]:
            name = next(s["readout"] for s in systems("A") if s["id"]==sid)
            parent = sid | layer<<14
            domains = (None,{name:{(0,0,0)}},{parent},None)
            channel(name,sid,parent,domains)
            for wrong in (parent | 1<<42, parent | 1<<34, parent | 1<<54):
                with self.assertRaises(ValueError):
                    channel(name,sid,wrong,domains)

    def test_native_persistence(self):
        hits = [(123,1.),(123,.5)]
        self.assertEqual(compare(hits,list(reversed(hits)),1),0.)
        self.assertEqual(compare([],[],10),0.)
        with self.assertRaises(ValueError):
            compare(hits,hits,10)
        for changed in ([],[(22,1.)],[(123,1.1)],[(123,float("nan"))]):
            with self.assertRaises(ValueError):
                compare(hits[:1],changed,1)

    def test_root_reordering_fails_even_when_transport_succeeds(self):
        check_winding("Converted subdetector:HCALBarrel")
        for diagnostic in ("Error in <TGeoArb8::ComputeTwist>",
                           "Vertices must be defined clockwise in XY planes. Re-ordering..."):
            with self.assertRaisesRegex(ValueError, "Arb8 winding"):
                check_winding(diagnostic)

    def test_reserve(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            with patch("pilot.shutil.disk_usage") as disk:
                disk.return_value.free = GIB
                with self.assertRaises(RuntimeError):
                    space(folder,2*GIB)
                disk.side_effect = [type("Disk",(),{"free":v}) for v in (3*GIB,GIB)]
                with self.assertRaisesRegex(RuntimeError,"reserve breached"):
                    monitor([sys.executable,"-c","import time; time.sleep(30)"],folder,{},2*GIB)
            self.assertEqual(json.loads((folder/"storage.jsonl").read_text())["free"],GIB)
