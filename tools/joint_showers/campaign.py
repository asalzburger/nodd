"""Matched 50 GeV DDSim study. Run once per world and label."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/"tools/joint_transport"))
import pilot
from native import WORK, sha, systems

SEED = 21261222
PDG = (11, 22, -211)
REPEATS = 32
POINTS = [
    ("bundle", 2.245, 346.25), ("utility", 2.245, 8.86),
    ("panel", math.asinh(3650/850), 31.359686254696065),
    ("barrel", .94, 11.25), ("barrel_low", .94, 11.), ("barrel_high", .94, 11.5),
    ("barrel_bulk", .94, 5.625),
]
# F1 is rotated by pi about x at negative z. Match LOCAL phi at these points.
for tag, eta, offset in [("collar",3.4,.30), ("overlap",4.,1.5), ("core",5.,2.)]:
    POINTS.extend([(tag,eta,90.),(tag+"_low",eta,90.-offset),
                   (tag+"_high",eta,90.+offset),(tag+"_bulk",eta,10.)])
BLOCK = len(POINTS)*2*len(PDG)


def primaries(repeats):
    rows = []
    for repeat in range(repeats):
        for name, eta, angle in POINTS:
            for side in (1,-1):
                phi = (angle if eta<3 or side>0 else 360-angle)
                for pdg in PDG:
                    p = math.sqrt(50**2-pilot.MASS[pdg]**2)
                    pt = p/math.cosh(eta)
                    rows.append(dict(event=len(rows), repeat=repeat, point=name, pdg=pdg,
                                     energy_GeV=50, eta=side*eta, phi_deg=phi, momentum_GeV=p,
                                     px=pt*math.cos(math.radians(phi)),py=pt*math.sin(math.radians(phi)),
                                     pz=side*p*math.tanh(eta)))
    return rows


def receipt(folder):
    run=json.loads((folder/"run.json").read_text())
    log=(folder/"transport.log").read_text(errors="replace")
    pilot.check_winding(log)
    run["diagnostics"]={msg:log.count(msg) for msg in
                        ("G4Exception","GeomNav","Stuck","FATAL","Error in <","ERROR")}
    seeds={}
    for event,initial,seed in re.findall(r"eventID=(\d+), runID=0 initialSeed=(\d+), newSeed=(\d+)",log):
        if int(initial)!=SEED or (int(event) in seeds and seeds[int(event)]!=int(seed)):
            raise ValueError("Seed mismatch")
        seeds[int(event)]=int(seed)
    if set(seeds)!=set(range(run["events"])) or len(set(seeds.values()))!=len(seeds):
        raise ValueError("Missing or repeated event seeds")
    pilot.write(folder/"seeds.json",[seeds[k] for k in range(len(seeds))])
    for f in [folder/"seeds.json",folder/"transport.log",*folder.glob("flow-*.jsonl")]:
        run["sha256"][f.name]=sha(f)
    run["root_bytes"]=(folder/"events.root").stat().st_size
    run["folder_bytes"]=sum(p.stat().st_size for p in folder.iterdir() if p.is_file())
    pilot.write(folder/"receipt.json",run)
    print(run["diagnostics"],"ROOT MiB",round(run["root_bytes"]/2**20,2),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices="ABC")
    parser.add_argument("label")
    parser.add_argument("--repeats",type=int,default=REPEATS)
    parser.add_argument("--workers",type=int,default=12)
    args=parser.parse_args()
    if not 1<=args.repeats<=REPEATS or not 1<=args.workers<=16:
        parser.error("Invalid worker or repeat count")
    rows=primaries(args.repeats)
    plugin=ROOT/"build/showers/plugin"/("libnODDShowerScore"+(".dylib" if sys.platform=="darwin" else ".so"))
    extra=[HERE/name for name in ("CMakeLists.txt","Score.cpp","observe.py","campaign.py")]
    pilot.launch(args.case,args.label,len(rows),args.workers,None,20*pilot.GIB,sample=rows,
                 seed=SEED,steering=HERE/"observe.py",extra_libs=[plugin],extra_sources=extra)
    receipt(WORK/"runs"/args.label/args.case)
