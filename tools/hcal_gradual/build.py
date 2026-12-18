"""Selected DD4hep Barrel and optional comparison using the existing radial-band builder."""
from collections import Counter
import copy
import itertools
import json
import math
import shutil
import sys
import xml.etree.ElementTree as ET

from profile_hcal import BASE, ROOT, SELECTION, WORK, profile, read, selected_cases

sys.path.insert(0,str(ROOT/"tools/hcal_response"))
import export as ex
import model


def barrel(det, system, lengths):
    short = system == 16
    config = read(model.CONFIG)
    config["layers"] = len(lengths)
    b = config["barrel"]
    b.update(half_z_mm=3140 if short else 5740, front_apothem_mm=2647 if short else 3130,
             outer_apothem_mm=3130 if short else 5720)
    layers = model.barrel_layout(config)
    if short:
        layers[0].update(steel_front_mm=2662,steel_mm=15)
    if (b["end_flange_mm"],b["row_gap_mm"],b["axial_phases_mm"]) != (20,20,[-60,-20,20,60]):
        raise ValueError("Unexpected row contract")
    for t in list(det.findall("template")):
        if t.get("unit") is None:
            det.remove(t)
    root = ex.template(det,"BarrelRoot")
    ex.shape(root,"assembly")
    changes, materials = [], Counter()
    probes = []
    tangent = math.tan(math.pi/16)
    for h, group in itertools.groupby(layers,lambda q:lengths[q["layer"]]):
        subset = list(group)
        lo = subset[0]["steel_front_mm"]
        cover = 10 if subset[-1] is layers[-1] else 0
        hi = subset[-1]["carrier_front_mm"]+13+cover
        ids = {}
        for q in subset:
            k, phase = q["layer"],q["axial_phase_mm"]
            old_h = 3140 if short else (5740 if k<8 else 6000)
            old = list(q["rows_mm"])
            if old_h==6000:
                old += [-5720,5720]
            limit = (h-220-abs(phase))//260
            rows = [y for y in old if abs(y)<=260*limit]
            # Append complete pairs from the centre out. The first extra
            # pair keeps its original indices when more pairs are added.
            for j in range(1,limit+1):
                for y in (-260*j,260*j):
                    if y not in rows:
                        rows.append(y)
            if set(rows)!=set(range(-limit*260,limit*260+1,260)):
                raise ValueError("Non-contiguous rows")
            q["rows_mm"] = rows
            entries = model.barrel_row_units(q)
            n = len(entries)
            # Retain old sparse row IDs. New pairs append behind all old rows.
            ids[k] = [old.index(y) if y in old else i for i,y in enumerate(rows)]
            delta = 16*(len(rows)-len(old))
            channels = 0
            if delta:
                units = {0:model.unit_zero(),**{e["unit"]:model.edge_unit(e["width_mm"]) for e in q["edges"]}}
                for e in entries:
                    unit = units[e["unit"]]
                    channels += delta*unit["sensitive_count"]
                    for name,v in unit["material_totals"].items():
                        materials[name] += delta*v["mass_g"]
            r = q["steel_front_mm"]
            thickness = q["carrier_front_mm"]-r
            extra = 32*(h-old_h)
            materials["Steel235"] += extra*thickness*((2*r+thickness)*tangent-6)*.00785
            materials["Aluminium"] += extra*4*(thickness+13)*.0027
            if short and k==10:
                materials["Aluminium"] += extra*10*(6250*tangent-2)*.0027
            if h!=old_h:
                changes.append(dict(layer=k,old_h_mm=old_h,h_mm=h,rows=len(rows),old_rows=len(old),
                                    carriers=delta*n,channels=channels))
            # First and last rows plus every appended row, all sectors.
            for i,y in enumerate(rows):
                if y not in old or abs(y)==260*limit:
                    for col,e in enumerate(entries):
                        probes.append((k,ids[k][i]*n+col,e["unit"],e["x"],y+phase,q["carrier_front_mm"]+6))
        tmp = ET.Element("band")
        c = copy.deepcopy(config)
        c["barrel"].update(front_apothem_mm=lo,outer_apothem_mm=hi,half_z_mm=h)
        c.update(layers=len(subset),back_cover_mm=cover)
        ex.barrel_band(tmp,dict(config=c,barrel_layers=subset,depth=dict(total_mm=hi-lo)))
        prefix = f"G{system}L{subset[0]['layer']}_"
        names = {q.get("name") for q in tmp}
        for node in tmp.iter():
            if node.get("carrier") is not None:
                k = int(node.get("layer"))
                width = len(model.barrel_row_units(layers[k]))
                row,col = divmod(int(node.get("carrier")),width)
                node.set("carrier",str(ids[k][row]*width+col))
            for attr in ("ref","name"):
                if node.get(attr) in names:
                    node.set(attr,prefix+node.get(attr))
            if node.get("material")=="Aluminium":
                node.set("material","HCAL_Aluminium")
        det.extend(tmp)
        ex.place(root,prefix+"BarrelRoot")
    materials["HCAL_Aluminium"] = materials.pop("Aluminium")
    points=[]
    for k,cid,uid,x,z,r in probes:
        t = det.find(f"template[@unit='{uid}']/piece[@module='0'][@sensor='0']")
        dx,dz,dr = [float(t.get(key).removesuffix("*mm")) for key in "xyz"]
        for s in range(16):
            raw = (model.encode(13,0,s,k,cid,unit=uid)&~255)|system
            a = s*math.pi/8
            points.append([raw,(r+dr)*math.cos(a)-(x+dx)*math.sin(a),
                           (r+dr)*math.sin(a)+(x+dx)*math.cos(a),z+dz+7])
    return dict(changes=changes,delta_g=dict(materials),delta_kg=sum(materials.values())/1000,
                channels=sum(q["channels"] for q in changes),carriers=sum(q["carriers"] for q in changes)),points


def build(case):
    baseline = read(ROOT/"detector/config/combined-calorimeter-adr013.json")
    manifest = read(BASE/"manifest.json")
    for name,digest in baseline["sha256"].items():
        if model.sha(BASE/name)!=digest:
            raise ValueError("Baseline mismatch")
    out = WORK/case/"F1"
    out.mkdir(exist_ok=True,parents=True)
    doc = ET.parse(BASE/"detector.xml").getroot()
    doc.find("info").set("title","Gradual HCAL Barrel "+case)
    report, points = {},[]
    for system, lengths in profile(case).items():
        det = doc.find(f"detectors/detector[@id='{system}']")
        report[system],new = barrel(det,system,lengths)
        points.extend(new)
    ex.write(out/"detector.xml",doc)
    shutil.copyfile(BASE/"materials.xml",out/"materials.xml")
    (out/"changes.json").write_text(json.dumps(report,indent=2)+"\n")
    (out/"points.json").write_text(json.dumps(points))
    for name in ("detector.xml","materials.xml","changes.json","points.json"):
        manifest["sha256"][str((out/name).relative_to(ROOT))] = model.sha(out/name)
    if case == SELECTION["case"]:
        for name, digest in SELECTION["sha256"].items():
            if model.sha(out/name) != digest:
                raise ValueError(f"Selected compact mismatch in {name}")
    manifest["interfaces"]["gradual_half_lengths_mm"] = profile(case)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(case,len(points),[(r["channels"],r["delta_kg"]) for r in report.values()])


if __name__=="__main__":
    for case in selected_cases():
        build(case)
