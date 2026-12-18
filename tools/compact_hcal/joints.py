"""Keep the 16-gon and the cassette frame fixed. Vary only the steel cuts."""
from copy import deepcopy
import math
import xml.etree.ElementTree as ET

from compact import ex, model

OFFSETS = (-8.4375, -2.8125, 2.8125, 8.4375)


def group(index):
    return (index // 4) % len(OFFSETS)


def quarter(helper, a, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    first = helper.clip_halfplane(helper.polygon(a,16),c,s,10)
    return helper.clip_halfplane(first,-s,c,10)


def reshape(plate, apothem, g, helper):
    outer, inner = [quarter(helper,a,OFFSETS[g]) for a in (apothem-20,310)]
    plate.remove(plate.find("shape"))
    shape = ex.polygon(plate,outer,30)
    cut = ET.SubElement(shape,"cut",kind="xtru")
    ex.dim(cut,depth=30)
    for x,y in inner:
        ex.dim(ET.SubElement(cut,"vertex"),x=x,y=y)
    ex.pose(cut,[0,0,0])
    area = helper.polygon_area
    delta = [area(poly)-area(helper.quarter_polygon(a,20,16))
             for poly,a in ((outer,apothem-20),(inner,310))]
    return 8*30*(delta[0]-delta[1])*.00785  # both sides, grams


def stagger(det, p):
    helper = model.endcap_helpers()
    table = {q.get("name"):q for q in det.findall("template")}
    delta = 0.
    for i,(layer,a) in enumerate(zip(p["layers"],p["apothems_mm"],strict=True)):
        delta += reshape(table[f"Nose{layer}Steel"],a,group(i),helper)
    # Each phase template is shared. Split it into four groups without
    # touching any placement matrix or sensitive daughter.
    name = "EndcapQuarterSteel"
    masses = []
    for t in list(table):
        if t != name and not t.startswith("EndcapLayerS"):
            continue
        original = table[t]
        index = list(det).index(original)
        det.remove(original)
        for g in range(len(OFFSETS)):
            copy = deepcopy(original)
            copy.set("name",f"{t}G{g}")
            if t == name:
                masses.append(reshape(copy,5710,g,helper))
            else:
                for child in copy.findall(f"place[@ref='{name}']"):
                    child.set("ref",f"{name}G{g}")
            det.insert(index+g,copy)
    for side in (1,2):
        layers = table[f"EndcapSide{side}"].findall("place[@layer]")
        if len(layers) != p["full_layers"]:
            raise ValueError(len(layers))
        for layer in layers:
            g = group(len(p["layers"])+int(layer.get("layer")))
            layer.set("ref",layer.get("ref")+f"G{g}")
            if side==1:
                delta += masses[g]
    return delta
