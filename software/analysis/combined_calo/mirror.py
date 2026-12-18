"""Post-pilot F1 end check at fixed local azimuth. Separate cohort and run seed."""
import math
import statistics as stats

from reduce import FIELDS, OUT, WORK, check_run, load, write
from transport import MIRROR_POINTS, mirror_primaries


def compare(sample, events):
    groups = {}
    for p, e in zip(sample, events, strict=True):
        if p["event"] != e["event"]:
            raise ValueError("Mismatched primary")
        end = 1 if p["eta"] > 0 else -1
        key = (p["point"], p["phi_deg"]*end, end)
        groups.setdefault(key, []).append(1000*e["values"][FIELDS.index("silica")])
    output = []
    for point in MIRROR_POINTS:
        for local in (-10, 10):
            result = dict(point=point, local_phi_deg=local)
            means, errors = [], []
            for end, tag in [(-1, "negative"), (1, "positive")]:
                values = groups.pop((point, local, end))
                if len(values) != 12:
                    raise ValueError("Incomplete end check")
                means.append(stats.mean(values))
                errors.append(stats.stdev(values)/math.sqrt(len(values)))
                result[tag] = dict(global_phi_deg=local*end, n=len(values),
                                   mean_MeV=means[-1], se_MeV=errors[-1])
            result.update(negative_minus_positive_MeV=means[0]-means[1], se_MeV=math.hypot(*errors))
            output.append(result)
    if groups:
        raise ValueError("Unexpected angles")
    return output


if __name__ == "__main__":
    sample = load(WORK/"mirror-sample/primaries.json")
    if sample != mirror_primaries(12):
        raise ValueError("Wrong end control sample")
    data, info = check_run("F1", "mirror")
    pilot, _ = check_run("F1", "pilot")
    if {e["seed"] for e in data}.intersection(e["seed"] for e in pilot):
        raise ValueError("Repeated pilot seed")
    write(OUT/"mirror.json", dict(sample=load(WORK/"mirror-sample/sample.json"), run=info,
                                  comparisons=compare(sample, data)))
