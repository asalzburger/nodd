"""Native DD4hep geometry checks. No production tracker or calorimeter edits."""
import json
import math
import sys
from model import AIR, BUILD, CFG, HERE, OUT, ROOT, at, build, check, length, ref, route, sha


def ecal_services(cfg=CFG):
    """Distance to a slot's entire radial half-plane, independent of z.

    Each service ray sweep stays in a half-plane. Use its minimum R
    and subtract a microradian for the stored station angle rounding.
    """
    path = ROOT/"docs/validation/service-sector/results.json"
    station = json.loads(path.read_text())["stations"]
    bounds = []
    for slot in cfg["slots"]:
        phi = slot*math.tau/16 + cfg["offset_mm"]/cfg["side_radius_mm"]
        for k in range(16):
            kind = {0: "barrel", 8: "endcap"}.get(k, "ordinary")
            for line in station[kind]["lines"]:
                angle = k*math.tau/16 + line["phi_rad"]
                delta = max(0., abs(math.remainder(phi-angle, math.tau))-1e-6)
                radius = {"barrel": 2547., "endcap": 2639.5}[line["source"]]
                distance = radius*math.sin(min(delta, math.pi/2))
                margin = distance-line["radius_mm"]-cfg["jacket_mm"]/2-cfg["allowance_mm"]
                bounds.append((margin, slot, k, line["source"], line["name"]))
    low, slot, sector, source, line = min(bounds)
    return dict(pairs=len(bounds), minimum_lower_mm=low, limiting_slot=slot,
                limiting_sector=sector, source=source, line=line, sha256=sha(path))


def envelope(cfg=CFG):
    """Bound distance to obstacles by sampling at <=1 mm arclength.

    Distance to a closed solid is 1-Lipschitz. Deduct half the maximum
    spacing from the minimum over all samples, including both endpoints.
    Use inscribed inner and circumscribed outer radii for the HCAL polygons.
    """
    layout = json.loads((ROOT/"docs/layouts/LAYOUT-002-ADR014.json").read_text())
    env = layout["envelopes"]
    barrel = layout["barrel_r_h_mm"]
    cos = math.cos(math.pi/16)
    blocks = {}
    for name in ("ecal_barrel", "ecal_endcap", "forward_core", "collar", "collector"):
        e = env[name]
        blocks[name] = [(*e.get("u_mm", e.get("allocation_u_mm")), *e["radial_mm"])]
    sol = layout["solenoid"]
    blocks["solenoid"] = [(0, sol["vessel_half_length_m"]*1000, sol["vessel_inner_radius_m"]*1000,
                           sol["assembly_outer_reservation_m"]*1000)]
    blocks["hcal_barrel"] = [(0, h, r, next_r/cos) for (r, h), next_r in
                              zip(barrel, [t[0] for t in barrel[1:]]+[layout["outer_mm"]])]
    e = env["hcal_endcap"]
    lo, hi = e["apothem_mm"]
    blocks["hcal_endcap"] = [(*e["u_mm"], lo, hi/cos)]
    blocks["hcal_front"] = [(u, u+43, lo, r/cos) for u, r in layout["plates_u_r_mm"]]
    keep = cfg["jacket_mm"]/2+cfg["allowance_mm"]
    lower = {key: math.inf for key in blocks}
    for seg in route(cfg):
        n = math.ceil(length(seg))
        for j in range(n+1):
            u, r = at(seg, j/n)
            for key, rects in blocks.items():
                d = min(math.hypot(max(0, a-u, u-b), max(0, c-r, r-d)) for a, b, c, d in rects)
                lower[key] = min(lower[key], d-keep-length(seg)/(2*n))
    return lower


# Trace passive volumes only. All mixtures include their actual allocated air.
TRACE = r"""
#include "TGeoManager.h"
#include "TGeoNavigator.h"
namespace trackerpanels {
std::vector<double> trace(TGeoManager* g, double eta, double phi) {
  const double r=1./cosh(eta);
  g->InitTrack(0.,0.,0.,r*cos(phi),r*sin(phi),tanh(eta));
  auto nav=g->GetCurrentNavigator();
  std::vector<double> sums(2);
  int steps=0;
  while (!nav->IsOutside()) {
    auto v=nav->GetCurrentNode()->GetVolume();
    nav->FindNextBoundaryAndStep();
    double length=nav->GetStep();
    if (!(length>0.) || !std::isfinite(length) || ++steps>1000)
      throw std::runtime_error("Invalid tracker service ray");
    if (v==g->GetTopVolume()) continue;
    auto m=v->GetMaterial();
    if (!(m->GetRadLen()>0. && m->GetIntLen()>0.))
      throw std::runtime_error("Missing native radiation or interaction length");
    sums[0]+=length/m->GetRadLen();
    sums[1]+=length/m->GetIntLen();
  }
  return sums;
}
}
"""


def scan(R, manager):
    """Deterministic phi grid with a quarter-degree offset from nominal seams."""
    check(R.gInterpreter.Declare(TRACE), "native tracer")
    result = {}
    for sign in (-1, 1):
        rows = []
        peaks = [[0.], [0.]]
        for i in range(200):
            eta = sign*(.805+.01*i)
            vals = [list(R.trackerpanels.trace(manager, eta, math.radians(j+.25))) for j in range(360)]
            for k in range(2):
                peaks[k] = max(peaks[k], max([pair[k], eta, j+.25] for j, pair in enumerate(vals)))
            # Keep averages and maxima in 5-degree bins for the map. No
            # smoothing of narrow cable lobes by the 5-degree plot binning.
            rows.append([round(eta, 3), sum(v[0] for v in vals)/360, sum(v[1] for v in vals)/360,
                         [round(max(t[0] for t in vals[j:j+5]), 6) for j in range(0, 360, 5)]])
        result[str(sign)] = dict(rays=200*360, peak_X0_eta_phi_deg=peaks[0],
            peak_lambda_eta_phi_deg=peaks[1], columns=["eta", "mean_X0", "mean_lambda", "peak_X0_per_5deg"],
            profiles=rows)
    return result


def audit(R, dd4hep, manager, parts):
    mm = float(dd4hep.mm)
    root = manager.GetTopVolume()
    check(root.GetNdaughters() == 1, "not a standalone world")
    body = root.GetNode(0).GetVolume()
    nodes = {str(body.GetNode(i).GetVolume().GetName()): body.GetNode(i)
             for i in range(body.GetNdaughters())}
    check(len(nodes) == body.GetNdaughters() == len(parts), "placement mismatch")
    report = dict(placements=len(nodes), tolerance_mm=.001, seed=176)
    R.gRandom.SetSeed(report["seed"])
    manager.GetListOfOverlaps().Clear()
    for mother in (body, root):
        mother.CheckOverlaps(report["tolerance_mm"]*mm)
    issues = [str(x.GetTitle()) for x in manager.GetListOfOverlaps()]
    check(not issues, f"overlaps {issues[:5]}")
    report["overlaps"] = issues
    points = 0

    def hit(name, xyz):
        nonlocal points
        node = manager.FindNode(*(v*mm for v in xyz))
        found = str(node.GetVolume().GetName())
        check(found == name, f"at {xyz} expected {name}, found {found}")
        points += 1

    mass = {"-1": 0., "1": 0.}
    x0 = {}
    max_volume, max_density, max_placement = 0., 0., 0.
    for p in parts:
        name = p["name"]
        node = nodes[name]
        v = node.GetVolume()
        check(not dd4hep.Volume(v).isSensitive(), "sensitive signal volume")
        hit(name, p["probe"])
        pose = node.GetMatrix()
        for i in range(3):
            max_placement = max(max_placement, abs(pose.GetTranslation()[i]/mm-p["xyz"][i]))
            for j in range(3):
                check(abs(pose.GetRotationMatrix()[3*i+j]-p["axes"][j][i]) < 1e-10, "rotation mismatch")
        volume = v.GetShape().Capacity()/mm**3
        rho = v.GetMaterial().GetDensity()
        air = AIR*(1-sum(p["content"].values())/p["volume_mm3"])
        target = 1e6*ref.mass_kg(p["content"])/p["volume_mm3"]+air
        max_volume = max(max_volume, abs(volume/p["volume_mm3"]-1))
        max_density = max(max_density, abs(rho/target-1))
        mass[str(p["side"])] += volume*(rho-air)/1e6
        radlen = v.GetMaterial().GetRadLen()/mm
        check(0 < radlen < math.inf, "invalid radiation length")
        if p["group"] == "panel":
            x0[next(iter(p["content"]))] = radlen

    check(max_volume < 1e-8 and max_density < 1e-7 and max_placement < 1e-8,
          f"geometry discrepancy {max_volume} {max_density} {max_placement}")
    # Test adjacent volumes 10 microns to either side of every junction and
    # sample the centreline on both signs, including the free radial endpoint.
    for side, label in ((-1, "N"), (1, "P")):
        for slot in CFG["slots"]:
            phi = math.tau*slot/16+CFG["offset_mm"]/CFG["side_radius_mm"]
            prefix = f"TP_{label}_{slot}_"

            def probe(tag, u, r):
                hit(tag, (r*math.cos(phi), r*math.sin(phi), side*u))

            for j, seg in enumerate(route(CFG)):
                eps = .01/length(seg)
                for frac in [eps, .25, .5, .75, 1-eps]:
                    probe(prefix+f"run{j}", *at(seg, frac))
            rp = CFG["panel_r_mm"]
            u0 = CFG["redistribution_ru_mm"][-1]
            probe("TP_"+label+"_fan", u0-.01, rp)
            probe(prefix+"in", u0+.01, rp)
            u = CFG["panel_u_mm"]-sum(t for _, t in CFG["sheets_mm"])/2
            probe(prefix+"in", u-.01, rp)
            for key, t in CFG["sheets_mm"]:
                probe(prefix+key, u+.01, rp)
                u += t
                probe(prefix+key, u-.01, rp)
            probe(prefix+"out", u+.01, rp)
            probe(prefix+"out", 3700-.01, rp)
        for key, (lo, hi, start, first, width, count) in CFG["handoff_ru_deg"].items():
            for i in range(count):
                phi = math.radians(first+width/2+360*i/count)
                r = (lo+hi)/2
                end = CFG["redistribution_ru_mm"][2]
                for u in (start+.01, end-.01, end+.01):
                    name = "fan" if u > end else key+str(i)
                    hit(f"TP_{label}_{name}", (r*math.cos(phi), r*math.sin(phi), side*u))
    report.update(probes=points, nonair_kg=mass, max_capacity_relative_error=max_volume,
                  max_density_relative_error=max_density, max_translation_mm=max_placement,
                  native_sheet_X0_mm=x0, native_panel_percent_X0=100*sum(
                      t/x0[key] for key, t in CFG["sheets_mm"]), ROOT=R.gROOT.GetVersion())
    return report


def main():
    import ROOT as R
    import dd4hep
    R.gROOT.SetBatch(True)
    R.EnableImplicitMT(1)
    lib = BUILD/"plugin"/("libnODDTrackerPanels"+(".dylib" if sys.platform == "darwin" else ".so"))
    check(R.gSystem.Load(str(lib)) >= 0, "plugin load failed")
    parts, report = build()
    manifest = json.loads((BUILD/"manifest.json").read_text())
    report["compact_sha256"] = {name: sha(BUILD/name) for name in ("detector.xml", "materials.xml")}
    check(report == manifest, "rerun export")
    report["ecal_services"] = ecal_services()
    check(report["ecal_services"]["minimum_lower_mm"] > 0, "ECAL service envelope conflict")
    report["clearance_lower_mm"] = envelope()
    check(min(report["clearance_lower_mm"].values()) > 0, str(report["clearance_lower_mm"]))
    detector = dd4hep.Detector.getInstance()
    try:
        detector.fromXML(str(BUILD/"detector.xml"))
        native = audit(R, dd4hep, detector.manager(), parts)
        for side, measured in native["nonair_kg"].items():
            check(abs(measured-report["signed"][side]["total_kg"]) < 1e-5, "material ledger")
        report["native"] = native
        report["directional"] = scan(R, detector.manager())
        report["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in
            [HERE/name for name in ("model.py", "inputs.json", "export.py", "validate.py")] +
            [ROOT/"prototypes/tracker_panels"/name for name in ("CMakeLists.txt", "Panels.cpp")]}
        OUT.mkdir(parents=True, exist_ok=True)
        # One compact row per signed sample keeps directional maps diffable.
        scans = report.pop("directional")
        text = json.dumps(report, indent=2, allow_nan=False)[:-2] + ',\n  "directional": {\n'
        ends = []
        for sign, end in scans.items():
            profiles = end.pop("profiles")
            header = json.dumps(end, allow_nan=False)[:-1]
            lines = [json.dumps(row, separators=(",", ":"), allow_nan=False) for row in profiles]
            ends.append('    "' + sign + '": ' + header + ', "profiles": [\n      ' +
                        ',\n      '.join(lines) + '\n    ]}')
        (OUT/"results.json").write_text(text + ',\n'.join(ends) + '\n  }\n}\n')
        print(native)
    finally:
        R.DisableImplicitMT()
        dd4hep.Detector.destroyInstance()


if __name__ == "__main__":
    main()
