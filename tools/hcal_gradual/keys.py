"""Compare barrel placements per sector against the ADR-013 compact."""
import json
import math
import sys
import xml.etree.ElementTree as ET

from profile_hcal import ROOT, WORK, BASE, read, selected_cases
sys.path.insert(0, str(ROOT/"tools/hcal_response"))
from model import sha


def inventory(doc, system):
    det = doc.find(f"detectors/detector[@id='{system}']")
    defs = {t.get("name"):t for t in det.findall("template")}
    poses = {}
    units = {k:len(v.findall("piece[@sensor]")) for k,v in defs.items() if "unit" in v.attrib}
    root = defs[det.get("root_template")]
    bands = [root] if root.find("place[@sector]") is not None else [
        defs[p.get("ref")] for p in root.findall("place")]
    for band in bands:
        copies = band.findall("place")
        if sorted(int(q.get("sector")) for q in copies)!=list(range(16)) or len({q.get("ref") for q in copies})!=1:
            raise ValueError("Incomplete sectors")
        def val(node,key):
            return float(node.get(key).removesuffix("*mm"))
        rr = val(band.find("shape"),"inner")+val(band.find("shape"),"outer")
        for q in copies:
            phi = int(q.get("sector"))*math.pi/8
            expected = [rr*math.cos(phi)/2,rr*math.sin(phi)/2,0]
            matrix = [-math.sin(phi),0,math.cos(phi), math.cos(phi),0,math.sin(phi), 0,1,0]
            if q.get("side")!="0" or max(abs(val(q,k)-v) for k,v in zip(
                    ["x","y","z"]+[f"a{i}{j}" for i in range(3) for j in range(3)],expected+matrix,strict=True))>1e-8:
                raise ValueError("Sector transform")
        for p in defs[copies[0].get("ref")].findall("place[@carrier]"):
            key = (int(p.get("layer")),int(p.get("carrier")))
            if key in poses or not 0<=key[0]<64 or not 0<=key[1]<4096:
                raise ValueError(key)
            poses[key] = (p.get("ref"),val(p,"x"),val(p,"y"),val(p,"z")+rr/2,
                          tuple(p.get(f"a{i}{j}") for i in range(3) for j in range(3)))
    return poses,units


def audit(cases):
    old = ET.parse(BASE/"detector.xml")
    for case in cases:
        folder = WORK/case/"F1"
        new = ET.parse(folder/"detector.xml")
        changes = read(folder/"changes.json")
        result = dict(sha256=sha(folder/"detector.xml"))
        for path in ["readouts"]+[f"detectors/detector[@id='{i}']" for i in (10,11,14,15)]:
            if ET.tostring(old.find(path))!=ET.tostring(new.find(path)):
                raise ValueError(path)
        for system in ("13","16"):
            path = f"detectors/detector[@id='{system}']/template[@unit]"
            if list(map(ET.tostring,old.findall(path)))!=list(map(ET.tostring,new.findall(path))):
                raise ValueError("Unit definition changed")
            before,units = inventory(old,system)
            after,_ = inventory(new,system)
            shared = before.keys() & after.keys()
            if any(before[k]!=after[k] for k in shared):
                raise ValueError("Reused ID moved")
            extra = after.keys()-shared
            lost = before.keys()-shared
            channels = 16*(sum(units[after[k][0]] for k in extra)-sum(units[before[k][0]] for k in lost))
            if channels!=changes[system]["channels"] or (case=="retain" and lost):
                raise ValueError("Channel ledger")
            result[system] = dict(kept=16*len(shared),added=16*len(extra),removed=16*len(lost))
        print(case,result)
        (folder/"keys.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    audit(selected_cases())
