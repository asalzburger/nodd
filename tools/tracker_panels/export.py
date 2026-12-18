"""Export a standalone DD4hep compact for the signed tracker signal fixture."""
import json
import xml.etree.ElementTree as ET
from model import AIR, BUILD, CFG, ROOT, build, ref, sha


def materials():
    # Use the complete natural-element table, as in the tracker material builder.
    root = ET.Element("materials")
    weight = {}
    for item in json.loads((ROOT/"detector/config/elements.json").read_text())["elements"]:
        key = item["name"]
        weight[key] = item["A"]
        node = ET.SubElement(root, "element", name="TP"+key, formula=key, Z=str(item["Z"]))
        ET.SubElement(node, "atom", type="A", value=str(item["A"]), unit="g/mol")
    cache = {}

    def add(name, density, masses, state="solid"):
        node = ET.SubElement(root, "material", name=name, state=state)
        ET.SubElement(node, "D", value=str(density), unit="g/cm3")
        for symbol, mass in sorted(masses.items()):
            ET.SubElement(node, "fraction", ref=symbol, n=str(mass/sum(masses.values())))

    add("Air", AIR, {"TPN": .754, "TPO": .234, "TPAr": .012}, "gas")
    add("Vacuum", 1e-12, {"TPH": 1}, "gas")
    for name, atoms in {"Al": {"Al": 1}, "Cu": {"Cu": 1}, "SiO2": {"Si": 1, "O": 2},
                        "PI": {"C": 22, "H": 10, "N": 2, "O": 5}}.items():
        add("TPS_"+name, ref.MATERIAL[name][0], {"TP"+s: weight[s]*n for s, n in atoms.items()})

    def mixture(p):
        content = p["content"]
        if p["group"] == "panel":
            return "TPS_"+next(iter(content))
        capacity = p["volume_mm3"]
        mass = {"TPS_"+k: v*ref.MATERIAL[k][0]/capacity for k, v in content.items()}
        mass["Air"] = AIR*(1-sum(content.values())/capacity)
        key = tuple(sorted((k, round(v, 14)) for k, v in mass.items()))
        if key not in cache:
            cache[key] = f"TPS_mix{len(cache)}"
            add(cache[key], sum(mass.values()), mass)
        return cache[key]

    return root, mixture


def export():
    parts, report = build()
    mat, mixture = materials()
    doc = ET.Element("lccdd")
    ET.SubElement(doc, "info", name="SignalPanels", title="Tracker passive signal fixture",
                  author="nODD", status="prototype", version="0.1")
    ET.SubElement(ET.SubElement(doc, "includes"), "gdmlFile", ref="materials.xml")
    define = ET.SubElement(doc, "define")
    for axis in "xyz":
        ET.SubElement(define, "constant", name="world_"+axis, value=f"{CFG['world_half_mm']}*mm")
    det = ET.SubElement(ET.SubElement(doc, "detectors"), "detector",
                        name="TrackerPanelFixture", id="17", type="nODDTrackerPanels")
    for p in parts:
        e = ET.SubElement(det, "piece", name=p["name"], material=mixture(p))
        for key, val in p["shape"].items():
            if key == "kind":
                e.set(key, val)
            else:
                unit = "rad" if key in ("start", "end", "delta") else "mm"
                e.set(key, f"{val:.17g}*{unit}")
        for axis, x in zip("xyz", p["xyz"]):
            e.set(axis, f"{x:.17g}*mm")
        for j, axis in enumerate(p["axes"]):
            for i, value in enumerate(axis):
                e.set(f"a{i}{j}", f"{value:.17g}")
    BUILD.mkdir(parents=True, exist_ok=True)
    for name, tree in (("detector.xml", doc), ("materials.xml", mat)):
        ET.indent(tree)
        ET.ElementTree(tree).write(BUILD/name, encoding="utf-8", xml_declaration=True)
    report["compact_sha256"] = {key: sha(BUILD/key) for key in ("detector.xml", "materials.xml")}
    (BUILD/"manifest.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    return report


if __name__ == "__main__":
    result = export()
    print(result["count"], "passive placements", result["compact_sha256"])
