"""DES039 standalone quartz-deposition input, transport and complete readback.

PROTOTYPE. No optical or electronics response. Every saved fibre and primary is
checked; an independent C++ stepping observer closes all positive quartz edep.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import resource
import shutil
import signal
import struct
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
ID_DESCRIPTOR = "fibre:22,component:1,population:1,ring:2,sector:4,side:2,system:8"
PARTICLES = {"electron": (11, 0.00051099895), "pion": (-211, 0.13957039)}
ENERGY_GEV = 50.0
COLLECTION = "FCALHits"
PROTOCOL = ROOT / "docs/validation/fcal50/protocol.md"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def verify_hashes(directory, hashes):
    for name, digest in hashes.items():
        if Path(name).name != name or sha(Path(directory) / name) != digest:
            raise ValueError("Changed/unsafe bound FCAL artifact: " + name)


def decode_cell(cell):
    if type(cell) is not int or cell < 0 or cell >> 40:
        raise ValueError("Noncanonical FCAL ID")
    d = dict(fibre=cell & ((1 << 22)-1), component=(cell >> 22) & 1,
             population=(cell >> 23) & 1, ring=(cell >> 24) & 3,
             sector=(cell >> 26) & 15, side=(cell >> 30) & 3, system=(cell >> 32) & 255)
    if d["system"] != 10 or d["side"] not in (1, 2) or d["component"] or d["ring"] >= 3:
        raise ValueError("FCAL identifier outside common-body design")
    return d


def compile_cells(expected):
    if expected.get("id_descriptor") != ID_DESCRIPTOR:
        raise ValueError("Changed FCAL identifier descriptor")
    result = {}
    for c in expected["cells"]:
        fields = decode_cell(c["cell_id"])
        if any(c[k] != fields[k] for k in ("fibre", "component", "population", "ring", "sector", "side")):
            raise ValueError("Physical FCAL row/encoded ID disagree")
        if c["cell_id"] in result or not 0 <= fields["fibre"] < expected["fibres_per_side"]:
            raise ValueError("Duplicate/invalid physical FCAL fibre")
        if len(c["centre_mm"]) != 3 or not all(math.isfinite(x) for x in c["centre_mm"]):
            raise ValueError("Invalid physical FCAL centre")
        if c["radius_mm"] != .3 or c["length_mm"] != (1100. if fields["population"] else 1200.):
            raise ValueError("Physical FCAL core dimensions changed")
        result[c["cell_id"]] = c
    if len(result) != expected["raw_sensitive_ids"] or len(result) != 2*expected["fibres_per_side"]:
        raise ValueError("Incomplete physical FCAL cells")
    return result


def checked_direction(eta, phi):
    if not all(isinstance(x, (float, int)) and math.isfinite(x) for x in (eta, phi)):
        raise ValueError("Fixed direction requires finite eta/phi")
    if not 3.8 <= abs(eta) <= 5.0 or not -math.pi <= phi < math.pi:
        raise ValueError("Fixed direction outside declared FCAL phase space")
    return float(eta), float(phi)


def verify_direction(direction, expected_digest, eta, phi):
    if direction.get("status") != "PASS" or direction.get("expected_sha256") != expected_digest:
        raise ValueError("Fixed FCAL direction receipt not bound/passed")
    if direction.get("native_confirmation", {}).get("status") != "PASS":
        raise ValueError("Fixed direction lacks native confirmation")
    library_digest = direction.get("geometry_library_sha256") or direction.get("native_confirmation", {}).get("library_sha256")
    if not isinstance(library_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", library_digest):
        raise ValueError("Fixed direction lacks geometry-library hash binding")
    winner = direction.get("winner", {})
    a, b = checked_direction(winner.get("eta"), winner.get("phi_rad"))
    if abs(a-eta) > 1e-12 or abs(b-phi) > 1e-12:
        raise ValueError("Fixed FCAL primaries differ from prospective geometry point")


def prepare(args):
    geometry = args.geometry.resolve()
    expected = load(geometry / "expected.json")
    expected_digest = sha(geometry / "expected.json")
    cells = compile_cells(expected)
    verify_hashes(geometry, expected["export_sha256"])
    tree = ET.parse(geometry / "detector.xml")
    roots = tree.findall("detectors/detector")
    if tree.find("fields") is not None or len(roots) != 1 or roots[0].get("name") != "FCAL" or roots[0].get("id") != "10" or roots[0].get("readout") != COLLECTION:
        raise ValueError("Expected standalone FCAL-only compact with no field")
    if roots[0].get("world_material") != "FCALVacuum":
        raise ValueError("FCAL benchmark requires its vacuum world")
    pdg, mass = PARTICLES[args.particle]
    n = args.events
    if type(n) is not int or n <= 0:
        raise ValueError("Positive integer event population required")
    role = args.sample_role
    if role != "control" and n != {"angular": 10000, "calibration": 2000, "validation": 10000}[role]:
        raise ValueError("Production population differs from prospective role")
    fixed = args.fixed_eta is not None or args.fixed_phi is not None
    if role == "angular" and fixed:
        raise ValueError("Angular production requires the declared random illumination")
    if role in ("calibration", "validation") and not fixed:
        raise ValueError("Calibration/evaluation require prospectively fixed direction")
    direction = None
    if fixed:
        eta, phi = checked_direction(args.fixed_eta, args.fixed_phi)
        if args.direction_receipt is None:
            raise ValueError("Fixed primaries require native-confirmed direction receipt")
        direction = load(args.direction_receipt)
        verify_direction(direction, expected_digest, eta, phi)
    elif args.direction_receipt:
        raise ValueError("Angular sample must not carry a fixed-direction receipt")
    protocol = args.protocol.resolve()
    if not protocol.is_file():
        raise ValueError("Prospective protocol is required")
    out = args.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    names = ["detector.xml", "materials.xml", "expected.json"]
    for name in names:
        shutil.copyfile(geometry / name, out / name)
    if direction is not None:
        shutil.copyfile(args.direction_receipt, out / "direction.json"); names.append("direction.json")
        verify_direction(load(out / "direction.json"), expected_digest, eta, phi)
    rng = random.Random(args.input_seed)
    momentum = math.sqrt(ENERGY_GEV**2-mass**2)
    with (out / "particles.HEPEvt").open("w") as hepevt, (out / "truth-input.jsonl").open("w") as truth:
        for event in range(n):
            if fixed:
                eeta, ephi = eta, phi
            else:
                eeta = rng.uniform(3.8, 5.0) * (1 if rng.random() < .5 else -1)
                ephi = rng.uniform(-math.pi, math.pi)
            p = [momentum*math.cos(ephi)/math.cosh(eeta), momentum*math.sin(ephi)/math.cosh(eeta), momentum*math.tanh(eeta)]
            hepevt.write("1\n1 " + str(pdg) + " 0 0 " + " ".join(f"{x:.17g}" for x in p+[mass]) + "\n")
            truth.write(json.dumps(dict(event=event, pdg=pdg, energy_GeV=ENERGY_GEV, mass_GeV=mass,
                                        eta=eeta, phi=ephi, momentum_GeV=p), separators=(",", ":")) + "\n")
    names += ["particles.HEPEvt", "truth-input.jsonl"]
    manifest = dict(schema_version=1, sample_id=args.sample_id or f"FCAL50-{args.particle}-{role}",
        sample_role=role, particle=args.particle, pdg=pdg, mass_GeV=mass, energy_GeV=ENERGY_GEV,
        energy_definition="primary total energy", events=n, input_seed=None if fixed else args.input_seed,
        distributions=dict(abs_eta=[3.8, 5.0], sign="equal probability", phi_rad=[-math.pi, math.pi],
                           fixed=dict(eta=eta, phi_rad=phi) if fixed else None),
        expected_raw_sensitive_ids=len(cells), expected_sha256=expected_digest,
        geometry_export_sha256=expected["export_sha256"], geometry_source_sha256=expected["source_sha256"],
        source_revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        producer_sha256=sha(__file__), protocol_path=str(protocol.relative_to(ROOT)), protocol_sha256=sha(protocol),
        hashes={name: sha(out/name) for name in names}, created_at=now(),
        scope="standalone common-body raw quartz deposited energy; no optical response")
    save(out / "sample.json", manifest)
    print(json.dumps(dict(sample=manifest["sample_id"], events=n, particle=args.particle,
                          sample_sha256=sha(out/"sample.json")), indent=2))


def validate_sample(sample):
    manifest = load(sample / "sample.json")
    verify_hashes(sample, manifest["hashes"])
    expected = load(sample / "expected.json")
    cells = compile_cells(expected)
    if sha(sample/"expected.json") != manifest["expected_sha256"] or len(cells) != manifest["expected_raw_sensitive_ids"]:
        raise ValueError("FCAL sample geometry changed")
    pdg, mass = PARTICLES[manifest["particle"]]
    if manifest["pdg"] != pdg or manifest["mass_GeV"] != mass or manifest["energy_GeV"] != ENERGY_GEV:
        raise ValueError("FCAL particle/energy identity changed")
    fixed = manifest["distributions"]["fixed"]
    if fixed:
        verify_direction(load(sample/"direction.json"),manifest["expected_sha256"],fixed["eta"],fixed["phi_rad"])
    return manifest, expected, cells


def neutron_policy_from_log(log):
    pattern=r"Adding tracking cuts for neutron\s+TimeCut\(ns\)=\s*([-+0-9.eE]+)\s+KinEnergyCut\(MeV\)=\s*([-+0-9.eE]+)"
    pairs=sorted(set((float(a),float(b)) for a,b in re.findall(pattern,log)))
    observed=len(pairs)==1 and all(math.isfinite(x) and x>=0 for x in pairs[0])
    return dict(observed=observed,time_limit_ns=pairs[0][0] if observed else None,
        kinetic_energy_cut_MeV=pairs[0][1] if observed else None,
        distinct_observations=[dict(time_limit_ns=a,kinetic_energy_cut_MeV=b) for a,b in pairs],
        source="Geant4 neutron tracking-cut initialization log with explicit ns/MeV labels; no threshold changed")


def run(args):
    sample = args.sample.resolve(); manifest, expected, cells = validate_sample(sample)
    if args.events <= 0 or args.skip < 0 or args.skip+args.events > manifest["events"] or args.threads not in (1, 12):
        raise ValueError("Invalid FCAL event subset/workers")
    if not isinstance(args.seed, int) or args.seed <= 0 or not math.isfinite(args.range_cut_mm) or args.range_cut_mm <= 0 or not math.isfinite(args.max_step_mm) or args.max_step_mm < 0:
        raise ValueError("Invalid explicit FCAL transport policy")
    if not math.isfinite(args.reserve_gib) or args.reserve_gib < 0:
        raise ValueError("Invalid disk reserve")
    reserve = args.reserve_gib * 1024**3
    if shutil.disk_usage(sample).free < reserve:
        raise ValueError("Insufficient FCAL disk reserve")
    libs = [args.geometry_library.resolve(), args.audit_library.resolve()]
    library_hashes = {str(p): sha(p) for p in libs}
    if manifest["distributions"]["fixed"]:
        direction = load(sample/"direction.json")
        bound = direction.get("geometry_library_sha256") or direction.get("native_confirmation",{}).get("library_sha256")
        if bound is not None and bound != library_hashes[str(libs[0])]:
            raise ValueError("Transport geometry library differs from fixed-point native proof")
    executable = shutil.which("ddsim")
    if executable is None:
        raise ValueError("DDSim unavailable")
    out = args.output.resolve();out.mkdir(parents=True, exist_ok=False);(out/"audit").mkdir()
    env = os.environ.copy()
    env.update(NODD_FCAL_AUDIT=str(out/"audit"), NODD_FCAL_MAX_STEP_MM=format(args.max_step_mm,".17g"),
        NODD_FCAL_EXPECTED_GEOMETRY=str(sample/"expected.json"),
        NODD_FCAL_GEOMETRY_LIBRARY=str(libs[0]), NODD_FCAL_AUDIT_LIBRARY=str(libs[1]),
        NODD_FCAL_EXPECTED_RAW_IDS=str(len(cells)))
    for name in ("DD4HEP_LIBRARY_PATH","DYLD_LIBRARY_PATH","LD_LIBRARY_PATH"):
        env[name] = os.pathsep.join([*(str(p.parent) for p in libs),env.get(name,"")])
    steering = Path(__file__).with_name("steering.py")
    producer_hashes={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),steering,
        Path(__file__).with_name("Audit.cpp"),Path(__file__).with_name("CMakeLists.txt")]}
    command=[sys.executable,"-u",executable,"--compactFile",str(sample/"detector.xml"),
        "--steeringFile",str(steering),"--runType","batch","--inputFiles",str(sample/"particles.HEPEvt"),
        "--numberOfEvents",str(args.events),"--skipNEvents",str(args.skip),"--numberOfThreads",str(args.threads),
        "--random.seed",str(args.seed),"--random.enableEventSeed","--physics.list","FTFP_BERT",
        "--physics.rangecut",str(args.range_cut_mm),"--part.userParticleHandler","",
        "--outputConfig.forceEDM4HEP","--outputFile",str(out/"events.root")]
    common=dict(command=command,started_at=now(),events=args.events,skip=args.skip,seed=args.seed,threads=args.threads,
        range_cut_mm=args.range_cut_mm,max_step_mm=args.max_step_mm,reserve_bytes=reserve,
        sample_sha256=sha(sample/"sample.json"),sample_role=manifest["sample_role"],particle=manifest["particle"],pdg=manifest["pdg"],expected_sha256=manifest["expected_sha256"],protocol_sha256=manifest["protocol_sha256"],library_sha256=library_hashes,
        source_revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        source_state=subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).splitlines(),
        producer_sha256=producer_hashes,steering_sha256=sha(steering),runner_sha256=sha(__file__),ddsim_sha256=sha(executable))
    save(out/"started.json",dict(common,free_bytes=shutil.disk_usage(out).free))
    start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);disk_abort=False;last=start
    with (out/"transport.log").open("w") as log:
        with subprocess.Popen(command,env=env,cwd=out,stdout=log,stderr=subprocess.STDOUT) as child:
            while child.poll() is None:
                if shutil.disk_usage(out).free<reserve:
                    disk_abort=True;child.send_signal(signal.SIGINT)
                if time.monotonic()-last>=30:
                    last=time.monotonic();size=(out/"events.root").stat().st_size if(out/"events.root").exists()else 0
                    print(f"FCAL {manifest['particle']} {args.threads} workers: {last-start:.1f}s; ROOT {size/1e6:.1f}MB",flush=True)
                time.sleep(1)
            code=child.returncode
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    receipt=dict(common,ended_at=now(),exit_code=code,disk_abort=disk_abort,wall_seconds=time.monotonic()-start,
        cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
        output_bytes=(out/"events.root").stat().st_size if(out/"events.root").exists()else 0,
        free_bytes_after=shutil.disk_usage(out).free,log_sha256=sha(out/"transport.log"),
        producers_unchanged=all(sha(ROOT/p)==v for p,v in producer_hashes.items()),
        libraries_unchanged=all(sha(p)==v for p,v in library_hashes.items()),
        maps_audit_sha256=sha(out/"audit/maps-initialized.json")if(out/"audit/maps-initialized.json").exists()else None,
        converted_solids_sha256=sha(out/"audit/converted-solids.json")if(out/"audit/converted-solids.json").exists()else None,
        physics_policy=dict(list="FTFP_BERT",calorimeter_action="Geant4CalorimeterAction",deposition_filter="edep0",added_detector_time_window=None,neutron_tracking_cut=neutron_policy_from_log((out/"transport.log").read_text())))
    save(out/"receipt.json",receipt)
    print(json.dumps(dict(exit_code=code,events=args.events,wall_seconds=receipt["wall_seconds"],output_bytes=receipt["output_bytes"],receipt_sha256=sha(out/"receipt.json")),indent=2),flush=True)
    if code or disk_abort or not receipt["producers_unchanged"] or not receipt["libraries_unchanged"]:
        raise RuntimeError("FCAL transport failed/changed; diagnostics retained")


def verify_workers(workers,receipt):
    required=set(range(receipt["threads"])) if receipt["threads"]>1 else {-1}
    if len(workers)!=receipt["threads"] or {w["thread_id"]for w in workers}!=required or sum(w["events"]for w in workers)!=receipt["events"]:
        raise ValueError("Incomplete FCAL worker/event population")
    for w in workers:
        if w["status"]!="complete" or not w["maps_initialized_serially"] or w["maximum_abs_magnetic_field_tesla"]!=0 or len(w["sensitive_fcal"])!=2:
            raise ValueError("FCAL worker did not finish expected raw-zero-field model")
        if not any(len(r["mm"])==4 and all(math.isclose(c,receipt["range_cut_mm"],rel_tol=0.,abs_tol=1e-12) for c in r["mm"]) for r in w["region_cuts"]):
            raise ValueError("Actual FCAL production cuts differ")
        for v in w["sensitive_fcal"]:
            if v["Birks_mm_per_MeV"]!=0 or not math.isclose(v["density_g_cm3"],2.2,rel_tol=0.,abs_tol=1e-8) or(receipt["max_step_mm"]>0 and(v["max_step_mm"]is None or v["max_step_mm"]>receipt["max_step_mm"])):
                raise ValueError("FCAL worker response/step policy differs")
            cuts=v.get("region_cuts_mm")
            if not isinstance(cuts,list) or len(cuts)!=4 or any(not math.isclose(c,receipt["range_cut_mm"],rel_tol=0.,abs_tol=1e-12) for c in cuts):
                raise ValueError("Active FCAL region production cuts differ")
        if not set(("e-","e+","gamma","pi-","proton","neutron"))<=set(w["processes"]):
            raise ValueError("Incomplete FCAL process audit")
        if w.get("optical_production_processes", []) or any(p in("Cerenkov","Scintillation")for v in w["processes"].values()for p in v):
            raise ValueError("Optical production not permitted in quartz edep diagnostic")


def audit(args):
    import edm4hep  # registers persisted types
    import ROOT as PyROOT
    from podio import root_io
    sample=args.sample.resolve();directory=args.run.resolve();manifest,expected,cells=validate_sample(sample)
    receipt=load(directory/"receipt.json")
    if receipt["exit_code"] or receipt["disk_abort"] or not receipt["producers_unchanged"] or not receipt["libraries_unchanged"] or receipt["sample_sha256"]!=sha(sample/"sample.json"):
        raise ValueError("Incomplete/changed FCAL transport")
    if sha(__file__) != receipt["runner_sha256"]:
        raise ValueError("FCAL auditor source differs from the frozen launch source")
    if receipt["log_sha256"]!=sha(directory/"transport.log"):
        raise ValueError("FCAL transport log changed")
    log=(directory/"transport.log").read_text()
    if not re.search(r"\bFTFP_BERT\b",log)or not re.search(r"with seed\s+"+str(receipt["seed"])+r"\b",log):
        raise ValueError("FTFP_BERT or initial RNG seed not observed")
    maps=load(directory/"audit/maps-initialized.json");converted=load(directory/"audit/converted-solids.json")
    if maps["status"]!="PASS"or maps["thread_id"]>=0 or maps["raw_sensitive_ids"]!=len(cells)or maps["native_contexts_checked"]!=len(cells)or receipt["maps_audit_sha256"]!=sha(directory/"audit/maps-initialized.json"):
        raise ValueError("FCAL serial map gate failed/changed")
    if converted["status"]!="PASS"or len(converted["solids"])!=2 or any(s["mismatches"]or s["probes"]<10000 for s in converted["solids"])or receipt["converted_solids_sha256"]!=sha(directory/"audit/converted-solids.json"):
        raise ValueError("FCAL converted-solid gate failed/changed")
    worker_paths=sorted((directory/"audit").glob("worker-*.json"));workers=[load(p)for p in worker_paths];verify_workers(workers,receipt)
    neutron_policy=neutron_policy_from_log(log)
    if receipt["physics_policy"]["neutron_tracking_cut"]!=neutron_policy:
        raise ValueError("FCAL neutron policy differs from transport log")
    if any("nKiller" in w["processes"]["neutron"] for w in workers) and not neutron_policy["observed"]:
        raise ValueError("Registered neutron tracking cutoff lacks actual numeric log observation")
    observed={};observer_paths=sorted((directory/"audit").glob("events-*.jsonl"))
    for p in observer_paths:
        with p.open() as stream:
            for line in stream:
                row=json.loads(line)
                if row["event"]in observed:raise ValueError("Duplicate native FCAL event")
                observed[row["event"]]=row
    required=set(range(receipt["skip"],receipt["skip"]+receipt["events"]))
    if set(observed)!=required:raise ValueError("Incomplete native FCAL event set")
    with (sample/"truth-input.jsonl").open() as stream:
        truth=[json.loads(l)for l in stream]
    if len(truth)!=manifest["events"]or any(t["event"]!=i for i,t in enumerate(truth)):
        raise ValueError("Incomplete generated FCAL primary ledger")
    output=directory/"event-summary.jsonl"
    if output.exists()or(directory/"readback.json").exists():raise ValueError("Refusing successful FCAL audit overwrite")
    temporary=directory/f"event-summary.partial-{time.time_ns()}.jsonl"
    seen=set();total_hits=0;max_position=0.;max_primary=dict(momentum_GeV=0.,energy_GeV=0.,eta=0.,phi=0.)
    max_closure=dict(step_native_GeV=0.,native_saved_GeV=0.,native_saved_cell_GeV=0.,population_GeV=0.,side_GeV=0.)
    with temporary.open("w") as stream:
        for frame in root_io.Reader(str(directory/"events.root")).get("events"):
            header,=frame.get("EventHeader");event=int(header.getEventNumber())
            if int(header.getRunNumber())!=0 or event not in required or event in seen:
                raise ValueError("Unexpected/repeated saved FCAL primary ID")
            seen.add(event);primary,=[p for p in frame.get("MCParticles")if p.getGeneratorStatus()==1]
            if primary.getPDG()!=manifest["pdg"]or tuple((primary.getVertex().x,primary.getVertex().y,primary.getVertex().z))!=(0.,0.,0.):
                raise ValueError("Saved FCAL primary species/vertex differs")
            p=primary.getMomentum();momentum=[float(p.x),float(p.y),float(p.z)]
            energy=float(primary.getEnergy());eta=math.asinh(p.z/math.hypot(p.x,p.y));phi=math.atan2(p.y,p.x);ref=truth[event]
            errors=dict(momentum_GeV=max(abs(a-b)for a,b in zip(momentum,ref["momentum_GeV"])),energy_GeV=abs(energy-ref["energy_GeV"]),eta=abs(eta-ref["eta"]),phi=abs((phi-ref["phi"]+math.pi)%(2*math.pi)-math.pi))
            if any(v>(1e-7 if k.endswith("GeV")else 1e-9)for k,v in errors.items()):raise ValueError("Saved FCAL primary four-vector differs")
            if abs(float(primary.getMass())-manifest["mass_GeV"])>1e-8:raise ValueError("Saved primary mass differs")
            for k,v in errors.items():max_primary[k]=max(max_primary[k],v)
            native=observed[event];native_cells={int(k):float(v)for k,v in native["native_cells"]}
            if len(native_cells)!=native["native_hit_count"]:raise ValueError("Native per-cell keys/count differ")
            pop=[[],[]];side=[[],[]];towers={};saved={};bit_rows=[];cell_error=0.
            for hit in frame.get(COLLECTION):
                cell=int(hit.getCellID());value=float(hit.getEnergy());fields=decode_cell(cell)
                if cell not in cells or cell in saved or not math.isfinite(value)or value<=0:
                    raise ValueError("Invalid/duplicate saved physical FCAL fibre")
                pos=hit.getPosition();position=[float(pos.x),float(pos.y),float(pos.z)]
                if not all(math.isfinite(x)for x in position):raise ValueError("Nonfinite saved FCAL position")
                error=max(abs(a-b)for a,b in zip(position,cells[cell]["centre_mm"]))
                if error>.001:raise ValueError("Saved FCAL hit centre differs from original physical quartz core")
                max_position=max(max_position,error);saved[cell]=value;pop[fields["population"]].append(value);side[fields["side"]-1].append(value)
                tower=f"side{fields['side']}/ring{fields['ring']}/sector{fields['sector']}"
                towers.setdefault(tower, []).append(value)
                bit_rows.append((cell,value,*position))
            if set(saved)!=set(native_cells):raise ValueError("Native/saved FCAL cell sets differ")
            for cell,value in saved.items():
                delta=abs(value-native_cells[cell]);cell_error=max(cell_error,delta)
                if delta>1e-10+2e-6*abs(native_cells[cell]):raise ValueError("Native/saved FCAL fibre energy differs beyond float persistence")
            sums=[math.fsum(v)for v in pop];sides=[math.fsum(v)for v in side];signal=math.fsum(saved.values());total_hits+=len(saved)
            closures=dict(step_native_GeV=abs(native["step_energy_GeV"]-native["native_hit_energy_GeV"]),native_saved_GeV=abs(signal-native["native_hit_energy_GeV"]),native_saved_cell_GeV=cell_error,population_GeV=max(abs(a-b)for a,b in zip(sums,native["native_population_energies_GeV"])),side_GeV=max(abs(a-b)for a,b in zip(sides,native["native_side_energies_GeV"])))
            if any(v>1e-7+2e-6*signal for v in closures.values()):raise ValueError("FCAL event/population/side energy closure failed")
            for k,v in closures.items():max_closure[k]=max(max_closure[k],v)
            tower_sums={k:math.fsum(v) for k,v in towers.items()}
            native_towers=native["native_tower_energies_GeV"]
            if set(tower_sums)!=set(native_towers) or any(abs(v-native_towers[k])>1e-7+2e-6*signal for k,v in tower_sums.items()):
                raise ValueError("Native/saved FCAL tower closure failed")
            row=dict(event=event,pdg=manifest["pdg"],energy_GeV=energy,eta=eta,phi=phi,signal_GeV=signal,sensitive_energy_GeV=signal,response=signal/energy,
                by_population_GeV=dict(L=sums[0],S=sums[1]),by_side_GeV=dict(positive=sides[0],negative=sides[1]),by_tower_GeV=tower_sums,counts=dict(FCALHits=len(saved)),
                cells_sha256=hashlib.sha256(b"".join(struct.pack("<Qdddd",*r)for r in sorted(bit_rows))).hexdigest(),
                begin_event_rng_seed=native["begin_event_rng_seed"],end_event_rng_seed=native["end_event_rng_seed"],
                observer={k:native[k]for k in("step_energy_GeV","native_hit_energy_GeV","positive_sensitive_steps","world_escape_kinetic_GeV")})
            stream.write(json.dumps(row,separators=(",", ":"))+"\n")
    if seen!=required:raise ValueError("Incomplete saved FCAL primary population")
    root_file=PyROOT.TFile.Open(str(directory/"events.root"),"READ")
    if not root_file or root_file.IsZombie()or root_file.Get("events").GetEntries()!=len(seen):raise ValueError("ROOT FCAL count/file mismatch")
    compression=dict(algorithm=int(root_file.GetCompressionAlgorithm()),level=int(root_file.GetCompressionLevel()));root_file.Close()
    temporary.replace(output)
    seeds={name:Counter(row[name]for row in observed.values())for name in("begin_event_rng_seed","end_event_rng_seed")}
    seed_audit={name:dict(unique=len(c),repeated_values={str(k):v for k,v in c.items()if v>1})for name,c in seeds.items()}
    proof=dict(status="PASS",events=len(seen),event_ids=dict(min=min(seen),max=max(seen)),saved_hits=total_hits,
        maximum_input_errors=max_primary,maximum_saved_position_error_mm=max_position,position_tolerance_mm=.001,
        maximum_energy_closure_GeV=max_closure,internal_event_seed_audit=seed_audit,
        seed_scope="Observed engine getSeed values at event begin/end; duplicates retained, not a proof of statistically independent random streams",
        compression=compression,sample=manifest,sample_sha256=receipt["sample_sha256"],sample_role=manifest["sample_role"],particle=manifest["particle"],pdg=manifest["pdg"],expected_sha256=manifest["expected_sha256"],protocol_sha256=manifest["protocol_sha256"],physics_policy=receipt["physics_policy"],workers=workers,maps_audit=maps,converted_solids_audit=converted,
        root_sha256=sha(directory/"events.root"),event_summary_sha256=sha(output),receipt_sha256=sha(directory/"receipt.json"),
        audit_sha256=sha(__file__),transport_runner_sha256=receipt["runner_sha256"],auditor_matches_launch_source=sha(__file__)==receipt["runner_sha256"],
        worker_audit_sha256={p.name:sha(p)for p in worker_paths},observer_sha256={p.name:sha(p)for p in observer_paths},
        scope="All generated/native/saved primary IDs and all physical fibre IDs/centres plus step/native/saved per-cell deposited energy; no optical response",
        leakage_scope="World-boundary escaped kinetic energy only; not FCAL-boundary leakage or complete energy balance")
    save(directory/"readback.json",proof)
    print(json.dumps({k:proof[k]for k in("status","events","saved_hits","maximum_input_errors","maximum_saved_position_error_mm","maximum_energy_closure_GeV","internal_event_seed_audit","receipt_sha256","event_summary_sha256")},indent=2))


def compare(args):
    rows=[];receipts=[]
    for path in(args.first,args.second):
        proof=load(path/"readback.json")
        if proof["status"]!="PASS"or proof["event_summary_sha256"]!=sha(path/"event-summary.jsonl"):
            raise ValueError("Comparison requires unchanged audited FCAL ledgers")
        if proof.get("receipt_sha256") != sha(path/"receipt.json"):
            raise ValueError("Comparison transport receipt changed")
        receipt=load(path/"receipt.json")
        if receipt["exit_code"] or receipt["disk_abort"] or not receipt["producers_unchanged"] or not receipt["libraries_unchanged"]:
            raise ValueError("Comparison transport did not finish unchanged")
        receipts.append(receipt)
        with (path/"event-summary.jsonl").open() as stream:
            ledger=[json.loads(line) for line in stream]
        indexed={r["event"]:r for r in ledger}
        if len(indexed) != len(ledger):
            raise ValueError("Duplicate FCAL comparison primary IDs")
        rows.append(indexed)
    if {r["threads"] for r in receipts}!={1,12}:
        raise ValueError("Comparison requires serial and twelve-worker runs")
    for key in ("sample_sha256","seed","events","skip","range_cut_mm","max_step_mm","library_sha256","producer_sha256","physics_policy"):
        if receipts[0][key]!=receipts[1][key]:
            raise ValueError("FCAL comparison source/primary/physics identity differs: "+key)
    if set(rows[0])!=set(rows[1]):raise ValueError("FCAL comparison primary sets differ")
    if any(any(rows[0][i][key]!=rows[1][i][key] for key in ("pdg","energy_GeV","eta","phi")) for i in rows[0]):
        raise ValueError("FCAL comparison primary four-vectors differ")
    changed=[i for i in rows[0]if rows[0][i]["cells_sha256"]!=rows[1][i]["cells_sha256"]]
    result=dict(status="PASS"if not changed else"FAIL",events=len(rows[0]),mismatched_events=changed,
        scope="Exact persisted fibreID/energy/global-position bits by primary ID",source_readback_sha256=[sha(p/"readback.json")for p in(args.first,args.second)])
    if args.output:save(args.output,result)
    print(json.dumps(result,indent=2))
    if changed:raise ValueError("Serial/twelve-worker FCAL saved cells differ")


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="stage",required=True)
    p=sub.add_parser("prepare");p.add_argument("--geometry",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--particle",choices=PARTICLES,required=True);p.add_argument("--events",type=int,default=10000);p.add_argument("--input-seed",type=int,default=20261202)
    p.add_argument("--sample-role",choices=("angular","calibration","validation","control"),default="angular");p.add_argument("--sample-id")
    p.add_argument("--fixed-eta",type=float);p.add_argument("--fixed-phi",type=float);p.add_argument("--direction-receipt",type=Path);p.add_argument("--protocol",type=Path,default=PROTOCOL)
    p=sub.add_parser("run")
    for name in("sample","output","geometry-library","audit-library"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--events",type=int,default=10000);p.add_argument("--skip",type=int,default=0);p.add_argument("--threads",type=int,default=12)
    p.add_argument("--seed",type=int,required=True);p.add_argument("--range-cut-mm",type=float,default=.7);p.add_argument("--max-step-mm",type=float,default=5.);p.add_argument("--reserve-gib",type=float,default=30.)
    p=sub.add_parser("audit");p.add_argument("--sample",type=Path,required=True);p.add_argument("--run",type=Path,required=True)
    p=sub.add_parser("compare");p.add_argument("--first",type=Path,required=True);p.add_argument("--second",type=Path,required=True);p.add_argument("--output",type=Path)
    args=parser.parse_args();globals()[args.stage](args)


if __name__=="__main__":main()
