"""Passive tracker signals, DES-043 isolated extension. Lengths in mm."""
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BUILD = ROOT / "build/panels"
OUT = ROOT / "docs/validation/tracker-panels"
sys.path.insert(0, str(ROOT / "tools/layout_interfaces"))
import screen as ref

CFG = json.loads((HERE / "inputs.json").read_text())
PI = math.pi
TAU = 2*PI
Z = (0, 0, 1)
I = ((1, 0, 0), (0, 1, 0), Z)
AIR = .0012


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def partition(total, n):
    """Balanced integer counts with no fractional packages or rounding surplus."""
    return [(i+1)*total//n - i*total//n for i in range(n)]


def scaled(values, scale):
    return {key: value*scale for key, value in values.items()}


def area(source):
    # Signal share only. The balance of a jacket is left as air.
    return {"pixel": {"Cu": .1, "PI": .4},
            "short": {"SiO2": PI*1.8**2/2, "PI": PI*1.8**2/2},
            "long": {"SiO2": 48*PI*.125**2/4,
                     "PI": PI*(48*(.25**2-.125**2)/4 + 1.8**2-1.5**2)}}[source]


def loads(side, reference, segments):
    counts, = [row["sector_counts"] for row in segments
               if row["side"] == side and row["z_mm"] == [3250, 3500]]
    # See integrated_services.py, barrel half staves [25,25,22] x 4,
    # two optical groups each and six discs of three groups per petal.
    rows = dict(pixel=partition(reference["pixel_equivalents"], 3),
                short=[68, 68, 62]*4, long=[pair[0] for pair in counts])
    check([sum(v) for v in rows.values()] == [reference[k] for k in
          ("pixel_equivalents", "short", "long")], "source ledger drift")
    return rows


def distribute(sources, directions, cfg):
    """Try all cyclic slot orders. Never split an individual optical group."""
    flows = []
    r0, r1, a, b = cfg["redistribution_ru_mm"]
    rp = cfg["panel_r_mm"]
    for name, counts in sources.items():
        lo, hi, u, first, width, n = cfg["handoff_ru_deg"][name]
        check(n == len(counts) and r0 <= lo < hi <= r1 and u < a, "unconnected source")
        wanted = partition(sum(counts), len(directions))

        def sweep(offset):
            result, k, left = [], offset, wanted[offset]
            for i, number in enumerate(counts):
                angle = math.radians(first+width/2+360*i/n)
                while number:
                    arc = rp*abs(math.remainder(directions[k]-angle, TAU))
                    length = (b-a)+abs((lo+hi)/2-rp)+arc
                    take = min(number, left)
                    result.append(dict(source=name, index=i, slot=cfg["slots"][k], count=take,
                                       arc_mm=arc, length_mm=length))
                    number -= take
                    left -= take
                    if left == 0:
                        k = (k+1) % len(wanted)
                        left = wanted[k]
            return result

        flows.extend(min((sweep(i) for i in range(len(directions))),
                         key=lambda rows: sum(q["length_mm"]*q["count"] for q in rows)))
    return flows


def cross(a, b):
    return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))


def mul(k, v):
    return tuple(k*t for t in v)


def radial(angle):
    return (math.cos(angle), math.sin(angle), 0.)


def route(cfg):
    """In (u,r) give straights or quarter turns via centre and local axes."""
    p, b, h, r = (cfg[k] for k in ("panel_r_mm", "bend_mm", "crossing_u_mm", "side_radius_mm"))
    u, c, end = (cfg[k] for k in ("turn_u_mm", "exit_bend_mm", "exit_r_mm"))
    return [
        ((3700, p), (h-b, p)),
        ((h-b, p+b), (0, -b), (b, 0)),
        ((h, p+b), (h, r-b)),
        ((h+b, r-b), (-b, 0), (0, b)),
        ((h+b, r), (u, r)),
        ((u, r+c), (0, -c), (c, 0)),
        ((u+c, r+c), (u+c, end))]


def at(segment, t):
    a, b, *c = segment
    if not c:
        return tuple(x+t*(y-x) for x, y in zip(a, b))
    return tuple(x+y*math.cos(t*PI/2)+z*math.sin(t*PI/2) for x, y, z in zip(a, b, c[0]))


def length(seg):
    return math.dist(*seg) if len(seg) == 2 else PI/2*math.hypot(*seg[1])


def volume(shape):
    if shape["kind"] == "box":
        return shape["sx"]*shape["sy"]*shape["length"]
    if shape["kind"] == "tube":
        return ((shape["end"]-shape["start"])/2*(shape["outer"]**2-shape["inner"]**2)
                * shape["length"])
    return PI*shape["outer"]**2*shape["major"]*shape["delta"]


def build(cfg=CFG):
    reference = json.loads((ROOT/cfg["reference"]).read_text())
    check(set(cfg["slots"]) == set(range(16))-{0, 8} and len(cfg["slots"]) == 14, "utility slot")
    for name, digest in reference["sha256"].items():
        check(sha(ROOT/name) == digest, "changed input "+name)
    with gzip.open(ROOT/"docs/validation/DES-023/inventory.json.gz") as stream:
        segments = json.load(stream)["engineering"]["services"]["segments"]
    turns = route(cfg)
    L = sum(map(length, turns))
    check(abs(L-reference["route"]["length_mm"]) < 1e-8, "outward length differs")
    for first, second in zip(turns, turns[1:]):
        check(math.dist(at(first, 1), at(second, 0)) < 1e-9, "route break")
    directions = [s*TAU/16+cfg["offset_mm"]/cfg["side_radius_mm"] for s in cfg["slots"]]
    rr0, rr1, ua, ub = cfg["redistribution_ru_mm"]
    rp, h = cfg["panel_r_mm"], cfg["jacket_mm"]/2
    sheets = cfg["sheets_mm"]
    start = cfg["panel_u_mm"]-sum(t for _, t in sheets)/2
    parts, results = [], {}
    for side in (-1, 1):
        reference_side = reference["signed"][str(side)]
        sources = loads(side, reference_side, segments)
        flows = distribute(sources, directions, cfg)
        label = "P" if side > 0 else "N"
        masses, mixes, ledger = Counter(), Counter(), []

        def place(key, group, origin, frame, shape, content, probe):
            cap = volume(shape)
            check(cap > 0 and min(content.values()) > 0 and sum(content.values()) <= cap*(1+1e-9),
                  "invalid inventory "+key)
            check(math.dist(cross(*frame[:2]), frame[2]) < 1e-9, "improper pose")
            masses[group] += ref.mass_kg(content)
            parts.append(dict(name=f"TP_{label}_{key}", group=group, side=side, xyz=origin,
                              axes=frame, shape=shape, content=content, probe=probe, volume_mm3=cap))

        def ring(key, group, ri, ro, u0, u1, phi, width, content):
            # DD4hep Tube angles are start and end. Global phi on either signed end.
            mid = side*(u0+u1)/2
            probe = (*mul((ri+ro)/2, radial(phi+width/2))[:2], mid)
            place(key, group, (0, 0, mid), I,
                  dict(kind="tube", inner=ri, outer=ro, length=u1-u0, start=phi, end=phi+width),
                  content, probe)

        for name, counts in sources.items():
            lo, hi, u, first, width, n = cfg["handoff_ru_deg"][name]
            for i, count in enumerate(counts):
                check(sum(f["count"] for f in flows if f["source"] == name and f["index"] == i)
                      == count, "lost source traffic")
                ring(name+str(i), "feed", lo, hi, u, ua, math.radians(first+360*i/n),
                     math.radians(width), scaled(area(name), count*(ua-u)))
        ring_content = Counter()
        for f in flows:
            ring_content.update(scaled(area(f["source"]), f["count"]*f["length_mm"]))
        ring("fan", "fan", rr0, rr1, ua, ub, 0., TAU, ring_content)
        for slot, angle in zip(cfg["slots"], directions, strict=True):
            R, U = radial(angle), mul(side, Z)
            counts, cable = Counter(), Counter()
            for f in flows:
                if f["slot"] == slot:
                    counts[f["source"]] += f["count"]
                    cable.update(scaled(area(f["source"]), f["count"]))
            mixes.update(cable)
            packages = counts["short"]+counts["long"]
            cells = packages+math.ceil(counts["pixel"]/4)
            envelope = 1.25*(PI*1.8**2*packages+counts["pixel"])
            check(cells <= 432 and envelope <= .4*PI*(cfg["bore_mm"]/2)**2, "slot load")
            ledger.append(dict(slot=slot, phi_deg=math.degrees(angle), counts=dict(counts),
                               cells=cells, demand_mm2=envelope, signal_mm2=dict(cable)))

            def xyz(ur):
                return tuple(a+b for a, b in zip(mul(ur[0], U), mul(ur[1], R)))

            def lead(suffix, group, seg):
                l = length(seg)
                if len(seg) == 2:
                    centre = xyz(at(seg, .5))
                    z = U if seg[0][1] == seg[1][1] else R
                    x = R if z is U else U
                    frame = (x, cross(z, x), z)
                    shape = dict(kind="tube", inner=0., outer=h, length=l, start=0., end=TAU)
                else:
                    major = math.hypot(*seg[1])
                    centre = xyz(seg[0])
                    x, y = (mul(1/major, xyz(v)) for v in seg[1:])
                    frame = (x, y, cross(x, y))
                    shape = dict(kind="torus", major=major, outer=h, start=0., delta=PI/2)
                place(f"{slot}_{suffix}", group, centre, frame, shape, scaled(cable, l), xyz(at(seg, .5)))

            lead("in", "leads", ((ub, rp), (start, rp)))
            u = start
            sx, sy = cfg["panel_face_mm"]
            for mat, thickness in sheets:
                centre = xyz((u+thickness/2, rp))
                place(f"{slot}_{mat}", "panel", centre, (R, cross(U, R), U),
                      dict(kind="box", sx=sx, sy=sy, length=thickness),
                      {mat: sx*sy*thickness}, centre)
                u += thickness
            lead("out", "leads", ((u, rp), (3700, rp)))
            for j, seg in enumerate(turns):
                lead(f"run{j}", "onward", seg)
        check(all(math.isclose(v, mixes[k]) for k, v in reference_side["signal_mm2"].items()),
              "constituent area drift")
        check(abs(masses["onward"]-reference_side["all_signals_kg"]) < 1e-8 and
              abs(masses["panel"]-reference["panel"]["kg_per_end"]) < 1e-8, "interface mass drift")
        results[str(side)] = dict(counts={k: sum(v) for k, v in sources.items()}, slots=ledger,
            mass_kg=dict(masses), total_kg=sum(masses.values()), inherited=reference_side,
            fan_volume_fraction=sum(ring_content.values())/(PI*(rr1**2-rr0**2)*(ub-ua)),
            fan_mean_mm={k:sum(f["count"]*f["length_mm"] for f in flows if f["source"] == k)/sum(v)
                         for k, v in sources.items()}, transfers=flows)
    return parts, dict(revision=cfg["revision"], length_mm=L, count=len(parts), signed=results,
                       reference_sha256=sha(ROOT/cfg["reference"]), panel=reference["panel"],
                       slot_margins_mm=reference["route"]["ordinary_slot_mm"])
