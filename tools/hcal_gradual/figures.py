"""Sector-face views and finite material path differences."""
import sys
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon,Rectangle

from profile_hcal import CASES, OUT, ROOT, LONG, SHORT, profile, route_model
from compare import calculate, GRID
sys.path.insert(0,str(ROOT/"tools/hcal_response"))
service = route_model()
from coupled_svg import save_svg

INK, HC, EC = "#182f43","#cc6600","#cccc00"
TEAL, PURPLE, BLUE = "#006d66","#724589","#365d80"
plt.rcParams.update({"text.color":INK,"font.size":10,"axes.titleweight":"bold",
                     "axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#bdccd7",
                     "axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK})


def save(fig,name):
    fig.savefig(OUT/(name+".png"),dpi=165,facecolor="white")
    save_svg(fig,OUT/(name+".svg"))
    plt.close(fig)


def edge(case):
    data = profile(case) if case else {16:[3140]*11,13:[5740]*8+[6000]*52}
    return [(h,r) for h,a,b in zip(data[16]+data[13],SHORT+LONG,SHORT[1:]+LONG+[5720],strict=True)
            for r in (a,b)]


def label(ax,x,y,s,c=INK,**kw):
    ax.text(x,y,s,ha="center",va="center",color=c,**kw)


def bend(ax,source):
    q = [service.point(piece,t) for piece in service.path(source,5660,5825)
         for t in np.linspace(0,1,200)]
    x,y,a = np.asarray(q).T
    def side(r):
        return list(zip(x-r*np.sin(a),y+r*np.cos(a)))
    ax.add_patch(Polygon(side(50)+side(-50)[::-1],fc="#96d5cd",ec=TEAL,lw=.9))
    ax.plot(x,y,ls="--",color=TEAL,lw=1.)
    for k in (-70,70):
        ax.plot(*zip(*side(k)),ls=":",color=TEAL,lw=1)


def view(ax,case,lims):
    a,b,c,d = lims
    ax.set(xlim=(a,b),ylim=(c,d),xlabel="|z|  [mm]",ylabel="Apothem  [mm]")
    ax.set_aspect("equal",adjustable="box")
    for x,y,w,h in [(0,1700,4100,941.7),(4500,301,1160,2648)]:
        ax.add_patch(Rectangle((x,y),w,h,fc=EC,ec=INK,lw=.8))
    cap = [(6168,300)]
    for i,r in enumerate((3010,3050,3100,3180)):
        cap.extend([(6168+43*i,r),(6211+43*i,r)])
    ax.add_patch(Polygon(cap+[(6340,5710),(8930,5710),(8930,300)],fc=HC,ec=INK,lw=.8))
    points=edge(case)
    ax.add_patch(Polygon([(0,2662)]+points+[(0,5720)],fc=HC,ec=INK,lw=.85))
    for (u,r),(_,hi) in zip(points[::2],points[1::2],strict=True):
        ax.add_patch(Rectangle((u,r),120,hi-r,fc="#e9deef",ec="none"))
    ax.plot(*zip(*[(u+120,r) for u,r in points]),color=PURPLE,lw=.9)
    ax.plot(*zip(*edge(None)),ls=(0,(4,3)),color=INK,lw=1.6)
    bend(ax,"barrel")


def drawing():
    fig=plt.figure(figsize=(14,10))
    fig.text(.066,.944,"HCAL Barrel   /   Following the service bends",weight="bold",fontsize=21)
    fig.text(.066,.903,"Dashed navy    ADR-013 baseline          Violet    120 mm collector          Teal    OD100 jacket with dotted 20 mm allowance",fontsize=11)
    for i,limits in enumerate(((2820,3940,2490,3240),(5370,6490,2810,3560))):
        ax=fig.add_axes([.072+i*.49,.511,.391,.337])
        view(ax,"retain",limits)
        ax.set_title(("Inner bend   /   Keep every installed row","Outer bend   /   Keep every installed row")[i],loc="left",pad=10)
        if not i:
            label(ax,3020,3045,"HCAL Barrel","white",weight="bold")
            label(ax,3010,2720,"3140","white",weight="bold")
            label(ax,3430,3103,"3540","white",weight="bold")
            label(ax,3765,2745,"400 mm\nbends",TEAL,weight="bold")
            label(ax,3650,2550,"ECAL barrel",weight="bold")
            ax.set_xticks([2900,3140,3350,3540,3800])
        else:
            label(ax,5570,3390,"HCAL Barrel","white",weight="bold")
            label(ax,5610,3170,"5740","white",weight="bold")
            label(ax,5890,3510,"6000","white",weight="bold")
            label(ax,6405,3340,"HCAL\nEndcap","white",rotation=90,weight="bold")
            label(ax,5510,2870,"ECAL endcap",weight="bold")
            label(ax,5990,3198,"400 mm\nbend",TEAL,weight="bold",fontsize=9,bbox=dict(fc="white",ec="none",pad=.5))
            ax.set_xticks([5400,5600,5740,6000,6168,6340])
    ax=fig.add_axes([.072,.108,.875,.315])
    view(ax,"gradual",(2780,6610,2480,3510))
    ax.set_title("Fully gradual alternative   /   Shorten the first long layers to keep each rise at or below 260 mm",loc="left",pad=10)
    label(ax,3110,3255,"HCAL Barrel","white",weight="bold")
    label(ax,6480,2930,"HCAL\nEndcap","white",weight="bold")
    label(ax,4950,2770,"ECAL endcap",weight="bold")
    label(ax,3620,2550,"ECAL barrel",weight="bold")
    label(ax,4830,3039.5,"Axial service run",TEAL,weight="bold",bbox=dict(fc="#96d5cd",ec="none",pad=1))
    label(ax,4300,3350,"Shorter layers","white",weight="bold")
    ax.set_xticks([3000,3540,4000,4500,5000,5500,6000,6340])
    fig.text(.072,.026,"Equal scales   /   Both ends mirrored   /   Service reservations shown in projection   /   E/600 F1 prototype",fontsize=10)
    save(fig,"layout")


def response(curves):
    fig=plt.figure(figsize=(12.8,5.6))
    fig.text(.073,.9,"Sampling changes relative to ADR-013",fontsize=20,weight="bold")
    fig.text(.073,.833,"DD4hep straight paths     /     Median paired difference at each |η|     /     49 regular azimuths and both ends",fontsize=11)
    for i,key in enumerate(("lambda","scintillator_mm")):
        ax=fig.add_axes([.073+i*.493,.205,.40,.503])
        ax.set_title(("Interaction lengths","Scintillator path  [mm]")[i],loc="left",pad=10)
        ax.axhline(0,color=INK,lw=.9)
        ax.axvspan(1.18,1.3,color="#e8eff4")
        for case,c,ls,title in zip(CASES,(TEAL,PURPLE),("-","--"),("Keep all rows","Fully gradual"),strict=True):
            ax.plot(GRID,curves[case][key],color=c,ls=ls,label=title,lw=2.3)
        ax.set(xlim=(.75,1.50),xlabel="|η|")
        ax.grid(axis="y",color="#dce4ea")
        ax.legend(loc="lower left",fontsize=9,frameon=False)
    fig.text(.073,.047,"Shading marks the transition where shortening layers removes active sampling. Exact sector seams are excluded.")
    save(fig,"paths")


if __name__=="__main__":
    _,curves=calculate()
    drawing()
    response(curves)
