#!/usr/bin/env python3
"""Check E/600 PROTOTYPE saved hits and summarize raw deposits, including empty events."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from software.analysis.hcal_response import transport as hcal
from software.analysis.lar_response import transport as lar

COLLECTIONS = {**lar.COLLECTIONS, **hcal.COLLECTIONS, "FCALHits": 15}
FORWARD_ID = "system:8,side:2,component:1,sector:4,ring:2,population:1,fibre:22"


def carrier_ids(detector):
    """Flatten the compact HCAL templates to physical parent addresses."""
    templates = {t.get("name"): t for t in detector.findall("template")}
    offsets = {"side": 8, "sector": 10, "layer": 14, "carrier": 20}

    def visit(template, parent):
        for p in template.findall("place"):
            target = templates[p.get("ref")]
            address = parent
            for key, shift in offsets.items():
                if key in p.attrib:
                    address |= int(p.get(key)) << shift
            if "carrier" in p.attrib:
                yield address | int(target.get("unit", 0)) << 42
            elif target.find("place") is not None:
                yield from visit(target, address)

    return set(visit(templates[detector.get("root_template")], int(detector.get("id"))))


def inventory(option):
    """Require exact channel membership, including the edge units and individual fibres."""
    directory = ROOT / "build/combined" / option
    doc = ET.parse(directory / "detector.xml").getroot()
    readouts = doc.find("readouts")
    tables, parents = {}, set()
    for ro in list(readouts):
        name = ro.get("name")
        if name in lar.COLLECTIONS:
            continue
        readouts.remove(ro)  # lar.cell_inventory expects only the two LAr readouts.
        if name in hcal.COLLECTIONS:
            if ro.findtext("id") != hcal.ID_DESCRIPTOR:
                raise ValueError("Unexpected HCAL descriptor")
            detector = doc.find(f"detectors/detector[@readout='{name}']")
            parents.update(carrier_ids(detector))
            table = list(map(float, ro.find("segmentation").get("tile_table_mm").split()))
            if len(table) % 9:
                raise ValueError("Incomplete HCAL tile table")
            tables[name] = {tuple(table[i:i+3]) for i in range(0, len(table), 9)}
        elif name != "FCALHits" or ro.findtext("id") != FORWARD_ID:
            raise ValueError("Unexpected readout/descriptor")
    lar_cells = lar.compile_inventory(lar.cell_inventory(doc))
    if len(parents) != 245616 + 110880 or set(tables) != set(hcal.COLLECTIONS):
        raise ValueError("Incomplete E/600 HCAL inventory")
    del doc
    forward = json.loads((directory / "forward/cells.json").read_text())
    fibres = {row["cell_id"] for row in forward["cells"]}
    if (forward["option"] != option or forward["id_descriptor"] != FORWARD_ID or
            len(fibres) != len(forward["cells"]) or len(fibres) != {"F0": 48648, "F1": 94272}[option]):
        raise ValueError("Wrong forward inventory")
    return lar_cells, tables, parents, fibres


def channel(name, cell, channels):
    lar_cells, tables, parents, fibres = channels
    if cell & 255 != COLLECTIONS[name]:
        raise ValueError(f"Wrong system for {name}")
    if name in lar.COLLECTIONS:
        fields = lar.validate_cell(cell, name, lar_cells)
        return fields["layer" if name == "LArBarrelHits" else "z"]
    if name in hcal.COLLECTIONS:
        fields = hcal.decode_cell(cell)
        tile = fields["unit"], fields["module"], fields["sensor"]
        if cell & hcal.PARENT_MASK not in parents or tile not in tables[name]:
            raise ValueError("Unplaced HCAL tile")
        return fields["layer"]
    if cell not in fibres:
        raise ValueError("Unplaced forward fibre")
    return (cell >> 10) & 1


def check_primary(frame, ref):
    primary, = [p for p in frame.get("MCParticles") if p.getGeneratorStatus() == 1]
    vertex = primary.getVertex()
    if primary.getPDG() != ref["pdg"] or (vertex.x, vertex.y, vertex.z) != (0., 0., 0.):
        raise ValueError("Wrong saved primary species/origin")
    p = primary.getMomentum()
    x, y, z = float(p.x), float(p.y), float(p.z)
    transverse = math.hypot(x, y)
    observed = (x, y, z, math.hypot(x, y, z), float(primary.getEnergy()))
    expected = tuple(ref[k] for k in ("px", "py", "pz", "momentum_GeV", "energy_GeV"))
    if not transverse or not all(map(math.isfinite, (*observed, *expected, ref["eta"], ref["phi_deg"]))):
        raise ValueError("Invalid primary kinematics")
    delta = max(abs(a-b) for a, b in zip(observed, expected))
    eta = abs(math.asinh(z/transverse) - ref["eta"])
    phi = abs(math.remainder(math.atan2(y, x) - math.radians(ref["phi_deg"]), math.tau))
    if delta > 1e-7 or eta > 1e-9 or phi > 1e-9:
        raise ValueError(f"Saved primary differs from sample ({delta=}, {eta=}, {phi=})")
    return dict(primary_max_abs_GeV=delta, primary_max_abs_rad=phi, primary_abs_eta=eta)


def closure(saved, native, label):
    errors = []
    for a, b in zip(saved, native, strict=True):
        if not (math.isfinite(a) and math.isfinite(b) and a >= 0 and b >= 0):
            raise ValueError(f"Invalid energy in {label}")
        # Same GeV floor and relative float persistence allowance as HCAL readback.
        if abs(a-b) > 1e-7 + 2e-6*a:
            raise ValueError(f"{label} closure failed at index {len(errors)} ({a}, {b})")
        errors.append(abs(a-b))
    return max(errors)


def summarize(frame, ref, audit, channels):
    errors = check_primary(frame, ref)
    barrel, endcap, layers, silica = [0.]*11, [0.]*10, [0.]*60, [0.]*2
    saved, counts, cells = [], [], []
    for name, profile in zip(COLLECTIONS, (barrel, endcap, layers, layers, silica), strict=True):
        ids, deposits = set(), []
        for hit in frame.get(name):
            cell, energy, pos = int(hit.getCellID()), float(hit.getEnergy()), hit.getPosition()
            if cell in ids or not energy > 0 or not all(map(math.isfinite, (energy, pos.x, pos.y, pos.z))):
                raise ValueError(f"Duplicate or invalid hit in {name}")
            profile[channel(name, cell, channels)] += energy
            cells.append((COLLECTIONS[name], cell, energy, float(pos.x), float(pos.y), float(pos.z)))
            ids.add(cell)
            deposits.append(energy)
        saved.append(math.fsum(deposits))
        counts.append(len(ids))
    if counts != audit["native_hit_counts"]:
        raise ValueError("Native and saved collection counts differ")
    native = audit["native_hit_energies_GeV"]
    errors["native_saved_max_abs_GeV"] = closure(saved, native, "saved/native")
    # Retain any physical step-to-native discrepancy for investigation.
    steps = audit["step_energies_GeV"]
    if any(not math.isfinite(value) or value < 0 for value in steps):
        raise ValueError("Invalid step energy")
    residuals = [s-n for s, n in zip(steps, native, strict=True)]
    errors["step_minus_native_GeV"] = residuals
    errors["step_native_max_abs_GeV"] = max(map(abs, residuals))
    if "layer_energies_GeV" in audit:
        errors["layer_max_abs_GeV"] = closure(layers, audit["layer_energies_GeV"], "HCAL layer")
    # Canonical little-endian encoding of the sorted system, cell ID, E and xyz.
    digest = hashlib.sha256()
    for record in sorted(cells):
        digest.update(struct.pack("<BQdddd", *record))
    return dict(event=ref["event"], cells_sha256=digest.hexdigest(), saved_GeV=saved, counts=counts, silica_GeV=silica,
                hcal_layer_GeV=layers, ecal_barrel_layer_GeV=barrel, ecal_endcap_z_GeV=endcap, **errors)


def index_events(records):
    result = {}
    for record in records:
        event = record["event"]
        if type(event) is not int or event < 0 or event in result:
            raise ValueError("Invalid or repeated event ID")
        result[event] = record
    if not result:
        raise ValueError("Empty event ledger")
    return result


def sample_prefix(primaries, run, option):
    count = run["events"]
    if run["option"] != option or type(count) is not int or not 0 < count <= len(primaries):
        raise ValueError("Wrong run option or event count")
    selected = primaries[:count]
    if any(r["event"] != i for i, r in enumerate(selected)):
        raise ValueError("Noncontiguous generated prefix")
    return selected


def read_events(frames, primaries, observations, channels):
    expected, native = index_events(primaries), index_events(observations)
    if expected.keys() != native.keys():
        raise ValueError("Native and generated event sets differ")
    rows = {}
    for frame in frames:
        header, = frame.get("EventHeader")
        event = int(header.getEventNumber())
        if header.getRunNumber() != 0 or event not in expected or event in rows:
            raise ValueError(f"Unexpected or duplicate event {event}")
        try:
            rows[event] = summarize(frame, expected[event], native[event], channels)
        except ValueError as error:
            raise ValueError(f"Event {event}: {error}") from error
    if rows.keys() != expected.keys():
        raise ValueError("Saved and generated event sets differ")
    return [rows[k] for k in sorted(rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("sample", type=Path)
    parser.add_argument("option", choices=("F0", "F1"))
    args = parser.parse_args()
    import edm4hep  # Load the event dictionaries before constructing the reader.
    import ROOT as PyROOT
    from podio import root_io

    run = json.loads((args.run / "run.json").read_text())
    if run["exit_code"] != 0:
        raise ValueError("Incomplete transport")
    hcal.verify_hashes(args.sample, {"sample.json": run["sha256"]["sample.json"]})
    hcal.verify_hashes(args.sample, json.loads((args.sample / "sample.json").read_text())["sha256"])
    hcal.verify_hashes(ROOT / "build/combined" / args.option, run["compact"])
    hcal.verify_hashes(args.run, {"events.root": run["root_sha256"]})
    primaries = sample_prefix(json.loads((args.sample / "primaries.json").read_text()), run, args.option)
    observations = (json.loads(line) for path in sorted((args.run / "audit").glob("events-*.jsonl"))
                    for line in path.read_text().splitlines())
    path = str(args.run / "events.root")
    reader = root_io.Reader(path)
    rows = read_events(reader.get("events"), primaries, observations, inventory(args.option))
    file = PyROOT.TFile.Open(path, "READ")
    if not file or file.IsZombie() or file.Get("events").GetEntries() != len(rows):
        raise ValueError("ROOT event count mismatch")
    file.Close()
    with (args.run / "readback.jsonl").open("x") as stream:
        for row in rows:
            stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
    print(f"{args.option}: read {len(rows)} events, {sum(sum(row['counts']) for row in rows)} hits")


if __name__ == "__main__":
    main()
