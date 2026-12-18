"""Audit native placements and exclusive material ledgers without expanding HCAL."""
from collections import Counter
import json
import math
import sys

from assemble import ROOT, SYSTEMS
from forward import check_placements
from scan import run

# Load the existing HCAL Boolean capacity integrator with its own model.
sys.path.insert(0, str(ROOT/"tools/hcal_response"))
sys.modules.pop("model", None)
import model as hcal
from native import shape_capacity


def children(v):
    for i in range(v.GetNdaughters()):
        yield v.GetNode(i)


def physical(v, R, dd4hep, system, mm, pieces):
    """Count reused subtrees once, accumulating their full placement multiplicity."""
    cache = {}

    def visit(vol):
        key = R.addressof(vol)
        if key in cache:
            return cache[key]
        name = str(vol.GetName())
        mass = Counter()
        sensitive = int(dd4hep.Volume(vol).isSensitive())
        counts = Counter(R.addressof(n.GetVolume()) for n in children(vol))
        displaced = 0.
        for node in children(vol):
            child = node.GetVolume()
            count = counts.pop(R.addressof(child), 0)
            if count:
                sub, hits, capacity = visit(child)
                sensitive += count*hits
                displaced += count*capacity
                for material, value in sub.items():
                    mass[material] += value*count
        capacity = displaced
        if not vol.IsAssembly():
            material = str(vol.GetMaterial().GetName())
            if material != "Air":
                if system in (10, 11):
                    # Reuse the analytically clipped blade volumes. Check actual
                    # material, native density and placement multiplicity separately.
                    piece = pieces[name]
                    if piece["material"] != material:
                        raise ValueError(name)
                    capacity = piece["volume_mm3"]
                elif system == 15:
                    capacity = float(vol.GetShape().Capacity())/mm**3
                else:
                    capacity = shape_capacity(vol.GetShape(), mm)
                    if displaced:
                        raise ValueError("Unexpected HCAL material daughters")
                exclusive = capacity-displaced
                if exclusive < -1e-5:
                    raise ValueError((name, capacity, displaced))
                mass[material] += exclusive*vol.GetMaterial().GetDensity()/1000
        cache[key] = mass, sensitive, capacity
        return cache[key]
    mass, sensitive, _ = visit(v)
    return dict(mass_g=dict(sorted(mass.items())), total_kg=sum(mass.values())/1000,
                physical_sensitive=sensitive)


def compare(record, materials, sensitive):
    if record["physical_sensitive"] != sensitive or set(record["mass_g"]) != set(materials):
        raise ValueError((record["physical_sensitive"], sensitive, record["mass_g"].keys(), materials.keys()))
    for k, v in materials.items():
        if not math.isclose(record["mass_g"][k], v["mass_g"], rel_tol=2e-8, abs_tol=1e-4):
            raise ValueError((k, record["mass_g"][k], v["mass_g"]))


def audit(folder, R, dd4hep, detector, g, mm):
    roots = {int(p.second): n for n in children(g.GetTopVolume())
             for p in dd4hep.PlacedVolume(n).volIDs() if str(p.first) == "system"}
    if set(roots) != {s for s, _ in SYSTEMS.values()} or g.GetTopVolume().GetNdaughters() != 5:
        raise ValueError(roots)
    results = {}
    for system, part in ((10, "barrel"), (11, "endcaps")):
        data = json.loads((ROOT/"build/e600/e400"/part/"expected.json").read_text())
        plates = data["pieces"] if system == 10 else [p for w in data["wheels"] for p in w["pieces"]]
        pieces = {p["name"]: p for p in plates+data["passive"]}
        row = physical(roots[system].GetVolume(), R, dd4hep, system, mm, pieces)
        compare(row, data["material_totals"], data["physical_sensitive_elements"])
        row["channels"] = data["logical_channels"]
        results[system] = row
        print(system, row["total_kg"], flush=True)
        del pieces, data

    config = json.loads(hcal.CONFIG.read_text())
    config["barrel"]["half_z_mm"] = 5740
    config["endcap"].update(front_abs_z_mm=6340, back_abs_z_mm=8930)
    hc = hcal.build(config)
    combined = Counter()
    for system, region in ((13, "barrel"), (14, "endcap")):
        row = physical(roots[system].GetVolume(), R, dd4hep, system, mm, {})
        if row["physical_sensitive"] != hc["counts"][region+"_carriers"]:
            raise ValueError(region)
        combined.update(row["mass_g"])
        row["channels"] = hc["sensitive_tiles_by_system"][str(system)]
        results[system] = row
        print(system, row["total_kg"], flush=True)
    combined["Aluminium"] = combined.pop("HCAL_Aluminium")
    compare(dict(mass_g=combined, physical_sensitive=sum(results[s]["physical_sensitive"] for s in (13, 14))),
            hc["material_totals"], hc["counts"]["carriers"])

    reference = json.loads((folder/"forward/cells.json").read_text())
    row = physical(roots[15].GetVolume(), R, dd4hep, 15, mm, {})
    check_placements(R, dd4hep, detector, g, mm, reference, roots[15])
    row.update(channels=len(reference["cells"]), water_probes=len(reference["coolant_probes"]))
    if row["channels"] != row["physical_sensitive"]:
        raise ValueError("Fibre multiplicity")
    results[15] = row
    print(15, row["total_kg"], flush=True)
    (folder/"audit.json").write_text(json.dumps(results, allow_nan=False, indent=2)+"\n")


if __name__ == "__main__":
    run(sys.argv[1], audit)
