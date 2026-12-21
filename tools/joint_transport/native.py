"""Load one joint compact per process and run the existing ROOT overlap screen."""
from collections import Counter
import fcntl
import json
import sys

from geometry import ROOT, BUILD, CALO, OUTPUT, sha, checked_sources

WORK = BUILD/"joint"


CALORIMETERS = {
    10: ("LArBarrel", "LArBarrelHits", 27456),
    11: ("LArEndcaps", "LArEndcapHits", 9856),
    13: ("HCALBarrel", "HCALBarrelHits", 256080),
    14: ("HCALEndcaps", "HCALEndcapHits", 90112),
    15: ("FCAL", "FCALHits", 94272),
    16: ("HCALBarrelStep", "HCALBarrelStepHits", 20576),
}
TRACKERS = ["PixelBarrel", "PixelEndcapN", "PixelEndcapP", "ShortStripBarrel",
            "ShortStripEndcap", "LongStripBarrel", "LongStripEndcap"]


def systems(case):
    rows = [dict(id=i, name=n, readout=r, count=c) for i,(n,r,c) in CALORIMETERS.items()]
    if case != "A":
        groups = json.loads((ROOT/"docs/layouts/tracker-baseline-des043.json").read_text())
        counts = Counter()
        for g in groups["tracker"]["sensitive_groups"]:
            counts[g["system"]] += g["count"]
        for i, name in enumerate(TRACKERS, 1):
            readout = {2:"PixelEndcapHits", 3:"PixelEndcap3Hits"}.get(i, name+"Hits")
            rows.append(dict(id=i, name=name, readout=readout, count=counts[i]))
    return rows


def inputs(case):
    if case not in ("A","B","C"):
        raise ValueError(case)
    directory = CALO if case=="A" else OUTPUT/case
    sources = checked_sources()
    files = {n: sha(directory/n) for n in ("detector.xml", "materials.xml")}
    if case!="A":
        manifest = json.loads((directory/"manifest.json").read_text())
        if (manifest["case"]!=case or manifest["sha256"]!=files or manifest["inputs"]!=sources):
            raise ValueError("Stale joint compact")
    names = ["e600/ec/libnODDLArBarrelPrototype", "e600/ec/libnODDLArEndcapPrototype",
             "joint/hcal/libnODDHCALResponsePrototype", "combined/fc/libnODDCombinedForward"]
    if case!="A":
        names.extend("joint/native/detector/libnODD"+n for n in
                     ("PixelBarrel","BeamPipe","ShortStripBarrel","ShortStripEndcap","LongStrip"))
    if case=="C":
        names.append("panels/plugin/libnODDTrackerPanels")
    ext = ".dylib" if sys.platform=="darwin" else ".so"
    return directory, files, [BUILD/(name+ext) for name in names]


def verify(case):
    sys.path.insert(0, str(ROOT/"tools/combined_calo"))
    from overlaps import check
    import ROOT as R
    import dd4hep
    directory, files, libs = inputs(case)
    folder = WORK/"checks"/case
    folder.mkdir(parents=True, exist_ok=True)
    R.gROOT.SetBatch(True)
    R.EnableImplicitMT(1)
    R.gRandom.SetSeed(43)
    for lib in libs:
        if R.gSystem.Load(str(lib)) < 0:
            raise RuntimeError(lib)
    d = dd4hep.Detector.getInstance()
    try:
        d.fromXML(str(directory/"detector.xml"))
        g = d.manager()
        for s in systems(case):
            name = s["name"]
            if d.detector(name).id()!=s["id"] or d.sensitiveDetector(name).readout().name()!=s["readout"]:
                raise ValueError(name)
        if case!="A" and d.detector("BeamPipe").id()!=0:
            raise ValueError("Beam pipe")
        if case=="C":
            panel = d.detector("TrackerPanelFixture")
            if panel.id()!=17 or panel.placement().volume().ptr().GetNdaughters()!=392:
                raise ValueError("Panel fixture")
        check(folder,R,dd4hep,d,g,float(dd4hep.mm))
        (folder/"verified.json").write_text(json.dumps(dict(case=case, compact=files,
            libraries={p.name:sha(p) for p in libs}, systems=systems(case)),indent=2)+"\n")
    finally:
        R.DisableImplicitMT()
        dd4hep.Detector.destroyInstance()


if __name__=="__main__":
    case = sys.argv[1]
    if case not in ("A","B","C"):
        raise ValueError(case)
    # Serialize writers when overlapping campaign launches reuse a case.
    folder = WORK/"checks"/case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/"check.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        directory, files, libs = inputs(case)
        previous = folder/"verified.json"
        if ("--force" not in sys.argv and previous.exists() and
                json.loads(previous.read_text()) == dict(case=case, compact=files,
                    systems=systems(case), libraries={p.name:sha(p) for p in libs}) and
                not json.loads((folder/"overlaps.json").read_text())["findings"]):
            print("Reusing matching native receipt",case)
        else:
            verify(case)
