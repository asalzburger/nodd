"""Replay figures using the reduced results and the ADR-014 drawing input."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from layout import ROOT, OUT, read

INK, GREY, TEAL, RED = "#142f48","#50697c","#00736d","#b34835"
HC, EC, FC, PURPLE = "#cc6600","#cccc00","#99ccff","#764495"
plt.rcParams.update({"svg.fonttype":"none","svg.hashsalt":"compact-z","font.size":10,
                     "axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#adc0ca","axes.labelcolor":INK,"text.color":INK,
                     "xtick.color":GREY,"ytick.color":GREY,"axes.axisbelow":True})


def page(title,subtitle,h=9):
    fig = plt.figure(figsize=(14,h))
    fig.text(.055,.945,title,size=21,weight="bold")
    fig.text(.055,.905,subtitle,size=12,color=GREY)
    fig.text(.945,.95,"nODD   /   HCAL   •   PROTOTYPE",ha="right",weight="bold",color=TEAL)
    return fig


def finish(fig,name):
    fig.savefig(OUT/(name+".png"),dpi=175)
    path = OUT/(name+".svg")
    fig.savefig(path,metadata={"Date":None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    plt.close(fig)


def axes(fig,rect,title,ylabel,xlabel):
    ax = fig.add_axes(rect)
    ax.set_title(title,loc="left",pad=10,weight="bold",size=13)
    ax.grid(color="#dce6ed",lw=.65)
    ax.set(ylabel=ylabel,xlabel=xlabel)
    return ax


def layout(d):
    p = d["profile"]
    src = read(ROOT/"docs/layouts/LAYOUT-002-ADR014.json")
    fig = page("A shorter HCAL Endcap","The ECAL opening stays at 400 mm. Eight inner periods fill the front and fourteen full periods come off the rear.",10)
    whole = axes(fig,[.07,.458,.87,.393],"Detector section   /   both ends","R [mm]","z [mm]")
    front = axes(fig,[.07,.095,.395,.255],"Service turn   /   positive end","R [mm]","z [mm]")
    back = axes(fig,[.55,.095,.39,.255],"Rear takeoffs   /   positive end","R [mm]","z [mm]")
    whole.set(xlim=(-9400,9400),ylim=(0,6200))
    whole.set_aspect("equal",adjustable="box")
    front.set(xlim=(5200,6750),ylim=(2250,3900))
    back.set(xlim=(7650,9320),ylim=(0,1500))
    def label(ax,x,y,t,c=INK):
        ax.text(x,y,t,ha="center",va="center",weight="bold",color=c,fontsize=10)
    for ax in (whole,front,back):
        def band(x0,x1,lo,hi,color,alpha=1,**kwargs):
            ax.add_patch(Rectangle((min(x0,x1),lo),abs(x0-x1),hi-lo,
                                   facecolor=color,alpha=alpha,**kwargs))
        if ax is whole:
            for g in src["tracker"]:
                band(*(g[f+"_m"]*1000 for f in ("z_min","z_max","r_min","r_max")),
                     {"long":"#009999","short":"#ff9933","pixel":"#0066cc"}[g["component"].split("_")[0]],.7)
            m = src["solenoid"]
            h = 1000*m["vessel_half_length_m"]
            band(-h,h,1240,1640,"#b4bec7")
            ax.plot([-4000,4000],[27.4]*2,color="#ffbb44",lw=1.3)
        for s in ((-1,1) if ax is whole else (1,)):
            for key in ("ecal_barrel","ecal_endcap","forward_core","collar"):
                e = src["envelopes"][key]
                band(*(s*u for u in e["u_mm"]),*e["radial_mm"],EC if "ecal" in key else FC,.6 if "ecal" in key else 1)
            rows = src["barrel_r_h_mm"]
            for (r,h),top in zip(rows,[a for a,_ in rows[1:]]+[src["outer_mm"]],strict=True):
                band(0,s*h,r,top,HC,.59)
                if ax is front:
                    band(s*h,s*(h+120),r,top,PURPLE,.17)
            band(s*p["rear_mm"],s*8930,300,5710,"#f5eaeb",.85,hatch="///",edgecolor="#ce9991",lw=.5)
            band(s*p["full_front_mm"],s*p["rear_mm"],300,5710,HC,.62)
            for i,(u,r) in enumerate(zip(p["plates_u_mm"],p["apothems_mm"],strict=True)):
                band(s*u,s*(u+43),300,r,HC,1 if i<8 else .67,edgecolor="#a34b00",lw=.4)
            x,y = np.array(src["route_mm"]).T
            ax.plot(s*x,y,c=TEAL,lw=2.2 if ax is whole else 4)
            if ax is whole:
                a = np.linspace(0,np.pi/2,40)
                # The two routes use different azimuths and project onto one line at the exit.
                u = np.r_[3650,4150+150*np.sin(a),4450-150*np.cos(a),5825+400*np.sin(a),6225]
                r = np.r_[850,1000-150*np.cos(a),2889.5+150*np.sin(a),3439.5-400*np.cos(a),5950]
                ax.plot(s*u,r,c=PURPLE,lw=1.6,ls="--")
                ax.scatter(s*3650,850,s=23,c=PURPLE,marker="s")
            if ax in (whole,back):
                if ax is whole:
                    band(*(s*u for u in p["receiving_band_mm"]),5880,6020,FC)
                for j,u in enumerate(p["coolant_turns_mm"]):
                    angle = np.linspace(0,np.pi/2,30)
                    r = (294,284)[j]
                    ax.plot(s*np.r_[6650,u+18*np.sin(angle),u+18],
                            np.r_[r,r+18*(1-np.cos(angle)),5950],
                            color="#255f90",lw=1.7 if ax is back else .8)
    label(whole,0,4500,"HCAL Barrel")
    label(whole,0,2180,"ECAL Barrel")
    label(whole,0,1440,"Solenoid")
    for s in (-1,1):
        whole.text(s*7360,3050,"HCAL Endcap",rotation=90,weight="bold",ha="center",va="center")
        whole.text(s*5060,1580,"ECAL Endcap",rotation=90,weight="bold",ha="center",va="center")
    label(whole,-2740,5510,"EM services",TEAL)
    label(whole,2320,5510,"Tracker signals  – –",PURPLE)
    label(front,5460,2640,"ECAL")
    label(front,5972,2510,"+8")
    label(front,6505,3460,"HCAL")
    label(front,5460,3650,"HCAL Barrel")
    front.annotate("140 mm",xy=(5730,2640),xytext=(5660,2360),ha="center",
                   arrowprops=dict(arrowstyle="->",color=INK),weight="bold")
    front.annotate("R400 bend",xy=(6080,3130),xytext=(5840,3430),
                   arrowprops=dict(arrowstyle="->",color=TEAL),ha="center",color=TEAL)
    label(back,7970,1020,"46 full periods")
    label(back,8690,1040,"626 mm\nremoved",RED)
    label(back,7970,585,"Rear at 8304")
    back.annotate("F1 to R5950",xy=(8445,455),xytext=(8950,230),ha="center",
                  arrowprops=dict(arrowstyle="->",color=INK))
    fig.text(.07,.018,"HCAL apothems. Dashes show a separate tracker slot. Lower views use expanded axes. F1 line widths are exaggerated. Tracker and magnet shown for context.",color=GREY)
    finish(fig,"layout")


def depth(d):
    data = d["cases"]
    fig = page("How much steel remains?","Both compact options keep 46 full periods. Only the quarter-plate cuts change between them.")
    ax = axes(fig,[.075,.535,.86,.278],"Minimum steel depth on regular rays from the IP","Steel [nuclear interaction lengths]","|η|")
    low = axes(fig,[.075,.12,.395,.26],"Active sampling   /   regular mean","Scintillator path [mm]","|η|")
    edge = axes(fig,[.555,.12,.38,.26],"Exact Barrel seam   /   φ = 11.25°","Steel [interaction lengths]","|η|")
    for k,color,style,label in [("control",INK,"-","ADR-014"),("aligned",RED,"--","Compact, aligned cuts"),
                                ("stagger",TEAL,"-","Compact, staggered cuts")]:
        c = data[k]["curves"]
        eta = c["eta"]
        ax.plot(eta,c["min_lambda"],style,color=color,lw=2,label=label)
        if k!="aligned":
            low.plot(eta,c["mean_active_mm"],color=color,lw=1.6)
            edge.plot(eta,c["seam_lambda"],color=color,lw=1.8)
    for panel in (ax,edge):
        panel.axhline(8,color=GREY,ls=":",lw=1.4)
        panel.set(xlim=(0,4.25),ylim=(-.3,19))
    low.set(xlim=(0,4.25),ylim=(0,None))
    ax.legend(loc="upper right",ncol=3,frameon=False,bbox_to_anchor=(1,1.22))
    ax.text(.08,7.05,"8 λ reference",color=GREY)
    ax.text(3.98,13,"Forward\nbore",color=GREY,ha="center")
    ax.axvline(3,ls=":",color=GREY,lw=1)
    ax.text(2.94,1.1,"Screen ends at 3",ha="right",color=GREY)
    fig.text(.075,.035,"49 azimuths × two signs per |η|. The regular grid misses exact Barrel cracks. Curves show finite paths through geometry, without showers.",color=GREY)
    finish(fig,"depth")


if __name__=="__main__":
    d = read(OUT/"results.json")
    layout(d)
    depth(d)
