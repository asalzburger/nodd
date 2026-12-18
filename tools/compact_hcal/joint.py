"""Overlay the separately built passive tracker extension for a cross-PR check."""
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

from layout import ROOT, WORK, read, write
from native_check import scan, overlaps, SYSTEMS

JOINT = WORK.parent/"joint/F1"


def overlay(panels, *, source=WORK, target=JOINT, extra=None):
    target.mkdir(parents=True,exist_ok=True)
    doc = ET.parse(source/"detector.xml")
    fixture = ET.parse(panels/"detector.xml").find("detectors/detector[@id='17']")
    if fixture.get("type")!="nODDTrackerPanels" or len(fixture.findall("piece"))!=392:
        raise ValueError("Expected the 392-piece signal geometry")
    doc.find("detectors").append(fixture)
    if extra is not None:
        doc.find("detectors").append(extra)
    materials = ET.parse(source/"materials.xml")
    for node in ET.parse(panels/"materials.xml").findall("material"):
        if not node.get("name").startswith("TPS_"):
            continue
        for f in node.findall("fraction"):
            name = f.get("ref")
            if name.startswith("TP") and not name.startswith("TPS_"):
                key = name[2:]
                if materials.find(f"element[@name='{key}']") is None:
                    raise ValueError(key)
                f.set("ref",key)
        materials.getroot().append(node)
    manifest = read(source/"manifest.json")
    for name,tree in [("materials.xml",materials),("detector.xml",doc)]:
        tree.write(target/name,encoding="utf-8",xml_declaration=True)
        manifest["sha256"][str((target/name).relative_to(ROOT))] = scan.sha(target/name)
    manifest["panel_inputs"] = {n:scan.sha(panels/n) for n in ("detector.xml","materials.xml")}
    write(target/"manifest.json",manifest)


def check(folder,R,dd4hep,detector,g,mm):
    body = detector.detector("TrackerPanelFixture")
    if body.id()!=17 or g.GetTopVolume().GetNdaughters()!=7 or body.placement().volume().ptr().GetNdaughters()!=392:
        raise ValueError("Passive extension missing")
    overlaps.check(folder,R,dd4hep,detector,g,mm)


if __name__=="__main__":
    import ROOT as R
    panels = Path(sys.argv[1]).resolve()
    overlay(panels)
    ext = ".dylib" if sys.platform=="darwin" else ".so"
    if R.gSystem.Load(str(panels/"plugin"/("libnODDTrackerPanels"+ext)))<0:
        raise RuntimeError("Missing tracker panel plugin")
    scan.run("F1",check,work=JOINT.parent,systems=SYSTEMS)
