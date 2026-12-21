"""Compare the two HCAL libraries in separate ROOT processes, then compare readbacks."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from native import inputs, sha, WORK
from results import OUT, load

AUDIT = WORK/"winding"
REFERENCE = "241e33b9b9665725f120269b1d50f7a51fd523dd"
EXPECTED = {13: 97, 16: 56}


def snapshot(label, lib):
    import ROOT as R
    import dd4hep

    directory, compact, libraries = inputs("A")
    path = directory/"detector.xml"
    names = {}
    counts = Counter()
    for detector in ET.parse(path).findall("detectors/detector"):
        sid = int(detector.get("id"))
        if sid not in EXPECTED:
            continue
        for t in detector.findall("template"):
            if t.find("shape").get("kind") == "arb8":
                names[detector.get("name")+t.get("name")] = sid
                counts[sid] += 1
    if counts != EXPECTED or len(names) != sum(counts.values()):
        raise ValueError("HCAL template inventory changed")

    hcal, = [p for p in libraries if p.stem == "libnODDHCALResponsePrototype"]
    if lib:
        libraries[libraries.index(hcal)] = lib
    for p in libraries:
        if R.gSystem.Load(str(p)) < 0:
            raise RuntimeError(p)
    d = dd4hep.Detector.getInstance()
    try:
        d.fromXML(str(path))
        faces = {}
        for name, sid in sorted(names.items()):
            volume = d.manager().FindVolumeFast(name)
            shape = volume.GetShape()
            if shape.ClassName() != "TGeoArb8":
                raise ValueError(name)
            xy = [float(shape.GetVertices()[i]) for i in range(16)]
            for start in (0, 8):
                pts = list(zip(xy[start:start+8:2],xy[start+1:start+8:2]))
                if not sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1])) < 0:
                    raise ValueError(f"Non-clockwise native face in {name}")
            faces[name] = [sid, str(volume.GetMaterial().GetName()), shape.GetDz(),
                           shape.Capacity(), *xy]
        AUDIT.mkdir(parents=True,exist_ok=True)
        out = dict(compact=compact, library=sha(lib or hcal), faces=faces)
        (AUDIT/f"{label}.json").write_text(json.dumps(out,allow_nan=False)+"\n")
        print(label, len(faces), "native HCAL solids")
    finally:
        dd4hep.Detector.destroyInstance()


def compare():
    a, b = [load(AUDIT/f"{s}.json") for s in ("before","after")]
    if (a["compact"] != b["compact"] or a["library"] == b["library"]
            or a["faces"] != b["faces"] or len(b["faces"]) != sum(EXPECTED.values())):
        raise ValueError("Native HCAL solid comparison failed")
    digest = hashlib.sha256(json.dumps(b["faces"],sort_keys=True).encode()).hexdigest()
    report = dict(reference=REFERENCE, by_system=EXPECTED, matched_solids=len(b["faces"]),
                  native_faces_sha256=digest, runs={})
    for key, plugin in (("before",a), ("after",b)):
        log = (AUDIT/f"{key}.log").read_text(errors="replace")
        n = log.count("TGeoArb8::ComputeTwist")
        if n != (153 if key=="before" else 0):
            raise ValueError(f"Unexpected {key} winding diagnostics")
        report[key] = dict(library_sha256=plugin["library"], reorderings=n)
    report["native_diagnostics"] = {}
    for case in "ABC":
        log = (AUDIT/f"native-{case}.log").read_text(errors="replace")
        if "TGeoArb8::ComputeTwist" in log or "Vertices must be defined clockwise" in log:
            raise ValueError(f"Unexpected winding diagnostics in {case}")
        old_screen = load(AUDIT/"before/checks"/case/"overlaps.json")
        if old_screen != load(WORK/"checks"/case/"overlaps.json") or old_screen["findings"]:
            raise ValueError(f"Changed overlap report in {case}")
        report["native_diagnostics"][case] = 0
    old = AUDIT/"before"
    for label, cases in (("joint","ABC"),("control","A"),("serial","C"),("replay","C")):
        for case in cases:
            rel = Path("runs")/label/case
            folders = [old/rel, WORK/rel]
            left, right = [load(p/"run.json") for p in folders]
            if any(left[key] != right[key] for key in
                   ("case","events","workers","seed","compact","physics","cut_mm","geant4","datasets")):
                raise ValueError(f"Changed run conditions in {rel}")
            if left.get("carrier_region",False) != right["carrier_region"]:
                raise ValueError(f"Changed production region in {rel}")
            if left["sha256"]["primaries.json"] != right["sha256"]["primaries.json"]:
                raise ValueError(f"Unmatched primaries in {rel}")
            fingerprints = []
            if left["exit_code"] or right["exit_code"]:
                raise ValueError(f"Unsuccessful run in {rel}")
            for folder, run, snap in zip(folders,(left,right),(a,b),strict=True):
                plugin, = [h for name,h in run["sha256"].items()
                           if Path(name).stem == "libnODDHCALResponsePrototype"]
                if plugin != snap["library"] or sha(folder/"events.root") != run["sha256"]["events.root"]:
                    raise ValueError(f"Unmatched library or event file in {folder}")
                if (folder/"transport.log").read_text(errors="replace").count(
                        "TGeoArb8::ComputeTwist") != (153 if folder == old/rel else 0):
                    raise ValueError(f"Unexpected winding diagnostics in {folder}")
                rows = load(folder/"readback.json")
                if [r["event"] for r in rows] != list(range(run["events"])):
                    raise ValueError(f"Incomplete event list in {folder}")
                fingerprints.append([r["sha256"] for r in rows])
            if fingerprints[0] != fingerprints[1]:
                raise ValueError(f"Changed saved hits in {rel}")
            report["runs"][f"{label}/{case}"] = dict(matched=len(fingerprints[0]),
                fingerprints_sha256=hashlib.sha256("".join(fingerprints[0]).encode()).hexdigest())
    (OUT/"winding.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Matched",report["matched_solids"],"solids and",
          sum(v["matched"] for v in report["runs"].values()),"events")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("before","after","compare"))
    parser.add_argument("--old-library",type=Path)
    args = parser.parse_args()
    if (args.action=="before") != bool(args.old_library):
        parser.error("Supply --old-library only for the before snapshot")
    if args.action=="compare":
        compare()
    else:
        snapshot(args.action,args.old_library)
