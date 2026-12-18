"""Rebuild only the short layers of the #177 staggered case."""
import json
import shutil
import xml.etree.ElementTree as ET

from entry import BASE, ROOT, WORK, BEND, SHIFT, JOIN, lengths, read
from build import barrel, ex, model
from keys import inventory


def build():
    manifest = read(BASE/"manifest.json")
    evidence = read(ROOT/"docs/validation/compact-hcal/results.json")["cases"]["stagger"]
    if model.sha(BASE/"detector.xml")!=evidence["compact_sha256"]:
        raise ValueError("Expected the staggered #177 control")
    for path,digest in manifest["sha256"].items():
        if model.sha(ROOT/path)!=digest:
            raise ValueError(path)
    doc = ET.parse(BASE/"detector.xml").getroot()
    before,units = inventory(doc,16)
    doc.find("info").set("title","HCAL Barrel with ECAL service bend at 3660 mm")
    det = doc.find("detectors/detector[@id='16']")
    change,points = barrel(det,16,lengths())
    after,new_units = inventory(doc,16)
    extra = after.keys()-before.keys()
    if units!=new_units or any(after.get(k)!=v for k,v in before.items()):
        raise ValueError("Existing carrier moved or lost")
    added = 16*len(extra)
    channels = 16*sum(units[after[k][0]] for k in extra)
    # barrel() reports the entire difference to the original flat short
    # Barrel. Subtract the ADR-014 grade to obtain the incremental change.
    original = read(ROOT/"build/gradual-study/retain/F1/changes.json")["16"]
    if (added!=change["carriers"]-original["carriers"] or
            channels!=change["channels"]-original["channels"]):
        raise ValueError("Address and volume ledgers disagree")
    keys = dict(kept=16*len(before),added=added,channels=channels,
                delta_kg=change["delta_kg"]-original["delta_kg"])
    WORK.mkdir(parents=True,exist_ok=True)
    ex.write(WORK/"detector.xml",doc)
    shutil.copyfile(BASE/"materials.xml",WORK/"materials.xml")
    for name,value in (("changes",{"16":change}),("points",points),("keys",keys)):
        (WORK/(name+".json")).write_text(json.dumps(value,indent=2)+"\n")
    for name in ("detector.xml","materials.xml","changes.json","points.json","keys.json"):
        manifest["sha256"][str((WORK/name).relative_to(ROOT))] = model.sha(WORK/name)
    manifest["interfaces"]["entry"] = dict(bend_mm=BEND,join_mm=JOIN+SHIFT,half_lengths_mm=lengths())
    (WORK/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(keys,len(points))


if __name__=="__main__":
    build()
