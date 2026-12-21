"""Matched zero-field 50 GeV joint smoke test. Run one case per process."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from native import ROOT, WORK, inputs, systems, sha

sys.path.insert(0, str(ROOT))
from software.analysis.combined_calo.transport import bind_data, write

HERE = Path(__file__).resolve().parent
SEED = 21261221
MASS = {13: .1056583755, 11: .00051099895, 22: 0., -211: .13957039}
# Global phi in degrees, on both ends. Exact seam as a diagnostic only.
POINTS = [
    ("bulk", .30, 10.), ("gain", .98, 10.), ("sector", .94, 11.25),
    ("barrel", 1.06, 10.), ("exit", 1.35, 10.), ("shoulder", 1.65, 10.),
    ("panel", math.asinh(3650/850), 31.359686254696065),
    ("bundle", 2.245, 346.25), ("utility", 2.245, 8.86),
    ("endcap", 2.5, 10.), ("inner", 3.2, 10.), ("collar", 3.4, 10.),
    ("mirror", 3.4, -10.), ("seam", 3.4, 90.), ("outer", 3.6, 10.), ("core", 4., 10.)]
GIB = 1 << 30


def primaries():
    rows = []
    for name, eta, phi in POINTS:
        for sign in (1, -1):
            for pdg, mass in MASS.items():
                p = math.sqrt(50**2-mass**2)
                pt = p/math.cosh(eta)
                rows.append(dict(event=len(rows), point=name, pdg=pdg, energy_GeV=50,
                                 eta=sign*eta, phi_deg=phi, momentum_GeV=p,
                                 px=pt*math.cos(math.radians(phi)),
                                 py=pt*math.sin(math.radians(phi)), pz=p*math.tanh(sign*eta)))
    return rows


def space(folder, reserve):
    free = shutil.disk_usage(folder).free
    if free < reserve:
        raise RuntimeError(f"Free space {free/GIB:.2f} GiB below reserve {reserve/GIB:.2f} GiB")
    return free


def monitor(command, folder, env, reserve):
    start = time.monotonic()
    with (folder/"transport.log").open("x") as log, (folder/"storage.jsonl").open("x") as stats:
        minimum = space(folder, reserve)
        with subprocess.Popen(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT) as child:
            try:
                while True:
                    free = shutil.disk_usage(folder).free
                    minimum = min(minimum, free)
                    size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
                    print(json.dumps(dict(seconds=round(time.monotonic()-start, 2), free=free,
                                          output_bytes=size)), file=stats, flush=True)
                    if free < reserve:
                        raise RuntimeError("Storage reserve breached, stopping DDSim")
                    if child.poll() is not None:
                        break
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        pass
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        child.kill()
    return dict(exit_code=child.returncode, seconds=time.monotonic()-start, minimum_free=minimum)


def check_winding(log):
    # ROOT can repair a malformed input yet still return exit code zero.
    if "TGeoArb8::ComputeTwist" in log or "Vertices must be defined clockwise" in log:
        raise ValueError("ROOT reported invalid Arb8 winding, inspect transport.log")


def launch(case, label, events, workers, data, reserve, regional=True, *,
           sample=None, seed=SEED, steering=HERE/"steering.py", extra_libs=(), extra_sources=()):
    space(WORK, reserve)
    directory, files, libs = inputs(case)
    verified = WORK/"checks"/case
    # A short serial commissioning prefix can run alongside the long overlap
    # scans. Never accept the main sample without a matching native receipt.
    prefix = sample is None and workers==1 and events<=16
    check = None if prefix else json.loads((verified/"verified.json").read_text())
    if not prefix and (check != dict(case=case, compact=files, systems=systems(case),
                      libraries={p.name:sha(p) for p in libs})
            or json.loads((verified/"overlaps.json").read_text())["findings"]):
        raise ValueError("Native validation is stale or failed")
    inputs_rows = primaries() if sample is None else sample
    if not 1 <= workers <= events <= len(inputs_rows) or not label.isidentifier():
        raise ValueError("Invalid label or counts")
    env = os.environ.copy()
    env.pop("JOINT_REGION",None)
    if regional:
        env["JOINT_REGION"] = "1"
    if data is None:
        rows = subprocess.check_output(["geant4-config","--datasets"],text=True).splitlines()
        data = Path(rows[0].split(maxsplit=2)[2]).parent
    datasets = bind_data(env, data)
    folder = WORK/"runs"/label/case
    folder.mkdir(parents=True)
    write(folder/"systems.json", systems(case))
    write(folder/"primaries.json", inputs_rows[:events])
    with (folder/"particles.HEPEvt").open("x") as f:
        for r in inputs_rows[:events]:
            values = [r["px"],r["py"],r["pz"],MASS[r["pdg"]]]
            print("1\n1", r["pdg"], "0 0", *(format(x,".17g") for x in values), file=f)
    libs.append(WORK/"plugin"/("libnODDJointAudit"+libs[0].suffix))
    libs.extend(extra_libs)
    env.update(JOINT_AUDIT=str(folder), JOINT_LIBS=os.pathsep.join(map(str,libs)))
    for key in ("DD4HEP_LIBRARY_PATH","DYLD_LIBRARY_PATH","LD_LIBRARY_PATH"):
        env[key] = os.pathsep.join([*(str(p.parent) for p in libs), env.get(key,"")])
    ddsim = Path(shutil.which("ddsim"))
    cmd = [sys.executable, "-u", str(ddsim), "--compactFile", str(directory/"detector.xml"),
           "--steeringFile", str(steering), "--runType", "batch",
           "--inputFiles", str(folder/"particles.HEPEvt"), "--numberOfEvents", str(events),
           "--numberOfThreads", str(workers), "--random.seed", str(seed), "--random.enableEventSeed",
           "--physics.list", "FTFP_BERT", "--physics.rangecut", "0.7",
           "--part.userParticleHandler", "", "--outputConfig.forceEDM4HEP",
           "--outputFile", str(folder/"events.root")]
    sources = [HERE/n for n in ("pilot.py","steering.py","Audit.cpp","geometry.py","native.py")]
    sources.extend(extra_sources)
    record = dict(carrier_region=regional, serial_prefix=prefix, case=case, events=events, workers=workers, seed=seed, cut_mm=.7,
                  physics="FTFP_BERT", datasets=datasets, compact=files, reserve=reserve,
                  geant4=subprocess.check_output(["geant4-config","--version"],text=True).strip(),
                  sha256={p.name:sha(p) for p in [*libs,*sources,ddsim,folder/"primaries.json",
                                                   folder/"particles.HEPEvt",folder/"systems.json"]})
    record["revision"] = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    write(folder/"started.json",record)
    record.update(monitor(cmd, folder, env, reserve))
    for p in [folder/"events.root",folder/"maps.json",*folder.glob("events-*.jsonl")]:
        if p.is_file():
            record["sha256"][p.name] = sha(p)
    write(folder/"run.json",record)
    if record["exit_code"]:
        raise SystemExit("DDSim failed, inspect "+str(folder/"transport.log"))
    check_winding((folder/"transport.log").read_text(errors="replace"))
    print(label, case, events, record["seconds"], record["minimum_free"]/GIB, "GiB free minimum")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices="ABC")
    parser.add_argument("label")
    parser.add_argument("--events",type=int,default=128)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--data",type=Path)
    parser.add_argument("--reserve-gib",type=int,default=20)
    parser.add_argument("--single-region",action="store_true")
    args = parser.parse_args()
    if args.reserve_gib<1:
        parser.error("Set a positive free space reserve")
    launch(args.case,args.label,args.events,args.workers,args.data,args.reserve_gib*GIB,not args.single_region)
