"""Reduce matched shower pilot and numerical controls. No event dumps in Git."""
from collections import defaultdict
import hashlib
import subprocess
import json
import math
from pathlib import Path
import re
import statistics as stats
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transport import HERE, ROOT, SEED, MIRROR_SEED, SOURCE, WORK, POINTS, primaries, sha, write

OUT = ROOT/"docs/validation/combined-showers"
TAGS = ("F0", "F1")
JOBS = {"pilot": (2592, 8, 5., .7), "serial": (72, 1, 5., .7),
        "step": (72, 2, 1., .7), "cut": (72, 2, 5., .35)}
FIELDS = ["LAr", "scintillator", "core", "collar", "silica", "escape_kinetic",
          "all_deposit", "last_six_HCAL"]
LAYERS = ("ecal_barrel_layer_GeV", "ecal_endcap_z_GeV", "hcal_layer_GeV")
SPECIES = {11: "electron", 22: "photon", -211: "pion"}
READOUTS = ["LArBarrel", "LArEndcaps", "HCALBarrel", "HCALEndcaps", "FCAL"]


def load(p):
    return json.loads(p.read_text())


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def check_workers(folder, info, tag):
    maps = load(folder/"audit/maps-initialized.json")
    expected = {int(k): v["physical_sensitive"] for k, v in load(SOURCE)["cases"][tag]["audit"].items()}
    if maps["status"] != "PASS" or dict(maps["counts"]) != expected:
        raise ValueError("Wrong raw ID coverage")
    seen = {}
    for f in sorted(folder.glob("audit/worker-*.json")):
        rec = load(f)
        if (rec["status"] != "complete" or rec["maximum_abs_magnetic_field_tesla"] != 0
                or set(rec["sensitive_calo"]) != set(READOUTS) or not rec["maps_initialized_serially"]
                or rec["rng_engine"] != "MixMaxRng" or rec["begin_run_rng_seed"] != info["seed"]):
            raise ValueError(f)
        if not rec["region_cuts"] or any(r["mm"] != [info["cut_mm"]]*4 for r in rec["region_cuts"]):
            raise ValueError("Wrong range cuts")
        for sd in rec["sensitive_calo"].values():
            if not sd["volumes"] or any(v["max_step_mm"] > info["active_step_mm"]
                    or v["Birks_mm_per_MeV"] != 0. for v in sd["volumes"]):
                raise ValueError("Sensitive policy")
        seen[rec["thread_id"]] = rec["events"]
    if len(seen) != info["workers"] or sum(seen.values()) != info["events"]:
        raise ValueError((folder, seen))
    return maps["raw_sensitive_ids"], seen


def check_run(tag, job):
    folder = WORK/job/tag
    info = load(folder/"run.json")
    seed = MIRROR_SEED if job == "mirror" else SEED
    inputs = WORK/("mirror-sample" if job == "mirror" else "sample")
    settings = {**JOBS, "diagnostic": JOBS["pilot"], "mirror": (240, 4, 5., .7)}
    if (info["events"], info["workers"], info["active_step_mm"], info["cut_mm"]) != settings[job]:
        raise ValueError("Settings")
    if (info["option"] != tag or info["exit_code"] != 0 or info["seed"] != seed
            or info["physics"] != "FTFP_BERT" or info["sha256"]["sample.json"] != sha(inputs/"sample.json")):
        raise ValueError("Run identity")
    for filename, digest in info["compact"].items():
        if load(SOURCE)["cases"][tag]["sha256"][f"build/combined/{tag}/{filename}"] != digest:
            raise ValueError("Compact mismatch")
    names = ["Audit.cpp", "CMakeLists.txt", "transport.py", "steering.py"]
    if info.get("diagnostic"):
        names.append("Midpoint.cpp")
    if bool(info.get("diagnostic")) != (job == "diagnostic"):
        raise ValueError("Wrong observer")
    for name in names:
        if sha(HERE/name) != info["sha256"][name]:
            # The pilot predates the optional diagnostic. Check the producer
            # at the revision recorded by the actual launcher in that case.
            rev = info["revision"]
            if not re.fullmatch("[0-9a-f]{40}", rev):
                raise ValueError("Invalid producer revision")
            blob = subprocess.check_output(["git", "show", rev+":"+str((HERE/name).relative_to(ROOT))], cwd=ROOT)
            if hashlib.sha256(blob).hexdigest() != info["sha256"][name]:
                raise ValueError("Producer changed: "+name)
    ids, workers = check_workers(folder, info, tag)
    log = (folder/"transport.log").read_text(errors="replace")
    if sha(folder/"transport.log") != info["log_sha256"] or "TimeCut(ns)= 10000" not in log:
        raise ValueError("Transport log")
    seeds = re.findall(r"EventSeed::setSeed: eventID=(\d+), runID=0 initialSeed=(\d+), newSeed=(\d+)", log)
    # DDG4 logs both generator and begin-event seeding. The event order can
    # differ under MT. Require the same seed every time an ID is mentioned.
    info["seed_log_entries"] = len(seeds)
    seeds = sorted({tuple(map(int, s)) for s in seeds})
    if [s[0] for s in seeds] != list(range(info["events"])) or any(s[1] != seed for s in seeds):
        raise ValueError(("Event seed records", len(seeds)))
    native = sorted((d for p in folder.glob("audit/events-*.jsonl") for d in rows(p)), key=lambda d: d["event"])
    saved = rows(folder/"readback.jsonl")
    if len(saved) != info["events"] or len(native) != len(saved):
        raise ValueError("Population")
    joined = []
    for i, (a, b) in enumerate(zip(native, saved, strict=True)):
        if a["event"] != i or b["event"] != i or a["native_hit_counts"] != b["counts"]:
            raise ValueError("Event alignment")
        lar_b, lar_e, sc_b, sc_e, quartz = b["saved_GeV"]
        core, collar = b["silica_GeV"]
        if not math.isclose(core+collar, quartz, abs_tol=1e-10) or (tag == "F0" and collar):
            raise ValueError("Forward split")
        values = [lar_b+lar_e, sc_b+sc_e, core, collar, quartz, a["world_escape_kinetic_GeV"],
                  a["total_deposit_GeV"], sum(b["hcal_layer_GeV"][-6:])]
        if not all(math.isfinite(v) and v >= 0 for v in values):
            raise ValueError("Deposits")
        joined.append(dict(values=values, seed=seeds[i][2], **b))
    if len({x["seed"] for x in joined}) != len(joined):
        raise ValueError("Duplicate event seeds")
    discrepancies = [x for x in saved if x["step_native_max_abs_GeV"] > 1e-8]
    info["positive_sensitive_steps"] = sum(a["positive_sensitive_steps"] for a in native)
    by_system = list(zip(*(x["step_minus_native_GeV"] for x in saved)))
    info.update(raw_ids=ids, worker_events=workers, hits=[sum(c) for c in zip(*(x["counts"] for x in saved))],
                affected_events=len(discrepancies), step_minus_native_sum_GeV=[math.fsum(v) for v in by_system],
                max_abs_step_native_GeV=[max(map(abs, v)) for v in by_system],
                maxima={k: max(x[k] for x in saved) for k in ("primary_max_abs_GeV", "primary_abs_eta",
                    "primary_max_abs_rad", "native_saved_max_abs_GeV", "layer_max_abs_GeV")},
                readback_sha256=sha(folder/"readback.jsonl"), readback_bytes=(folder/"readback.jsonl").stat().st_size,
                g4_exception_lines=log.count("G4Exception"), log_bytes=(folder/"transport.log").stat().st_size)
    if job == "diagnostic":
        return joined, info
    info["fibre_centres"] = load(folder/"centres.json")
    if sum(info["fibre_centres"]["counts"]) != info["hits"][-1]:
        raise ValueError("Forward centre population")
    return joined, info


def stats_by_sign(values, signs):
    """Mean and SE for a 50:50 mixture, with each stratum's count fixed."""
    groups = [[v for v, s in zip(values, signs, strict=True) if s == sign] for sign in (-1, 1)]
    if len(groups[0]) != len(groups[1]) or len(groups[0]) < 2:
        raise ValueError("Unbalanced or too few repeats")
    return [stats.mean(values), math.sqrt(sum(stats.variance(g)/len(g) for g in groups))/2]


def rounded(value):
    if isinstance(value, float):
        return float(f"{value:.8g}")
    if isinstance(value, list):
        return [rounded(x) for x in value]
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return value


def summarize(sample, pilot):
    groups = defaultdict(list)
    for i, primary in enumerate(sample):
        groups[(primary["point"], primary["energy_GeV"], primary["pdg"])].append(i)
    bins, profiles = [], []
    for (name, energy, pdg), ix in groups.items():
        signs = [1 if sample[i]["eta"] > 0 else -1 for i in ix]
        row = dict(point=name, energy=energy, pdg=pdg, n=len(ix))
        series = {}
        for tag in TAGS:
            events = [pilot[tag][i] for i in ix]
            transposed = [list(v) for v in zip(*(e["values"] for e in events))]
            series[tag] = transposed
            row[tag] = dict(mean_se=[stats_by_sign(v, signs) for v in transposed],
                            sd=[stats.stdev(v) for v in transposed],
                            zeros=[v.count(0.) for v in transposed],
                            means_by_sign=[[stats.mean(t for t, s in zip(v, signs) if s == sign)
                                            for v in transposed] for sign in (-1, 1)],
                            se_by_sign=[[stats.stdev(t for t, s in zip(v, signs) if s == sign)
                                         /math.sqrt(len(ix)//2) for v in transposed] for sign in (-1, 1)],
                            cov_LAr_scintillator=stats.covariance(*transposed[:2]))
            if energy == 50:
                profiles.append(dict(point=name, pdg=pdg, tag=tag, n=len(ix),
                    **{key: [stats.mean(vals) for vals in zip(*(e[key] for e in events))] for key in LAYERS}))
        row["paired_delta_se"] = [stats_by_sign([b-a for a, b in zip(x, y)], signs)
                                  for x, y in zip(series["F0"], series["F1"])]
        bins.append(row)
    return rounded(bins), rounded(profiles)


def reduce():
    sample = load(WORK/"sample/primaries.json")
    if sample != primaries(12):
        raise ValueError("Not the planned grid")
    pilots, records, controls = {}, {}, {}
    for tag in TAGS:
        records[tag], controls[tag] = {}, {}
        for job in JOBS:
            data, records[tag][job] = check_run(tag, job)
            if job == "pilot":
                pilots[tag] = data
                continue
            ref = pilots[tag][:len(data)]
            if [x["seed"] for x in data] != [x["seed"] for x in ref]:
                raise ValueError("Wrong control seeds")
            differences = [[b-a for a, b in zip(x["values"], y["values"])] for x, y in zip(ref, data)]
            controls[tag][job] = dict(n=len(data),
                identical_cells=sum(x["cells_sha256"] == y["cells_sha256"] for x, y in zip(ref, data)),
                mean_abs_shift_GeV=[stats.mean(map(abs, v)) for v in zip(*differences)],
                mean_shift_GeV=[stats.mean(v) for v in zip(*differences)])
    if [x["seed"] for x in pilots["F1"]] != [x["seed"] for x in pilots["F0"]]:
        raise ValueError("Unpaired event seeds")
    bins, profiles = summarize(sample, pilots)
    report = dict(fields_GeV=FIELDS, systems=READOUTS, signs=[-1, 1], points=POINTS, species=SPECIES,
                  sample=load(WORK/"sample/sample.json"), jobs=records, controls=controls)
    write(OUT/"results.json", report)
    for name, data in (("bins", bins), ("profiles", profiles)):
        with (OUT/(name+".json")).open("w") as f:
            print("[", file=f)
            print(",\n".join(json.dumps(r, allow_nan=False, separators=(",", ":")) for r in data), file=f)
            print("]", file=f)
    print(len(bins), "comparison bins", len(profiles), "50 GeV profiles")


if __name__ == "__main__":
    reduce()
