"""Reduce checked EDM4hep events. Raw events and hit streams stay in build/."""
from collections import Counter
import json
import math

from native import WORK, ROOT, inputs, systems, sha
from pilot import POINTS, SEED, check_winding, primaries, write

OUT = ROOT/"docs/validation/joint-transport"
VIEWS = (0, 9, 58, 75)


def load(p):
    return json.loads(p.read_text())


def summarize(case, folder):
    run = load(folder/"run.json")
    compact = inputs(case)[1]
    native = WORK/"checks"/case
    verified = load(native/"verified.json")
    overlaps = load(native/"overlaps.json")
    maps = load(folder/"maps.json")
    checks = {d["id"]:d["count"] for d in systems(case)}
    if (overlaps["findings"] or verified["compact"]!=compact or run["compact"]!=compact
            or verified["case"]!=case or verified["systems"]!=systems(case)
            or any(run["sha256"].get(k)!=v for k,v in verified["libraries"].items())
            or run["physics"]!="FTFP_BERT" or run["cut_mm"]!=.7
            or run["case"]!=case or run["exit_code"] or run["seed"]!=SEED
            or dict(maps["counts"])!=checks or maps["placements"]!=sum(checks.values())):
        raise ValueError("Inconsistent compact, maps or overlap receipt")
    rows = load(folder/"readback.json")
    if [r["event"] for r in rows]!=list(range(run["events"])):
        raise ValueError("Incomplete readback")
    if load(folder/"primaries.json")!=primaries()[:len(rows)]:
        raise ValueError("Unmatched primary list")
    for name in ("events.root","primaries.json","particles.HEPEvt","maps.json","systems.json"):
        if sha(folder/name)!=run["sha256"][name]:
            raise ValueError(name)
    collections = load(folder/"summary.json")
    coverage = {}
    for item in systems(case):
        name = item["readout"]
        entries = [r["collections"][name] for r in rows]
        if (sum(v["hits"] for v in entries)!=collections[name]["hits"] or
                any(v["hits"]<0 for v in entries)):
            raise ValueError("Hit total drift")
        coverage[name] = [sum(v["hits"]>0 for v in entries[i:i+8])
                          for i in range(0,len(rows),8)]
    storage = [json.loads(s) for s in (folder/"storage.jsonl").read_text().splitlines()]
    if min(s["free"] for s in storage)!=run["minimum_free"] or run["minimum_free"]<run["reserve"]:
        raise ValueError("Storage record mismatch")
    log = (folder/"transport.log").read_text(errors="replace")
    check_winding(log)
    messages = {k:log.count(k) for k in ("FATAL", "ERROR", "Error in <", "G4Exception",
                                          "GeomNav", "TGeoArb8::ComputeTwist")}
    messages["reordered_vertices"] = log.count("Vertices must be defined clockwise in XY planes. Re-ordering")
    # Optional timing diagnostic on filesystems with file creation times.
    # The observer opens its per-thread stream at the start of the first event.
    first_event_s = None
    clock = (folder/"storage.jsonl").stat()
    if hasattr(clock, "st_birthtime"):
        elapsed = min(p.stat().st_birthtime for p in folder.glob("events-*.jsonl")) - clock.st_birthtime
        if 0 <= elapsed <= run["seconds"]:
            first_event_s = round(elapsed, 1)
    return dict(run=run, maps=maps, overlaps=overlaps, messages=messages,
                first_event_s=first_event_s,
                hits=sum(v["hits"] for v in collections.values()), collections=collections,
                events_with_hits_by_point=coverage, output_bytes=storage[-1]["output_bytes"],
                root_bytes=(folder/"events.root").stat().st_size, samples=len(storage)), rows


def projected(hits):
    # Only the displayed projections are retained, never the event payload.
    # Bin centres are in mm, and the sum of hit energy in each bin is in MeV.
    cells = Counter()
    for sid,_,e,x,y,z in hits:
        r = math.hypot(x,y)
        if 0<=z<8500 and 0<=r<6000:
            cells[sid, int(z//10)*10+5, int(r//10)*10+5] += e*1000
    return [[*k,float(f"{v:.5g}")] for k,v in sorted(cells.items())]


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases, events = {}, {}
    for case in "ABC":
        folder = WORK/"runs/joint"/case
        cases[case], events[case] = summarize(case,folder)
        if (cases[case]["run"]["events"]!=128 or cases[case]["run"]["workers"]!=4
                or cases[case]["maps"]["carrier_roots"]!=124):
            raise ValueError("Wrong sample size")
    controls = {}
    for label,case in (("control","A"),("replay","C"),("serial","C")):
        c, rows = summarize(case,WORK/"runs"/label/case)
        n = len(rows)
        if n!={"A":128,"C":16}[case]:
            raise ValueError("Wrong control size")
        c["matched_saved_fingerprints"] = sum(x["sha256"]==y["sha256"]
            for x,y in zip(rows,events[case][:n],strict=True))
        if c["matched_saved_fingerprints"]!=n:
            raise ValueError(f"Non-reproducible saved hit data in {label}")
        if c["run"]["workers"] != (4 if case=="A" else 1):
            raise ValueError("Wrong control worker count")
        if bool(c["maps"].get("carrier_roots",0)) != (label=="replay"):
            raise ValueError("Wrong control region assignment")
        controls[label] = c
    write(OUT/"results.json",dict(status="DRAFT / PROTOTYPE", systems=systems("C"), points=POINTS, cases=cases,
                                  controls=controls))
    display = load(WORK/"runs/joint/C/displays.json")
    figures = []
    for i in VIEWS:
        hits = display[str(i)]
        if len(hits)!=sum(v["hits"] for v in events["C"][i]["collections"].values()):
            raise ValueError("Display hit count mismatch")
        figures.append(dict(primary=primaries()[i], hits=len(hits),
                            outside=sum(not (0<=z<8500 and math.hypot(x,y)<6000)
                                        for _,_,_,x,y,z in hits),
                            bins=projected(hits)))
    (OUT/"projections.json").write_text(json.dumps(figures,separators=(",",":"),allow_nan=False)+"\n")
    print({k:v["hits"] for k,v in cases.items()})
    print({k:v["matched_saved_fingerprints"] for k,v in controls.items()})


if __name__=="__main__":
    main()
