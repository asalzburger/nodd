"""Produce matched Geant4 geantino runs from the checked PR #180 compacts."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"tools/joint_transport"))
from native import WORK, inputs, sha, systems
from pilot import GIB, POINTS, SEED, bind_data, check_winding, monitor, space, write

BASE = ROOT/"build/budget"
N = 1000
TARGETS = list(POINTS) + [
    ("sector_lo", .94, 11.225), ("sector_hi", .94, 11.275),
    ("seam_lo", 3.4, 89.975), ("seam_hi", 3.4, 90.025),
    ("endcap_far", 4.75, 10.), ("transition", 1.45, 10.),
    ("bundle_lo", 2.245, 344.), ("bundle_hi", 2.245, 348.5),
]


def grid(mode):
    if mode=="production":
        return np.concatenate((grid("grid"),grid("targets")))
    if mode=="grid":
        a = (np.arange(N//2,dtype=float)+.5)*(10/N)
        eta = np.repeat(np.r_[-a[::-1],a],N)
        phi = np.tile((np.arange(N,dtype=float)+.5)*(360/N),N)
    else:
        eta,phi = np.array([(sign*e,p) for _,e,p in TARGETS for sign in (1,-1)]).T
        for e,center in ((.94,11.25),(3.4,90.)):
            offsets = np.arange(-50,51)*.01
            for sign in (1,-1):
                eta=np.r_[eta,np.full(len(offsets),sign*e)]
                phi=np.r_[phi,center+offsets]
        if mode=="smoke":
            i = np.arange(4096)
            eta = np.r_[eta, (i//64+.5)*(10/64)-5]
            phi = np.r_[phi, (i%64+.5)*(360/64)]
    angle = np.deg2rad(phi)
    return np.column_stack((np.cos(angle)/np.cosh(eta), np.sin(angle)/np.cosh(eta), np.tanh(eta)))


def launch(args):
    case = args.case
    BASE.mkdir(parents=True,exist_ok=True)
    space(BASE,20*GIB)
    root,compact,libs = inputs(case)
    verified = WORK/"checks"/case
    matches = dict(case=case,compact=compact,systems=systems(case),libraries={p.name:sha(p) for p in libs})
    if (json.loads((verified/"verified.json").read_text())!=matches or
        json.loads((verified/"overlaps.json").read_text())["findings"]):
        raise ValueError("A successful, current native screen is required")
    folder = BASE/args.label/case
    folder.mkdir(parents=True)
    unit = grid(args.mode)
    unit.astype("<f8").tofile(folder/"directions.bin")
    exe=BASE/args.build/"nodd-material"
    job=dict(xml=str(root/"detector.xml"),libraries=[str(p) for p in libs],case=case,
             systems=systems(case),threads=args.threads,events=len(unit),region=not args.single_region)
    write(folder/"job.json",job)
    env=os.environ.copy()
    for key in ("DD4HEP_LIBRARY_PATH","DYLD_LIBRARY_PATH","LD_LIBRARY_PATH"):
        env[key]=os.pathsep.join([*(str(p.parent) for p in libs),env.get(key,"")])
    definitions=subprocess.check_output(["geant4-config","--datasets"],text=True).splitlines()
    datasets=bind_data(env,Path(definitions[0].split(maxsplit=2)[2]).parent)
    record=dict(**matches, revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                mode=args.mode,threads=args.threads,events=len(unit),region=job["region"],seed=SEED,
                reserve=20*GIB,geant4=subprocess.check_output(["geant4-config","--version"],text=True).strip(),
                datasets=datasets,numpy=np.__version__,sha256={p.name:sha(p) for p in
                (HERE/"campaign.py",HERE/"Scan.cpp",HERE/"CMakeLists.txt",exe,folder/"directions.bin",verified/"overlaps.json")})
    write(folder/"started.json",record)
    record.update(monitor([str(exe),"job.json"],folder,env,record["reserve"]))
    log=(folder/"transport.log").read_text(errors="replace")
    record["messages"]={s:log.count(s) for s in ("TGeoArb8::ComputeTwist","G4Exception","GeomNav",
                                                 "FATAL","Error in <","ERROR","Stuck")}
    for f in ("budget.bin","scan.json"):
        if (folder/f).is_file():
            record["sha256"][f]=sha(folder/f)
    write(folder/"run.json",record)
    print(case,args.label,record["exit_code"],record["seconds"],record["messages"],flush=True)
    check_winding(log)
    if record["exit_code"] or any(record["messages"].values()):
        raise RuntimeError(f"Inspect {folder}/transport.log")
    if (folder/"budget.bin").stat().st_size!=len(unit)*42*8:
        raise ValueError("Invalid output size")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=list("ABC"))
    parser.add_argument("label")
    parser.add_argument("--mode",choices=["production","targets","smoke"],required=True)
    parser.add_argument("--threads",type=int,default=8)
    parser.add_argument("--single-region",action="store_true")
    parser.add_argument("--build",default="native")
    args=parser.parse_args()
    if not args.label.isidentifier() or not args.build.isidentifier() or not 1<=args.threads<=32:
        parser.error("Invalid label, build or worker count")
    launch(args)
