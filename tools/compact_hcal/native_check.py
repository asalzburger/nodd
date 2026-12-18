"""Native combined-world geometry checks. Run each stage in a fresh process."""
import math
import sys

from layout import BASE, ROOT, WORK, ROOT_LAMBDA, read, write

sys.path.insert(0,str(ROOT/"tools/combined_calo"))
import scan
import overlaps

SYSTEMS = dict(scan.SYSTEMS,HCALBarrelStep=(16,"HCALBarrelStepHits"))

TRACE = r"""
#include "TGeoManager.h"
#include "TGeoNavigator.h"
#include <unordered_set>
namespace compactz {
std::unordered_set<TGeoVolume*> active;
void add(TGeoVolume* v){active.insert(v);}
std::vector<double> ray(TGeoManager* g,double mm,TGeoMaterial* steel,
                        double side,double eta,double phi,double r=0) {
  const double dr = r ? 0. : 1./cosh(eta);
  const double dz = r ? side : side*tanh(eta);
  const double start = !r ? 0. : (r>3500 ? 6100. : 5680.);
  g->InitTrack(mm*r*cos(phi),mm*r*sin(phi),side*mm*start,dr*cos(phi),dr*sin(phi),dz);
  auto nav=g->GetCurrentNavigator();
  double len=0., limit=mm*(12000.-start);
  std::vector<double> result(4);
  for(int n=0; len<limit; ++n){
    if(nav->IsOutside() || n>100000) throw std::runtime_error("outside world or stuck");
    auto v=nav->GetCurrentNode()->GetVolume();
    nav->FindNextBoundaryAndStep(limit-len);
    double step=nav->GetStep();
    if(!(step>0) || !std::isfinite(step)) throw std::runtime_error("invalid step");
    len+=step;
    if(v==g->GetTopVolume()) continue;
    auto material=v->GetMaterial();
    if(material==steel) result[0]+=step/mm;
    if(active.count(v)) result[1]+=step/mm;
    result[2]+=step/material->GetIntLen();
    result[3]+=step/material->GetRadLen();
  }
  return result;
}
}
"""


def paths(folder,R,dd4hep,detector,g,mm,*,out=WORK.parent):
    if not R.gInterpreter.Declare(TRACE):
        raise RuntimeError("Trace compilation")
    steel = g.GetMaterial("Steel235")
    length = steel.GetIntLen()/mm
    if abs(length-ROOT_LAMBDA)>1e-5:
        raise ValueError(length)
    for v in g.GetListOfVolumes():
        if dd4hep.Volume(v).isSensitive() and str(v.GetMaterial().GetName())=="PSHost":
            R.compactz.add(v)
    controls = []
    for side in (-1,1):
        for r,n in [(1200,58),(4500,46)]:
            row = list(R.compactz.ray(g,mm,steel,side,0.,math.radians(10),r))
            count = n+6 if folder==BASE and r==1200 else 60 if folder==BASE else n
            if not math.isclose(row[0],30*count,abs_tol=1e-5) or row[0]/length<8:
                raise ValueError((side,r,row,count))
            controls.append(dict(side=side,r_mm=r,steel_mm=row[0],lambda_steel=row[0]/length))
    print(controls,flush=True)
    name = "parent" if folder==BASE else "compact"
    write(out/(name+"-normal.json"),dict(lambda_mm=length,controls=controls))
    with (out/(name+".dat")).open("w") as f:
        for side in (-1,1):
            for eta in scan.GRID:
                for phi in scan.PHI+scan.SPECIAL:
                    row = list(R.compactz.ray(g,mm,steel,side,eta,math.radians(phi)))
                    if not all(math.isfinite(x) and x>=0 for x in row):
                        raise ValueError((side,eta,phi,row))
                    print(side,eta,phi,*row,file=f)
    print(name,"done",flush=True)


def inspect(folder,R,dd4hep,detector,g,mm):
    import audit
    import readback
    roots = {int(p.second): n for n in audit.children(g.GetTopVolume())
             for p in dd4hep.PlacedVolume(n).volIDs() if str(p.first)=="system"}
    if set(roots)!={i for i,_ in SYSTEMS.values()} or g.GetTopVolume().GetNdaughters()!=6:
        raise ValueError("Unexpected systems")
    ledger = read(folder/"ledger.json")
    hcal = audit.physical(roots[14].GetVolume(),R,dd4hep,14,mm,{})
    audit.compare(hcal,{k:dict(mass_g=v) for k,v in ledger["mass_g"].items()},ledger["carriers"])
    fc = audit.physical(roots[15].GetVolume(),R,dd4hep,15,mm,{})
    old = read(ROOT/"docs/validation/combined-calo/results.json")["cases"]["F1"]["audit"]["15"]
    # Two feeds per component and per side, shortened on both ends.
    expected = dict(old["mass_g"])
    for material,area,density in [("water",4,1.),("aluminium",5,2.699)]:
        expected["FCAL_"+material] -= 8*ledger["profile"]["cut_mm"]*math.pi*area*density/1000
    audit.compare(fc,{k:dict(mass_g=v) for k,v in expected.items()},old["physical_sensitive"])
    ref = read(folder/"forward/cells.json")
    audit.check_placements(R,dd4hep,detector,g,mm,ref,roots[15])
    points = read(folder/"points.json")
    rows = readback.readback(folder,R,dd4hep,detector,g,mm,systems=SYSTEMS,
                             extra_points=[[x*mm for x in p[1:]] for p in points])
    if rows[-len(points):]!=[(14,raw,raw) for raw,*_ in points]:
        raise ValueError("Endcap point ID mismatch")
    result = dict(endcap=hcal,forward=fc,water=len(ref["coolant_probes"]),fibres=len(ref["cells"]),
                  probes=len(points),all_probes=len(rows))
    write(folder/"audit.json",result)
    print(result, flush=True)


if __name__=="__main__":
    stage, = sys.argv[1:]
    action = {"parent":paths,"compact":paths,"inspect":inspect,"overlaps":overlaps.check}[stage]
    scan.run("F1",action,work=(BASE if stage=="parent" else WORK).parent,systems=SYSTEMS)
