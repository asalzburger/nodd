"""Rebuild the shower comparison SVGs offline from compact bin statistics."""
from html import escape
from pathlib import Path
import json
import math

OUT = Path(__file__).resolve().parents[2]/"docs/validation/joint-showers"
INK = "#122e47"
TEXT = "#476078"
MUTED = "#d6e0e8"
GREEN = "#00776e"
RED = "#a33b47"
ECAL = "#cccc00"
HCAL = "#cc6600"
FCAL = "#99ccff"
PARTICLES = [(11,"Electron"),(22,"Photon"),(-211,"Negative pion")]


class Plot:
    def __init__(self,h,title,description):
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{h}" viewBox="0 0 1800 {h}">',
                f'<title>{escape(title)}</title><desc>{escape(description)}</desc>',
                '<rect width="100%" height="100%" fill="white"/><g font-family="Helvetica,Arial,sans-serif">']
        self.text(56,63,title,42,INK,bold=True)
        self.text(1744,59,"nODD    /    GEANT4    ·    50 GeV",21,GREEN,"end",True)
        self.text(57,108,description,23)

    def text(self,x,y,s,size=20,c=TEXT,anchor="start",bold=False):
        self.s.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{c}" text-anchor="{anchor}" '
                      f'font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

    def rect(self,x,y,w,h,c):
        self.s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>')

    def line(self,x,y,u,v,c=INK,weight=2):
        self.s.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{c}" stroke-width="{weight}"/>')

    def dot(self,x,y,c):
        self.s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7.3" fill="{c}" stroke="{INK}" stroke-width="1.6"/>')

    def end(self):
        return "\n".join(self.s+["</g></svg>"])+"\n"


def load(folder=OUT):
    d={}
    for name in ("bins","paired"):
        for row in json.loads((folder/(name+".json")).read_text()):
            key=row["case"],row["point"],row["pdg"]
            d.setdefault(key,[]).append(row)
    return d


def estimate(data,case,point,pdg,field,factor=1):
    both=data[case,point,pdg]
    if len(both)!=2 or both[0]["eta"]!=-both[1]["eta"]:
        raise ValueError("Missing sign")
    a,b=[r["metrics"][field] for r in both]
    return (factor*(a[0]+b[0])/2,
            factor*math.hypot(a[1]/math.sqrt(both[0]["n"]),b[1]/math.sqrt(both[1]["n"]))/2)


def nice(high):
    scale=10**math.floor(math.log10(max(high,1e-6)))
    return scale*next(x for x in (1,1.5,2,2.5,3,4,5,6,8,10) if x*scale>=high)


def column(f,x,top,label,items,colour,decimals,*,signed=False,limit=None):
    """A shared axis within each column. The value labels are mean ± standard error."""
    w=304
    yend=top+(len(items)-1)*53
    f.text(x,top-70,label,23,INK,bold=True)
    hi=limit or nice(max(abs(m)+err for m,err in items))
    lo=-hi if signed else min(0,min(m-e for m,e in items))
    if not signed and lo<0:
        lo=-max(.05*hi,abs(lo))
    def coord(value):
        return x+(value-lo)*w/(hi-lo)
    for t in ([lo,0,hi] if signed else [0,hi/2,hi]):
        u=coord(t)
        f.line(u,top-20,u,yend+19,"#9aadb9" if t==0 else MUTED,1.6)
        f.text(u,top-32,f"{t:g}",17,TEXT,"middle")
    for j,(m,e) in enumerate(items):
        y=top+53*j
        c=colour[j] if isinstance(colour,list) else colour
        u=coord(m)
        f.line(coord(0),y,u,y,c,5)
        f.line(coord(m-e),y,coord(m+e),y)
        for a in (m-e,m+e):
            f.line(coord(a),y-6,coord(a),y+6)
        f.dot(u,y,c)
        txt=f"{m:+.{decimals}f}" if signed else f"{m:.{decimals}f}"
        f.text(x+w+23,y+7,txt+" ± "+f"{e:.{decimals}f}",18,INK)


def matrix(title,sub,rows,cols,note,detail):
    top=228
    bottom=top+(len(rows)-1)*53
    f=Plot(bottom+165,title,sub)
    for i,(group,name) in enumerate(rows):
        y=top+i*53
        if group:
            f.line(54,y-26,1740,y-26,MUTED,1)
            f.text(55,y+7,group,20,INK,bold=True)
        f.text(288,y+7,name,19,TEXT,"end")
    for j,args in enumerate(cols):
        label,vals,colour,precision,kw=args
        column(f,323+j*485,top,label,vals,colour,precision,**kw)
    f.text(55,bottom+77,note,21,INK,bold=True)
    f.text(55,bottom+119,detail,20)
    return f.end()


def forward(data):
    rows=[]
    keys=[]
    for point,eta in (("collar","3.4"),("overlap","4.0"),("core","5.0")):
        for suffix,label in [("","Seam"),("_low","Lower φ"),("_high","Higher φ"),("_bulk","Far control")]:
            rows.append(("|η| = "+eta if not suffix else "",label))
            keys.append(point+suffix)
    cols=[(label+"   /   GeV",[estimate(data,"C",k,pdg,"escape") for k in keys],
           [RED,GREEN,GREEN,GREEN]*3,2,dict(limit=50)) for pdg,label in PARTICLES]
    return matrix("How much kinetic energy leaves the world?",
                  "Integrated prototype C   ·   Neutrinos excluded   ·   Both ends, matched in local φ   ·   Mean ± one standard error",rows,cols,
                  "The seam is at local φ = 90°. The lower and higher angles are ±0.30°, ±1.50° and ±2.00° from it at increasing |η|. The far control is at 10°.",
                  "Each point combines 32 events on each end. The score is taken at the outer world boundary, beyond the calorimeters. It excludes rest energy.")


def services(data):
    rows=[]
    keys=[]
    for pdg,label in PARTICLES:
        for name,short in [("bundle","Bundle"),("utility","Utility"),("panel","Panel")]:
            rows.append((label if name=="bundle" else "",short))
            keys.append((name,pdg))
    def values(case,field):
        return [estimate(data,case,k,p,field,1000) for k,p in keys]
    cols=[("Signal material in C   /   MeV",values("C","signals"),GREEN,1,{}),
          ("LAr active, C − B   /   MeV",values("C-B","lar"),ECAL,1,dict(signed=True)),
          ("All calorimeters, C − B   /   MeV",values("C-B","calo"),GREEN,1,dict(signed=True))]
    return matrix("Energy changes along the tracker routes",
                  "Matched primaries   ·   C adds the passive signal fixture to B   ·   32 events per sign and pointing   ·   Mean ± one standard error",rows,cols,
                  "The left column counts deposits in the added material. The other columns subtract B from C event by event before averaging over the two ends.",
                  "The bundle and utility slot have the same |η|. Each has its own B control. The panel centre uses a different |η|. No calibration weights are applied.")


def barrel(data):
    rows=[]
    keys=[]
    for case,label in [("A","A  Calo"),("B","B  Tracker"),("C","C  Signals")]:
        for tag,angle in [("barrel","11.25°"),("barrel_low","11.00°"),("barrel_high","11.50°"),("barrel_bulk","5.625°")]:
            rows.append((label if tag=="barrel" else "",angle))
            keys.append((case,tag))
    def values(field,factor):
        return [estimate(data,case,key,-211,field,factor) for case,key in keys]
    cols=[("HCAL active   /   MeV",values("tile",1000),HCAL,1,{}),
          ("HCAL all material   /   GeV",values("hcal",1),HCAL,2,{}),
          ("World escape   /   GeV",values("escape",1),RED,3,{})]
    return matrix("Negative pions at the HCAL Barrel seam",
                  "|η| = 0.94   ·   Same global φ on both ends   ·   32 events per sign and pointing   ·   Mean ± one standard error",rows,cols,
                  "The seam lies at 11.25°. The adjacent probes are 0.25° away. The 5.625° control samples the sector interior.",
                  "HCAL includes both Barrel identifiers and the Endcap. The world score excludes neutrinos. The active signal is part of the total HCAL deposit.")


def collar(data):
    rows=[]
    keys=[]
    for pdg,label in PARTICLES:
        for k,angle in [("collar","90.00°"),("collar_low","89.70°"),("collar_high","90.30°"),("collar_bulk","10.00°")]:
            rows.append((label if k=="collar" else "",angle))
            keys.append((k,pdg))
    def values(field,factor):
        return [estimate(data,"C",k,p,field,factor) for k,p in keys]
    cols=[("Collar silica hits   /   MeV",values("collar_hit",1000),FCAL,2,{}),
          ("FCAL all material   /   GeV",values("fcal",1),FCAL,2,{}),
          ("HCAL all material   /   GeV",values("hcal",1),HCAL,2,{})]
    return matrix("Where showers deposit energy at the F1 collar",
                  "Integrated prototype C   ·   |η| = 3.4   ·   Local φ on each end   ·   64 events per point   ·   Mean ± one standard error",rows,cols,
                  "The 90° seam interrupts the collar. The first column keeps only the saved collar fibre deposits. The centre includes the full collar and core.",
                  "The right column includes the HCAL absorber and active material. These are raw energy deposits. The columns must not be summed.")


def render(folder=OUT):
    data=load(folder)
    return {f.__name__:f(data) for f in (forward,services,barrel,collar)}


if __name__=="__main__":
    for name,svg in render().items():
        (OUT/(name+".svg")).write_text(svg)
