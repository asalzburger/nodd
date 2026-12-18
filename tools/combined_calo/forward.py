"""ADR-012 isolated E/600 forward compact. Execute in its own Python process."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
FORWARD = ROOT / "tools/forward_calorimeter"
DESCRIPTOR = "system:8,side:2,component:1,sector:4,ring:2,population:1,fibre:22"


def load(path):
    spec = importlib.util.spec_from_file_location("_combined_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


source = load(ROOT / "tools/fcal_response/export.py")
model, native = source.source_modules()


def coolant_builder():
    # Bind the forward modules even when another subsystem also has a model.py.
    names = ("model", "native", "e600_collar")
    previous = {k: sys.modules.get(k) for k in names}
    try:
        sys.modules.update(model=model, native=native)
        sys.modules["e600_collar"] = load(FORWARD / "e600_collar.py")
        return load(FORWARD / "e600_native.py").coolant
    finally:
        for key, value in previous.items():
            if value is None:
                sys.modules.pop(key, None)
            else:
                sys.modules[key] = value


class Primitives(source.PrimitiveRecorder):
    """Record the extra ROOT operations used by e600_native.coolant."""
    class TGeoRotation:
        def SetMatrix(self, entries):
            self.rows = [list(entries[i:i+3]) for i in (0, 3, 6)]

    def TGeoCombiTrans(self, x, y, z, rotation):
        return dict(centre_mm=[v/native.MM for v in (x, y, z)], rotation=rotation.rows)

    def TGeoTorus(self, name, major, rmin, rmax, start, delta):
        return dict(name=name, kind="torus", major=major/native.MM, rmin=rmin/native.MM,
                    rmax=rmax/native.MM, start_deg=start, delta_deg=delta)


class Assembly(dict):
    def AddNode(self, child, number, transform):
        self["placements"].append(dict(ref=child["name"], number=number, ids={}, **transform))


class Recorder(native.Builder):
    def __init__(self):
        super().__init__(Primitives(), None)
        self.volumes = {}

    def volume(self, name, shape, component, material, role, config=None):
        if name in self.volumes:
            raise ValueError("Repeated forward volume " + name)
        self.volumes[name] = Assembly(name=name, shape=shape, material=material,
                                      role=role, placements=[])
        return self.volumes[name]

    def assembly(self, name):
        return self.volume(name, dict(kind="assembly"), None, None, "assembly")

    def place(self, parent, child, number, x=0., y=0., z=0., phi=0., negative=False):
        ids = {}
        if parent["role"] == "matrix_half" and child["role"] == "hole":
            f = self.fibres[number-1]
            if (x, y) != (f["x_mm"], f["y_mm"]) or number != f["index"]+1:
                raise ValueError("Fibre index disagrees with recorded hole")
            ids = {k: f[k] for k in ("sector", "ring", "population")}
            ids["fibre"] = f["index"]
        parent["placements"].append(dict(ref=child["name"], number=number, centre_mm=[x, y, z],
                                          rotation=source.rotation(phi, negative), ids=ids))


def cells(body, name, front, component):
    for side, sign in ((1, 1), (2, -1)):
        for f in body["fibres"]:
            fields = {k: f[k] for k in ("sector", "ring", "population", "channel")}
            cell = (15 | side << 8 | component << 10 | f["sector"] << 11 | f["ring"] << 15
                    | f["population"] << 17 | f["index"] << 18)
            old = (10 << 32 | (cell >> 8 & 3) << 30 | (cell >> 11 & 15) << 26
                   | (cell >> 15 & 3) << 24 | (cell >> 17 & 1) << 23
                   | (cell >> 10 & 1) << 22 | cell >> 18)
            if old != model.fibre_id(body, f, sign):
                raise ValueError("Forward packed ID round trip failed")
            u = front + (f["z0_mm"]+f["z1_mm"])/2
            yield dict(cell_id=cell, side=side, component=component, fibre=f["index"], **fields,
                       centre_mm=[f["x_mm"], sign*f["y_mm"], sign*u],
                       length_mm=f["z1_mm"]-f["z0_mm"],
                       volume=name + ("_short" if f["population"] else "_long") + "_silica")


def export(option, output):
    if option not in ("F0", "F1"):
        raise ValueError("Expected F0 or F1")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    b, coolant = Recorder(), coolant_builder()
    end, bridge = b.assembly("FCALForwardEnd"), b.assembly("FCALCollector")
    config = model.load_config()
    parts = [("FCALCore", 4850, 8980-4850, model.build(config))]
    if option == "F1":
        parts.append(("FCALCollar", 3950, 440, model.build(model.collar_config(config))))
    rows, probes, ledger = [], [], {}
    for component, (name, front, extent, body) in enumerate(parts):
        b.fibres = body["fibres"]
        obj = b.component(body, name, extent)
        b.place(end, obj, component+1, z=front)
        end["placements"][-1]["ids"]["component"] = component
        rows.extend(cells(body, name, front, component))
        ledger[name] = source.record_inventory(dict(body=name, volumes=b.volumes,
                                                     inventory_per_end=model.inventory(body)))
        for volume, x, y, u in coolant(b, bridge, body["config"], front, core=component == 0):
            for side, sign in ((1, 1), (2, -1)):
                probes.append(dict(volume=volume, side=side, centre_mm=[x, sign*y, sign*u]))
    b.place(end, bridge, 3)
    if len(set(row["cell_id"] for row in rows)) != len(rows):
        raise ValueError("Forward IDs are not unique")
    doc = source.compact_xml(dict(volumes=b.volumes, body=end["name"], front_mm=0))
    doc.find("info").attrib.update(name="CombinedForward", title="ADR-012 forward " + option)
    doc.find("./define/constant[@name='world_z']").set("value", "12000*mm")
    doc.find("./readouts/readout/id").text = DESCRIPTOR
    detector = doc.find("./detectors/detector")
    detector.attrib.update(id="15", type="nODDCombinedForward")
    del detector.attrib["world_material"]
    source.write_xml(output / "detector.xml", doc)
    source.write_xml(output / "materials.xml", source.materials_xml(config))
    result = dict(option=option, system=15, detector="FCAL", collection="FCALHits",
                  id_descriptor=DESCRIPTOR, cells=rows, coolant_probes=probes, components=ledger)
    with (output / "cells.json").open("w") as stream:
        json.dump(result, stream, allow_nan=False, separators=(",", ":"))
        stream.write("\n")
    print(option, len(rows), "silica cores,", len(probes), "water probes")
    return result


def check_placements(R, dd4hep, detector, g, unit, reference, root):
    readout = detector.readout(reference["collection"])
    for key in ("cells", "coolant_probes"):
        for row in reference[key]:
            node = g.FindNode(*(unit*x for x in row["centre_mm"]))
            if not node or str(node.GetVolume().GetName()) != row["volume"]:
                raise ValueError(("Forward navigation mismatch", row, str(g.GetPath())))
    expected = {row["cell_id"]: row for row in reference["cells"]}
    origin = dd4hep.Position(0, 0, 0)

    def visit(node, parent, inherited):
        transform = R.TGeoHMatrix(parent)
        transform.Multiply(node.GetMatrix())
        ids = dict(inherited)
        ids.update({str(p.first): int(p.second) for p in dd4hep.PlacedVolume(node).volIDs()})
        volume = node.GetVolume()
        if dd4hep.Volume(volume).isSensitive():
            fields = R.std.vector("pair<string,int>")()
            for key, value in ids.items():
                fields.emplace_back(key, value)
            cell = int(readout.idSpec().encode(fields))
            row = expected.pop(cell)  # Missing or duplicate physical address fails here.
            if str(volume.GetName()) != row["volume"]:
                raise ValueError("Unexpected sensitive volume")
            if int(readout.segmentation().cellID(origin, origin, cell)) != cell:
                raise ValueError("Forward NoSegmentation closure failed")
            xyz = transform.GetTranslation()
            if max(abs(xyz[k]/unit-row["centre_mm"][k]) for k in range(3)) > 1e-7:
                raise ValueError("Forward global position mismatch")
        for i in range(volume.GetNdaughters()):
            visit(volume.GetNode(i), transform, ids)

    visit(root, R.TGeoHMatrix(), {})
    if expected:
        raise ValueError("Missing sensitive fibre placements")


def check_native(output, reference, library):
    """Independent traversal and navigation of the isolated forward compact."""
    import ROOT as R
    import dd4hep

    R.gROOT.SetBatch(True)
    R.EnableImplicitMT(1)
    R.gRandom.SetSeed(43)
    if R.gSystem.Load(str(library.resolve())) < 0:
        raise RuntimeError("Cannot load forward factory")
    detector = dd4hep.Detector.getInstance()
    try:
        detector.fromXML(str((output / "detector.xml").resolve()))
        g = detector.manager()
        unit = float(dd4hep.mm)
        check_placements(R, dd4hep, detector, g, unit, reference, g.GetTopNode())
        g.CheckOverlaps(.001*unit)
        if g.GetListOfOverlaps().GetEntries():
            raise ValueError("Forward overlaps or extrusions")
        print("PASS forward navigation, physical IDs, centres and overlap screen")
    finally:
        R.DisableImplicitMT()
        dd4hep.Detector.destroyInstance()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("option", choices=["F0", "F1"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-library", type=Path, help="Load this factory and audit the isolated compact")
    args = parser.parse_args()
    report = export(args.option, args.output)
    if args.check_library:
        check_native(args.output, report, args.check_library)
