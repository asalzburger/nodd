"""Offline vector replay from binned Geant4 material data. No simulation required."""
from collections import defaultdict
from html import escape
import json
import math
from pathlib import Path

OUT=Path(__file__).resolve().parents[2]/"docs/validation/joint-material"
INK="#122e47"
TEXT="#486078"
GREEN="#00776e"
ORANGE="#cc6600"
BLUE="#0066cc"
ECAL="#cccc00"
FCAL="#99ccff"
HCAL_TAIL="#e79d54"
LIGHT="#e0e7ec"
MISSING="#d5dae1"


class Plot:
    def __init__(self,height,title,subtitle):
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{height}" viewBox="0 0 1800 {height}">',
                f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>',
                '<rect width="100%" height="100%" fill="white"/><g font-family="Helvetica,Arial,sans-serif">']
        self.text(58,61,title,40,bold=True)
        self.text(1740,56,"nODD    /    GEANT4    ·    PROTOTYPE",20,GREEN,"end",True)
        self.text(59,106,subtitle,23,TEXT)

    def text(self,x,y,s,size=18,c=INK,anchor="start",bold=False):
        self.s.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{c}" text-anchor="{anchor}" '
                      f'font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

    def rect(self,x,y,w,h,c):
        self.s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>')

    def end(self):
        return "\n".join(self.s+["</g></svg>"])+"\n"


def colour(n):
    # Perceptually ordered, from dark violet to yellow. Grey denotes a missing denominator.
    if n<0:
        return MISSING
    stops=((45,15,79),(65,61,133),(42,117,142),(32,170,136),(129,211,76),(251,231,70))
    a=min(4,n//10)
    return "#"+"".join(f"{round(l+(r-l)*(n/10-a)):02x}" for l,r in zip(stops[a],stops[a+1]))


def image(f,x,y,w,h,data,limit,power=1):
    nr,nc=len(data),len(data[0])
    paths=defaultdict(list)
    for j,row in enumerate(reversed(data)):
        k=0
        while k<nc:
            def index(v):
                return -1 if v<0 else round(50*min(1,v/limit)**power)
            q=index(row[k])
            stop=k+1
            while stop<nc and index(row[stop])==q:
                stop+=1
            paths[q].append(f"M{k} {j}H{stop}v1H{k}Z")
            k=stop
    f.s.append(f'<g transform="translate({x} {y}) scale({w/nc} {h/nr})" shape-rendering="crispEdges">')
    for q,cmd in sorted(paths.items()):
        f.s.append(f'<path fill="{colour(q)}" d="{"".join(cmd)}"/>')
    f.s.append("</g>")


def bar(f,x,y,w,limit,power=1):
    for n in range(51):
        f.rect(x+n*w/51,y,w/51+.5,15,colour(n))
    for n in range(5):
        value=limit*(n/4)**(1/power)
        f.text(x+w*n/4,y+39,f"{value:.3g}",17,TEXT,"middle")


def crossings(data):
    f=Plot(1135,"Which sensitive volumes do the rays reach?",
           "Integrated prototype C   ·   Fraction of 100 rays per bin crossing at least one sensitive placement in each subsystem")
    for i,(key,title) in enumerate([("tracker","Tracker"),("ecal","ECAL"),("hcal","HCAL"),("fcal","FCAL")]):
        x,y=118+866*(i%2),191+418*(i//2)
        w,h=732,319
        f.text(x,y-26,title,25,bold=True)
        f.text(x-38,y-22,"φ",18,TEXT,"end",True)
        image(f,x,y,w,h,list(zip(*data["crossings"][key])),100)
        for a in range(0,361,90):
            f.text(x-13,y+h-a*h/360+6,str(a)+"°",18,TEXT,"end")
        for e in range(-5,6):
            f.text(x+(e+5)*w/10,y+h+24,e,18,TEXT,"middle")
        f.text(x+w+16,y+h+24,"η",19,INK,"start",True)
    bar(f,390,986,1020,100)
    f.text(1440,998,"%",20,TEXT)
    f.text(58,1085,"A crossing requires positive path length. Multiple layers count once per ray. These fractions describe geometry only.",21,INK,bold=True)
    return f.end()


def atlas(data):
    f=Plot(1190,"Material seen from the interaction point",
           "Integrated prototype C   ·   1,000,000 neutral geantinos   ·   100 directions per bin   ·   Both ends at fixed global φ")
    for i,(key,title,unit,power) in enumerate([
            ("total_X0","Mean detector depth","X₀",1),
            ("total_lambda","Mean detector depth","λᵢ",1),
            ("before_X0","Before first sensitive LAr crossing","X₀",.5),
            ("signal_max_X0","Largest tracker signal contribution","X₀",.5)]):
        d=data["atlas"][key]
        x,y=118+866*(i%2),198+488*(i//2)
        w,h=732,322
        high=max(max(r) for r in d)
        limit=math.ceil(high*10)/10 if high<10 else math.ceil(high/5)*5
        f.text(x,y-32,title+"    /    "+unit,25,bold=True)
        f.text(x-38,y-22,"φ",18,TEXT,"end",True)
        image(f,x,y,w,h,list(zip(*d)),limit,power)
        for a in range(0,361,90):
            f.text(x-13,y+h-a*h/360+6,str(a)+"°",18,TEXT,"end")
        for e in range(-5,6):
            f.text(x+(e+5)*w/10,y+h+24,e,18,TEXT,"middle")
        f.text(x+w+16,y+h+24,"η",19,INK,"start",True)
        bar(f,x+80,y+h+44,w-160,limit,power)
    f.text(60,1127,"Grey marks bins without a sensitive LAr crossing. The lower left averages crossing rays only. Both lower scales use square-root spacing.",20,INK,bold=True)
    f.text(60,1164,"World material is excluded. Internal air is included. The signal map shows peak material across each angular bin, including material after the ECAL.",20,TEXT)
    return f.end()


def service(data):
    f=Plot(1040,"Where tracker signals add material",
           "Configuration C   ·   Passive panels and routes only   ·   Maximum X₀ in each 0.02 × 1.8° bin   ·   10 rays per bin")
    d=data["service_max_X0"]
    limit=math.ceil(max(max(r) for s in d for r in s)*10)/10
    for i,side in enumerate(d):
        x,y,w,h=144,184+350*i,1570,258
        f.text(x,y-24,("Negative z","Positive z")[i],24,bold=True)
        f.text(x-17,y-16,"|η|",19,TEXT,"end",True)
        image(f,x,y,w,h,side,limit,.5)
        for j in range(6):
            f.text(x-16,y+h-j*h/5+6,f"{1.6+j*.2:.1f}",18,TEXT,"end")
        for a in range(0,361,30):
            f.text(x+w*a/360,y+h+25,str(a)+"°",18,TEXT,"middle")
        f.text(x+w+30,y+h+24,"φ",19,TEXT)
    bar(f,375,858,1050,limit,.5)
    f.text(60,950,"The two ends use the same global azimuth. The plotted range covers 1.6 ≤ |η| < 2.6. The colour scale uses square-root spacing.",21,INK,bold=True)
    f.text(60,991,"These are sampled path integrals through system 17. The effective signal model omits unresolved connections and the external ECAL service payload.",20,TEXT)
    return f.end()


def graph(f,x,y,title,series,xlo,xhi,ticks,label,positive=True):
    w,h=725,315
    ymax=max(v for _,_,a in series for v in a if v is not None)
    power=10**math.floor(math.log10(max(1e-9,ymax/4)))
    ymax=4*power*math.ceil(ymax/(4*power))
    f.text(x,y-65,title,25,bold=True)
    dx=x
    for name,c,_ in series:
        if name in ("HCAL 1st percentile","B tracker"):
            f.rect(dx,y-41,10,5,c)
            f.rect(dx+14,y-41,9,5,c)
        else:
            f.rect(dx,y-41,23,5,c)
        f.text(dx+31,y-32,name,18,TEXT,bold=True)
        dx+=57+10.8*len(name)
    for j in range(5):
        f.rect(x,y+h-h*j/4,w,1,LIGHT)
        f.text(x-13,y+h-h*j/4+6,f"{j*ymax/4:.4g}",18,TEXT,"end")
    for v in ticks:
        u=x+w*(v-xlo)/(xhi-xlo)
        f.rect(u,y,1,h,LIGHT if v!=0 else "#8295a5")
        f.text(u,y+h+26,f"{v:g}",18,TEXT,"middle")
    f.text(x+w,y+h+53,label,18,TEXT,"end",True)
    for name,c,a in series:
        path=[]
        move=True
        for j,z in enumerate(a):
            if z is None or z<0:
                move=True
                continue
            u=x+w*((j+.5)/len(a) if positive else j/(len(a)-1))
            path.append(f'{"M" if move else "L"}{u:.2f} {y+h-h*z/ymax:.2f}')
            move=False
        dash=' stroke-dasharray="8 6"' if name in ("HCAL 1st percentile","B tracker") else ""
        f.s.append(f'<path d="{" ".join(path)}" fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"{dash}/>')


def profiles(data):
    f=Plot(1200,"Material and depth by signed pseudorapidity",
           "Integrated prototype C unless specified   ·   5,000 grid directions in each Δη = 0.05 interval   ·   Global φ averaged uniformly")
    m,u=data["mean"],data["upstream"]
    ticks=range(-5,6)
    series=[
        ("Pipe, tracker and signals along the full path    /    X₀", [("Pipe + tracker",BLUE,m["tracker"][0]),("Signal fixture",GREEN,m["signals"][0])]),
        ("Before sensitive LAr    /    X₀",[(name,c,u[k]["mean_X0"]) for k,name,c in
           [("C","C integrated",GREEN),("B","B tracker",BLUE),("A","A calo",ORANGE)]]),
        ("Electromagnetic and forward depth    /    X₀",[("ECAL",ECAL,m["ecal"][0]),("FCAL",FCAL,m["fcal"][0])]),
        ("Nuclear interaction depth    /    λᵢ",[("Detector",INK,m["detector"][1]),("HCAL",ORANGE,m["hcal"][1]),
                                                  ("HCAL 1st percentile",HCAL_TAIL,data["hcal_p01_lambda"])])]
    for i,(title,lines) in enumerate(series):
        graph(f,116+862*(i%2),222+479*(i//2),title,lines,-5,5,ticks,"signed η")
    f.text(58,1125,"The upper right panel includes only rays entering sensitive LAr. The left panel includes all signal material along each ray, even beyond that entrance.",20,INK,bold=True)
    f.text(58,1163,"Lines show arithmetic means unless labelled. The lower tail is taken over directions. A separate fine scan resolves seams narrower than a grid interval.",20,TEXT)
    return f.end()


def seams(targets):
    f=Plot(735,"Two seams at finer angular spacing",
           "Integrated prototype C   ·   101 pointings per end and seam   ·   0.01° spacing   ·   Separate from the million-ray grid")
    for i,(key,title,axis) in enumerate([
        ("hcal_lambda","HCAL at |η| = 0.94    /    λᵢ","φ − 11.25°  [degrees]"),
        ("fcal_X0","FCAL at |η| = 3.40    /    X₀","φ − 90°  [degrees]")]):
        a,b=targets["seams"][key]
        graph(f,115+862*i,224,title,[("Positive z",BLUE,a),("Negative z",ORANGE,b)],
              -.5,.5,[-.5,-.25,0,.25,.5],axis,False)
    f.text(60,642,"Both ends use the same global φ. Where the two curves coincide, the orange curve covers the blue one.",21,INK,bold=True)
    f.text(60,682,"Each point is one straight geantino. The thin directions characterize geometry. A shower samples neighbouring material as well.",20,TEXT)
    return f.end()


def render(folder=OUT):
    data=json.loads((folder/"maps.json").read_text())
    target=json.loads((folder/"targets.json").read_text())
    return dict(atlas=atlas(data),crossings=crossings(data),services=service(data),profiles=profiles(data),seams=seams(target))


if __name__=="__main__":
    for name,svg in render().items():
        (OUT/(name+".svg")).write_text(svg)
