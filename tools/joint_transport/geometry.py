"""Isolated zero-field transport compacts from DES043, #176 and #178."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"
TRACKER = BUILD / "joint/tracker"
CALO = BUILD / "entry/F1"
PANELS = BUILD / "panels"
OUTPUT = BUILD / "joint/geometry"
ACTIVE = {*range(1, 8), 10, 11, 13, 14, 15, 16}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked_sources():
    def receipt(name):
        return json.loads((ROOT / "docs/validation" / name).read_text())

    tracker = receipt("DES-043/integration/summary.json")["payload_audit"]["artifacts"]["xml_sha256"]
    entry = receipt("hcal-entry/results.json")
    calo = receipt("combined-calo/results.json")["cases"]["F1"]["sha256"]
    expected = {TRACKER / n: tracker[n] for n in ("tracker.xml", "materials.xml")}
    expected[CALO / "detector.xml"] = entry["compact_sha256"]
    expected[CALO / "materials.xml"] = calo["build/combined/F1/materials.xml"]
    expected.update({PANELS / n: digest for n, digest in entry["tracker_inputs"].items()})
    for path, digest in expected.items():
        if sha(path) != digest:
            raise ValueError(f"Source XML differs from the recorded prototype: {path}")
    return {str(p.relative_to(ROOT)): digest for p, digest in expected.items()}


def recipe(node):
    density = node.find("D")
    return (density.get("unit"), float(density.get("value")), node.get("state"),
            sorted((f.tag, f.get("ref"), float(f.get("n"))) for f in node if f.get("ref")))


def add_tracker_materials(materials, extra, tracker):
    """Resolve name collisions without replacing either component's recipes."""
    base = {m.get("name"): m for m in materials}
    rename = {}
    for node in extra.findall("element"):
        if ET.tostring(node).strip() != ET.tostring(base[node.get("name")]).strip():
            raise ValueError("Different element definitions")
    for node in extra.findall("material"):
        name = node.get("name")
        if name in base and recipe(node) != recipe(base[name]):
            if name in ("Air", "Vacuum", "Beryllium"):
                raise ValueError("Inconsistent common medium " + name)
            rename[name] = "Tracker_" + name
    # Equal symbolic fractions can still refer to different compounds.
    # Propagate renaming through the complete recipe graph (e.g. CFRP and Foam).
    changed = True
    while changed:
        changed = False
        for node in extra.findall("material"):
            name = node.get("name")
            if name in base and name not in rename and any(f.get("ref") in rename for f in node):
                rename[name] = "Tracker_" + name
                changed = True
    for node in extra.findall("material"):
        name = node.get("name")
        if name in base and name not in rename:
            continue
        node.set("name", rename.get(name, name))
        for part in node:
            if part.get("ref") in rename:
                part.set("ref", rename[part.get("ref")])
        materials.append(node)
    for node in tracker.find("detectors").iter():
        for key, value in node.attrib.items():
            if (key == "material" or key.endswith("_material")) and value in rename:
                node.set(key, rename[value])
    return rename


def split_collection(tracker):
    """Keep the original bit fields but give each pixel end a distinct EDM collection."""
    readouts = tracker.find("readouts")
    source = readouts.find("readout[@name='PixelEndcapHits']")
    positive = tracker.find("detectors/detector[@id='3']")
    if positive.get("readout") != source.get("name") or positive.get("name") != "PixelEndcapP":
        raise ValueError("Unexpected positive pixel end")
    clone = deepcopy(source)
    clone.set("name", "PixelEndcap3Hits")
    positive.set("readout", clone.get("name"))
    readouts.append(clone)


def systems(doc, panels):
    detectors = doc.findall("detectors/detector")
    ids = [int(node.get("id")) for node in detectors]
    if set(ids) != ACTIVE | {0} | ({17} if panels else set()) or len(ids) != len(set(ids)):
        raise ValueError("Duplicate or missing system")
    mapping = {i: d.get("readout") for i, d in zip(ids, detectors, strict=True) if d.get("readout")}
    names = [node.get("name") for node in doc.findall("readouts/readout")]
    if set(mapping) != ACTIVE or len(names) != len(ACTIVE) or set(names) != set(mapping.values()):
        raise ValueError("Readout mismatch")
    return mapping


def add_panels(doc, materials):
    # The same passive pieces as the #178 overlay, without its Air witnesses.
    fixture = ET.parse(PANELS / "detector.xml").find("detectors/detector[@id='17']")
    if fixture.get("type") != "nODDTrackerPanels" or len(fixture.findall("piece")) != 392:
        raise ValueError("Expected the 392-piece signal geometry")
    doc.find("detectors").append(fixture)
    for node in ET.parse(PANELS / "materials.xml").findall("material"):
        if node.get("name").startswith("TPS_"):
            for part in node:
                ref = part.get("ref", "")
                if ref.startswith("TP") and not ref.startswith("TPS_"):
                    part.set("ref", ref[2:])
            materials.append(node)


def write_xml(path, root):
    """Keep the previous compact readable until the complete XML is closed."""
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            ET.ElementTree(root).write(stream, encoding="utf-8", xml_declaration=True)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def generate():
    sources = checked_sources()
    doc = ET.parse(CALO / "detector.xml").getroot()
    materials = ET.parse(CALO / "materials.xml").getroot()
    tracker = ET.parse(TRACKER / "tracker.xml").getroot()
    rename = add_tracker_materials(materials, ET.parse(TRACKER / "materials.xml").getroot(), tracker)
    split_collection(tracker)
    for constant in tracker.find("define"):
        if not constant.get("name").startswith("world_"):
            doc.find("define").append(constant)
    doc.insert(list(doc).index(doc.find("readouts")), tracker.find("display"))
    for section in ("readouts", "detectors"):
        doc.find(section).extend(tracker.find(section))
    for case in ("B", "C"):
        folder = OUTPUT / case
        folder.mkdir(parents=True, exist_ok=True)
        if case == "C":
            add_panels(doc, materials)
        doc.find("info").set("title", f"Joint tracker and calorimeter prototype {case}")
        mapping = systems(doc, case == "C")
        by_name = {node.get("name") for node in materials}
        if len(by_name) != len(materials) or any(f.get("ref") not in by_name for f in materials.iter() if f.get("ref")):
            raise ValueError("Duplicate name or missing material dependency")
        hashes = {}
        for name, root in (("detector.xml", doc), ("materials.xml", materials)):
            path = folder / name
            write_xml(path, root)
            hashes[name] = sha(path)
        manifest = dict(case=case, sha256=hashes, inputs=sources, readouts=mapping,
                        tracker_material_aliases=rename, panel_pieces=392 if case == "C" else 0)
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        print(case, hashes, rename, flush=True)


if __name__ == "__main__":
    generate()
