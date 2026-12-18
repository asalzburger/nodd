"""Enumerate compact carrier keys and composed transforms independently of TGeo."""
from collections import Counter
import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET

from faces import PARENT, WORK, ROOT

sys.path.insert(0, str(ROOT/"tools/hcal_response"))
from model import encode, sha


def xyz(node):
    return tuple(float(node.get(k).removesuffix("*mm")) for k in "xyz")


def matrix(node):
    return tuple(float(node.get(f"a{i}{j}")) for i in range(3) for j in range(3))


def apply(origin, m, point):
    x,y,z = point
    return tuple(origin[j]+m[3*j]*x+m[3*j+1]*y+m[3*j+2]*z for j in range(3))


def inspect_xml(folder, old_counts):
    doc = ET.parse(folder/"detector.xml")
    seen, probes, count = set(), [], Counter()
    old = {}
    for system in (13,14):
        det = doc.find(f"detectors/detector[@id='{system}']")
        definitions = {t.get("name"): t for t in det.findall("template")}
        units = {}
        for name, t in definitions.items():
            if t.get("unit") is not None:
                anchor = xyz(t.find("piece[@module='0'][@sensor='0']"))
                units[name] = int(t.get("unit")), anchor, len(t.findall("piece[@sensor]"))
        def visit(name, centre, rotation, ids):
            for node in definitions[name].findall("place"):
                ref = node.get("ref")
                fields = ids.copy()
                for attr in ("sector","side","layer","carrier"):
                    if node.get(attr) is not None:
                        if attr in fields:
                            raise ValueError("Duplicate path field")
                        fields[attr] = int(node.get(attr))
                m = matrix(node)
                # A carrier can rotate with respect to the layer it occupies.
                rot = rotation if m == identity else tuple(
                    sum(rotation[3*i+k]*m[3*k+j] for k in range(3)) for i in range(3) for j in range(3))
                pos = apply(centre,rotation,xyz(node))
                if ref not in units:
                    if definitions[ref].find("place") is not None:
                        visit(ref,pos,rot,fields)
                    continue
                uid, anchor, tiles = units[ref]
                layer, cid = fields["layer"], fields["carrier"]
                raw = encode(system,fields["side"],fields["sector"],layer,cid,unit=uid)
                if raw in seen:
                    raise ValueError("Repeated raw ID")
                seen.add(raw)
                new = (layer >= 60 if system == 14 else cid >= old_counts[layer])
                if new:
                    # Offset from the SiPM recess into the first active tile.
                    spot = apply(pos,rot,(anchor[0],anchor[1]+7,anchor[2]))
                    probes.append([raw,*spot])
                    count[str(system)] += tiles
                else:
                    old[raw] = tuple(round(v,8)+0. for v in (*pos,*rot))
        identity = (1,0,0,0,1,0,0,0,1)
        visit(det.get("root_template"),(0,0,0),identity,{})
    unchanged = [doc.find("readouts")]+[doc.find(f"detectors/detector[@id='{i}']") for i in (10,11,15,16)]
    unchanged += [node for i in (13,14) for node in doc.find(f"detectors/detector[@id='{i}']").findall("template[@unit]")]
    digest = hashlib.sha256()
    for node in unchanged:
        digest.update(ET.tostring(node))
    for raw, pose in sorted(old.items()):
        digest.update(repr((raw,pose)).encode())
    return dict(preserved_carriers=len(old), digest=digest.hexdigest()), probes, count


if __name__ == "__main__":
    folder = ROOT/"build/paired-tight/F1" if "--tight" in sys.argv else WORK
    source = json.loads((folder/"source.json").read_text())["additions"]
    counts = source["13"]["existing_carriers_per_sector"]
    before, empty, _ = inspect_xml(PARENT,counts)
    after, probes, channels = inspect_xml(folder,counts)
    if before != after or empty or before["preserved_carriers"] != 245616+110880:
        raise ValueError((before,after))
    if channels != {k:r["channels"] for k,r in source.items()}:
        raise ValueError(channels)
    receipt = dict(**after, extra_probes=len(probes), extra_channels=channels,
                   detector_sha256=sha(folder/"detector.xml"))
    (folder/"addresses.json").write_text(json.dumps(receipt,indent=2)+"\n")
    (folder/"points.json").write_text(json.dumps(probes))
    print(receipt)
