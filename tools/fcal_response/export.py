#!/usr/bin/env python3
"""Faithful DES039 common-body DD4hep export; geometry artifacts stay local.

The unchanged ROOT builder is executed against a primitive/placement recorder.
It therefore remains the construction authority for passive hardware as well
as every real finite fibre. No optical fanout is added to its native scope.
"""
import argparse
from collections import Counter, defaultdict
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
DESCRIPTOR = "fibre:22,component:1,population:1,ring:2,sector:4,side:2,system:8"
SOURCE_REVISION = "bfd0ed0e7e8a92fa7004458e5748574099b06888"
I = [[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]]
MATERIAL_NAMES = {k: "FCAL_" + k for k in
                  ("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap",
                   "aluminium", "silicon", "water", "air")}


def sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_modules():
    """Load the exact source files without ambiguous generic module imports."""
    directory = ROOT / "tools/forward_calorimeter"
    def load(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    model = load("_nodd_fcal_design_model", directory / "model.py")
    old = sys.modules.get("model")
    sys.modules["model"] = model
    try:
        native = load("_nodd_fcal_source_native", directory / "native.py")
    finally:
        if old is None:
            sys.modules.pop("model", None)
        else:
            sys.modules["model"] = old
    return model, native


def rotation(phi=0., negative=False):
    a = math.radians(phi)
    c, s = math.cos(a), math.sin(a)
    sign = -1. if negative else 1.
    return [[c, -s * sign, 0.], [s, c * sign, 0.], [0., 0., sign]]


class PrimitiveRecorder:
    """The source native builder supplies centimetres to ROOT constructors."""
    def TGeoTube(self, name, rmin, rmax, half_z):
        return dict(name=name, kind="tube", rmin=rmin / .1, rmax=rmax / .1,
                    length=2 * half_z / .1, start_deg=0., end_deg=360.)

    def TGeoTubeSeg(self, name, rmin, rmax, half_z, first, last):
        result = self.TGeoTube(name, rmin, rmax, half_z)
        result.update(kind="tube_segment", start_deg=first, end_deg=last)
        return result

    def TGeoBBox(self, name, hx, hy, hz):
        return dict(name=name, kind="box", sx=2 * hx / .1,
                    sy=2 * hy / .1, sz=2 * hz / .1)


def recorded_geometry():
    model_source, native_source = source_modules()
    model = model_source.build()
    context = json.loads((ROOT / "tools/forward_calorimeter/layout-contexts.json").read_text())
    config = model["config"]
    front = config["layouts"]["LAYOUT-002"]["package_front_abs_z_mm"]
    handoff = (1000 * context["LAYOUT-002"]["hcal"]["endcap_back_abs_z_m"]
               + config["layouts"]["LAYOUT-002"]["external_handoff_clearance_mm"])

    class Recorder(native_source.Builder):
        def __init__(self):
            super().__init__(PrimitiveRecorder(), None)
            self.volumes = {}

        def volume(self, name, shape, component, material, role, config=None):
            if name in self.volumes:
                raise ValueError("Duplicate source logical volume " + name)
            result = dict(name=name, shape=shape, material=material,
                          role=role, placements=[])
            self.volumes[name] = result
            return result

        def assembly(self, name):
            result = dict(name=name, shape=dict(kind="assembly"), material=None,
                          role="assembly", placements=[])
            self.volumes[name] = result
            return result

        def place(self, parent, child, number, x=0., y=0., z=0., phi=0., negative=False):
            item = dict(ref=child["name"], number=number, centre_mm=[x, y, z],
                        rotation=rotation(phi, negative), ids={})
            if parent["role"] == "matrix_half" and child["role"] == "hole":
                fibre = model["fibres"][number - 1]
                if not math.isclose(x, fibre["x_mm"], abs_tol=1e-12) or not math.isclose(y, fibre["y_mm"], abs_tol=1e-12):
                    raise ValueError("Source fibre position/copy-number binding differs")
                item["ids"] = {k: fibre[k] for k in ("sector", "ring", "population")}
                item["ids"]["fibre"] = fibre["index"]
            parent["placements"].append(item)

    recorder = Recorder()
    body = recorder.component(model, "FCALCore", handoff - front)
    cells = []
    for side in (1, 2):
        sign = 1 if side == 1 else -1
        for fibre in model["fibres"]:
            z = (fibre["z0_mm"] + fibre["z1_mm"]) / 2
            cells.append(dict(cell_id=model_source.fibre_id(model, fibre, sign),
                side=side, side_sign=sign, component=0,
                **{key: fibre[key] for key in ("sector", "ring", "population", "channel")},
                fibre=fibre["index"], centre_mm=[fibre["x_mm"], sign * fibre["y_mm"], sign * (front + z)],
                local_centre_mm=[fibre["x_mm"], fibre["y_mm"], z],
                core_local_centre_mm=[0., 0., 0.], axis=[0., 0., float(sign)],
                radius_mm=config["fibres"]["core_radius_mm"],
                length_mm=fibre["z1_mm"] - fibre["z0_mm"],
                volume="FCALCore_" + ("short" if fibre["population"] else "long") + "_silica"))
    if len({row["cell_id"] for row in cells}) != len(cells):
        raise ValueError("Source fibre IDs are not globally unique")
    return dict(model=model, volumes=recorder.volumes, body=body["name"],
                cells=cells, front_mm=front, service_end_abs_z_mm=handoff,
                inventory_per_end=model_source.inventory(model))


def capacity(shape):
    if shape["kind"] == "assembly":
        return 0.
    if shape["kind"] == "box":
        return shape["sx"] * shape["sy"] * shape["sz"]
    return (math.pi * (shape["rmax"] ** 2 - shape["rmin"] ** 2) * shape["length"]
            * (shape["end_deg"] - shape["start_deg"]) / 360.)


def record_inventory(geometry):
    volumes = geometry["volumes"]
    cache = {}
    def visit(name):
        if name in cache:
            return cache[name]
        v = volumes[name]
        counts, by_role, by_material = Counter(), defaultdict(float), defaultdict(float)
        if v["shape"]["kind"] != "assembly":
            own = capacity(v["shape"]) - sum(capacity(volumes[p["ref"]]["shape"]) for p in v["placements"])
            if own < -1e-5:
                raise ValueError("Source child volume exceeds mother " + name)
            counts[v["role"]] += 1
            by_material[v["material"]] += max(0., own)
            by_role[v["role"] + "|" + v["material"]] += max(0., own)
        for placement in v["placements"]:
            cc, cr, cm = visit(placement["ref"])
            counts.update(cc)
            for k, val in cr.items(): by_role[k] += val
            for k, val in cm.items(): by_material[k] += val
        cache[name] = counts, dict(by_role), dict(by_material)
        return cache[name]
    counts, roles, materials = visit(geometry["body"])
    expected = geometry["inventory_per_end"]
    for key in ("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap"):
        if not math.isclose(materials[key], expected["volumes_mm3"][key], rel_tol=1e-11, abs_tol=1e-4):
            raise ValueError("Independent source-volume mismatch " + key)
    if not math.isclose(roles["structural_aluminium|aluminium"], expected["volumes_mm3"]["aluminium"], rel_tol=1e-11, abs_tol=1e-4):
        raise ValueError("Independent structural-aluminium mismatch")
    return dict(physical_counts_per_end=dict(counts), exclusive_material_mm3_per_end=materials,
                exclusive_role_mm3_per_end=roles)


def write_xml(path, root):
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def materials_xml(config):
    root = ET.Element("materials")
    elements = {"W": (74, 183.84), "Si": (14, 28.0855), "O": (8, 15.999),
                "C": (6, 12.011), "H": (1, 1.008), "Al": (13, 26.9815), "N": (7, 14.)}
    # ROOT's mixture lookup needs the complete Z table, including unused
    # elements. Preserve the source builder's exact atomic masses above.
    table = json.loads((ROOT / "detector/config/elements.json").read_text())["elements"]
    for item in table:
        symbol = item["name"]
        z, mass = elements.get(symbol, (item["Z"], item["A"]))
        e = ET.SubElement(root, "element", name="FCAL" + symbol, formula=symbol, Z=str(z))
        ET.SubElement(e, "atom", type="A", value=str(mass), unit="g/mol")
    definitions = {"tungsten": [("W", 1)], "fused_silica": [("Si", 1), ("O", 2)],
                   "buffer_proxy": [("C", 1), ("H", 2)], "aluminium": [("Al", 1)],
                   "silicon": [("Si", 1)], "water": [("H", 2), ("O", 1)],
                   "air": [("N", 1)], "air_insertion_gap": [("N", 1)]}
    for name, composition in definitions.items():
        density = config["materials"][name]["density_g_cm3"] if name in config["materials"] else .0012
        mat = ET.SubElement(root, "material", name=MATERIAL_NAMES[name], state="gas" if name.startswith("air") else "solid")
        ET.SubElement(mat, "D", type="density", value=str(density), unit="g/cm3")
        total = sum(elements[s][1] * number for s, number in composition)
        for symbol, number in composition:
            ET.SubElement(mat, "fraction", n=format(elements[symbol][1] * number / total, ".17g"), ref="FCAL" + symbol)
    # DD4hep initializes its world before calling the detector factory and
    # requires these conventional names. The factory explicitly binds FCALVacuum.
    for name, density in (("FCALVacuum", "1e-25"), ("Vacuum", "1e-25"), ("Air", ".0012")):
        vacuum = ET.SubElement(root, "material", name=name, state="gas")
        ET.SubElement(vacuum, "D", type="density", value=density, unit="g/cm3")
        ET.SubElement(vacuum, "fraction", n="1", ref="FCALN")
    return root


def compact_xml(geometry):
    root = ET.Element("lccdd")
    ET.SubElement(root, "info", name="StandaloneFCAL", title="DES039 common-body deposited-energy prototype", author="nODD", version="0.1", status="prototype")
    ET.SubElement(ET.SubElement(root, "includes"), "gdmlFile", ref="materials.xml")
    define = ET.SubElement(root, "define")
    for name, value in zip(("world_x", "world_y", "world_z"), (6000, 6000, 9000)):
        ET.SubElement(define, "constant", name=name, value=str(value) + "*mm")
    ro = ET.SubElement(ET.SubElement(root, "readouts"), "readout", name="FCALHits")
    ET.SubElement(ro, "segmentation", type="NoSegmentation")
    ET.SubElement(ro, "id").text = DESCRIPTOR
    det = ET.SubElement(ET.SubElement(root, "detectors"), "detector", name="FCAL", id="10", type="nODDFCALResponsePrototype", readout="FCALHits", body=geometry["body"], world_material="FCALVacuum")
    ET.SubElement(det, "sensitive", type="calorimeter")
    for volume in geometry["volumes"].values():
        node = ET.SubElement(det, "volume", name=volume["name"], role=volume["role"], material=MATERIAL_NAMES.get(volume["material"], "FCALVacuum"))
        shape = volume["shape"]
        q = ET.SubElement(node, "shape", kind=shape["kind"])
        for key, value in shape.items():
            if key in ("kind", "name"): continue
            q.set(key, format(value, ".17g") + ("*deg" if key.endswith("_deg") else "*mm"))
        for placement in volume["placements"]:
            p = ET.SubElement(node, "place", ref=placement["ref"], number=str(placement["number"]))
            for key, value in zip(("x", "y", "z"), placement["centre_mm"]): p.set(key, format(value, ".17g") + "*mm")
            for i in range(3):
                for j in range(3): p.set(f"a{i}{j}", format(placement["rotation"][i][j], ".17g"))
            for key, value in placement["ids"].items(): p.set(key, str(value))
    for side, sign in ((1, 1), (2, -1)):
        p = ET.SubElement(det, "side", side=str(side), x="0*mm", y="0*mm", z=format(sign * geometry["front_mm"], ".17g") + "*mm")
        matrix = rotation(negative=side == 2)
        for i in range(3):
            for j in range(3): p.set(f"a{i}{j}", str(matrix[i][j]))
    return root


def export(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    geometry = recorded_geometry()
    ledger = record_inventory(geometry)
    write_xml(output / "detector.xml", compact_xml(geometry))
    write_xml(output / "materials.xml", materials_xml(geometry["model"]["config"]))
    source_paths = ["tools/forward_calorimeter/model.py", "tools/forward_calorimeter/native.py",
                    "tools/forward_calorimeter/inputs.json", "tools/forward_calorimeter/layout-contexts.json",
                    "detector/config/elements.json",
                    "tools/fcal_response/export.py", "prototypes/fcal_response/FCAL.cpp", "prototypes/fcal_response/CMakeLists.txt"]
    report = dict(schema_version=1, design_id="DES-039", status="DRAFT / PROTOTYPE", id_descriptor=DESCRIPTOR,
        source_revision=SOURCE_REVISION, execution=dict(commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        dirty=bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True))),
        detector="FCAL", collection="FCALHits", system=10,
        raw_sensitive_ids=len(geometry["cells"]), fibres_per_side=len(geometry["model"]["fibres"]),
        cells=geometry["cells"], shapes=list(geometry["volumes"].values()),
        config=geometry["model"]["config"], front_abs_z_mm=geometry["front_mm"],
        service_end_abs_z_mm=geometry["service_end_abs_z_mm"],
        source_inventory_per_end=geometry["inventory_per_end"], **ledger,
        source_sha256={name: sha(ROOT / name) for name in source_paths},
        export_sha256={name: sha(output / name) for name in ("detector.xml", "materials.xml")},
        scope="Unchanged native common body only, original LAYOUT002 placement, vacuum world/no field; no collar or surrounding detector. Raw quartz deposition, not optical light response.")
    (output / "expected.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(output=str(output), fibres_per_side=report["fibres_per_side"], raw_sensitive_ids=report["raw_sensitive_ids"], physical_counts_per_end=ledger["physical_counts_per_end"])))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    export(parser.parse_args().output)
