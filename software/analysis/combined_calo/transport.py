"""Matched primary pilot for the isolated ADR-012 combined calorimeters."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORK = ROOT/"build/showers"
SOURCE = ROOT/"docs/validation/combined-calo/results.json"
# These are global pointing directions, not finite angular bins.
POINTS = [
    ("bulk", .3, 10.), ("exit", .94, 10.), ("shoulder", 1.65, 10.),
    ("bridge", 3.4, 10.), ("seam", 3.4, 90.), ("near", 3.4, 90.21),
    ("endcap", 2.5, 10.), ("inner", 3.2, 10.), ("outer", 3.6, 10.),
    ("core", 4., 10.), ("aperture", 5., 10.), ("sector", .94, 11.25)]
MASS = {11: .00051099895, 22: 0., -211: .13957039}
SEED = 17261217
MIRROR_SEED = SEED+1
MIRROR_POINTS = ("inner", "bridge", "outer", "core", "aperture")


def sha(p):
    with p.open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024**2), b""):
            h.update(chunk)
        return h.hexdigest()


def write(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")


def primaries(repeats):
    rows = []
    for replicate in range(repeats):
        for energy in (50, 10, 80):
            for sign in (1, -1):
                for name, eta, phi in POINTS:
                    for pdg, mass in MASS.items():
                        p = math.sqrt(energy**2-mass**2)
                        pt = p/math.cosh(eta)
                        rows.append(dict(event=len(rows), point=name, replicate=replicate,
                            pdg=pdg, energy_GeV=energy, eta=sign*eta, phi_deg=phi,
                            momentum_GeV=p, px=pt*math.cos(math.radians(phi)),
                            py=pt*math.sin(math.radians(phi)), pz=p*math.tanh(sign*eta)))
    return rows


def mirror_primaries(repeats):
    """Post-pilot check. Cross physical end with local azimuth at fresh seeds."""
    result = []
    for row in primaries(repeats):
        if row["energy_GeV"] == 50 and row["pdg"] == 11 and row["point"] in MIRROR_POINTS:
            for sign in (1, -1):
                result.append(dict(row, event=len(result), py=sign*row["py"], phi_deg=sign*row["phi_deg"]))
    return result


def prepare(repeats, mirror=False):
    if repeats < 1:
        raise ValueError("Nonpositive repeat count")
    folder = WORK/("mirror-sample" if mirror else "sample")
    folder.mkdir(parents=True)
    rows = mirror_primaries(repeats) if mirror else primaries(repeats)
    write(folder/"primaries.json", rows)
    with (folder/"particles.HEPEvt").open("w") as f:
        for r in rows:
            values = [r["px"], r["py"], r["pz"], MASS[r["pdg"]]]
            print("1\n1", r["pdg"], "0 0", *(format(x, ".17g") for x in values), file=f)
    write(folder/"sample.json", dict(events=len(rows), repeats=repeats, seed=MIRROR_SEED if mirror else SEED,
          sha256={p.name: sha(p) for p in folder.iterdir()}))
    print(len(rows), "primaries per geometry")


def bind_data(env, base):
    # Use exactly the data versions requested by the active Geant4 build.
    output = subprocess.check_output(["geant4-config", "--datasets"], text=True)
    bound = {}
    for line in output.splitlines():
        name, var, default = line.split(maxsplit=2)
        path = base/Path(default).name
        if not path.is_dir() or not any(path.iterdir()):
            raise FileNotFoundError(path)
        env[var] = str(path.resolve())
        bound[name] = path.name
    if len(bound) != 12:
        raise ValueError("Expected twelve Geant4 data packages")
    env["GEANT4_DATA_DIR"] = str(base.resolve())
    return bound


def run(args):
    tag = args.option
    geometry = ROOT/"build/combined"/tag
    mirror = args.label == "mirror"
    inputs = WORK/("mirror-sample" if mirror else "sample")
    seed = MIRROR_SEED if mirror else SEED
    sample = json.loads((inputs/"sample.json").read_text())
    events = args.events if args.events is not None else sample["events"]
    if not 1 <= args.workers <= events <= sample["events"] or not 0 < args.step <= 5:
        raise ValueError("Invalid event/worker count or maximum step")
    for name, digest in sample["sha256"].items():
        if sha(inputs/name) != digest:
            raise ValueError("Primary input changed")
    expected = json.loads(SOURCE.read_text())["cases"][tag]
    hashes = {}
    for name in ("detector.xml", "materials.xml"):
        p = geometry/name
        hashes[name] = sha(p)
        if hashes[name] != expected["sha256"][str(p.relative_to(ROOT))]:
            raise ValueError("Not the recorded #169 compact")
    env = os.environ.copy()
    datasets = bind_data(env, args.data)
    ext = ".dylib" if sys.platform == "darwin" else ".so"
    libs = [ROOT/"build"/(name+ext) for name in ("e600/ec/libnODDLArBarrelPrototype",
            "e600/ec/libnODDLArEndcapPrototype", "e600/hc/libnODDHCALResponsePrototype",
            "combined/fc/libnODDCombinedForward", "showers/plugin/libnODDCombinedResponseAudit")]
    env["NODD_MIDPOINT"] = str(int(args.diagnostic))
    if args.diagnostic:
        libs[-1] = WORK/"midpoint"/libs[-1].name
    folder = WORK/args.label/tag
    folder.mkdir(parents=True)
    audit = folder/"audit"
    audit.mkdir()
    env.update(NODD_COMBINED_AUDIT=str(audit), NODD_COMBINED_MAX_STEP_MM=str(args.step),
               NODD_COMBINED_LIBS=os.pathsep.join(map(str, libs)),
               NODD_COMBINED_AUDIT_LIBRARY=str(libs[-1]),
               NODD_COMBINED_FORWARD_IDS=str(expected["audit"]["15"]["physical_sensitive"]))
    for key in ("DD4HEP_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "LD_LIBRARY_PATH"):
        env[key] = os.pathsep.join([*(str(p.parent) for p in libs), env.get(key, "")])
    ddsim = Path(shutil.which("ddsim"))
    command = [sys.executable, "-u", str(ddsim), "--compactFile", str(geometry/"detector.xml"),
        "--steeringFile", str(HERE/"steering.py"), "--runType", "batch",
        "--inputFiles", str(inputs/"particles.HEPEvt"), "--numberOfEvents", str(events),
        "--numberOfThreads", str(args.workers), "--random.seed", str(seed), "--random.enableEventSeed",
        "--physics.list", "FTFP_BERT", "--physics.rangecut", str(args.cut),
        "--part.userParticleHandler", "", "--outputConfig.forceEDM4HEP",
        "--outputFile", str(folder/"events.root")]
    sources = [HERE/name for name in ("transport.py", "steering.py", "Audit.cpp", "CMakeLists.txt")]
    if args.diagnostic:
        sources.append(HERE/"Midpoint.cpp")
    record = dict(diagnostic=args.diagnostic, option=tag, events=events, workers=args.workers, seed=seed, cut_mm=args.cut,
        active_step_mm=args.step, physics="FTFP_BERT", datasets=datasets, compact=hashes,
        geant4=subprocess.check_output(["geant4-config", "--version"], text=True).strip(),
        sha256={p.name: sha(p) for p in [*libs, *sources, ddsim, inputs/"sample.json"]},
        revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
    write(folder/"started.json", record)
    start = time.monotonic()
    with (folder/"transport.log").open("w") as log:
        result = subprocess.run(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    record.update(exit_code=result.returncode, wall_s=time.monotonic()-start,
                  cpu_s=usage.ru_utime+usage.ru_stime, log_sha256=sha(folder/"transport.log"))
    if (folder/"events.root").is_file():
        record.update(root_sha256=sha(folder/"events.root"), root_bytes=(folder/"events.root").stat().st_size)
    write(folder/"run.json", record)
    if result.returncode:
        raise SystemExit(result.returncode)
    print(tag, events, record["wall_s"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode", required=True)
    generate = sub.add_parser("prepare")
    generate.add_argument("--repeats", default=12, type=int)
    generate.add_argument("--mirror", action="store_true")
    launch = sub.add_parser("run")
    launch.add_argument("option", choices=["F1", "F0"])
    launch.add_argument("label")
    launch.add_argument("--data", type=Path, required=True)
    launch.add_argument("--workers", type=int, default=8)
    launch.add_argument("--diagnostic", action="store_true")
    launch.add_argument("--events", type=int)
    launch.add_argument("--step", type=float, default=5.)
    launch.add_argument("--cut", type=float, default=.7)
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.repeats, args.mirror)
    else:
        run(args)
