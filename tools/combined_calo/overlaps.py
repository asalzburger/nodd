"""Screen each distinct mother and all local placement frames in one world."""
import json
import sys

from scan import run

CHECK = r"""
#include "TGeoManager.h"
#include "TGeoVolume.h"
#include <set>
namespace screen {
std::vector<long> check(TGeoManager* g, double mm) {
  std::set<TGeoVolume*> seen;
  long edges=0, mothers=0;
  g->GetListOfOverlaps()->Clear();
  for (auto object : *g->GetListOfVolumes()) {
    auto v = static_cast<TGeoVolume*>(object);
    if (!seen.insert(v).second || !v->GetNdaughters()) continue;
    ++mothers;
    for(int i=0; i<v->GetNdaughters(); ++i) {
      auto mat=v->GetNode(i)->GetMatrix();
      const auto r=mat->GetRotationMatrix();
      const auto t=mat->GetTranslation();
      for (int a=0;a<3;++a) {
        if (!std::isfinite(t[a])) throw std::runtime_error("Bad centre");
        for(int b=0;b<3;++b) {
          double dot=0;
          for(int k=0;k<3;++k) dot+=r[3*a+k]*r[3*b+k];
          if (!(std::abs(dot-(a==b))<1e-9)) throw std::runtime_error("Nonorthogonal frame");
        }
      }
      double det=r[0]*(r[4]*r[8]-r[5]*r[7])-r[1]*(r[3]*r[8]-r[5]*r[6])
                +r[2]*(r[3]*r[7]-r[4]*r[6]);
      if (det<0) throw std::runtime_error("Reflection");
      ++edges;
    }
    v->CheckOverlaps(.001*mm);
  }
  return {long(seen.size()), mothers, edges};
}
}
"""


def check(folder, R, dd4hep, detector, g, mm):
    if not R.gInterpreter.Declare(CHECK):
        raise RuntimeError("Cannot compile overlap screen")
    volumes, mothers, edges = R.screen.check(g, mm)
    findings = [dict(pair=str(o.GetTitle()), depth_mm=o.GetOverlap()/mm)
                for o in g.GetListOfOverlaps()]
    report = dict(volumes=volumes, mothers=mothers, local_placements=edges, seed=43,
                  tolerance_mm=.001, findings=findings, nodes=int(g.GetNNodes()))
    print(volumes, mothers, edges, len(findings), flush=True)
    (folder/"overlaps.json").write_text(json.dumps(report, indent=2)+"\n")
    if findings:
        raise ValueError(findings[:3])


if __name__ == "__main__":
    run(sys.argv[1], check)
