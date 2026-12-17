"""Compare the core and collar EDM4hep positions with actual fibre midpoints."""
import argparse
import math

from transport import ROOT, WORK, write
from reduce import JOBS, TAGS, load, rows


def check(tag, job):
    import edm4hep
    from podio import root_io

    directory = WORK/job/tag
    data = load(ROOT/"build/combined"/tag/"forward/cells.json")
    centres = {r["cell_id"]: r["centre_mm"] for r in data["cells"]}
    reader = root_io.Reader(str(directory/"events.root"))
    errors, counts = [0., 0.], [0, 0]
    observed = {}
    for frame in reader.get("events"):
        header, = frame.get("EventHeader")
        event = header.getEventNumber()
        if event in observed:
            raise ValueError("Duplicate event")
        observed[event] = 0
        for hit in frame.get("FCALHits"):
            cell = int(hit.getCellID())
            component = (cell >> 10) & 1
            pos = hit.getPosition()
            delta = math.dist(centres[cell], [pos.x, pos.y, pos.z])
            if not delta <= .001:
                raise ValueError((tag, job, event, cell, delta))
            errors[component] = max(errors[component], delta)
            counts[component] += 1
            observed[event] += 1
    if observed != {r["event"]: r["counts"][4] for r in rows(directory/"readback.jsonl")}:
        raise ValueError("Forward hit count mismatch")
    write(directory/"centres.json", dict(counts=counts, max_error_mm=errors))
    print(tag, job, counts, errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tag", choices=TAGS)
    parser.add_argument("job", choices=[*JOBS, "mirror"])
    args = parser.parse_args()
    check(args.tag, args.job)
