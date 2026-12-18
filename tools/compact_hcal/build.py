"""Build the opt-in six-system DD4hep compact from the exact ADR-014 control."""
from collections import Counter
import math
import shutil
import sys
import xml.etree.ElementTree as ET

from layout import JOINTS, BASE, ROOT, WORK, profile, read, write

sys.path.insert(0,str(ROOT/"tools/hcal_interface"))
from compact import endcaps, ex, model
from addresses import xyz, matrix, apply


def coolant(det, cut):
    # The FCAL core and collar use separate axial starts. Move the outer
    # takeoffs with the rear face and shorten the two preceding straights.
    positions = {}
    for v in det.findall("volume"):
        name = v.get("name")
        if name in ("FCALCore_coolant_wall","FCALCore_coolant_water"):
            positions[name] = cut/2
        elif name.startswith("bridge_"):
            _,source,pipe,index,material = name.split("_")
            if source == "core" or int(index)>4:
                positions[name] = cut
            elif int(index)==4:
                positions[name] = cut/2
        if positions.get(name) == cut/2:
            shape = v.find("shape")
            length = float(shape.get("length").removesuffix("*mm"))
            if shape.get("kind") != "tube" or length not in (2514,4560) or length <= cut:
                raise ValueError(name)
            ex.dim(shape,length=length-cut)
    moved = Counter()
    for place in det.findall("volume/place"):
        name = place.get("ref")
        if name in positions:
            ex.dim(place,z=xyz(place)[2]-positions[name])
            moved[positions[name]] += 1
    if moved != {cut/2:8,cut:20}:
        raise ValueError(moved)
    ref = read(ROOT/"build/combined/F1/forward/cells.json")
    for p in ref["coolant_probes"]:
        p["centre_mm"][2] -= positions.get(p["volume"],0)*(1 if p["side"]==1 else -1)
    (WORK/"forward").mkdir(exist_ok=True)
    # Retain only the readout and navigation references. The old component
    # mass ledger describes longer pipes and must not be copied.
    ref.pop("components")
    write(WORK/"forward/cells.json",ref)


def addresses(det):
    table = {q.get("name"):q for q in det.findall("template")}
    anchor = xyz(table["EndcapCarrier"].find("piece[@module='0'][@sensor='0']"))
    positions = {}
    for p in table["EndcapRoot"].findall("place"):
        side = int(p.get("side"))
        entries = ([p] if p.get("layer") else
                   table[p.get("ref")].findall("place[@layer]"))
        for layer in entries:
            lid = int(layer.get("layer"))
            z = xyz(p)[2] + (xyz(layer)[2] if layer is not p else 0)
            block = table[layer.get("ref")]
            for q in block.findall("place[@ref='EndcapCarrier']"):
                sector, cid = int(q.get("sector")),int(q.get("carrier"))
                x,y,w = apply(xyz(q),matrix(q),(anchor[0],anchor[1]+7,anchor[2]))
                raw = model.encode(14,side,sector,lid,cid,unit=0)
                if raw in positions:
                    raise ValueError("Duplicate carrier")
                positions[raw] = (lid,x,y,z+w)
    return positions


def build():
    selected = read(ROOT/"detector/config/combined-calorimeter-baseline.json")
    manifest = read(BASE/"manifest.json")
    for name,digest in selected["sha256"].items():
        if model.sha(BASE/name)!=digest:
            raise ValueError(name)
    for name,digest in manifest["sha256"].items():
        if model.sha(ROOT/name)!=digest:
            raise ValueError(name)
    WORK.mkdir(parents=True,exist_ok=True)
    doc = ET.parse(BASE/"detector.xml").getroot()
    doc.find("info").set("title","Compact HCAL Endcap with E/600 EM gap and F1")
    p = profile()
    det = doc.find("detectors/detector[@id='14']")
    old = addresses(det)
    for child in det.findall("template"):
        det.remove(child)
    cfg = read(model.CONFIG)
    n = p["full_layers"]
    cfg["layers"] = n
    cfg["endcap"].update(front_abs_z_mm=p["full_front_mm"],back_abs_z_mm=p["rear_mm"])
    pattern = model.endcap_pattern(cfg)
    ex.endcaps(det,dict(config=cfg,endcap_pattern=pattern,depth=dict(total_mm=n*43+10)),model.unit_zero())
    add = endcaps(det,cfg,p,layer_ids=p["layers"],carrier_offsets=[2048]*8+[0]*4)
    if JOINTS == "stagger":
        from joints import stagger
        add["mass_g"]["Steel235"] += stagger(det, p)
    for el in det.iter():
        if el.get("material")=="Aluminium":
            el.set("material","HCAL_Aluminium")
    new = addresses(det)
    kept = old.keys() & new.keys()
    if any(new[k][:3]!=old[k][:3] or
           not math.isclose(new[k][3],old[k][3]-math.copysign(p["shift_mm"],old[k][3]),abs_tol=1e-7)
           for k in kept):
        raise ValueError("Unexpected remapping")
    if (any(not 46<=old[k][0]<=59 for k in old.keys()-kept) or
            any(not 46<=new[k][0]<=53 for k in new.keys()-kept)):
        raise ValueError("Unexpected ID reuse")
    # All new front carriers and one per side, sector and layer elsewhere.
    points, seen = [],set()
    for raw,(lid,x,y,z) in new.items():
        group = (raw>>8)&4095
        if raw not in old or group not in seen:
            points.append([raw,x,y,z])
        seen.add(group)
    write(WORK/"points.json",points)
    # The sixty equal full periods have identical mass. Retain one cover per end.
    base = read(ROOT/"docs/validation/combined-calo/results.json")["cases"]["F1"]["audit"]["14"]
    cover = 2*10*16*math.tan(math.pi/16)*(5710**2-300**2)*.0027
    mass = Counter({k:v*n/60 for k,v in base["mass_g"].items()})
    mass["HCAL_Aluminium"] += cover*(60-n)/60
    mass.update(add["mass_g"])
    if len(new) != n*2*len(pattern["carriers"])+add["carriers"] or len(seen)!=58*32:
        raise ValueError((len(new),len(seen)))
    write(WORK/"ledger.json",dict(profile=p,mass_g=mass,carriers=len(new),kept=len(kept),
          removed=len(old)-len(kept),added=len(new)-len(kept),channels=len(new)*72,
          old_carriers=len(old),probes=len(points),plates=add["plates"]))
    coolant(doc.find("detectors/detector[@id='15']"),p["cut_mm"])
    ex.write(WORK/"detector.xml",doc)
    shutil.copyfile(BASE/"materials.xml",WORK/"materials.xml")
    for name in ("detector.xml","materials.xml","ledger.json","points.json","forward/cells.json"):
        manifest["sha256"][str((WORK/name).relative_to(ROOT))]=model.sha(WORK/name)
    before = manifest.pop("interfaces")
    manifest["interfaces"] = dict(compact_z=p,
        proposed_navigation_world_half_xyz_mm=before["proposed_navigation_world_half_xyz_mm"])
    write(WORK/"manifest.json",manifest)
    print(len(old),len(new),len(kept),len(points),sum(mass.values())/1000)


if __name__ == "__main__":
    build()
