"""Native DD4hep checks in separate processes for each comparison."""
from collections import Counter
import json
import sys

from profile_hcal import ROOT, WORK, CASES, read

sys.path.insert(0,str(ROOT/"tools/combined_calo"))
import scan
import overlaps

SYSTEMS = dict(scan.SYSTEMS,HCALBarrelStep=(16,"HCALBarrelStepHits"))


def inspect(folder,R,dd4hep,detector,g,mm):
    import audit
    import readback
    roots = {int(p.second): n for n in audit.children(g.GetTopVolume())
             for p in dd4hep.PlacedVolume(n).volIDs() if str(p.first)=="system"}
    if set(roots)!={i for i,_ in SYSTEMS.values()} or g.GetTopVolume().GetNdaughters()!=6:
        raise ValueError("Unexpected systems")
    parents = {"16":read(ROOT/"docs/validation/stepped-hcal/results.json")["native"],
               "13":read(ROOT/"docs/validation/hcal-interface/results.json")["selected"]["audit"]["13"]}
    results = {}
    for system,change in read(folder/"changes.json").items():
        old = parents[system]
        mass = Counter(old["mass_g"])
        mass.update(change["delta_g"])
        native = audit.physical(roots[int(system)].GetVolume(),R,dd4hep,int(system),mm,{})
        audit.compare(native,{k:dict(mass_g=v) for k,v in mass.items()},
                      old["physical_sensitive"]+change["carriers"])
        results[system] = dict(kg=native["total_kg"],carriers=native["physical_sensitive"],
                               delta_kg=native["total_kg"]-old["total_kg"])
    points = read(folder/"points.json")
    rows = readback.readback(folder,R,dd4hep,detector,g,mm,systems=SYSTEMS,
                             forward=ROOT/"build/combined/F1",
                             extra_points=[[x*mm for x in p[1:]] for p in points])
    if len(set(p[0] for p in points))!=len(points) or rows[-len(points):]!=[
            (raw & 255,raw,raw) for raw,*_ in points]:
        raise ValueError("Endpoint ID mismatch")
    results["endpoint_probes"] = len(points)
    print(results,flush=True)
    (folder/"audit.json").write_text(json.dumps(results,indent=2)+"\n")


def nearby(*args):
    scan.scan(*args,grid=[k/100 for k in range(0,162,2)],
              phis=[p+d for p in (11.25,191.25) for d in (-.001,.001)],
              output="grade-offsets.dat")


if __name__=="__main__":
    case,stage = sys.argv[1:]
    if case=="parent" and stage=="nearby":
        scan.run("F1",nearby,work=ROOT/"build/paired",systems=SYSTEMS)
        sys.exit(0)
    if case not in CASES:
        raise ValueError(case)
    action = {"inspect":inspect,"overlaps":overlaps.check,"scan":scan.scan,"nearby":nearby}[stage]
    scan.run("F1",action,work=WORK/case,systems=SYSTEMS)
