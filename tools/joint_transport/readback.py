"""Verify every saved primary, hit ID and deposit against the DDG4 event observer."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

from native import ROOT, BUILD, CALO, WORK, CALORIMETERS, inputs, systems, sha
from pilot import primaries, write
from software.analysis.combined_calo import readback as original
from software.analysis.lar_response import transport as lar
from software.analysis.hcal_response import transport as hcal


def inventory():
    """Read membership from the common #178 compact, including system 16 and layers 60–63."""
    doc = ET.parse(CALO/"detector.xml").getroot()
    readouts = doc.find("readouts")
    tiles, parents = {}, set()
    for ro in list(readouts):
        name = ro.get("name")
        if name in lar.COLLECTIONS:
            continue
        readouts.remove(ro)
        if name=="FCALHits" and ro.findtext("id")==original.FORWARD_ID:
            continue
        if ro.findtext("id")!=hcal.ID_DESCRIPTOR:
            raise ValueError(name)
        body = doc.find(f"detectors/detector[@readout='{name}']")
        addresses = original.carrier_ids(body)
        if len(addresses)!=CALORIMETERS[int(body.get("id"))][2]:
            raise ValueError("Missing HCAL placements")
        parents.update(addresses)
        table = list(map(float, ro.find("segmentation").get("tile_table_mm").split()))
        if len(table)%9:
            raise ValueError("Partial tile table")
        tiles[name] = {tuple(table[i:i+3]) for i in range(0,len(table),9)}
    lar_cells = lar.compile_inventory(lar.cell_inventory(doc))
    f = BUILD/"combined/F1/forward/cells.json"
    expected = json.loads((ROOT/"docs/validation/stepped-hcal/results.json").read_text())
    hashes = expected["sha256"]
    if sha(f)!=hashes[str(f.relative_to(ROOT))]:
        raise ValueError("Forward membership changed")
    fibres = {r["cell_id"] for r in json.loads(f.read_text())["cells"]}
    if len(fibres)!=94272 or len(tiles)!=3:
        raise ValueError("Incomplete channel inventory")
    return lar_cells, tiles, parents, fibres


def channel(name, sid, cell, domains):
    if not (0<=cell<2**64) or cell & (31 if sid<10 else 255)!=sid:
        raise ValueError("Wrong detector or invalid 64-bit address")
    if sid<10:
        return  # The native observer checks each tracker placement against both maps.
    lar_cells, tiles, parents, fibres = domains
    if sid in (10,11):
        lar.validate_cell(cell,name,lar_cells)
    elif sid==15:
        if cell not in fibres:
            raise ValueError("Unknown F1 fibre")
    else:
        tile = ((cell>>42)&255,(cell>>32)&3,(cell>>34)&63)
        if (cell>>50 or (cell>>40)&3 or (cell & hcal.PARENT_MASK) not in parents
                or tile not in tiles[name]):
            raise ValueError("Unplaced HCAL tile")


def compare(saved, native, sid):
    if len(saved)!=len(native):
        raise ValueError("Changed hit count")
    ids = [hit[0] for hit in saved]
    if sid>=10 and len(ids)!=len(set(ids)):
        raise ValueError("Duplicate calorimeter cell")
    worst = 0.
    for (cell, energy), (expected, raw) in zip(sorted(saved), sorted(native), strict=True):
        if cell!=expected or not math.isfinite(energy) or not math.isfinite(raw) or min(energy,raw)<0:
            raise ValueError("Hit identity or deposit changed")
        worst = max(worst,original.closure([energy],[raw],"hit"))
    return max(worst,original.closure([math.fsum(e for _,e in saved)],
                                      [math.fsum(e for _,e in native)],"collection"))


def event(frame, ref, audit, mapping, domains):
    original.check_primary(frame,ref)
    if set(mapping)!=set(audit):
        raise ValueError("Missing or extra native collections")
    hits, summary = [], {}
    for name, sid in mapping.items():
        seen = []
        for hit in frame.get(name):
            cell = int(hit.getCellID())
            energy = float(hit.getEDep() if sid<10 else hit.getEnergy())
            pos = hit.getPosition()
            xyz = tuple(float(x) for x in (pos.x,pos.y,pos.z))
            if not all(map(math.isfinite,xyz)):
                raise ValueError("Invalid hit coordinates")
            channel(name,sid,cell,domains)
            seen.append((cell,energy))
            hits.append((sid,cell,energy,*xyz))
        native = audit[name]["cells"]
        error = compare(seen,native,sid)
        residual = audit[name]["steps_GeV"]-math.fsum(e for _,e in native)
        if not math.isfinite(residual):
            raise ValueError("Non-finite residual")
        summary[name] = dict(hits=len(seen), saved_GeV=math.fsum(e for _,e in seen),
                             persistence_GeV=error, step_difference_GeV=residual)
    digest = hashlib.sha256()
    for h in sorted(hits):
        digest.update(struct.pack("<BQdddd",*h))
    return dict(event=ref["event"], collections=summary, sha256=digest.hexdigest()), hits


def read(folder):
    import edm4hep  # register dictionaries before opening the file
    from podio import root_io
    run = json.loads((folder/"run.json").read_text())
    case, n = run["case"], run["events"]
    if run["exit_code"] or run["compact"]!=inputs(case)[1] or not 1<=n<=128:
        raise ValueError("Incomplete or stale run")
    files = [folder/f for f in ("primaries.json","systems.json","maps.json","events.root")]
    observations = list(folder.glob("events-*.jsonl"))
    for p in files+observations:
        if sha(p)!=run["sha256"][p.name]:
            raise ValueError(p)
    refs = json.loads((folder/"primaries.json").read_text())
    if refs!=primaries()[:n] or json.loads((folder/"systems.json").read_text())!=systems(case):
        raise ValueError("Wrong primaries or readout mapping")
    mapping = {s["readout"]:s["id"] for s in systems(case)}
    audits = original.index_events(json.loads(line) for p in observations for line in p.read_text().splitlines())
    if set(audits)!=set(range(n)):
        raise ValueError("Incomplete native events")
    domains = inventory()
    reader = root_io.Reader(str(folder/"events.root"))
    rows, displays = {}, {}
    for frame in reader.get("events"):
        header, = frame.get("EventHeader")
        i = int(header.getEventNumber())
        if i not in audits or i in rows or header.getRunNumber()!=0:
            raise ValueError("Invalid event identity")
        rows[i], hits = event(frame,refs[i],audits[i]["hits"],mapping,domains)
        if i in (0,1,2,3,8,9,10,11,49,50,57,58,73,75,89,91):
            displays[i] = hits
    if set(rows)!=set(audits):
        raise ValueError("Incomplete EDM4hep event set")
    rows = [rows[i] for i in range(n)]
    write(folder/"displays.json",displays)
    write(folder/"readback.json",rows)
    totals = {}
    for name,sid in mapping.items():
        values = [row["collections"][name] for row in rows]
        totals[name] = dict(hits=sum(v["hits"] for v in values),
                            events_with_hits=sum(v["hits"]>0 for v in values),
                            max_persistence_GeV=max(v["persistence_GeV"] for v in values),
                            max_step_difference_GeV=max(abs(v["step_difference_GeV"]) for v in values),
                            step_flags=sum(abs(v["step_difference_GeV"])>1e-8 for v in values))
    print(case,n,{k:v["hits"] for k,v in totals.items()})
    if n==128 and not all(x["hits"] for x in totals.values()):
        raise ValueError("Missing detector coverage")
    write(folder/"summary.json",totals)


if __name__=="__main__":
    read(Path(sys.argv[1]))
