"""Issue 174. Offline signed-end budgets, bend clearance and envelope path checks."""
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/validation/layout-174"
SOURCE = "8b480f59a5d3de4fb9e93dc19315b573e445503a"
PI = math.pi
# Density in g/cm3 and X0 in mm. PDG record IDs are in the report.
MATERIAL = {"Al": (2.699, 88.97), "Cu": (8.96, 14.36),
            "PI": (1.420, 285.7), "SiO2": (2.200, 122.9)}
PANELS = 14
FACE = 240 * 180
ROUTE = 3039.5
RADIUS = 150
SLOT = 470
OUTER_RADIUS = 45
KEEP = OUTER_RADIUS + 20
COS = math.cos(PI/16)


def mass_kg(volumes):
    return sum(MATERIAL[k][0]*v for k, v in volumes.items()) / 1e6


def x0(thickness):
    return sum(t/MATERIAL[k][1] for k, t in thickness.items())


def cable_length(bend=RADIUS):
    # Start at (u3700,R850), radial leg u4300, side lane, final turn to R5950.
    return (4300-bend-3700 + ROUTE-850-2*bend + PI*bend
            + 5825-4300-bend + PI*400/2 + 5950-ROUTE-400)


def clearance(front, bend=RADIUS):
    # Closest distance between second quarter-circle and the warm outer corner.
    # Negative signed distance before subtracting KEEP means the arc enters the vessel.
    along = max(0, 4300 + bend - front)
    return bend - math.hypot(along, 2949 - (ROUTE-bend)) - KEEP


def panel():
    foil = {"Al": 1., "PI": 2., "Cu": .035}
    return dict(kg_per_end=mass_kg({k: t*FACE*PANELS for k, t in foil.items()}),
                hit_percent_X0=100*x0(foil),
                annulus_percent_X0=100*x0(foil)*FACE*PANELS/(PI*(1000**2-700**2)),
                minimum_half_pitch_mm=760*math.tan(PI/16),
                maximum_corner_mm=math.hypot(940, 120))


def inventory(load, side):
    short = load("docs/validation/DES-043/integration/summary.json")["services"]["route_totals"]
    segments = load("docs/validation/DES-023/inventory.json.gz")["engineering"]["services"]["segments"]
    last, = [s for s in segments if s["side"] == side and s["z_mm"] == [3250, 3500]]
    long_count = sum(v[0] for v in last["sector_counts"])
    pixel = load("docs/validation/DES-019/service-accounting.json")
    ref = load("tools/module_layout/services_budget_inputs.json")
    budget = ref["scenarios"]["reference"]
    label = "positive" if side == 1 else "negative"
    inherited = pixel["inherited_scenario_screens"]["scenarios"][0]
    trunk, = [t for t in inherited["sides"] if t["side"] == label]
    sectors = load("docs/validation/DES-012/PR34/engineering/screening.json")["sectors"]
    pixel_barrel = sum(v["scenarios"]["reference"]["terminal_cable_footprint_mm2"]["links"]
                       for v in sectors if v["side"] == label)
    discs = sum((budget["pixel_commands_per_module"]+budget["pixel_uplinks_per_module"])*d["modules"]
                + budget["pixel_uplinks_per_chip"]*d["chips"] for d in pixel["discs"] if d["side"] == side)
    link = ref["pixel"]["differential_link_area_mm2"]
    if link != 1 or inherited["scenario"] != "reference":
        raise ValueError("Refresh the inherited pixel link budget")
    pixels = int(pixel_barrel/link) + discs
    groups = short["optical_groups"]//2
    od = load("tools/short_strip_redesign/inputs.json")["fibre_OD_mm"]
    area = PI*(od/2)**2
    frac = load("detector/config/short-strip-des043.json")["fibre_volume_fractions"]
    px = load("detector/config/pixel-detector-balanced.json")["cable_volume_fractions"]
    # DES-023 explicit cores, coatings and jacket. Exclude all power conductors.
    glass = groups*area*frac["Silica"] + long_count*48*PI*.125**2/4
    polymer = (groups*area*frac["Polyimide"] +
               long_count*PI*(48*(.25**2-.125**2)/4 + 1.8**2-1.5**2))
    cross = {"SiO2": glass, "PI": polymer+pixels*link*px["Polyimide"],
             "Cu": pixels*link*px["Copper"]}
    n = math.ceil(groups/PANELS) + math.ceil(long_count/PANELS)
    p = math.ceil(pixels/PANELS)
    capacity = .40*PI*40**2
    segment = cable_length()
    return dict(short=groups, long=long_count, pixel_equivalents=pixels,
                pixel_utilization=[trunk["trunk_utilization"], trunk["inherited_neck_utilization"]],
                per_panel=[n,p], cells_used=n+math.ceil(p/4), cells_available=24*18,
                demand_mm2=1.25*(n*area+p*link), doubled_pixel_mm2=1.25*(n*area+2*p*link),
                capacity_mm2=capacity, signal_mm2=cross,
                strip_only_kg=mass_kg({"SiO2": glass*segment, "PI": polymer*segment}),
                all_signals_kg=mass_kg({k:v*segment for k,v in cross.items()}),
                radial_at_2m_percent_X0=100*x0(cross)/(2*PI*2000),
                strip_power_100mm_kg=mass_kg({"Cu":100*(short["power_feeds"]/2*25.22+long_count*6.14)}))


def path(eta, zlo, zhi, rlo, rhi):
    """Length on a ray from the IP at a polygon face or in a circular wheel."""
    if eta == 0:
        return 0.
    slope = math.sinh(eta)
    return max(0., min(zhi, slope*rhi) - max(zlo, slope*rlo)) / math.tanh(eta)


def delta(eta, case, phi=0.):
    # Only the changed region contributes. HCAL uses the polygon normal at phi=0.
    if case == "cyan":
        low, high, inner, outer, shift = 4610,5260,1470.2351532160478,2790,100
    else:
        c = math.cos(phi)
        low, high, inner, outer, shift = 6168,8930,300/c,2800/c,344
    if case == "extra":
        return path(eta, low-shift, low, inner, outer)
    return (path(eta, low-shift, high-shift, inner, outer)
            - path(eta, low, high, inner, outer))


def scan(case, phi=0.):
    points = [(i/1000, delta(i/1000, case, phi)) for i in range(4101)]
    return dict(loss_bins=sum(d < -1e-7 for _, d in points),
                gain_bins=sum(d > 1e-7 for _, d in points),
                worst_mm=list(min(points, key=lambda v:v[1])), best_mm=list(max(points, key=lambda v:v[1])))


def calculate():
    hashes, data = {}, {}

    def load(name):
        if name not in data:
            raw = (ROOT/name).read_bytes()
            hashes[name] = hashlib.sha256(raw).hexdigest()
            data[name] = json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)
        return data[name]

    drawing = load("docs/layouts/LAYOUT-002-ADR014.json")
    for name, expected in drawing["sha256"].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ValueError("Layout source drift: "+name)
    env = drawing["envelopes"]
    wheel = drawing["ecal_sampling"][1]
    if (env["ecal_endcap"]["u_mm"] != [4500,5660] or
            wheel["wheels_mm"][-1] != [1470.2351532160478,2790] or
            drawing["plates_u_r_mm"][0] != [6168,3010] or
            env["hcal_endcap"]["u_mm"] != [6340,8930]):
        raise ValueError("Review step inputs against the selected layout")
    lo, hi = 5790,5870
    deficit = 6168-5660
    periods = (deficit-120-20)//43
    # Gross polygon before removing frame and quadrant seams. Not a cassette BOM.
    steel = load("tools/hcal_response/config.json")["steel_mm"]
    gross_t = periods*16*math.tan(PI/16)*(2800**2-300**2)*steel*7.85e-9
    return dict(revision=SOURCE, sha256=hashes, panel=panel(),
                signed={str(s):inventory(load,s) for s in (-1,1)},
                route=dict(length_mm=cable_length(), ordinary_slot_mm=[
                    ROUTE*math.sin((SLOT-350)/ROUTE)-KEEP,
                    ROUTE*math.sin(PI/16-SLOT/ROUTE)-KEEP],
                    utility_slot_mm=ROUTE*math.sin((SLOT-550)/ROUTE)-KEEP,
                    warm_gap_clearance_mm=4300-4100-KEEP,
                    front_corner_mm=[clearance(4500),clearance(4400),clearance(4400,400)]),
                cyan=dict(gap_mm=4500-4100, rigid_max_mm=4500-env["collector"]["allocation_u_mm"][1]-20),
                magenta=dict(gross_steel_t_per_end=gross_t, gap_mm=deficit, periods=periods, first_mm=6168-43*periods,
                             residual_mm=deficit-43*periods, corner_mm=2800/COS,
                             bus_margin_mm=ROUTE-70-2800/COS, rigid_max_mm=hi-lo-50,
                             full_sweep_max_mm=6340-hi-470),
                paths={**{case:scan(case) for case in ("cyan","magenta","extra")},
                       "magenta_corner":scan("magenta",PI/16), "extra_corner":scan("extra",PI/16)})


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/"results.json").write_text(json.dumps(calculate(),indent=2)+"\n")
