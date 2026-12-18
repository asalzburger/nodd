"""Signed E/600 TGeo scans. Start a separate process for every geometry."""
import json
import math
import sys
from pathlib import Path

import model

WORK = model.ROOT/"build/e600"
OUT = model.ROOT/"docs/validation/e600-forward"
TAGS = ("ecal", "hcal", "core", "F1", "F2", "F3")
FRONT = {"core": 4850, "F1": 3950, "F2": 4350, "F3": 4400}
ETA = [i/100 for i in range(260, 541)]
PHI = [360*(i+.5)/49 for i in range(49)]
SPECIAL = [10., 11.25, 90., 90.21, 191.25, 270.]
FIELDS = ("X0", "lambda", "sampling_X0", "silica_mm", "cut_X0", "cut_lambda", "cut_sampling_X0")

TRACE = r"""
#include "TGeoManager.h"
#include "TGeoNavigator.h"
#include <unordered_set>
namespace e600 {
std::unordered_set<TGeoVolume*> sample, silica;
void mark(TGeoVolume* v, bool sampling, bool quartz) {
  if (sampling) sample.insert(v);
  if (quartz) silica.insert(v);
}
std::vector<double> trace(TGeoManager* g, double mm, double eta, double phi, bool ecal) {
  const double dr = 1./cosh(eta), du = abs(tanh(eta));
  g->InitTrack(0.,0.,0.,cos(phi)*dr,sin(phi)*dr,tanh(eta));
  auto nav = g->GetCurrentNavigator();
  double pos = 0., limit = 12000.*mm;
  const double lo = mm*std::max(301./dr,4500./du);
  const double hi = mm*std::min(569./dr,5010./du);
  int steps = 0;
  std::vector<double> out(7);
  while (!nav->IsOutside() && pos < limit) {
    auto v = nav->GetCurrentNode()->GetVolume();
    nav->FindNextBoundaryAndStep(limit-pos);
    double len = nav->GetStep();
    if (!(len>0.) || !std::isfinite(len) || ++steps>100000)
      throw std::runtime_error("Invalid step or navigation loop");
    double cut = ecal ? std::max(0., std::min(hi,pos+len)-std::max(lo,pos)) : 0.;
    pos += len;
    if (v==g->GetTopVolume()) continue;
    auto m = v->GetMaterial();
    double x = m->GetRadLen(), l = m->GetIntLen();
    if (!(x>0 && l>0)) throw std::runtime_error(m->GetName());
    out[0] += len/x; out[1] += len/l;
    if (sample.count(v)) {out[2] += len/x; out[6] += cut/x;}
    if (silica.count(v)) out[3] += len/mm;
    out[4] += cut/x; out[5] += cut/l;
  }
  return out;
}
}
"""


def compact(R, tag):
    import dd4hep
    ec = tag == "ecal"
    folder = WORK/("e400" if ec else "hcal")
    xml = (folder/"combined" if ec else folder)/"detector.xml"
    ext = "dylib" if sys.platform == "darwin" else "so"
    for name in (["LArBarrel", "LArEndcap"] if ec else ["HCALResponse"]):
        lib = WORK/(tag[0]+"c")/f"libnODD{name}Prototype.{ext}"
        if R.gSystem.Load(str(lib)) < 0:
            raise RuntimeError(lib)
    det = dd4hep.Detector.getInstance()
    det.fromXML(str(xml))
    geom = det.manager()
    if not R.gInterpreter.Declare(TRACE):
        raise RuntimeError("Trace compilation failed")
    names = set()
    if ec:
        endcaps = json.loads((folder/"endcaps/expected.json").read_text())
        names = {p["name"] for w in endcaps["wheels"] for p in w["pieces"]}
        if not names:
            raise ValueError("No endcap blades")
    found = set()
    for v in geom.GetListOfVolumes():
        if str(v.GetName()) in names:
            found.add(str(v.GetName()))
            R.e600.mark(v, True, False)
    if found != names:
        raise ValueError("Missing endcap blades")
    return geom, float(dd4hep.mm), {"compact_sha256": model.sha(xml)}, det


def scan(tag):
    import ROOT as R
    R.gROOT.SetBatch(True)
    if tag in ("ecal", "hcal"):
        geom, mm, record, owner = compact(R, tag)
    else:
        from e600_native import forward
        R.gSystem.Load("libGeom")
        if not R.gInterpreter.Declare(TRACE):
            raise RuntimeError("Trace compilation failed")
        geom, mm, record, owner = forward(R, tag, FRONT[tag])
    errors = []
    output = WORK/(tag+".dat")
    with output.open("w") as f:
        for side in (-1, 1):
            for eta in ETA:
                for phi in PHI+SPECIAL:
                    row = list(R.e600.trace(geom, mm, side*eta, math.radians(phi), tag=="ecal"))
                    if not all(math.isfinite(x) and x >= 0 for x in row):
                        raise ValueError((side, eta, phi, row))
                    if tag in FRONT and phi in SPECIAL and eta in (3.2, 3.5, 3.7, 4., 4.5, 5.):
                        fixture = owner[1]
                        sf = FRONT[tag]+fixture["zones_mm"]["sampling"][0]
                        ref = model.ray_sample(fixture, eta, math.radians(phi), sf, side)
                        errors.extend([abs(row[2]-ref["x0"]), abs(row[3]-ref["paths_mm"]["fused_silica"])])
                    print(side, eta, phi, *row, file=f)
    record.update(ROOT=R.gROOT.GetVersion(), rays=2*len(ETA)*(len(PHI)+len(SPECIAL)),
                  sha256=model.sha(output), reference_residual_max=max(errors, default=None))
    print(tag, record, flush=True)
    (WORK/(tag+".json")).write_text(json.dumps(record, indent=2)+"\n")
    if tag in FRONT:
        for obj in owner[0].keep:
            R.SetOwnership(obj, False)
        R.SetOwnership(geom, False)
        geom.Delete()
    if errors and max(errors) > 1e-5:
        raise ValueError("Independent fibre check failed")


if __name__ == "__main__":
    if sys.argv[1] not in TAGS:
        raise ValueError("Unknown geometry")
    scan(sys.argv[1])
