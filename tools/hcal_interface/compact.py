"""Build the isolated paired HCAL in the six-system F1 compact."""
from collections import Counter
from copy import deepcopy
import json
import math
import shutil
import sys
import xml.etree.ElementTree as ET

from faces import ROOT, PARENT, WORK, solve

sys.path.insert(0, str(ROOT/"tools/hcal_response"))
import export as ex
import model


def add_units(counts, units, steel, aluminium):
    mass = Counter(Steel235=steel*.00785, Aluminium=aluminium*.0027)
    heat = [0., 0., 0.]
    tiles = boards = 0
    for uid, n in counts.items():
        unit = units[uid]
        for material, q in unit["material_totals"].items():
            mass[material] += n*q["mass_g"]
        tiles += n*unit["sensitive_count"]
        boards += n*unit["boards"]
        for i, scenario in enumerate(unit["budgets"]["power_scenarios"]):
            heat[i] += n*scenario["total_heat_W"]
    mass["HCAL_Aluminium"] = mass.pop("Aluminium")
    return dict(carriers=sum(counts.values()), boards=boards, channels=tiles,
                local_heat_W=heat, mass_g=dict(mass), total_kg=sum(mass.values())/1000)


def barrel(det, config, selected):
    k, split = selected["first"], selected["split_mm"]
    layers = model.barrel_layout(config)
    units, counts, old_counts = {0:model.unit_zero()}, Counter(), []
    steel = 0.
    t = math.tan(math.pi/16)
    for q in layers:
        entries = model.barrel_row_units(q)
        if len(q["rows_mm"]) != 43:
            raise ValueError("Unexpected baseline row grid")
        old_counts.append(43*len(entries))
        if q["layer"] < k:
            continue
        # Preserve existing carrier IDs. Append the two new rows in -z,+z order.
        q["rows_mm"] = [*q["rows_mm"], -5720, 5720]
        if max(abs(y+q["axial_phase_mm"]) for y in q["rows_mm"])+120 > selected["half_mm"]-100:
            raise ValueError("Insufficient flange clearance")
        for edge in q["edges"]:
            units[edge["unit"]] = model.edge_unit(edge["width_mm"])
        for e in entries:
            counts[e["unit"]] += 2*16
        steel += 16*520*30*((2*q["steel_front_mm"]+30)*t-6)
    # Added guide length and rear cover. The flange pair moves without growing.
    al = 16*520*(4*(5710-split)+10*((5710+5720)*t-2))
    for child in list(det.findall("template")):
        if child.get("unit") is None:
            det.remove(child)
    root = ex.template(det, "BarrelRoot")
    ex.shape(root, "assembly")
    for prefix, lo, hi, half, subset, cover in (
            ("Inner",3130,split,5740,layers[:k],0),
            ("Outer",split,5720,selected["half_mm"],layers[k:],10)):
        c = deepcopy(config)
        c["barrel"].update(front_apothem_mm=lo, outer_apothem_mm=hi, half_z_mm=half)
        c.update(layers=len(subset), back_cover_mm=cover)
        if hi-lo != 43*len(subset)+cover:
            raise ValueError("Barrel band closure")
        tmp = ET.Element("band")
        ex.barrel_band(tmp, dict(config=c, barrel_layers=subset, depth=dict(total_mm=hi-lo)))
        names = {x.get("name") for x in tmp}
        for node in tmp.iter():
            for key in ("name","ref"):
                if node.get(key) in names:
                    node.set(key, prefix+node.get(key))
        det.extend(tmp)
        ex.place(root, prefix+"BarrelRoot")
    result = add_units(counts, units, steel, al)
    result["existing_carriers_per_sector"] = old_counts
    return result


def area(points):
    return abs(sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1])))/2


def endcaps(det, config, profile, *, layer_ids=None, carrier_offsets=None):
    helper = model.endcap_helpers()
    root = det.find("template[@name='EndcapRoot']")
    counts, inventory = Counter(), []
    steel = al = 0.
    for i, (u, a) in enumerate(zip(profile["plates_u_mm"], profile["apothems_mm"], strict=True)):
        c = deepcopy(config)
        c["endcap"]["outer_apothem_mm"] = a
        layer = 60+i if layer_ids is None else layer_ids[i]
        offset = 0 if carrier_offsets is None else carrier_offsets[i]
        phase = c["endcap"]["phases_deg"][i % len(c["endcap"]["phases_deg"])]
        carriers = model.endcap_pattern(c)["carriers"]
        counts[0] += 2*len(carriers)
        inventory.append(dict(layer=layer, front_mm=u, outer_mm=a, phase_deg=phase,
                              carriers_per_side=len(carriers)))
        tag = f"Nose{layer}"
        plate = ex.template(det, tag+"Steel", "Steel235")
        outer, inner = (helper.quarter_polygon(r,20,16) for r in (a-20,310))
        sh = ex.polygon(plate, outer, 30)
        cut = ET.SubElement(sh,"cut",kind="xtru")
        ex.dim(cut,depth=30)
        for x,y in inner:
            ex.dim(ET.SubElement(cut,"vertex"),x=x,y=y)
        ex.pose(cut,[0,0,0])
        steel += 2*4*30*(area(outer)-area(inner))
        for name, lo, hi in (("Inner",300,310),("Outer",a-20,a)):
            ex.ring(ex.template(det,tag+name,"Aluminium"),lo,hi,43)
            al += 2*43*16*math.tan(math.pi/16)*(hi**2-lo**2)
        for side, sign in ((1,1),(2,-1)):
            name = tag+f"Side{side}"
            slab = ex.template(det,name)
            ex.ring(slab,300,a,43)
            for part in ("Inner","Outer"):
                ex.place(slab,tag+part)
            for q in range(4):
                ex.place(slab,tag+"Steel",[0,0,-6.5*sign],helper.frame_for(phase+90*q,side))
            by_sector = Counter()
            for ca in carriers:
                x,y = helper.rotate_xy(ca["center_xy_mm"],phase)
                y *= sign
                s = helper.sector_of(x,y,16)
                cid = offset + by_sector[s]
                model.encode(14,side,s,layer,cid)
                ex.place(slab,"EndcapCarrier",[x,y,sign*14.5],helper.frame_for(phase,side),
                         sector=s,carrier=cid)
                by_sector[s] += 1
            ex.place(root,name,[0,0,sign*(u+21.5)],side=side,layer=layer)
    result = add_units(counts, {0:model.unit_zero()}, steel, al)
    result["plates"] = inventory
    return result


def build(tight=False):
    folder = ROOT/"build/paired-tight/F1" if tight else WORK
    folder.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PARENT/"manifest.json").read_text())
    for f, checksum in manifest["sha256"].items():
        if model.sha(ROOT/f) != checksum:
            raise ValueError(f)
    if manifest["option"] != "F1" or len(manifest["systems"]) != 6:
        raise ValueError("Expected #171")
    doc = ET.parse(PARENT/"detector.xml").getroot()
    doc.find("info").set("title","E/600 F1 HCAL Barrel and Endcap interface")
    c = json.loads(model.CONFIG.read_text())
    c["barrel"]["half_z_mm"] = 5740
    c["endcap"].update(front_abs_z_mm=6340,back_abs_z_mm=8930)
    model.validate_config(c)
    if (c["steel_mm"], c["barrel"]["edge_rail_mm"], c["endcap"]["outer_frame_mm"],
            c["endcap"]["inner_frame_mm"], c["endcap"]["quarter_gap_mm"]) != (30,2,20,10,20):
        raise ValueError("Check the material ledger and packing assumptions")
    profile = solve(tight)
    additions = {}
    for system, builder, args in ((13,barrel,profile["selected"]), (14,endcaps,profile)):
        det = doc.find(f"detectors/detector[@id='{system}']")
        additions[system] = builder(det,c,args)
        for node in det.iter():
            if node.get("material") == "Aluminium":
                node.set("material","HCAL_Aluminium")
    ex.write(folder/"detector.xml",doc)
    shutil.copyfile(PARENT/"materials.xml",folder/"materials.xml")
    report = dict(profile=profile, additions=additions)
    (folder/"source.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    manifest["interfaces"]["paired_faces"] = profile
    for name in ("detector.xml","materials.xml","source.json"):
        manifest["sha256"][str((folder/name).relative_to(ROOT))] = model.sha(folder/name)
    (folder/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    for system, row in additions.items():
        print(system,row["total_kg"],row["carriers"],row["channels"])


if __name__ == "__main__":
    build("--tight" in sys.argv)
