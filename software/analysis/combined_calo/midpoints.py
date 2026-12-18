"""Account for missing native hits with an observation-only paired replay."""
import math
import re
import xml.etree.ElementTree as ET

from reduce import OUT, ROOT, TAGS, WORK, check_run, load, rows, write


def check_messages(log, records):
    messages = log.split("cellID: failed")[1:]
    remaining = list(records)
    for msg in messages:
        raw = int(re.search(r"VolumeID: \w+ \[(\d+)\]", msg)[1])
        xyz = [float(x) for x in re.search(r"G4-local:\s*\(([^)]+)\)", msg)[1].split(",")]
        volume = re.search(r"Pre-step:\s*(\S+)\s+SD: LArEndcaps", msg)[1]
        record, = [r for r in remaining if r["raw_volume"] == raw and r["physical_volume"] == volume
                   and r["reason"] in msg and len(xyz) == 3
                   and max(abs(a-b) for a, b in zip(xyz, r["mid_local_mm"])) <= .50001e-6]
        remaining.remove(record)
    if remaining:
        raise ValueError("Missing DDG4 error")


def classify(r, radii, half):
    if r["reason"] != "Hit outside turbine wheel/depth" or not r["edep_MeV"] > 0:
        raise ValueError("Unexpected assignment failure")
    inner, outer = radii[4*r["wheel"]:4*r["wheel"]+2]
    margins = []
    for point in ("pre", "mid", "post"):
        x, y, z = r[point+"_local_mm"]
        radius = math.hypot(x, y)
        if not radius <= outer+1e-8 or not abs(z) <= half+1e-8:
            raise ValueError("Unexpected outer or depth failure")
        margins.append(radius-inner)
    if not margins[1] < -1e-8:
        raise ValueError("Midpoint inside guard")
    return margins


def compare_events(pilot, replay):
    # Native per-layer sums can accumulate equal deposits in different
    # orders across workers. Keep strict fingerprint equality for all hits.
    max_rounding = 0.
    for x, y in zip(pilot, replay, strict=True):
        a, b = x.copy(), y.copy()
        delta = abs(a.pop("layer_max_abs_GeV") - b.pop("layer_max_abs_GeV"))
        max_rounding = max(max_rounding, delta)
        if a != b or not delta <= 1e-12:
            raise ValueError(f"Replay changed event {x['event']}")
    return max_rounding


def diagnose(tag):
    pilot, original = check_run(tag, "pilot")
    replay, info = check_run(tag, "diagnostic")
    for key in ("datasets", "compact", "geant4", "hits", "raw_ids", "positive_sensitive_steps"):
        if info[key] != original[key]:
            raise ValueError("Changed "+key)
    for name, digest in original["sha256"].items():
        if name.startswith("libnODDCombinedResponseAudit") or name in ("CMakeLists.txt", "transport.py", "steering.py"):
            continue
        if info["sha256"][name] != digest:
            raise ValueError("Changed "+name)
    rounding = compare_events(pilot, replay)
    directory = WORK/"diagnostic"/tag
    failures = []
    for tid in info["worker_events"]:
        first, *records = rows(directory/f"audit/midpoint-{tid}.jsonl")
        if first != {"active": True}:
            raise ValueError("Inactive observer")
        failures.extend(records)
    root = ET.parse(ROOT/"build/combined"/tag/"detector.xml")
    # DDG4 prints the placed name including the zero-based daughter index.
    # The independent observer records the logical volume name.
    placed = {(int(w.get("index")), piece.get("name")): f"{piece.get('name')}_{i}"
              for w in root.findall(".//detector[@name='LArEndcaps']/wheel")
              for i, piece in enumerate(w.findall("piece"))}
    for r in failures:
        r["physical_volume"] = placed[r["wheel"], r["volume"]]
    for job in ("pilot", "diagnostic"):
        check_messages((WORK/job/tag/"transport.log").read_text(errors="replace"), failures)
    seg = root.find(".//readout[@name='LArEndcapHits']/segmentation")
    radii = list(map(float, seg.get("wheel_table_mm").split()))
    half = float(seg.get("sampling_depth_mm"))/2
    sample = load(WORK/"sample/primaries.json")
    unassigned = [0.]*len(sample)
    for r in sorted(failures, key=lambda r: r["event"]):
        i = r["event"]
        if not 0 <= i < len(sample):
            raise ValueError("Unexpected event")
        r["pre_mid_post_minus_inner_mm"] = classify(r, radii, half)
        r["primary"] = {k: sample[i][k] for k in ("pdg", "energy_GeV", "eta", "point")}
        unassigned[i] += r["edep_MeV"]/1000
    residual = max(abs(x-(unassigned[i] if s == 1 else 0.))
                   for i, row in enumerate(pilot) for s, x in enumerate(row["step_minus_native_GeV"]))
    if not residual <= 1e-8:
        raise ValueError("Unexplained loss")
    total = math.fsum(row["saved_GeV"][1]+row["step_minus_native_GeV"][1] for row in pilot)
    return dict(replay=info, identical_hit_fingerprints=len(pilot), max_unexplained_GeV=residual,
                max_change_layer_closure_GeV=rounding,
                lost_MeV=math.fsum(unassigned)*1000, fraction_of_endcap_deposit=math.fsum(unassigned)/total,
                steps=sorted(failures, key=lambda r: r["event"]))


if __name__ == "__main__":
    write(OUT/"midpoints.json", {tag: diagnose(tag) for tag in TAGS})
