"""Build an opt-in E/600 compact from the native components, preserving local recipes."""
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import interfaces

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "build/combined"
SOURCES = [ROOT / "build/e600/e400/combined", ROOT / "build/e600/hcal"]
SYSTEMS = {"LArBarrel": (10, "LArBarrelHits"), "LArEndcaps": (11, "LArEndcapHits"),
           "HCALBarrel": (13, "HCALBarrelHits"), "HCALEndcaps": (14, "HCALEndcapHits"),
           "FCAL": (15, "FCALHits")}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recipe(node):
    return (node.tag, sorted(node.items()), (node.text or "").strip(), [recipe(c) for c in node])


def merge(target, table, node):
    key = node.tag, node.attrib["name"]
    if key in table:
        if node.tag not in ("material", "element") or recipe(node) != recipe(table[key]):
            raise ValueError(f"Conflicting definition {key}")
    else:
        target.append(node)
        table[key] = node


def assemble(option):
    if option not in ("F0", "F1"):
        raise ValueError(option)
    out = WORK / option
    screen = interfaces.check()
    if min(screen["world_margin_xyz_mm"]) <= 0:
        raise ValueError("Insufficient world clearance")
    doc = ET.Element("lccdd")
    ET.SubElement(doc, "info", name="CombinedCalo", title=f"ADR-012 E/600 {option}",
                  author="nODD", version="0.1", status="prototype")
    ET.SubElement(ET.SubElement(doc, "includes"), "gdmlFile", ref="materials.xml")
    define = ET.SubElement(doc, "define")
    for axis, half in zip("xyz", screen["proposed_navigation_world_half_xyz_mm"]):
        ET.SubElement(define, "constant", name="world_"+axis, value=f"{half}*mm")
    materials = ET.Element("materials")
    collections = {k: ET.SubElement(doc, k) for k in ("readouts", "detectors")}
    names, hashes = {}, {}
    for directory in [*SOURCES, out/"forward"]:
        for filename in ("materials.xml", "detector.xml"):
            path = directory / filename
            hashes[str(path.relative_to(ROOT))] = sha(path)
            tree = ET.parse(path).getroot()
            aliases = {"Aluminium": "HCAL_Aluminium"} if directory == SOURCES[1] else {}
            if directory == out/"forward":
                if tree.tag == "materials":
                    # The standalone writer defaults all non-gases to solid.
                    # Correct only the phase metadata in this opt-in compact.
                    tree.find("material[@name='FCAL_water']").set("state", "liquid")
                aliases = {"Air": "FCAL_Air", "Vacuum": "FCAL_Vacuum"}
            if aliases:
                for node in tree.iter():
                    for attr in ("name", "ref", "material"):
                        if node.get(attr) in aliases:
                            node.set(attr, aliases[node.get(attr)])
            if tree.tag == "materials":
                for node in tree:
                    merge(materials, names, node)
            else:
                for key, target in collections.items():
                    for node in tree.find(key):
                        merge(target, names, node)
    actual = {n.get("name"): (int(n.get("id")), n.get("readout")) for n in doc.find("detectors")}
    if actual != SYSTEMS or len(set(i for i, _ in actual.values())) != len(actual):
        raise ValueError(actual)
    for system, readout in actual.values():
        if names["readout", readout].findtext("id").split(",")[0] != "system:8":
            raise ValueError(system)
    for name, tree in [("materials.xml", materials), ("detector.xml", doc)]:
        ET.indent(tree)
        ET.ElementTree(tree).write(out/name, encoding="utf-8", xml_declaration=True)
        hashes[str((out/name).relative_to(ROOT))] = sha(out/name)
    (out/"manifest.json").write_text(json.dumps(dict(sha256=hashes, systems=actual,
        option=option, interfaces=screen), indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    assemble(sys.argv[1])
