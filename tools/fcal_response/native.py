#!/usr/bin/env python3
"""Native DD4hep/ROOT audit of the unchanged DES039 common-body export.

The exposed trace helper accepts arbitrary finite origins/directions. CLI
--rays adds geometry-only fixed-direction/neighbourhood probes; this is not
transport or a shower/optical containment measurement.
"""
import argparse
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import time
import xml.etree.ElementTree as ET

from export import ROOT, DESCRIPTOR, MATERIAL_NAMES, capacity, sha, source_modules


@lru_cache(maxsize=1)
def sampling_envelopes():
    source, _ = source_modules(); model = source.build()
    front = model["config"]["layouts"]["LAYOUT-002"]["package_front_abs_z_mm"]
    low, high = model["zones_mm"]["sampling"]
    module = model["config"]["module"]
    return [(sign * (front + low), sign * (front + high),
             module["sampling_inner_radius_mm"], module["sampling_outer_radius_mm"])
            for sign in (1, -1)]


def annulus_step_length(origin, direction, start, end, envelope):
    """Intersect a ray step with an annular sampling envelope in mm."""
    z0, z1, inner, outer = envelope
    low, high = start, end
    if abs(direction[2]) < 1e-16:
        if not min(z0, z1) <= origin[2] <= max(z0, z1): return 0.
    else:
        a, b = sorted(((z0-origin[2])/direction[2], (z1-origin[2])/direction[2]))
        low, high = max(low, a), min(high, b)
    if high <= low: return 0.
    def cylinder(radius):
        a = direction[0]**2 + direction[1]**2
        b = 2*(origin[0]*direction[0] + origin[1]*direction[1])
        c = origin[0]**2 + origin[1]**2 - radius**2
        if a < 1e-30: return (low, high) if c <= 0 else None
        disc = b*b - 4*a*c
        if disc <= 0: return None
        d = math.sqrt(disc)
        lo, hi = max(low, (-b-d)/(2*a)), min(high, (-b+d)/(2*a))
        return (lo, hi) if hi > lo else None
    outside, inside = cylinder(outer), cylinder(inner)
    return 0. if outside is None else max(0., outside[1]-outside[0] -
        (max(0., min(outside[1], inside[1])-max(outside[0], inside[0])) if inside else 0.))


def shape_dimensions(shape, expected, unit):
    errors = []
    kind = expected["kind"]
    if kind == "assembly":
        return errors
    if kind == "box":
        if str(shape.ClassName()) != "TGeoBBox": return ["box type"]
        actual = [2 * shape.GetDX() / unit, 2 * shape.GetDY() / unit, 2 * shape.GetDZ() / unit]
        wanted = [expected[k] for k in ("sx", "sy", "sz")]
    else:
        if str(shape.ClassName()) not in ("TGeoTube", "TGeoTubeSeg"): return ["tube type"]
        actual = [shape.GetRmin() / unit, shape.GetRmax() / unit, 2 * shape.GetDz() / unit]
        wanted = [expected[k] for k in ("rmin", "rmax", "length")]
        if str(shape.ClassName()) == "TGeoTubeSeg":
            span = shape.GetPhi2() - shape.GetPhi1()
            if abs(span - (expected["end_deg"] - expected["start_deg"])) > 1e-8: errors.append("azimuth span")
            if abs(math.remainder(shape.GetPhi1() - expected["start_deg"], 360)) > 1e-8: errors.append("azimuth start")
    if any(abs(a - b) > 1e-8 for a, b in zip(actual, wanted)): errors.append("dimensions")
    return errors


def native_capacity(shape, unit):
    kind = str(shape.ClassName())
    if kind == "TGeoBBox": return 8 * shape.GetDX() * shape.GetDY() * shape.GetDZ() / unit ** 3
    if kind in ("TGeoTube", "TGeoTubeSeg"):
        fraction = 1 if kind == "TGeoTube" else (shape.GetPhi2() - shape.GetPhi1()) / 360
        return 2 * math.pi * (shape.GetRmax() ** 2 - shape.GetRmin() ** 2) * shape.GetDz() * fraction / unit ** 3
    raise ValueError("Unexpected native primitive " + kind)


def trace(manager, dd4hep, origin, direction, max_length_mm=9000.):
    """Exact ROOT boundary walk; all vectors use mm/dimensionless world axes."""
    if len(origin) != 3 or len(direction) != 3 or not all(math.isfinite(v) for v in list(origin) + list(direction)):
        raise ValueError("Require finite three-dimensional ray")
    norm = math.sqrt(sum(x * x for x in direction))
    if norm <= 0 or max_length_mm <= 0: raise ValueError("Nonzero ray and positive range required")
    direction = [x / norm for x in direction]
    unit = float(dd4hep.mm)
    manager.InitTrack(*(x * unit for x in origin), *direction)
    nav = manager.GetCurrentNavigator()
    distance = 0.; steps = 0; materials = defaultdict(float)
    sampling = dict.fromkeys(("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap", "seam_air"), 0.)
    quartz_population = dict(L=0., S=0.); cells = set()
    reverse_material = {value: key for key, value in MATERIAL_NAMES.items()}
    while not nav.IsOutside() and distance < max_length_mm:
        node = nav.GetCurrentNode()
        if not node: break
        volume = node.GetVolume(); material = str(volume.GetMaterial().GetName())
        name = str(volume.GetName()); sensitive = bool(dd4hep.Volume(volume).isSensitive())
        ids = {}
        if sensitive:
            for up in range(nav.GetLevel() + 1):
                ancestor = node if up == 0 else nav.GetMother(up)
                if ancestor: ids.update({str(p.first): int(p.second) for p in dd4hep.PlacedVolume(ancestor).volIDs()})
        nav.FindNextBoundaryAndStep((max_length_mm - distance) * unit)
        length = float(nav.GetStep()) / unit
        if not math.isfinite(length) or length <= 0: raise RuntimeError("Invalid ROOT ray step at " + str(nav.GetPath()))
        if material == "FCALVacuum":
            sampling["seam_air"] += sum(annulus_step_length(origin, direction, distance, distance+length, envelope)
                                        for envelope in sampling_envelopes())
        distance += length; steps += 1
        if material != "FCALVacuum": materials[material] += length
        key = reverse_material.get(material)
        if key in ("tungsten", "fused_silica", "buffer_proxy") or name.endswith("_hole"):
            sampling["air_insertion_gap" if name.endswith("_hole") else key] += length
        if sensitive:
            cells.add((ids["side"], ids["fibre"]))
            quartz_population["S" if ids["population"] else "L"] += length
        if steps > 200000: raise RuntimeError("ROOT ray step ceiling")
    return dict(origin_mm=list(origin), direction=direction, distance_mm=distance,
                material_paths_mm=dict(materials), sampling_paths_mm=dict(sampling),
                source_sampling_paths_mm=dict(sampling), quartz_paths_mm_by_population=quartz_population,
                seam_gap_vacuum_mm=sampling["seam_air"],
                sensitive_crossings=len(cells), crossed_fibres=[list(x) for x in sorted(cells)], boundary_steps=steps)


def check(args):
    # The DD4hep plugin service discovers the generated .components file on
    # startup; loading the dylib alone does not populate that search registry.
    for key in ("DD4HEP_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "LD_LIBRARY_PATH"):
        os.environ[key] = str(args.library.resolve().parent) + os.pathsep + os.environ.get(key, "")
    import ROOT as R
    import dd4hep
    R.EnableImplicitMT(1)
    try:
        R.gROOT.SetBatch(True)
        unit = float(dd4hep.mm)
        auditor_hash = sha(__file__)
        directory = args.directory.resolve()
        expected = json.loads((directory / "expected.json").read_text())
        errors = []
        for name, digest in expected["export_sha256"].items():
            if sha(directory / name) != digest: raise ValueError("Changed geometry export " + name)
        for name, digest in expected["source_sha256"].items():
            if sha(ROOT / name) != digest: raise ValueError("Changed geometry source " + name)
        if expected["id_descriptor"] != DESCRIPTOR: raise ValueError("Changed FCAL ID descriptor")
        material_xml = ET.parse(directory / "materials.xml").getroot()
        elements = {e.get("name"): (int(e.get("Z")), float(e.find("atom").get("value")))
                    for e in material_xml.findall("element")}
        recipes = {m.get("name"): sorted((*elements[x.get("ref")], float(x.get("n")))
                    for x in m.findall("fraction")) for m in material_xml.findall("material")}
        if R.gSystem.Load(str(args.library.resolve())) < 0: raise RuntimeError("Cannot load bound FCAL factory")
        detector = dd4hep.Detector.getInstance()
        detector.fromXML(str(directory / "detector.xml"))
        manager = detector.manager()
        volumes = {str(v.GetName()): v for v in manager.GetListOfVolumes()}
        shapes = {v["name"]: v for v in expected["shapes"]}
        materials = {}
        for name, source in shapes.items():
            if name not in volumes: errors.append("missing logical volume " + name); continue
            native = volumes[name]
            for error in shape_dimensions(native.GetShape(), source["shape"], unit): errors.append(name + " " + error)
            if bool(dd4hep.Volume(native).isSensitive()) != (source["role"] == "silica_core"): errors.append("sensitivity " + name)
            if source["shape"]["kind"] != "assembly":
                material = native.GetMaterial(); key = source["material"]
                if str(material.GetName()) != MATERIAL_NAMES[key]: errors.append("material " + name)
                materials[key] = dict(density_g_cm3=float(material.GetDensity()), x0_mm=float(material.GetRadLen()) / unit,
                                      nuclear_length_mm=float(material.GetIntLen()) / unit)
                wanted = expected["config"]["materials"].get(key, {}).get("density_g_cm3", .0012)
                if not math.isclose(material.GetDensity(), wanted, rel_tol=1e-10): errors.append("density " + name)
                if material.IsMixture():
                    composition = sorted((int(round(material.GetZmixt()[i])), float(material.GetAmixt()[i]),
                                          float(material.GetWmixt()[i])) for i in range(material.GetNelements()))
                else:
                    composition = [(int(round(material.GetZ())), float(material.GetA()), 1.)]
                wanted_composition = recipes[str(material.GetName())]
                if len(composition) != len(wanted_composition) or any(
                    z != wz or abs(a-wa) > 1e-8 or abs(w-ww) > 1e-12
                    for (z,a,w),(wz,wa,ww) in zip(composition, wanted_composition)):
                    errors.append("constituent atomic mass/Z/fraction " + name)
                materials[key]["constituents_Z_A_mass_fraction"] = composition
            if native.GetNdaughters() != len(source["placements"]): errors.append("daughter count " + name)
            for index, placement in enumerate(source["placements"]):
                node = native.GetNode(index); matrix = node.GetMatrix()
                if str(node.GetVolume().GetName()) != placement["ref"]: errors.append("child order " + name); break
                if int(node.GetNumber()) != placement["number"]: errors.append("copy number " + name); break
                if any(abs(matrix.GetTranslation()[k] / unit - placement["centre_mm"][k]) > 1e-8 for k in range(3)):
                    errors.append("child translation " + name); break
                if any(abs(matrix.GetRotationMatrix()[3*i+j] - placement["rotation"][i][j]) > 1e-10 for i in range(3) for j in range(3)):
                    errors.append("child rotation " + name); break
        actual_sensitive = {name for name, v in volumes.items() if dd4hep.Volume(v).isSensitive()}
        wanted_sensitive = {name for name, v in shapes.items() if v["role"] == "silica_core"}
        if actual_sensitive != wanted_sensitive: errors.append("sensitive logical volume set")
        world = manager.GetTopVolume()
        world_density = float(world.GetMaterial().GetDensity())
        if str(world.GetMaterial().GetName()) != "FCALVacuum" or world_density > 1e-24: errors.append("world is not bound vacuum")
        readout = detector.readout("FCALHits"); decoder = readout.idSpec().decoder()
        expected_cells = {row["cell_id"]: row for row in expected["cells"]}
        seen = set(); max_centre_error = 0.; max_axis_error = 0.
        def visit(node, parent_matrix, inherited):
            nonlocal max_centre_error, max_axis_error
            matrix = R.TGeoHMatrix(parent_matrix); matrix.Multiply(node.GetMatrix())
            ids = dict(inherited); ids.update({str(p.first): int(p.second) for p in dd4hep.PlacedVolume(node).volIDs()})
            volume = node.GetVolume()
            if dd4hep.Volume(volume).isSensitive():
                fields = R.std.vector("pair<string,int>")()
                for key, val in ids.items(): fields.emplace_back(key, val)
                cell = int(readout.idSpec().encode(fields))
                if cell in seen: errors.append("duplicate actual sensitive ID")
                seen.add(cell)
                source = expected_cells.get(cell)
                if source is None: errors.append("unknown actual sensitive ID"); return
                for key in ("system", "side", "component", "sector", "ring", "population", "fibre"):
                    wanted = 10 if key == "system" else source[key]
                    if int(decoder.get(cell, key)) != wanted: errors.append("actual ID decoder " + key); break
                centre = matrix.GetTranslation(); rot = matrix.GetRotationMatrix()
                ce = max(abs(centre[k] / unit - source["centre_mm"][k]) for k in range(3)); max_centre_error = max(max_centre_error, ce)
                ae = max(abs(rot[3*k+2] - source["axis"][k]) for k in range(3)); max_axis_error = max(max_axis_error, ae)
                if ce > 1e-7 or ae > 1e-10: errors.append("physical core centre/axis mismatch")
                origin = dd4hep.Position(0, 0, 0); returned = readout.segmentation().position(cell)
                if int(readout.segmentation().cellID(origin, origin, cell)) != cell or any(abs(x) > 1e-12 for x in (returned.x(), returned.y(), returned.z())):
                    errors.append("physical NoSegmentation ID/centre closure")
            for i in range(volume.GetNdaughters()): visit(volume.GetNode(i), matrix, ids)
        visit(manager.GetTopNode(), R.TGeoHMatrix(), {})
        if seen != set(expected_cells): errors.append("actual sensitive-ID completeness")
        @lru_cache(maxsize=None)
        def ledger(name):
            volume = volumes[name]; counts = Counter(); by_role = defaultdict(float); by_material = defaultdict(float)
            source = shapes.get(name)
            if source and not volume.IsAssembly():
                own = native_capacity(volume.GetShape(), unit) - sum(native_capacity(volume.GetNode(i).GetVolume().GetShape(), unit)
                    for i in range(volume.GetNdaughters()) if not volume.GetNode(i).GetVolume().IsAssembly())
                if own < -1e-4: errors.append("negative exclusive native volume " + name)
                counts[source["role"]] += 1; by_role[source["role"] + "|" + source["material"]] += max(0., own); by_material[source["material"]] += max(0., own)
            for i in range(volume.GetNdaughters()):
                cc, cr, cm = ledger(str(volume.GetNode(i).GetVolume().GetName())); counts.update(cc)
                for k, v in cr.items(): by_role[k] += v
                for k, v in cm.items(): by_material[k] += v
            return counts, dict(by_role), dict(by_material)
        counts, roles, material_volumes = ledger("FCALCore")
        if dict(counts) != expected["physical_counts_per_end"]: errors.append("native physical role counts")
        for key, want in expected["exclusive_material_mm3_per_end"].items():
            if not math.isclose(material_volumes[key], want, rel_tol=1e-10, abs_tol=1e-4): errors.append("native exclusive volume " + key)
        for key, want in expected["exclusive_role_mm3_per_end"].items():
            if not math.isclose(roles[key], want, rel_tol=1e-10, abs_tol=1e-4): errors.append("native exclusive role volume " + key)
        material_masses = {key: volume * materials[key]["density_g_cm3"] / 1000
                           for key, volume in material_volumes.items()}
        partial_masses = {key: material_masses[key] for key in ("tungsten", "fused_silica", "buffer_proxy")}
        partial_masses["aluminium"] = roles["structural_aluminium|aluminium"] * materials["aluminium"]["density_g_cm3"] / 1000
        for key, wanted in expected["source_inventory_per_end"]["partial_masses_g"].items():
            if not math.isclose(partial_masses[key], wanted, rel_tol=1e-10, abs_tol=1e-4):
                errors.append("source partial native mass " + key)
        overlaps = []; checked = []
        if not args.skip_overlaps:
            manager.GetListOfOverlaps().Clear()
            for name, volume in volumes.items():
                if volume.GetNdaughters(): volume.CheckOverlaps(1e-5 * unit); checked.append(name)
            overlaps = [dict(description=str(x.GetTitle()), penetration_mm=float(x.GetOverlap()) / unit) for x in manager.GetListOfOverlaps()]
            if overlaps: errors.append("native overlap/extrusion count " + str(len(overlaps)))
        ray_specs = []
        if not args.skip_rays:
            for eta in (3.8, 4., 4.2, 4.5, 5.):
                for sign in (1, -1):
                    for phi in (.37, math.pi / 8, math.pi / 2): ray_specs.append(dict(name=f"eta{sign*eta}phi{phi}", eta=sign*eta, phi_rad=phi))
        if args.rays:
            extra = json.loads(args.rays.read_text()); ray_specs.extend(extra.get("rays", []) if isinstance(extra, dict) else extra)
        source_model, _ = source_modules(); model = source_model.build(); rays = []
        for spec in ray_specs:
            if "direction" in spec: direction = spec["direction"]
            else:
                eta = float(spec["eta"]); phi = float(spec.get("phi_rad", spec.get("phi")))
                direction = [math.cos(phi) / math.cosh(eta), math.sin(phi) / math.cosh(eta), math.tanh(eta)]
            origin = spec.get("origin_mm", [0., 0., 0.])
            observed = trace(manager, dd4hep, origin, direction, spec.get("max_length_mm", 9000.))
            ray_errors = []
            if origin == [0., 0., 0.] and "eta" in spec:
                analytic = source_model.ray_sample(model, spec["eta"], spec.get("phi_rad", spec.get("phi")), expected["front_abs_z_mm"] + model["zones_mm"]["sampling"][0], 1 if spec["eta"] > 0 else -1)
                for key in ("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap", "seam_air"):
                    if abs(observed["sampling_paths_mm"].get(key, 0.) - analytic["paths_mm"][key]) > 1e-5: ray_errors.append("source/native material path " + key)
                if observed["sensitive_crossings"] != analytic["fibre_core_crossings"]: ray_errors.append("source/native core crossing count")
                observed["source_analytic"] = analytic
            observed.update(name=spec.get("name"), errors=ray_errors)
            rays.append(observed); errors.extend(str(spec.get("name")) + ":" + e for e in ray_errors)
        if sha(__file__) != auditor_hash: raise RuntimeError("Native auditor changed during execution")
        report = dict(schema_version=1, status="FAIL" if errors else "PASS", errors=errors,
            execution=dict(commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                dirty=bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)),
                python=platform.python_version(), ROOT=R.gROOT.GetVersion()),
            expected_sha256=sha(directory / "expected.json"), library_sha256=sha(args.library), auditor_sha256=auditor_hash,
            geometry_export_sha256=expected["export_sha256"], geometry_source_sha256=expected["source_sha256"],
            sensitive_ids_checked=len(seen), sensitive_logical_volumes=sorted(actual_sensitive),
            maximum_centre_error_mm=max_centre_error, maximum_axis_error=max_axis_error,
            physical_counts_per_end=dict(counts), exclusive_material_mm3_per_end=material_volumes,
            exclusive_role_mm3_per_end=roles, native_materials=materials,
            exclusive_material_mass_g_per_end=material_masses, source_partial_mass_g_per_end=partial_masses,
            world_material=str(world.GetMaterial().GetName()), world_density_g_cm3=world_density,
            overlap_tolerance_mm=1e-5, overlap_checks_performed=not args.skip_overlaps,
            checked_mothers=checked, overlaps=overlaps, rays=rays,
            scope="Native unchanged common-body geometry and IDs; no transport, optical response, current combined-detector fit or engineering qualification")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        print(report["status"], len(seen), "IDs;", len(overlaps), "overlaps;", len(rays), "rays; errors", errors[:10], flush=True)
        return 1 if errors else 0
    finally:
        R.DisableImplicitMT()
        dd4hep.Detector.destroyInstance()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "library", "output"): p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--rays", type=Path)
    p.add_argument("--skip-overlaps", action="store_true")
    p.add_argument("--skip-rays", action="store_true")
    raise SystemExit(check(p.parse_args()))
