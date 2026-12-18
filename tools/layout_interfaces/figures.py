"""Render the marked regions, angular separation and signed path changes."""
import json
import math
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle, Polygon

from screen import ROOT, OUT, delta, ROUTE, RADIUS, SLOT

sys.path.insert(0, str(ROOT/"tools/hcal_response"))
import sector_model as service

INK, GRAY, TEAL = "#142e45", "#466478", "#006c66"
EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
CYAN, PINK, BROWN = "#00bac7", "#c236a6", "#915a30"
mpl.rcParams.update({"font.size":10, "text.color":INK, "axes.labelcolor":INK,
                     "axes.edgecolor":"#b5c8d1", "xtick.color":GRAY, "ytick.color":GRAY,
                     "svg.fonttype":"none", "svg.hashsalt":"nodd-174"})


def save(fig, name):
    svg = OUT/(name+".svg")
    fig.savefig(svg, metadata={"Date":None})
    svg.write_text("".join(line.rstrip()+"\n" for line in svg.read_text().splitlines()))
    fig.savefig(OUT/(name+".png"), dpi=165)
    plt.close(fig)


def band(ax, a,b,r,s,color,alpha=1.,style=None):
    ax.add_patch(Rectangle((a,r), b-a, s-r, facecolor=mpl.colors.to_rgba(color,alpha),
                            edgecolor=color, linewidth=1, hatch=style))


def text(ax, x,y,t,c=INK,**kw):
    ax.text(x,y,t,ha="center",va="center",color=c,**kw)


def route():
    a = np.linspace(0,np.pi/2,100)
    b = RADIUS
    return ([(3700,850)] + list(zip(4300-b+b*np.sin(a),850+b-b*np.cos(a)))
            + list(zip(4300+b-b*np.cos(a), ROUTE-b+b*np.sin(a)))
            + list(zip(5825+400*np.sin(a),ROUTE+400-400*np.cos(a))) + [(6225,5950)])


def overview():
    d = json.loads((ROOT/"docs/layouts/LAYOUT-002-ADR014.json").read_text())
    fig = plt.figure(figsize=(15,9.2))
    fig.text(.045,.939,"Where can tracker signals leave the detector?",fontsize=22,weight="bold")
    fig.text(.045,.898,"LAYOUT-002    /    ADR-014    •    One end, mirrored in |z|    •    Proposed envelopes are unbuilt",fontsize=13,color=GRAY)
    ax = fig.add_axes([.06,.13,.546,.70])
    ax.set(xlim=(2680,7000),ylim=(0,3690),aspect="equal",xlabel="|z|  [mm]",ylabel="Radius or HCAL apothem  [mm]")
    ax.set_axisbelow(True)
    ax.grid(color="#e2e9eb",lw=.6)
    for k,t,c in [("ecal_barrel","ECAL Barrel",EC),("ecal_endcap","ECAL Endcap",EC),
                  ("forward_core","F1 core",FC),("collar","F1 collar",FC)]:
        e = d["envelopes"][k]
        band(ax,*e["u_mm"],*e["radial_mm"],c,.47 if c==EC else 1)
    for lo,hi in d["ecal_sampling"][1]["wheels_mm"]:
        band(ax,4610,5260,lo,hi,EC)
    band(ax,2680,3910,1772.8,2350,EC)
    band(ax,2680,3850,1240,1558.656,"#999999",.7)
    band(ax,4390,4440,291,447,"#367ca0",.15,"///")
    for (r,h),hi in zip(d["barrel_r_h_mm"],[r for r,h in d["barrel_r_h_mm"][1:]]+[5720]):
        band(ax,2680,h,r,hi,HC,.8)
    band(ax,6340,8930,300,5710,HC,.83)
    for u,r in d["plates_u_r_mm"]:
        band(ax,u,u+43,300,r,HC,.83)
    for a,b,r,s,c in [(2680,3500,717,781.5,"#ff9933"),(2680,3500,1144,1169,"#009999"),
                      (3150,3300,27,680,"#0066cc")]:
        band(ax,a,b,r,s,c,.66)
    for a,b,r,s,c in [(3450,4050,700,1000,BROWN),(4100,4500,1700,2641.7,CYAN),
                      (5660,6168,301,2949,PINK)]:
        band(ax,a,b,r,s,c,.11)
    band(ax,3600,3700,760,940,BROWN)
    for i in range(8):
        band(ax,5824+43*i,5867+43*i,300,2800,PINK,.035,"//")
    band(ax,4400,4500,1470.235,2949,CYAN,.10,"///")
    for source in ("barrel","endcap"):
        coords = [service.point(p,t)[:2] for p in service.path(source,5660,5825) for t in np.linspace(0,1,80)]
        ax.plot(*zip(*coords),color=TEAL,alpha=.22,lw=11)
        ax.plot(*zip(*coords),color=TEAL,lw=2.8)
    ax.plot(*zip(*route()),color="white",lw=4)
    ax.plot(*zip(*route()),color=BROWN,lw=2.5,ls="--")
    for x,y,t in [(3330,2020,"ECAL Barrel"),(4940,2040,"ECAL\nEndcap"),(6640,1740,"HCAL\nEndcap"),
                  (4870,3430,"HCAL Barrel"),(3290,1390,"Conditional 3 T"),(5410,175,"F1 core")]:
        text(ax,x,y,t,weight="bold")
    text(ax,4170,253,"F1",weight="bold")
    for x,y,k,c in [(3650,569,"1",BROWN),(4204,2220,"2",CYAN),(5738,2210,"3",PINK)]:
        text(ax,x,y,k,"white",weight="bold",bbox=dict(boxstyle="circle,pad=.3",fc=c,ec="none"))
    for x,y,t,c in [(3000,1010,"Long strips","#007577"),(3000,885,"Short strips","#a05200"),
                    (2940,375,"Pixels","#0066cc")]:
        text(ax,x,y,t,c,fontsize=9)
    text(ax,4830,2840,"Lane R3039.5",TEAL,fontsize=9,weight="bold")
    ax.annotate("To R5950", (6225,3610), (6630,3475), ha="center", fontsize=9, weight="bold",
                arrowprops=dict(arrowstyle="->",color=INK))
    for y,title,lines,c in [
        (.803,"1    Patch after the three handoffs","Trial faces at R850, |z| 3600–3700. The coloured\ntracker bands show service ends. Short links to\nthe panels still need routing.",BROWN),
        (.638,"2    Keep a radial crossing","Cross the 400 mm warm gap at |z| 4300. Cyan\nhatching tests a 100 mm outer step. F1 limits\nwhole-endcap movement at low radius.", "#007e87"),
        (.473,"3    A possible HCAL extension","Magenta hatching shows eight additional periods\nfrom |z| 5824. The 164 mm left at the ECAL rear\nis a trial reserve. The detector stays as long.", "#a02087")]:
        fig.text(.623,y,title,fontsize=14,color=c,weight="bold")
        fig.text(.623,y-.03,lines,fontsize=11.5,linespacing=1.42,va="top")
    fig.text(.623,.308,"One ordinary sector at R3039.5",weight="bold",fontsize=13)
    sub=fig.add_axes([.623,.196,.337,.088])
    width=math.pi*ROUTE/16
    sub.set(xlim=(-width,width),ylim=(-100,100),yticks=[],xticks=[-350,0,350,SLOT])
    band(sub,-350,350,-70,70,TEAL,.16)
    text(sub,0,0,"ECAL service reservation",TEAL,weight="bold")
    sub.add_patch(plt.Circle((SLOT,0),65,facecolor="#eed9c7",edgecolor=BROWN))
    sub.add_patch(plt.Circle((SLOT,0),45,facecolor=BROWN))
    fig.text(.623,.14,"Arc offset [mm]   •   Fourteen trial slots per end",color=GRAY)
    fig.text(.045,.042,"Dashed brown = tracker trial. Teal = ECAL services at other azimuths. Overlaid projections do not imply a shared conduit.",fontsize=11,color=GRAY)
    save(fig,"interfaces")


def paths():
    fig,axes = plt.subplots(1,2,figsize=(14,5.1))
    fig.subplots_adjust(left=.075,right=.97,top=.72,bottom=.23,wspace=.22)
    fig.text(.05,.90,"Equal stack thickness can still give a shorter path",fontsize=19,weight="bold")
    fig.text(.05,.826,"Change along rays from the interaction point    /    Local sampling or stack envelope, before any material weighting",fontsize=12,color=GRAY)
    eta=np.arange(4101)/1000
    for ax,cases,span,title in [(axes[0],["cyan"],(1,2.2),"ECAL  /  outer wheel 100 mm inward"),
                                 (axes[1],["extra","magenta"],(1.25,4.1),"HCAL  /  inner region 344 mm inward")]:
        ax.set_title(title,loc="left",weight="bold",pad=10)
        ax.set(xlim=span,xlabel="|η|",ylabel="Path change  [mm]")
        ax.axhline(0,lw=1,color=INK)
        for case in cases:
            v=np.array([delta(q,case) for q in eta])
            if case=="extra":
                ax.plot(eta,v,color=TEAL,lw=5,label="Add eight periods")
            else:
                ax.fill_between(eta,0,v,where=v<0,color="#f7c4cb")
                ax.fill_between(eta,0,v,where=v>0,color="#cae9ee")
                ax.plot(eta,v,color=INK,lw=1.8,ls="--" if case=="magenta" else "-",label="Move fixed depth")
        ax.legend(frameon=False,loc="lower left" if len(cases)>1 else "upper right")
    fig.text(.05,.055,"HCAL sector face shown. A negative change flags a depth risk. Neither curve measures X₀, interaction lengths or shower response.",fontsize=10.5,color=GRAY)
    save(fig,"paths")


if __name__ == "__main__":
    overview()
    paths()
