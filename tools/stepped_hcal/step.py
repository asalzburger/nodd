"""DRAFT B. Add a short, independently instrumented HCAL to the frozen F1 compact."""
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools/hcal_response"))
import export
import model

BASE = ROOT/"build/combined/F1"
OUT = ROOT/"build/stepped/F1"
NAME = "HCALBarrelStep"
HITS = NAME+"Hits"


def choose(clearance=20.):
    """Minimise the residual after maximising the count of complete carriers."""
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("Invalid clearance")
    cases = []
    for n in range(1, 13):
        for first in (30, 15):
            front = 3130-10-(n-1)*43-first-13
            gap = round(front-2641.7, 6)
            cases.append(dict(layers=n, first_steel_mm=first, front_mm=front,
                              gap_mm=gap, passes=gap >= clearance))
    selected = min((r for r in cases if r["passes"]), key=lambda r: (-r["layers"], r["gap_mm"]))
    # Extreme centre, half-cassette, stagger, end service clearance and flange.
    def half(rows):
        return (rows-1)//2*260+120+60+80+20
    # Bound the entire rectangular corner against the inside of the OD100
    # bend, including its 20 mm service margin. u and R increase on this arc.
    offset = 2947-selected["front_mm"]
    if not 0 < offset < 330:
        raise ValueError("Outside the first-arc screen")
    limit = 3100+math.sqrt(330**2-offset**2)
    rows = max(n for n in range(1, 44, 2) if half(n)+120 <= limit)
    margin = 350-math.hypot(half(rows)+120-3100, offset)
    return dict(selected=selected, controls=cases[-6:], rows=rows, half_z_mm=half(rows),
                next_rows_end_mm=half(rows+2)+120, reservation_end_mm=half(rows)+120,
                trial_clearance_mm=clearance, limit_mm=limit, bend_clearance_mm=margin)


def build():
    config = json.loads(model.CONFIG.read_text())
    model.validate_config(config)
    b = config["barrel"]
    if (config["steel_mm"], config["back_cover_mm"], config["installation_gap_mm"],
            b["front_apothem_mm"], b["row_gap_mm"], b["end_flange_mm"],
            model.common()[0]["fixture"]["carrier_size_mm"]) != (30, 10, 1, 3130, 20, 20, [380, 240, 12]):
        raise ValueError("Review DES-046 packing")
    route = json.loads(subprocess.check_output([sys.executable, "-B",
        ROOT/"tools/combined_calo/barrel_gap.py"]))
    if (route["barrel_mm"], route["face_mm"], route["neck_mm"]) != (2641.7, 3130, [3000, 4000]):
        raise ValueError("Changed E/600 interface")
    screen = choose()
    selection = screen["selected"]
    n, front = selection["layers"], selection["front_mm"]
    config["layers"] = n
    # Pack from the fixed rear face. Trimming the entrance plate does not move a carrier.
    b.update(half_z_mm=screen["half_z_mm"], outer_apothem_mm=3130, front_apothem_mm=3120-43*n)
    layers = model.barrel_layout(config)
    b["front_apothem_mm"] = front
    layers[0].update(steel_front_mm=front, steel_mm=selection["first_steel_mm"])
    units = {"0": model.unit_zero()}
    counts = Counter()
    faces = []
    for layer in layers:
        steel = layer["steel_front_mm"]
        carrier = layer["carrier_front_mm"]
        if carrier-steel != layer.get("steel_mm", 30) or len(layer["rows_mm"]) != screen["rows"]:
            raise ValueError("Stack or row mismatch")
        for edge in layer["edges"]:
            units[str(edge["unit"])] = model.edge_unit(edge["width_mm"])
        for e in model.barrel_row_units(layer):
            counts[str(e["unit"])] += 16*screen["rows"]
        faces.append([steel, carrier])
    if faces[-1][1]+13 != 3120 or any(a[1]+13 != b_[0] for a, b_ in zip(faces, faces[1:])):
        raise ValueError("Back cover or pitch mismatch")
    r = dict(config=config, barrel_layers=layers, units=units, depth=dict(total_mm=3130-front))
    return r, dict(screen=screen, faces_mm=faces, units=dict(counts), carriers=sum(counts.values()),
                   channels=sum(counts[k]*v["sensitive_count"] for k, v in units.items()),
                   boards=sum(counts[k]*v["boards"] for k, v in units.items()),
                   local_input_heat_W=[sum(counts[k]*v["budgets"]["power_scenarios"][i]["total_heat_W"]
                                           for k, v in units.items()) for i in range(3)],
                   mass_g=mass(r, counts))


def mass(r, counts):
    """Independent sector integrals and exclusive cassette bills of material."""
    b = r["config"]["barrel"]
    a, h = b["front_apothem_mm"], b["half_z_mm"]
    def volume(lo, hi, length, inset):
        return 16*(hi-lo)*length*((hi+lo)*math.tan(math.pi/16)-2*inset)
    steel = sum(volume(q["steel_front_mm"], q["carrier_front_mm"], 2*(h-20), 3)
                for q in r["barrel_layers"])
    al = volume(3120, 3130, 2*(h-20), 1)+volume(a, 3130, 40, 1)+16*4*2*(h-20)*(3120-a)
    totals = Counter(Steel235=steel*.00785, Aluminium=al*.0027)
    for uid, unit in r["units"].items():
        for k, values in unit["material_totals"].items():
            totals[k] += counts[uid]*values["mass_g"]
    totals["HCAL_Aluminium"] = totals.pop("Aluminium")
    return dict(totals)


def assemble():
    OUT.mkdir(parents=True, exist_ok=True)
    r, report = build()
    manifest = json.loads((BASE/"manifest.json").read_text())
    for filename, digest in manifest["sha256"].items():
        if model.sha(ROOT/filename) != digest:
            raise ValueError(filename)
    if manifest["option"] != "F1" or 16 in [x[0] for x in manifest["systems"].values()]:
        raise ValueError("Wrong parent or reserved ID already in use")
    doc = ET.parse(BASE/"detector.xml").getroot()
    doc.find("info").set("title", "ADR-012 E/600 F1 with DES-046 step B")
    export.tile_readout(doc.find("readouts"), HITS, r["units"])
    d = ET.SubElement(doc.find("detectors"), "detector", name=NAME, id="16",
                      type="nODDHCALResponsePrototype", readout=HITS)
    ET.SubElement(d, "sensitive", type="calorimeter")
    export.barrel(d, r, r["units"]["0"])
    for node in d.iter():
        if node.get("material") == "Aluminium":
            node.set("material", "HCAL_Aluminium")
    export.write(OUT/"detector.xml", doc)
    shutil.copyfile(BASE/"materials.xml", OUT/"materials.xml")
    (OUT/"step.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    manifest["systems"][NAME] = [16, HITS]
    manifest["interfaces"]["step"] = report["screen"]
    for path in (OUT/"materials.xml", OUT/"detector.xml", OUT/"step.json", BASE/"forward/cells.json"):
        manifest["sha256"][str(path.relative_to(ROOT))] = model.sha(path)
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(report["screen"], report["carriers"], report["channels"])


if __name__ == "__main__":
    assemble()
