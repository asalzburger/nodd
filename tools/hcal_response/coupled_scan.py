"""Native DD4hep/TGeo straight paths. One isolated process per component."""
import argparse
import json
import math
import sys
import time

from coupled_geometry import OUT, PAIRS, WORK, model

# Prime number of azimuths avoids locking the sample to the 16 sectors.
ETA = [i / 50 for i in range(-200, 201)]
PHI = [(i + .5) * 360 / 97 for i in range(97)]
# Independent local seam and utility-centre tests. The latter can be compared
# with a half-sector HCAL rotation without assuming azimuthal symmetry.
SPECIAL = [10., .001, 180.001] + [c + d for c in (11.25, 191.25)
                                  for d in (-.25, -.10, -.04, -.005, 0., .005, .04, .10, .25)]
FIELDS = ["X0", "lambda", "active_mm", "sampling_X0", "steel_mm", "structure_X0", "service_X0", "upstream_X0"]

NATIVE = r"""
#include "TGeoManager.h"
#include "TGeoNavigator.h"
#include <unordered_set>
namespace caloscan {
std::unordered_set<TGeoVolume*> active, sampling, structures, services;
void mark(TGeoVolume* v, bool a, bool s, bool structure, bool service) {
  if (structure) structures.insert(v);
  if (service) services.insert(v);
  if (a) active.insert(v);
  if (s) sampling.insert(v);
}
std::vector<double> trace(TGeoManager* g, double mm, double eta, double phi, double z) {
  g->InitTrack(0.,0.,z*mm,cos(phi)/cosh(eta),sin(phi)/cosh(eta),tanh(eta));
  auto nav = g->GetCurrentNavigator();
  double pos = 0., limit = 12000.*mm;
  int steps = 0;
  std::vector<double> out(8);
  bool seen = false;
  while (!nav->IsOutside() && pos < limit) {
    auto v = nav->GetCurrentNode()->GetVolume();
    nav->FindNextBoundaryAndStep(limit-pos);
    double len = nav->GetStep();
    if (!(len>0.) || !std::isfinite(len) || ++steps>100000)
      throw std::runtime_error("Invalid native step or navigation loop");
    pos += len;
    if (v==g->GetTopVolume()) continue;
    auto m = v->GetMaterial();
    double x = m->GetRadLen(), l = m->GetIntLen();
    if (!(x>0 && l>0)) throw std::runtime_error(m->GetName());
    out[0] += len/x;
    out[1] += len/l;
    if (active.count(v)) out[2] += len/mm;
    if (sampling.count(v)) {
      seen = true;
      out[3] += len/x;
    }
    if (structures.count(v)) out[5] += len/x;
    if (services.count(v)) out[6] += len/x;
    if (!seen) out[7] += len/x;
    if (strcmp(m->GetName(),"Steel235")==0) out[4] += len/mm;
  }
  if (!seen) out[7] = 0; // no sampling reference for upstream integral
  return out;
}
}
"""


def run(tag, stress):
    import ROOT as R
    import dd4hep
    R.gROOT.SetBatch(True)
    folder = WORK / tag
    ec = tag.startswith("e")
    compact = (folder / "combined" if ec else folder) / "detector.xml"
    libs = ["LArBarrel", "LArEndcap"] if ec else ["HCALResponse"]
    hashes = {}
    for name in libs:
        lib = WORK / (tag[0] + "c") / (f"libnODD{name}Prototype." + ("dylib" if sys.platform == "darwin" else "so"))
        if R.gSystem.Load(str(lib)) < 0:
            raise RuntimeError(lib)
        hashes[lib.name] = model.sha(lib)
    det = dd4hep.Detector.getInstance()
    det.fromXML(str(compact))
    geom = det.manager()
    mm = float(dd4hep.mm)
    if not R.gInterpreter.Declare(NATIVE):
        raise RuntimeError("Cannot compile navigator")
    names, structures, services = set(), set(), set()
    if ec:
        barrel = json.loads((folder / "barrel/expected.json").read_text())
        endcaps = json.loads((folder / "endcaps/expected.json").read_text())
        names.update(p["name"] for p in barrel["pieces"])
        names.update(p["name"] for w in endcaps["wheels"] for p in w["pieces"])
        for piece in barrel["passive"] + endcaps["passive"]:
            if piece["role"] in {"cold_board", "cooling_wall", "cooling_fluid"}:
                services.add(piece["name"])
            elif piece["role"] in {"support", "wheel_support", "rear_support", "warm_wall", "cold_wall"}:
                structures.add(piece["name"])
    wanted = names | structures | services
    found = set()
    for v in geom.GetListOfVolumes():
        name = str(v.GetName())
        if name in wanted:
            found.add(name)
        R.caloscan.mark(v, bool(dd4hep.Volume(v).isSensitive()), name in names,
                        name in structures, name in services)
    if wanted != found:
        raise ValueError(f"Missing {len(wanted - found)} classified pieces")

    def trace(eta, phi, z=0.):
        return list(R.caloscan.trace(geom, mm, eta, phi, z))

    checks = {}
    if tag in ("e400", "h6260"):
        ref = "lar-gap400/material-rays.json" if ec else "hcal50-edge/native.json"
        rays = json.loads((OUT.parent / ref).read_text())["material_rays"]
        errors = []
        for ray in rays:
            x, l, a, _, steel, *_ = trace(ray["eta"], ray["phi_rad"])
            errors.append(abs(l - ray["l_over_lambda"]))
            if ec:
                errors.extend([abs(x - ray["x_over_x0"]),
                               abs(a - ray["active_barrel_path_mm"] - ray["active_endcap_path_mm"])])
            else:
                errors.append(abs(steel - ray["material_path_mm"].get("Steel235", 0.)))
        checks.update(reference=ref, rays=len(rays), max_abs_difference=max(errors))
        print(checks, flush=True)
    if checks and checks["max_abs_difference"] > 1.e-6:
        raise RuntimeError("Stored control ray mismatch")
    if stress:
        # One HCAL row gap in each direction as a stress scale, not a beam model.
        for shift, rotation, key in [(-20, 0, "minus"), (20, 0, "plus"), (0, 11.25, "turn")]:
            if ec and rotation:
                continue
            with (folder / (key + ".txt")).open("w") as stream:
                for eta in ETA:
                    for phi in PHI:
                        print(eta, phi, *trace(eta, math.radians(phi - rotation), shift), file=stream)
            print(tag, key, flush=True)
        return

    t = time.monotonic()
    with (folder / "scan.txt").open("w") as stream:
        for i, eta in enumerate(ETA):
            for phi in PHI + SPECIAL:
                row = trace(eta, math.radians(phi))
                print(eta, phi, *row, file=stream)
            if i % 25 == 0:
                print(tag, eta, round(time.monotonic() - t, 2), flush=True)
    provenance = dict(compact=model.sha(compact), materials=model.sha(compact.parent / "materials.xml"),
                      libraries=hashes, ROOT=R.gROOT.GetVersion(), python=sys.version.split()[0],
                      reference_check=checks, scan_sha256=model.sha(folder / "scan.txt"))
    (folder / "run.json").write_text(json.dumps(provenance, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=sorted({f"e{g}" for g, _ in PAIRS.values()} |
                                                    {f"h{h}" for _, h in PAIRS.values()}))
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    run(args.component, args.stress)
