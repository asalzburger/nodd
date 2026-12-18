"""Native DD4hep checks. Each invocation owns its detector singleton."""
import sys

from faces import ROOT, WORK

sys.path.insert(0, str(ROOT/"tools/combined_calo"))
import scan
import overlaps

SYSTEMS = dict(scan.SYSTEMS, HCALBarrelStep=(16,"HCALBarrelStepHits"))


def nearby(*args):
    scan.scan(*args, grid=[.16,.5,.84,.98,1.],
              phis=[phi+d for phi in (11.25,191.25) for d in (-.01,-.001,.001,.01)],
              output="seam-control.dat")


if __name__ == "__main__":
    actions = {"paths":scan.scan, "nearby":nearby, "overlaps":overlaps.check}
    if sys.argv[1] == "inspect":
        from verify import inspect
        actions["inspect"] = inspect
    work = ROOT/"build/paired-tight" if "--tight" in sys.argv else WORK.parent
    if sys.argv[1] == "parent":
        scan.run("F1", nearby, work=ROOT/"build/stepped", systems=SYSTEMS)
    else:
        scan.run("F1", actions[sys.argv[1]], work=work, systems=SYSTEMS)
