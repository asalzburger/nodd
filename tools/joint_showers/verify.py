"""Verify native scores and every saved EDM4hep primary, hit ID and energy."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

from campaign import BLOCK, HERE, SEED, WORK, pilot, primaries, sha, systems
from native import inputs
import readback

ROLES = ["air_world","pipe","tracker","signals","ecal","hcal","fcal"]


def load(p):
    return json.loads(p.read_text())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked(folder):
    r = load(folder/"receipt.json")
    case = r["case"]
    n = r["events"]
    require(folder.name==case and not r["exit_code"] and r["carrier_region"] and
            r["physics"]=="FTFP_BERT" and r["cut_mm"]==.7 and r["seed"]==SEED,
            "Wrong transport settings")
    require(n>0 and n%BLOCK==0 and load(folder/"primaries.json")==primaries(n//BLOCK),
            "Wrong primary grid")
    files = ["events.root","primaries.json","particles.HEPEvt","systems.json","maps.json",
             "seeds.json","transport.log"]
    for pattern in ("flow-*.jsonl","events-*.jsonl"):
        streams = list(folder.glob(pattern))
        require(len(streams)==r["workers"],"Missing worker stream")
        files.extend(p.name for p in streams)
    for name in files:
        require(sha(folder/name)==r["sha256"][name],"Changed file "+name)
    for name in ("Score.cpp","campaign.py","observe.py","CMakeLists.txt"):
        require(sha(HERE/name)==r["sha256"][name],"Changed shower source "+name)
    for name in ("Audit.cpp","pilot.py","native.py","geometry.py","steering.py"):
        require(sha(pilot.HERE/name)==r["sha256"][name],"Changed pilot source "+name)
    native = WORK/"checks"/case
    verified = load(native/"verified.json")
    maps = load(folder/"maps.json")
    counts = {s["id"]:s["count"] for s in systems(case)}
    require(verified["compact"]==r["compact"]==inputs(case)[1] and not
            load(native/"overlaps.json")["findings"] and
            all(r["sha256"][k]==v for k,v in verified["libraries"].items()) and
            verified["systems"]==load(folder/"systems.json")==systems(case) and
            dict(maps["counts"])==counts and maps["placements"]==sum(counts.values())
            and maps["carrier_roots"]==124, "Unverified geometry")
    require(r["minimum_free"]>=r["reserve"]>=20*pilot.GIB and
            min(json.loads(x)["free"] for x in (folder/"storage.jsonl").read_text().splitlines())
            ==r["minimum_free"], "Storage reserve")
    require(not any(r["diagnostics"].values()),"Review transport diagnostics")
    seeds=load(folder/"seeds.json")
    require(len(seeds)==len(set(seeds))==n,"Event seed coverage")
    return r


def streams(folder,pattern,n):
    index={}
    for p in sorted(folder.glob(pattern)):
        with p.open("rb") as f:
            while True:
                start=f.tell()
                line=f.readline()
                if not line:
                    break
                i=json.loads(line)["event"]
                require(i not in index and 0<=i<n,"Duplicate or unknown event")
                index[i]=(p,start)
    require(len(index)==n,"Missing observer row")
    return index


def get(index,i):
    p,offset=index[i]
    with p.open("rb") as f:
        f.seek(offset)
        row=json.loads(f.readline())
        require(row["event"]==i,"Wrong observer offset")
        return row


def check_event(flow, audit, mapping, hits, summary):
    require(flow["steps"]>0,"Empty event")
    values=dict(zip(ROLES,flow["energy"],strict=True))
    values.update(escape=flow["escape"],neutrinos=flow["neutrinos"])
    active = {sid:audit[name]["steps_GeV"] for name,sid in mapping.items()}
    values.update(lar=active[10]+active[11],tile=active[13]+active[16]+active[14],
                  silica=active[15],silicon=sum(v for k,v in active.items() if k<10))
    for component,key in enumerate(("core_hit","collar_hit")):
        values[key]=math.fsum(e for sid,cell,e,*_ in hits if sid==15 and ((cell>>10)&1)==component)
    require(all(math.isfinite(v) and v>=0 for v in values.values()),"Bad energy")
    for key,owner in [("lar","ecal"),("tile","hcal"),("silica","fcal"),("silicon","tracker")]:
        require(values[key]<=values[owner]+1.e-8,"Active exceeds owner "+key)
    values["calo"]=values["ecal"]+values["hcal"]+values["fcal"]
    values["upstream_components"]=values["tracker"]+values["signals"]+values["pipe"]
    values["all_deposit"]=math.fsum(values[k] for k in ROLES)
    values["saved_lar"]=math.fsum(summary[name]["saved_GeV"] for name,sid in mapping.items() if sid in (10,11))
    return values


def run(folder):
    import edm4hep  # register the EDM4hep dictionaries
    from podio import root_io
    receipt=checked(folder)
    n=receipt["events"]
    mapping={s["readout"]:s["id"] for s in systems(folder.name)}
    domains=readback.inventory()
    audits=streams(folder,"events-*.jsonl",n)
    flows=streams(folder,"flow-*.jsonl",n)
    refs=load(folder/"primaries.json")
    reader=root_io.Reader(str(folder/"events.root"))
    results={}
    details={name:dict(hits=0,flags=0,max_residual=0,max_persistence=0) for name in mapping}
    for frame in reader.get("events"):
        header,=frame.get("EventHeader")
        i=int(header.getEventNumber())
        require(i in audits and i not in results and header.getRunNumber()==0,"Wrong event")
        audit=get(audits,i)["hits"]
        report,hits=readback.event(frame,refs[i],audit,mapping,domains)
        data=check_event(get(flows,i),audit,mapping,hits,report["collections"])
        if folder.name!="C":
            require(data["signals"]==0,"Unexpected signal material")
        if folder.name=="A":
            require(data["upstream_components"]==0,"Unexpected tracker")
        flags={}
        for name,val in report["collections"].items():
            info=details[name]
            error=val["step_difference_GeV"]
            info["hits"]+=val["hits"]
            info["max_persistence"]=max(info["max_persistence"],val["persistence_GeV"])
            info["max_residual"]=max(info["max_residual"],abs(error))
            if abs(error)>1e-8:
                flags[name]=error
                info["flags"]+=1
        results[i]=dict(event=i,values=data,flags=flags,sha256=report["sha256"])
    require(len(results)==n,"Missing persisted event")
    if folder.name=="C":
        require(any(r["values"]["signals"]>0 for r in results.values()),"No signal deposits")
    pilot.write(folder/"scores.json",[results[i] for i in range(n)])
    pilot.write(folder/"validation.json",dict(collections=details,events=n,
                scores_sha256=sha(folder/"scores.json"),verify_sha256=sha(Path(__file__))))
    print(folder.name,n,"read back",sum(v["hits"] for v in details.values()),"hits",
          {k:v["flags"] for k,v in details.items() if v["flags"]},flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]))
