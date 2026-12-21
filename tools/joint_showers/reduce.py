"""Reduce matched shower scores without retaining event-level products in Git."""
import json
import math
import statistics as st
from pathlib import Path

from campaign import BLOCK, HERE, PDG, POINTS, REPEATS, ROOT, WORK, primaries, sha
from verify import checked, load, require

OUT = ROOT/"docs/validation/joint-showers"
MAIN = WORK/"runs/showerMain"
CONTROL = WORK/"runs/showerControl/A"
SEAMS = ("barrel","collar","overlap","core")
METRICS = ("lar","tile","silica","core_hit","collar_hit","silicon","saved_lar",
           "ecal","hcal","fcal","calo","signals","pipe","tracker","air_world",
           "all_deposit","escape","neutrinos")
SIGNS = (1,-1)


def compact(x):
    return float(f"{x:.10g}")


def write(name, obj, pretty=False):
    (OUT/(name+".json")).write_text(json.dumps(obj, allow_nan=False, indent=2 if pretty else None,
                                     separators=None if pretty else (",",":"))+"\n")


def wilson(k,n):
    """Two-sided 95% Wilson interval for a descriptive zero count."""
    if not 0<=k<=n or n<=0:
        raise ValueError("Invalid count")
    z=1.95996398454
    center=(k+z*z/2)/(n+z*z)
    radius=z*math.sqrt(k*(n-k)/n+z*z/4)/(n+z*z)
    return max(0.,center-radius),min(1.,center+radius)


def mean_se(values):
    return st.fmean(values),st.stdev(values)/math.sqrt(len(values))


def combine(strata):
    """Independent equal-weight means. Each item is (mean, standard error)."""
    return st.fmean(m for m,_ in strata), math.hypot(*(s for _,s in strata))/len(strata)


def subtract(x,y):
    """Independent directions only. Matched worlds are subtracted upstream."""
    return x[0]-y[0], math.hypot(x[1],y[1])


def match(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]


def read(folder):
    run=checked(folder)
    validation=load(folder/"validation.json")
    n=run["events"]
    require(validation["events"]==n and sha(folder/"scores.json")==validation["scores_sha256"]
            and sha(HERE/"verify.py")==validation["verify_sha256"],"Stale readback")
    scores=load(folder/"scores.json")
    require([r["event"] for r in scores]==list(range(n)),"Non-contiguous events")
    require(all(all(math.isfinite(row["values"][k]) and row["values"][k]>=0
                    for k in METRICS) for row in scores),"Invalid deposit")
    maps=load(folder/"maps.json")
    # Collapse hashes of bulky per-worker streams. Each is checked locally above.
    record=dict(run=run,readback=validation,placements=maps["placements"],
                steps_to_hit_flags=sum(bool(row["flags"]) for row in scores))
    return scores,record


def group(refs,data):
    groups={}
    for case,scores in data.items():
        for ref,row in zip(refs,scores,strict=True):
            require(row["event"]==ref["event"],"Shifted event")
            key=(case,ref["point"],ref["pdg"],1 if ref["eta"]>0 else -1)
            bucket=groups.setdefault(key,[])
            require(len(bucket)==ref["repeat"],"Shifted repetition")
            bucket.append(row["values"])
    return groups


def tables(groups):
    bins=[]
    paired=[]
    combined={}
    for name,eta,angle in POINTS:
        for pdg in PDG:
            for case in ("A","B","C","B-A","C-B"):
                summaries={m:[] for m in METRICS}
                for sign in SIGNS:
                    src=groups[case[0],name,pdg,sign]
                    require(len(src)==REPEATS,"Wrong stratum size")
                    stats={}
                    for m in METRICS:
                        x=[r[m] for r in src]
                        if len(case)>1:
                            x=match(x,[r[m] for r in groups[case[-1],name,pdg,sign]])
                        summaries[m].append(mean_se(x))
                        stats[m]=[compact(st.fmean(x)),compact(st.stdev(x))]
                        if len(case)==1:
                            stats[m].append(x.count(0))
                    entry=dict(case=case,point=name,pdg=pdg,eta=sign*eta,
                               phi_deg=angle if eta<3 or sign>0 else 360-angle,n=len(src),metrics=stats)
                    if len(case)==1:
                        entry["escape_over_25"]=sum(v["escape"]>25 for v in src)
                        bins.append(entry)
                    else:
                        paired.append(entry)
                combined[case,name,pdg]={m:combine(values) for m,values in summaries.items()}
    return bins,paired,combined


def contrasts(combined):
    out=[]
    for pdg in PDG:
        for case,name,others in [
            ("C-B","bundle",["utility"]),
            *(("C",key,[key+"_bulk"]) for key in SEAMS),
            *(("C",key,[key+"_low",key+"_high"]) for key in SEAMS)]:
            metrics={}
            for m in METRICS:
                central=combined[case,name,pdg][m]
                off=combine([combined[case,other,pdg][m] for other in others])
                metrics[m]=[compact(x) for x in subtract(central,off)]
            out.append(dict(case=case,point=name,reference=others,pdg=pdg,metrics=metrics))
    return out


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    refs=primaries(REPEATS)
    data={}
    summary=dict(status="DRAFT / PROTOTYPE",cases={},repetitions=REPEATS,block=BLOCK)
    control,summary["control"]=read(CONTROL)
    require(len(control)==BLOCK and summary["control"]["run"]["workers"]==1,"Serial control")
    for case in "ABC":
        data[case],record=read(MAIN/case)
        summary["cases"][case]=record
        require(record["run"]["workers"]==12 and len(data[case])==len(refs),"Main sample")
    for name in ("seeds.json","primaries.json","particles.HEPEvt"):
        require(len({r["run"]["sha256"][name] for r in summary["cases"].values()})==1,
                "Inputs not matched")
    all_runs=[summary["control"]["run"]]+[r["run"] for r in summary["cases"].values()]
    for run in all_runs:
        require(run["geant4"]==all_runs[0]["geant4"] and run["datasets"]==all_runs[0]["datasets"],
                "Inconsistent runtime")
        for name,digest in all_runs[0]["sha256"].items():
            if name.endswith((".dylib",".so",".cpp",".py")) or name=="ddsim":
                require(run["sha256"][name]==digest,"Different shared input "+name)
    require(control==data["A"][:BLOCK] and
            load(CONTROL/"seeds.json")==load(MAIN/"A/seeds.json")[:BLOCK],"Serial replay")
    summary["replayed"]=len(control)
    bins,paired,combined=tables(group(refs,data))
    summary["units"]="GeV unless marked otherwise"
    summary["bin_fields"]=["mean","sample_sd","zero_count"]
    summary["paired_fields"]=["mean_delta","sample_sd_delta"]
    summary["contrast_fields"]=["difference","standard_error"]
    write("results",summary,True)
    write("bins",bins)
    write("paired",paired)
    write("contrasts",contrasts(combined))
    print(len(bins),"strata",len(paired),"paired strata",len(control),"exact replays")
    for case,r in summary["cases"].items():
        print(case,sum(v["hits"] for v in r["readback"]["collections"].values()),"hits",
              r["steps_to_hit_flags"],"flagged events")


if __name__=="__main__":
    main()
