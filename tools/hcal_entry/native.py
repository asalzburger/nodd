"""One fresh DD4hep process per stage. Never load the Air witnesses for depth."""
import sys
import math
from functools import partial

from entry import ROOT, WORK, BASE, read

sys.path.insert(0,str(ROOT/"tools/compact_hcal"))
from native_check import SYSTEMS, scan, overlaps, paths, TRACE
from joint import overlay
from check import inspect

JOINT = WORK.parent/"joint/F1"


def check_joint(folder,R,dd4hep,detector,g,mm):
    if g.GetTopVolume().GetNdaughters()!=8:
        raise ValueError("Incomplete overlay")
    for name,sid,n in (("TrackerPanelFixture",17,392),("EntryRoutes",18,1512)):
        body = detector.detector(name)
        if body.id()!=sid or body.placement().volume().ptr().GetNdaughters()!=n:
            raise ValueError(name)
    overlaps.check(folder,R,dd4hep,detector,g,mm)


def fine(folder,R,dd4hep,detector,g,mm):
    """Matched fine scan across the new rows, including both sides of cracks."""
    if not R.gInterpreter.Declare(TRACE):
        raise RuntimeError("Trace compilation")
    for v in g.GetListOfVolumes():
        if dd4hep.Volume(v).isSensitive() and str(v.GetMaterial().GetName())=="PSHost":
            R.compactz.add(v)
    steel = g.GetMaterial("Steel235")
    angles = [10.,11.249,11.25,11.251,90.,191.249,191.25,191.251]
    name = "before" if folder==BASE else "after"
    with (WORK.parent/(name+".dat")).open("w") as dest:
        for side in (-1,1):
            for i in range(850,1161):
                for phi in angles:
                    row = R.compactz.ray(g,mm,steel,side,i/1000,math.radians(phi))
                    print(side,i/1000,phi,*row,file=dest)


def main(stage):
    if stage=="joint":
        import ROOT as R
        from routes import detector
        panels = ROOT/"build/panels"
        inputs = read(ROOT/"docs/validation/compact-hcal/results.json")["cases"]["stagger"]["joint"]["inputs"]
        if any(scan.sha(panels/k)!=v for k,v in inputs.items()):
            raise ValueError("Tracker fixture differs from #176")
        overlay(panels,source=WORK,target=JOINT,extra=detector())
        ext = ".dylib" if sys.platform=="darwin" else ".so"
        if R.gSystem.Load(str(panels/"plugin"/("libnODDTrackerPanels"+ext)))<0:
            raise RuntimeError("Missing panels plugin")
        scan.run("F1",check_joint,work=JOINT.parent,systems=SYSTEMS)
    elif stage in ("before","after"):
        scan.run("F1",fine,work=(BASE if stage=="before" else WORK).parent,systems=SYSTEMS)
    elif stage=="control":
        scan.run("F1",partial(paths,out=BASE.parent),work=BASE.parent,systems=SYSTEMS)
    else:
        actions = dict(inspect=inspect,paths=partial(paths,out=WORK.parent),overlaps=overlaps.check)
        scan.run("F1",actions[stage],work=WORK.parent,systems=SYSTEMS)


if __name__=="__main__":
    main(sys.argv[1])
