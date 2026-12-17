"""Isolated DES-032/046 PROTOTYPE. Export each distinct component once."""
import json
from pathlib import Path
import subprocess
import sys

import export
import model


PAIRS = {"A": (1000, 6260), "B": (400, 6260), "C": (400, 6000),
         "D": (660, 6000), "E": (400, 5740)}
ROOT = model.ROOT
WORK = ROOT / "build/coupled"
OUT = ROOT / "docs/validation/coupled-calorimeters"


def ecal(gap):
    lar = ROOT / "tools/lar_calorimeter"
    spec = lar / ("restored-sampling.json" if gap == 1000 else "gap400-prototype.json")
    if gap == 660:
        data = json.loads(spec.read_text())
        data.update(id="COUPLED-660-PROTOTYPE", front_service_gap_mm=gap)
        data["external_routing"].update(hcal_barrel_half_z_mm=6000, hcal_endcap_front_z_mm=6500)
        spec = WORK / "660.json"
        spec.write_text(json.dumps(data, indent=2))
    subprocess.run([sys.executable, "-B", lar / "compact_prototype.py", "--spec", spec,
                    "--output", WORK / f"e{gap}"], check=True)


def hcal(half):
    folder = WORK / f"h{half}"
    folder.mkdir()
    cfg = json.loads(model.CONFIG.read_text())
    cfg["barrel"]["half_z_mm"] = half
    cfg["endcap"].update(front_abs_z_mm=half + 500, back_abs_z_mm=half + 3090)
    report = model.build(cfg)
    _, materials = model.common()
    export.write(folder / "materials.xml", materials.root)
    export.compact(report, folder)
    rows = {len(layer["rows_mm"]) for layer in report["barrel_layers"]}
    assert rows == {47 - (6260 - half) // 130}
    inventory = {k: report[k] for k in ("counts", "material_totals", "local_service_budgets")}
    inventory["rows"] = rows.pop()
    (folder / "inventory.json").write_text(json.dumps(inventory, indent=2))


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    for g in sorted({g for g, _ in PAIRS.values()}):
        ecal(g)
    for h in sorted({h for _, h in PAIRS.values()}):
        hcal(h)
