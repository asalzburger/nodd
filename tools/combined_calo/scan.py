"""Trace finite material paths in one native DD4hep instance per invocation."""
import json
import math
import sys

from assemble import ROOT, SYSTEMS, WORK, sha

sys.path.insert(0, str(ROOT/"tools/forward_calorimeter"))
from e600_scan import ETA, PHI, SPECIAL, model as forward_model

# Keep the forward grid identical to the independent E/600 scans.
GRID = [i/100 for i in range(0, 260, 2)] + ETA
FIELDS = ["X0", "lambda", "ecal_sampling_X0", "core_sampling_X0", "collar_sampling_X0",
          "silica_mm", "lar_mm", "scintillator_mm", "forward_X0", "forward_lambda", "collar_silica_mm",
          "reference_forward_X0", "reference_forward_lambda"]
TRACE = r"""
#include "TGeoNavigator.h"
#include "TGeoManager.h"
#include <unordered_map>
namespace coupled {
std::unordered_map<TGeoVolume*,int> roles;
std::unordered_map<TGeoVolume*,std::pair<double,double>> lengths;
void mark(TGeoVolume* v, int role, double x, double l) {
  roles[v] = role;
  if (role&64) lengths[v]={x,l};
}
std::vector<double> trace(TGeoManager* g, double mm, double eta, double phi) {
  const double dr=1./cosh(eta);
  g->InitTrack(0.,0.,0.,cos(phi)*dr,sin(phi)*dr,tanh(eta));
  auto nav=g->GetCurrentNavigator();
  double pos=0., limit=12000.*mm;
  std::vector<double> out(13);
  int steps=0;
  while (pos<limit) {
    if (nav->IsOutside()) throw std::runtime_error("Escaped common world");
    auto v=nav->GetCurrentNode()->GetVolume();
    nav->FindNextBoundaryAndStep(limit-pos);
    double len=nav->GetStep();
    if (!(len>0.) || !std::isfinite(len) || ++steps>100000)
      throw std::runtime_error("Invalid boundary step");
    pos+=len;
    if (v==g->GetTopVolume()) continue;
    auto m=v->GetMaterial();
    double x=m->GetRadLen(), l=m->GetIntLen();
    if (!(x>0. && l>0.)) throw std::runtime_error(m->GetName());
    out[0]+=len/x; out[1]+=len/l;
    int role=roles.at(v);
    if (role&1) out[2]+=len/x;
    if (role&2) out[3]+=len/x;
    if (role&4) out[4]+=len/x;
    if (role&8) {out[5]+=len/mm; if (role&4) out[10]+=len/mm;}
    if (role&16) out[6]+=len/mm;
    if (role&32) out[7]+=len/mm;
    if (role&64) {
      out[8]+=len/x; out[9]+=len/l;
      auto ref=lengths.at(v);
      out[11]+=len/(ref.first*mm); out[12]+=len/(ref.second*mm);
    }
  }
  return out;
}
}
"""


def run(option, action, *, work=WORK, systems=SYSTEMS):
    import ROOT as R
    import dd4hep
    if option not in ("F0", "F1"):
        raise ValueError(option)
    folder = work/option
    manifest = json.loads((folder/"manifest.json").read_text())
    for path, digest in manifest["sha256"].items():
        if sha(ROOT/path) != digest:
            raise ValueError("Stale inputs: "+path)
    R.gROOT.SetBatch(True)
    R.EnableImplicitMT(1)
    R.gRandom.SetSeed(43)
    ext = ".dylib" if sys.platform == "darwin" else ".so"
    for name in ("e600/ec/libnODDLArBarrelPrototype", "e600/ec/libnODDLArEndcapPrototype",
                 "e600/hc/libnODDHCALResponsePrototype", "combined/fc/libnODDCombinedForward"):
        lib = ROOT/"build"/(name+ext)
        if R.gSystem.Load(str(lib)) < 0:
            raise RuntimeError(lib)
    detector = dd4hep.Detector.getInstance()
    try:
        detector.fromXML(str(folder/"detector.xml"))
        g = detector.manager()
        mm = float(dd4hep.mm)
        world = g.GetTopVolume()
        shape = world.GetShape()
        half = [x/mm for x in (shape.GetDX(), shape.GetDY(), shape.GetDZ())]
        print("World", half, world.GetMaterial().GetName(), flush=True)
        if half != manifest["interfaces"]["proposed_navigation_world_half_xyz_mm"] or (
                str(world.GetMaterial().GetName()) != "Air"):
            raise ValueError("World changed")
        for name, (system, collection) in systems.items():
            if detector.detector(name).id() != system or detector.sensitiveDetector(
                    name).readout().name() != collection:
                raise ValueError(name)
        action(folder, R, dd4hep, detector, g, mm)
    finally:
        R.DisableImplicitMT()
        dd4hep.Detector.destroyInstance()


def scan(folder, R, dd4hep, detector, g, mm, *, grid=GRID, phis=PHI+SPECIAL, output="rays.dat"):
    if not R.gInterpreter.Declare(TRACE):
        raise RuntimeError("Trace compilation failed")
    endcap = json.loads((ROOT/"build/e600/e400/endcaps/expected.json").read_text())
    blades = {p["name"] for w in endcap["wheels"] for p in w["pieces"]}
    barrel = json.loads((ROOT/"build/e600/e400/barrel/expected.json").read_text())
    blades.update(p["name"] for p in barrel["pieces"])
    del barrel, endcap
    found = set()
    reference = forward_model.load_config()["materials"]
    lengths = {}
    for v in g.GetListOfVolumes():
        name = str(v.GetName())
        role = 0
        if name in blades:
            found.add(name)
            role |= 1
        if name.startswith(("FCAL", "bridge_")):
            role |= 64
            if "_matrix_" in name or name.endswith(("_buffer", "_silica")):
                role |= 2 if name.startswith("FCALCore") else 4
            if name.endswith("_silica"):
                role |= 8
        elif dd4hep.Volume(v).isSensitive():
            role |= 16 if str(v.GetMaterial().GetName()) == "LAr" else 32
            if str(v.GetMaterial().GetName()) not in ("LAr", "PSHost"):
                raise ValueError(name)
        x = l = 1.e12
        if role & 64 and not v.IsAssembly():
            material = v.GetMaterial()
            key = str(material.GetName()).removeprefix("FCAL_")
            if key not in ("air", "air_insertion_gap"):
                x, l = reference[key]["x0_mm"], reference[key]["lambda_nuclear_mm"]
            lengths[key] = dict(native_mm=[material.GetRadLen()/mm, material.GetIntLen()/mm],
                                reference_mm=[x, l])
        R.coupled.mark(v, role, x, l)
    (folder/"lengths.json").write_text(json.dumps(lengths, indent=2)+"\n")
    if found != blades or not found:
        raise ValueError("ECAL sampling mask changed")
    with (folder/output).open("w") as f:
        for side in (-1, 1):
            for eta in grid:
                for phi in phis:
                    row = list(R.coupled.trace(g, mm, side*eta, math.radians(phi)))
                    if len(row) != len(FIELDS) or not all(math.isfinite(x) and x >= 0 for x in row):
                        raise ValueError((side, eta, phi, row))
                    print(side, eta, phi, *row, file=f)
    print(folder.name, sha(folder/output), flush=True)


if __name__ == "__main__":
    run(sys.argv[1], scan)
