"""Run via run.py inspect, in the native environment."""
import json
from collections import Counter

import audit
import readback
from faces import PARENT, ROOT
from scan import sha


def inspect(folder, R, dd4hep, detector, g, mm):
    source = json.loads((folder/"source.json").read_text())["additions"]
    addresses = json.loads((folder/"addresses.json").read_text())
    if sha(folder/"detector.xml") != addresses["detector_sha256"]:
        raise ValueError("Stale address check")
    systems = dict(readback.SYSTEMS, HCALBarrelStep=(16,"HCALBarrelStepHits"))
    roots = {int(p.second): n for n in audit.children(g.GetTopVolume())
             for p in dd4hep.PlacedVolume(n).volIDs() if str(p.first) == "system"}
    if set(roots) != {i for i,_ in systems.values()} or g.GetTopVolume().GetNdaughters() != 6:
        raise ValueError("Unexpected systems")
    base = json.loads((ROOT/"docs/validation/combined-calo/results.json").read_text())["cases"]["F1"]["audit"]
    results = {}
    for key, inc in source.items():
        baseline = base[key]
        total = Counter(baseline["mass_g"])
        total.update(inc["mass_g"])
        row = audit.physical(roots[int(key)].GetVolume(), R, dd4hep, int(key), mm, {})
        audit.compare(row, {k:dict(mass_g=v) for k,v in total.items()},
                      baseline["physical_sensitive"]+inc["carriers"])
        row["added_kg"] = row["total_kg"]-baseline["total_kg"]
        row["channels"] = baseline["channels"]+inc["channels"]
        print(key, row["added_kg"],row["channels"],flush=True)
        results[key] = row
    points = json.loads((folder/"points.json").read_text())
    if len(points) != sum(r["carriers"] for r in source.values()):
        raise ValueError("Missing probes")
    extra = [[x*mm for x in row[1:]] for row in points]
    rows = readback.readback(folder,R,dd4hep,detector,g,mm,systems=systems,
                             forward=ROOT/"build/combined/F1",extra_points=extra)
    expected = [(raw & 255,raw,raw) for raw,*_ in points]
    if rows[-len(extra):] != expected:
        raise ValueError("Unexpected active tile, sector or carrier")
    new = {raw for _,raw,_ in expected}
    old = [p for p in rows[:-len(extra)] if p[1] not in new]
    with R.TFile(str(PARENT/"probes.root"),"READ") as saved:
        ref = [(int(r.system),int(r.raw),int(r.cell)) for r in saved.Get("probes")]
    if old != ref:
        raise ValueError(("Original probes changed",len(ref),len(old)))
    results.update(parent_probes=len(old), new_probes=len(new), all_probes=len(rows))
    (folder/"audit.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    print("Matched",len(old),"inherited and",len(new),"new probes",flush=True)
