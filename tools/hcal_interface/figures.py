"""Dimensioned R–Z profiles and angular changes from paired native scans."""
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from compare import ROOT, OUT, GRID, calculate

sys.path.append(str(ROOT/"tools/hcal_response"))
from coupled_svg import save_svg

EC, HC, FC = "#cccc00", "#cc6600", "#99ccff"
INK, BLUE, TEAL, PURPLE = "#162c42", "#375f87", "#00766e", "#70488c"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.edgecolor": "#c1ced7", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold",
                     "xtick.color": INK, "ytick.color": INK})


def save(fig, name):
    fig.savefig(OUT/(name+".png"), dpi=165, facecolor="white")
    save_svg(fig, OUT/(name+".svg"))
    plt.close(fig)


def box(ax, x, y, w, h, c, **opts):
    ax.add_patch(Rectangle((x,y),w,h,fc=c,ec=opts.pop("ec",INK),lw=.8,**opts))


def label(ax,x,y,s,c=INK,**opts):
    ax.text(x,y,s,ha="center",va="center",color=c,**opts)


def outline(ax, profile):
    p = profile["selected"]
    k, h = p["split_mm"], p["half_mm"]
    barrel = [(0,2662),(3140,2662),(3140,3130),(5740,3130),
              (5740,k),(h,k),(h,5720),(0,5720)]
    cap = [(6340,5710),(8930,5710),(8930,300),(6168,300)]
    for u, a in zip(profile["plates_u_mm"],profile["apothems_mm"],strict=True):
        cap.extend([(u,a),(u+43,a)])
    for shape in (barrel,cap):
        ax.add_patch(Polygon(shape,fc=HC,ec=INK,lw=.9))
    for args in [(0,1700,4100,941.7,EC),(4500,301,1160,2648,EC),
                 (3950,50,440,400,FC),(4850,50,1800,240,FC)]:
        box(ax,*args)


def route(ax):
    t = np.linspace(0,np.pi/2,160)
    def side(r):
        return [(5300,3439.5-r),*zip(5825+r*np.sin(t),3439.5-r*np.cos(t)),
                (5825+r,5950)]
    ax.add_patch(Polygon(side(450)+side(350)[::-1],fc="#94d9ce",ec=TEAL,lw=.9))
    for radius in (330,470):
        ax.plot(*zip(*side(radius)),ls=":",color=TEAL,lw=1.15)
    ax.plot(*zip(*side(400)),ls="--",color=TEAL,lw=1.1)


def layout(report):
    profile = report["selected"]["source"]["profile"]
    fig = plt.figure(figsize=(14,8))
    fig.text(.065,.928,"HCAL Barrel and Endcap   /   Shared service bend",fontsize=21,weight="bold")
    fig.text(.065,.878,"E/600  ·  F1     /     Combined calorimeter working baseline     /     Sector-face apothems in mm     /     Both ends mirrored",fontsize=12)
    ax = fig.add_axes([.065,.422,.385,.366])
    ax.set_title("Coupled calorimeters",loc="left",pad=12)
    outline(ax,profile)
    label(ax,2750,4430,"HCAL Barrel","white",weight="bold",fontsize=13)
    label(ax,7620,3400,"HCAL\nEndcap","white",weight="bold",fontsize=12)
    label(ax,2030,2160,"ECAL barrel",weight="bold")
    ax.annotate("F1 collar and core",xy=(4180,310),xytext=(410,660),fontsize=9,
                arrowprops=dict(arrowstyle="->",color=BLUE),color=BLUE)
    label(ax,5080,1625,"ECAL endcap",weight="bold",rotation=90)
    box(ax,5380,2760,1230,1120,"none",ec=INK,ls="--")
    ax.set(xlim=(0,9000),ylim=(0,6000),xlabel="|z|  [mm]",ylabel="R  [mm]",
           xticks=range(0,9001,1500),yticks=range(0,6001,1500))
    fig.text(.065,.287,"What changes relative to #171",fontsize=13,weight="bold")
    for j,(head,body) in enumerate([("260 mm","extra length on each end of 52 barrel layers"),
                                    ("172 mm","extra endcap depth at low radius"),
                                    ("20.3 mm","central ECAL–HCAL clearance retained")]):
        fig.text(.065,.223-.055*j,head,fontsize=12,weight="bold",color=TEAL)
        fig.text(.157,.223-.055*j,body,fontsize=10.5)
    ax = fig.add_axes([.526,.181,.448,.607])
    ax.set_aspect("equal",adjustable="box")
    ax.set_title("Interface detail   /   equal scale",loc="left",pad=12)
    outline(ax,profile)
    for u,a in zip(profile["plates_u_mm"],profile["apothems_mm"],strict=True):
        ax.plot([u+43]*2,[2760,a],lw=.8,color="#f7c88d")
    for u,y,h in [(5740,3130,344),(6000,3474,2300)]:
        box(ax,u,y,120,h,"#f3eff7",ec=PURPLE,hatch="///")
    route(ax)
    label(ax,5555,3340,"HCAL\nBarrel","white",weight="bold",fontsize=12)
    label(ax,6480,3510,"HCAL\nEndcap","white",weight="bold",fontsize=12)
    label(ax,5520,2850,"ECAL endcap",weight="bold")
    label(ax,5815,3670,"52 layers","white",weight="bold")
    label(ax,5858,3515,"R 3474","white",fontsize=9)
    label(ax,5995,3240,"400 mm\nbend",TEAL,fontsize=9,weight="bold")
    label(ax,6375,2870,"4 × 43 mm","white",weight="bold")
    ax.annotate("6168",xy=(6168,2840),xytext=(6030,2825),ha="center",
                arrowprops=dict(arrowstyle="->",color=INK))
    for u,v,y,ty in [(6000,6340,3770,3820),(5740,6340,3400,3440)]:
        ax.annotate("",xy=(u,y),xytext=(v,y),arrowprops=dict(arrowstyle="<->",color=INK,lw=1.4))
        ax.text((u+v)/2,ty,f"{v-u} mm",ha="center",va="center",weight="bold",
                bbox=dict(fc="white",ec="none",pad=1))
    ax.set(xlim=(5380,6610),ylim=(2760,3880),xticks=[5400,5600,5740,6000,6168,6340,6600],
           yticks=[2800,3000,3130,3300,3474,3600,3800],xlabel="|z|  [mm]",ylabel="R  [mm]")
    fig.text(.528,.083,"Hatched     120 mm collector         Teal     OD 100 mm jacket",fontsize=10.5,weight="bold")
    fig.text(.528,.045,"Dotted lines include 20 mm clearance. Service envelopes are overlays.",fontsize=10)
    save(fig,"layout")


def paths(arrays):
    fig = plt.figure(figsize=(14,8.2))
    fig.text(.067,.929,"Where the added depth reaches scintillator",fontsize=21,weight="bold")
    fig.text(.067,.883,"Changes from #171     /     DD4hep straight paths     /     49 regular azimuths     /     Exact seam diagnostics excluded",fontsize=11)
    eta = np.array(GRID)
    mask = (eta >= .8) & (eta <= 1.8)
    for i,(k,title,units,color) in enumerate([(1,"Depth (interaction lengths)","interaction lengths",BLUE),
                                               (7,"Scintillator path (mm)","mm of scintillator",TEAL)]):
        x = .067+.49*i
        cmap = LinearSegmentedColormap.from_list("scale",["#f4f6f8","#83cbbd",color if i==0 else "#005451"])
        values = arrays["selected"][1,mask,:,k].T
        ax = fig.add_axes([x,.565,.362,.234])
        ax.set_title(title+" added by the selected faces",loc="left",pad=10)
        im = ax.imshow(values,extent=(.79,1.81,0,360),origin="lower",aspect="auto",
                       interpolation="nearest",vmin=0,cmap=cmap)
        ax.set(ylabel="φ  [degrees]",yticks=[0,90,180,270,360],xlabel="η   /   positive end")
        fig.colorbar(im,cax=fig.add_axes([x+.371,.565,.011,.234]))
        ax = fig.add_axes([x,.163,.402,.25])
        ax.set_title("Median change   /   "+units,loc="left",pad=10)
        ax.axvspan(1.32,1.42,color="#e8edf2")
        for key,col,ls in (("selected",TEAL,"-"),("tight",PURPLE,"--")):
            v = arrays[key][...,k][:,mask,:]
            med = np.median(v,axis=(0,2))
            ax.plot(eta[mask],med,lw=2.1,ls=ls,color=col,label="Selected" if key=="selected" else "Tighter control")
        ax.set(xlim=(.79,1.81),xlabel="|η|   /   both ends")
        ax.grid(axis="y",color="#dce4ea")
        ax.legend(loc="upper right",frameon=False,fontsize=9)
    fig.text(.067,.047,"Shaded interval    1.32 ≤ |η| ≤ 1.42     /     Neither design adds scintillator on the sampled rays here. The existing sampling remains.",fontsize=11)
    save(fig,"paths")


if __name__ == "__main__":
    report, arrays = calculate()
    layout(report)
    paths(arrays)
