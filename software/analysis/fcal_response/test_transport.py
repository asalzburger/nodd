"""Failure-oriented guards for FCAL physical IDs, cohorts and persisted proof."""
import argparse
import copy
import json
import math
import os
import sys
import types
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from transport import (ID_DESCRIPTOR, PARTICLES, PROTOCOL, compile_cells,
                       decode_cell, prepare, checked_direction, verify_direction,
                       sha, compare, verify_workers, neutron_policy_from_log)


def encode(side=1,population=0,ring=0,sector=0,fibre=0,component=0,system=10):
    return fibre|component<<22|population<<23|ring<<24|sector<<26|side<<30|system<<32


def fixture(base):
    geometry=base/'geometry';geometry.mkdir()
    compact='<lccdd><readouts/><detectors><detector name="FCAL" id="10" readout="FCALHits" world_material="FCALVacuum"/></detectors></lccdd>'
    (geometry/'detector.xml').write_text(compact);(geometry/'materials.xml').write_text('<materials/>')
    expected=dict(schema_version=1,id_descriptor=ID_DESCRIPTOR,raw_sensitive_ids=2,fibres_per_side=1,
        source_sha256={'TEST-fixture':'0'*64},cells=[dict(cell_id=encode(side=s),side=s,component=0,population=0,
         ring=0,sector=0,fibre=0,centre_mm=[100.,0.,5470.*(1 if s==1 else -1)],radius_mm=.3,length_mm=1200.)for s in(1,2)],
        export_sha256={n:sha(geometry/n)for n in('detector.xml','materials.xml')})
    (geometry/'expected.json').write_text(json.dumps(expected))
    return geometry,expected


def args(geometry,out,particle='electron',**updates):
    d=dict(geometry=geometry,output=out,particle=particle,events=24,input_seed=20261202,
           sample_role='control',sample_id=None,fixed_eta=None,fixed_phi=None,direction_receipt=None,protocol=PROTOCOL)
    d.update(updates);return argparse.Namespace(**d)


class Contracts(unittest.TestCase):
    def test_ddsim_split_namespace_callback_keeps_local_imports_and_raw_action(self):
        callbacks=[];initializations=[]
        root=types.ModuleType('ROOT')
        root.gSystem=types.SimpleNamespace(Load=lambda path:0)
        root.gInterpreter=types.SimpleNamespace(Declare=lambda declaration:True)
        root.initializeFCALResponseMaps=lambda path,n:initializations.append((path,n))
        class Simulation:
            def __init__(self):
                self.physics=types.SimpleNamespace(setupUserPhysics=callbacks.append)
                self.action=types.SimpleNamespace();self.random=types.SimpleNamespace();self.filter=types.SimpleNamespace()
        module=types.ModuleType('DDSim.DD4hepSimulation');module.DD4hepSimulation=Simulation
        namespace={};kernel=types.SimpleNamespace();kernel.get=lambda:kernel;kernel.register_initialize=lambda fn:fn()
        with patch.dict(sys.modules,{'ROOT':root,'DDSim.DD4hepSimulation':module}),patch.dict(os.environ,
                NODD_FCAL_GEOMETRY_LIBRARY='fixture-geometry',NODD_FCAL_AUDIT_LIBRARY='fixture-audit',
                NODD_FCAL_AUDIT='fixture-output',NODD_FCAL_EXPECTED_RAW_IDS='2'):
            source=Path(__file__).with_name('steering.py').read_text()
            exec(compile(source,'steering.py','exec'),{},namespace)
            callbacks[0](kernel)
        self.assertEqual(initializations,[('fixture-output',2)])
        self.assertEqual(namespace['SIM'].action.calo,'Geant4CalorimeterAction')
        self.assertEqual(namespace['SIM'].filter.calo,'edep0')

    def test_neutron_policy_keeps_actual_runtime_units_and_rejects_missing_ambiguity(self):
        line='### Adding tracking cuts for neutron  TimeCut(ns)= 10000  KinEnergyCut(MeV)= 0'
        result=neutron_policy_from_log(line+'\n'+line)
        self.assertTrue(result['observed']);self.assertEqual(result['time_limit_ns'],10000.)
        self.assertEqual(result['kinetic_energy_cut_MeV'],0.)
        self.assertFalse(neutron_policy_from_log('nKiller')['observed'])
        self.assertFalse(neutron_policy_from_log(line+'\n'+line.replace('10000','20000'))['observed'])

    def test_only_canonical_common_body_identifiers(self):
        self.assertEqual(decode_cell(encode(side=2,population=1,sector=15,ring=2,fibre=123))['fibre'],123)
        for bad in(encode(component=1),encode(side=0),encode(side=3),encode(ring=3),encode(system=11),encode()|(1<<40),-1,3.0):
            with self.subTest(bad=bad),self.assertRaises(ValueError):decode_cell(bad)

    def test_physical_map_rejects_aliases_population_and_dimensions(self):
        with tempfile.TemporaryDirectory()as t:
            _,good=fixture(Path(t));self.assertEqual(len(compile_cells(good)),2)
            for field,value in(('side',2),('population',1),('fibre',1),('radius_mm',.4),('length_mm',1100.)):
                bad=copy.deepcopy(good);bad['cells'][0][field]=value
                with self.subTest(field=field),self.assertRaises(ValueError):compile_cells(bad)
            bad=copy.deepcopy(good);bad['cells'][1]=bad['cells'][0]
            with self.assertRaises(ValueError):compile_cells(bad)

    def test_species_share_angles_but_keep_actual_total_energy_and_mass(self):
        with tempfile.TemporaryDirectory()as t:
            base=Path(t);geometry,_=fixture(base);rows=[]
            for particle in PARTICLES:
                out=base/particle;prepare(args(geometry,out,particle));data=[json.loads(l)for l in(out/'truth-input.jsonl').read_text().splitlines()];rows.append(data)
                pdg,mass=PARTICLES[particle]
                for r in data:
                    self.assertEqual(r['pdg'],pdg);self.assertEqual(r['mass_GeV'],mass)
                    self.assertAlmostEqual(math.sqrt(sum(p*p for p in r['momentum_GeV'])+mass*mass),50.,places=12)
                    self.assertTrue(3.8<=abs(r['eta'])<=5 and -math.pi<=r['phi']<math.pi)
            self.assertEqual([(r['eta'],r['phi'])for r in rows[0]],[(r['eta'],r['phi'])for r in rows[1]])
            self.assertNotEqual(rows[0][0]['momentum_GeV'],rows[1][0]['momentum_GeV'])

    def test_changed_geometry_and_wrong_production_population_fail_before_output(self):
        with tempfile.TemporaryDirectory()as t:
            base=Path(t);geometry,_=fixture(base)
            for kwargs in(dict(sample_role='angular',events=24),dict(sample_role='calibration',events=2000)):
                with self.assertRaises(ValueError):prepare(args(geometry,base/'bad',**kwargs))
                self.assertFalse((base/'bad').exists())
            (geometry/'detector.xml').write_text('<changed/>')
            with self.assertRaises(ValueError):prepare(args(geometry,base/'bad'))
            self.assertFalse((base/'bad').exists())

    def test_fixed_control_is_geometry_bound_and_keeps_identical_primaries(self):
        with tempfile.TemporaryDirectory()as t:
            base=Path(t);geometry,_=fixture(base);receipt=base/'direction.json'
            good=dict(status='PASS',expected_sha256=sha(geometry/'expected.json'),geometry_library_sha256="1"*64,winner=dict(eta=4.2,phi_rad=math.pi/8),native_confirmation=dict(status='PASS'))
            receipt.write_text(json.dumps(good));out=base/'fixed'
            prepare(args(geometry,out,fixed_eta=4.2,fixed_phi=math.pi/8,direction_receipt=receipt))
            data=[json.loads(l)for l in(out/'truth-input.jsonl').read_text().splitlines()]
            self.assertEqual({tuple(r['momentum_GeV'])for r in data},{tuple(data[0]['momentum_GeV'])})
            for field,val in(('status','FAIL'),('expected_sha256','f'*64)):
                bad=copy.deepcopy(good);bad[field]=val
                with self.assertRaises(ValueError):verify_direction(bad,good['expected_sha256'],4.2,math.pi/8)
            bad=copy.deepcopy(good);bad.pop('geometry_library_sha256')
            with self.assertRaises(ValueError):verify_direction(bad,good['expected_sha256'],4.2,math.pi/8)
            bad=copy.deepcopy(good);bad['native_confirmation']['status']='FAIL'
            with self.assertRaises(ValueError):verify_direction(bad,good['expected_sha256'],4.2,math.pi/8)
            with self.assertRaises(ValueError):verify_direction(good,good['expected_sha256'],4.3,math.pi/8)

    def test_directions_reject_missing_nonfinite_and_unpublished_domain(self):
        self.assertEqual(checked_direction(4.2,.1),(4.2,.1))
        for pair in((None,0),(4.2,None),(math.nan,0),(3.7,0),(5.1,0),(4.2,math.pi),(4.2,math.inf)):
            with self.subTest(pair=pair),self.assertRaises(ValueError):checked_direction(*pair)

    def test_worker_gate_catches_cut_optics_and_incomplete_workers(self):
        receipt=dict(threads=1,events=24,range_cut_mm=.7,max_step_mm=5.)
        w=dict(thread_id=-1,events=24,status='complete',maps_initialized_serially=True,maximum_abs_magnetic_field_tesla=0,
            sensitive_fcal=[dict(Birks_mm_per_MeV=0,density_g_cm3=2.2,max_step_mm=5.,region_cuts_mm=[.7]*4)]*2,
            region_cuts=[dict(mm=[.7]*4)],processes={p:['Transportation']for p in('e-','e+','gamma','pi-','proton','neutron')})
        verify_workers([w],receipt)
        for key,value in(('events',23),('status','initialized'),('maximum_abs_magnetic_field_tesla',1)):
            bad=copy.deepcopy(w);bad[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):verify_workers([bad],receipt)
        bad=copy.deepcopy(w);bad['processes']['e-'].append('Cerenkov')
        with self.assertRaises(ValueError):verify_workers([bad],receipt)
        bad=copy.deepcopy(w);bad['region_cuts'][0]['mm']=[.07]*4
        with self.assertRaises(ValueError):verify_workers([bad],receipt)
        bad=copy.deepcopy(w);bad['sensitive_fcal'][0]['region_cuts_mm']=[.07]*4
        with self.assertRaises(ValueError):verify_workers([bad],receipt)
        bad=copy.deepcopy(w);bad['optical_production_processes']=[dict(particle='mu-',process='Scintillation')]
        with self.assertRaises(ValueError):verify_workers([bad],receipt)

    def test_serial_mt_comparison_checks_cell_bits_and_fingerprints(self):
        with tempfile.TemporaryDirectory()as t:
            dirs=[Path(t)/s for s in('serial','mt')]
            for d,threads in zip(dirs,(1,12)):
                d.mkdir();(d/'event-summary.jsonl').write_text(json.dumps(dict(event=0,pdg=11,energy_GeV=50.,eta=4.2,phi=.1,cells_sha256='a'*64))+'\n')
                (d/'receipt.json').write_text(json.dumps(dict(exit_code=0,disk_abort=False,producers_unchanged=True,libraries_unchanged=True,threads=threads,
                    sample_sha256='0'*64,seed=11,events=1,skip=0,range_cut_mm=.7,max_step_mm=5.,library_sha256={'test':'1'*64},producer_sha256={'test':'2'*64},physics_policy={'list':'FTFP_BERT'})))
                (d/'readback.json').write_text(json.dumps(dict(status='PASS',event_summary_sha256=sha(d/'event-summary.jsonl'),receipt_sha256=sha(d/'receipt.json'))))
            compare(argparse.Namespace(first=dirs[0],second=dirs[1],output=None))
            (dirs[1]/'event-summary.jsonl').write_text(json.dumps(dict(event=0,pdg=11,energy_GeV=50.,eta=4.2,phi=.1,cells_sha256='b'*64))+'\n')
            with self.assertRaises(ValueError):compare(argparse.Namespace(first=dirs[0],second=dirs[1],output=None))
            (dirs[1]/'readback.json').write_text(json.dumps(dict(status='PASS',event_summary_sha256=sha(dirs[1]/'event-summary.jsonl'),receipt_sha256=sha(dirs[1]/'receipt.json'))))
            with self.assertRaises(ValueError):compare(argparse.Namespace(first=dirs[0],second=dirs[1],output=None))


if __name__=='__main__':unittest.main()
