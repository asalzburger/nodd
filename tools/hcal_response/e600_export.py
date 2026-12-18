"""Prepare independent ECAL and HCAL compact inputs for the E/600 study."""
import json
import subprocess
import sys

import export
import model

ROOT = model.ROOT
WORK = ROOT / "build/e600"


def prepare():
    point = json.loads((ROOT/"docs/validation/service-sector/results.json").read_text())["cases"]["E-600"]
    half, front = point["H_mm"], point["HCAL_front_mm"]
    if (half, front, point["gap_mm"], point["width_mm"]) != (5740, 6340, 400, 600):
        raise ValueError("Review the E/600 inputs")
    lar = ROOT/"tools/lar_calorimeter"
    # Only the ECAL solids are used. Its historical reference HCAL lane
    # is an unbuilt reservation and is superseded by the E-600 record.
    WORK.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-B", lar/"compact_prototype.py", "--spec",
                    lar/"gap400-prototype.json", "--output", WORK/"e400"], check=True)
    folder = WORK/"hcal"
    folder.mkdir(exist_ok=True)
    c = json.loads(model.CONFIG.read_text())
    c["barrel"]["half_z_mm"] = half
    c["endcap"].update(front_abs_z_mm=front, back_abs_z_mm=front+2590)
    report = model.build(c)
    if {len(layer["rows_mm"]) for layer in report["barrel_layers"]} != {43}:
        raise ValueError("Wrong HCAL packing")
    _, materials = model.common()
    export.write(folder/"materials.xml", materials.root)
    export.compact(report, folder)


if __name__ == "__main__":
    prepare()
