"""Native screens. Invoke in a fresh process, with the same libraries as #169."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools/combined_calo"))
import scan
import overlaps
import readback
import audit

BASE = ROOT/"build/combined/F1"
SYSTEMS = dict(scan.SYSTEMS, HCALBarrelStep=(16, "HCALBarrelStepHits"))


def inspect(folder, R, dd4hep, detector, g, mm):
    roots = {int(p.second): n for n in audit.children(g.GetTopVolume())
             for p in dd4hep.PlacedVolume(n).volIDs() if str(p.first) == "system"}
    if set(roots) != {i for i, _ in SYSTEMS.values()} or g.GetTopVolume().GetNdaughters() != 6:
        raise ValueError("Wrong number of systems")
    source = json.loads((folder/"step.json").read_text())
    row = audit.physical(roots[16].GetVolume(), R, dd4hep, 16, mm, {})
    audit.compare(row, {k: dict(mass_g=v) for k, v in source["mass_g"].items()}, source["carriers"])
    # Enumerate actual placement keys. Disjoint carrier prefixes times
    # each validated unit table give the full channel count without expansion.
    import xml.etree.ElementTree as ET
    doc = ET.parse(folder/"detector.xml")
    ro = doc.find("readouts/readout[@name='HCALBarrelStepHits']")
    table = ro.find("segmentation").get("tile_table_mm").split()
    tiles = {}
    for i in range(0, len(table), 9):
        uid, module, sensor = map(int, table[i:i+3])
        if (module, sensor) in tiles.setdefault(uid, set()):
            raise ValueError("Duplicate cell")
        tiles[uid].add((module, sensor))
    def tags(node):
        return {str(p.first): int(p.second) for p in dd4hep.PlacedVolume(node).volIDs()}
    prefixes = set()
    channels = 0
    for sector in audit.children(roots[16].GetVolume()):
        for ca in audit.children(sector.GetVolume()):
            fields = tags(ca)
            if "carrier" not in fields:
                continue
            fields.update(tags(sector))
            key = fields["sector"], fields["layer"], fields["carrier"]
            if fields["side"] or key in prefixes:
                raise ValueError("Bad step carrier")
            prefixes.add(key)
            active, = [n for n in audit.children(ca.GetVolume()) if dd4hep.Volume(n.GetVolume()).isSensitive()]
            uid = tags(active)["unit"]
            for module, sensor in tiles[uid]:
                # DES-046 bit capacities and offsets. Only the low system byte changes.
                audit.hcal.encode(13, 0, *key, module, sensor, uid)
            channels += len(tiles[uid])
    if channels != source["channels"] or len(prefixes) != source["carriers"]:
        raise ValueError("Bad step multiplicity")
    row.update(channels=channels, unique_carriers=len(prefixes))
    (folder/"audit.json").write_text(json.dumps(row, indent=2, allow_nan=False)+"\n")
    readback.readback(folder, R, dd4hep, detector, g, mm, systems=SYSTEMS, forward=BASE)
    def ids(path):
        with R.TFile(str(path/"probes.root"), "READ") as saved:
            return [(int(r.system), int(r.raw), int(r.cell)) for r in saved.Get("probes")]
    probes = ids(folder)
    if [p for p in probes if p[0] != 16] != ids(BASE):
        raise ValueError("Existing probe sequence changed")
    print("Matched parent probes", row["total_kg"], channels, flush=True)


def nearby(*args):
    scan.scan(*args, grid=[.5, .84], phis=[11.25+d for d in (-.01, -.001, .001, .01)],
              output="nearby.dat")


if __name__ == "__main__":
    if sys.argv[1] == "parent":
        scan.run("F1", nearby)
        sys.exit(0)
    action = {"overlaps": overlaps.check, "inspect": inspect, "nearby": nearby, "scan": scan.scan}[sys.argv[1]]
    scan.run("F1", action, work=ROOT/"build/stepped", systems=SYSTEMS)
