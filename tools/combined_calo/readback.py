"""Synthetic cellID I/O test at native sensitive points. No shower transport."""
from array import array
import json
import math
import sys

from scan import SYSTEMS, run


def points(g, dd4hep, mm, eta, phi):
    direction = [math.cos(phi)/math.cosh(eta), math.sin(phi)/math.cosh(eta), math.tanh(eta)]
    g.InitTrack(0., 0., 0., *direction)
    nav = g.GetCurrentNavigator()
    distance = 0.
    probes = []
    while distance < 12000*mm:
        sensitive = dd4hep.Volume(nav.GetCurrentNode().GetVolume()).isSensitive()
        nav.FindNextBoundaryAndStep(12000*mm-distance)
        length = nav.GetStep()
        if not length > 0:
            raise ValueError("Stuck navigator")
        if sensitive and length > 1.e-6*mm:
            probes.append([(distance+length/2)*x for x in direction])
        distance += length
    return probes


def identify(g, detector, R, dd4hep, point, systems=SYSTEMS):
    node = g.FindNode(*point)
    if not dd4hep.Volume(node.GetVolume()).isSensitive():
        raise ValueError(point)
    nav = g.GetCurrentNavigator()
    tags = {}
    for n in [node]+[nav.GetMother(i) for i in range(1, nav.GetLevel()+1)]:
        for pair in dd4hep.PlacedVolume(n).volIDs():
            if str(pair.first) in tags:
                raise ValueError("Repeated placement field")
            tags[str(pair.first)] = int(pair.second)
    fields = R.std.vector("pair<string,int>")()
    for name, value in tags.items():
        fields.emplace_back(name, value)
    system = tags["system"]
    readout = detector.readout(dict(systems.values())[system])
    raw = int(readout.idSpec().encode(fields))
    local = array("d", [0.]*3)
    nav.MasterToLocal(array("d", point), local)
    seg = readout.segmentation()
    cell = int(seg.cellID(dd4hep.Position(*local), dd4hep.Position(*point), raw))
    if cell & 255 != system:
        raise ValueError("Readout crossed systems")
    centre = seg.position(cell)
    if not all(math.isfinite(x) for x in (centre.x(), centre.y(), centre.z())):
        raise ValueError("Nonfinite cell reference")
    if system in (13, 14, 15, 16) and int(seg.volumeID(cell)) != raw:
        raise ValueError("Tile or fibre raw ID changed")
    return system, raw, cell


def readback(folder, R, dd4hep, detector, g, mm, *, systems=SYSTEMS, forward=None, extra_points=()):
    probes = []
    for eta in (.3, 1., 1.6, 2.5, 3.4, 4.2):
        for sign in (-1, 1):
            for phi in (.123, .41):
                probes.extend(points(g, dd4hep, mm, sign*eta, phi))
    cells = json.loads(((forward or folder)/"forward/cells.json").read_text())["cells"]
    probes += [[x*mm for x in row["centre_mm"]] for row in cells[::4000]]
    probes.extend(extra_points)
    expected = [identify(g, detector, R, dd4hep, p, systems) for p in probes]
    path = str(folder/"probes.root")
    with R.TFile(path, "RECREATE") as output:
        tree = R.TTree("probes", "Synthetic sensitive point identifiers")
        columns = [array("Q", [0]) for _ in range(3)]
        for field, col in zip(("system", "raw", "cell"), columns):
            tree.Branch(field, col, field+"/l")
        for row in expected:
            for col, x in zip(columns, row):
                col[0] = x
            tree.Fill()
        tree.Write()
    with R.TFile(path, "READ") as saved:
        rows = [(int(r.system), int(r.raw), int(r.cell)) for r in saved.Get("probes")]
    if rows != expected:
        raise ValueError("Raw or segmented ID changed in ROOT I/O")
    counts = {name: sum(s == system for s, _, _ in rows) for system, name in systems.values()}
    if min(counts.values()) == 0:
        raise ValueError(counts)
    print(counts, flush=True)
    (folder/"readback.json").write_text(json.dumps(counts, indent=2)+"\n")
    return rows


if __name__ == "__main__":
    run(sys.argv[1], readback)
