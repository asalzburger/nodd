import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from entry import ROOT, OUT, read
from routes import full_path, _service


def save(fig,name):
    fig.savefig(OUT/(name+'.png'),dpi=165)
    path=OUT/(name+'.svg')
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)


def coordinates(bend):
    # Shift just the takeoff. Rejoin the fixed exit at u5825.
    points = []
    for i,p in enumerate(full_path('barrel')):
        for t in np.linspace(0,1,101):
            u,r,_ = _service().point(p,t)
            if i<3:
                u += bend-3660
            elif i==3:
                u += (bend-3660)*(1-t)
            points.append((u,r))
    return np.asarray(points).T

ink='#15304a'; teal='#00766c'; brown='#994900'; grey='#536d80';purple='#754997'
plt.rcParams.update({'svg.hashsalt':'nodd-hcal-entry','svg.fonttype':'none','font.size':10,'text.color':ink,'axes.labelcolor':ink,'ytick.color':grey,'xtick.color':grey,'axes.edgecolor':'#afc4d0','axes.axisbelow':True})


def detail(data):
    fig=plt.figure(figsize=(12,7.5))
    fig.text(.07,.94,'Moving the ECAL Barrel service bend outward',size=20,weight='bold')
    fig.text(.07,.895,'One end shown  •  mirror at negative z  •  distances in mm  •  DD4hep prototype',size=11,color=grey)
    fig.text(.944,.94,'HCAL   /   R–Z',ha='right',color=teal,weight='bold')
    a=fig.add_axes([.08,.295,.85,.505])
    a.set(xlim=(2850,4700),ylim=(2410,3210),ylabel='R   [mm]',xlabel='|z|   [mm]')
    a.grid(color='#e0e9ef',lw=.7)
    def box(u,v,r,s,col,**kwargs):
        a.add_patch(Rectangle((u,r),v-u,s-r,facecolor=col,**kwargs))
    def txt(u,r,label,color=ink,sz=10):
        a.text(u,r,label,ha='center',va='center',weight='bold',color=color,fontsize=sz)
    box(2800,4100,2350,2641.7,'#e8e89c')
    box(4500,4900,2350,2949,'#e8e89c')
    box(2800,4900,3130,3300,'#efb778')
    txt(3160,2480,'ECAL Barrel')
    txt(4600,2685,'ECAL\nEndcap')
    txt(3700,3170,'HCAL Barrel   •   long layers')
    H=[q["new_mm"] for q in data["screen"]["layers"]]
    base=[q["old_mm"] for q in data["screen"]["layers"]]
    SHORT=[q["front_mm"] for q in data["screen"]["layers"]]
    for i,(r,h,h0) in enumerate(zip(SHORT,H,base)):
        top=SHORT[i+1] if i<10 else 3130
        box(2800,h0,r,top,'#efb778',edgecolor='white',lw=.65)
        box(h0,h,r,top,'#ce6800',edgecolor='white',lw=.65)
        box(h,h+120,r,top,'#dfd4ea',edgecolor='white',lw=.65)
    txt(3060,2940,'HCAL Barrel')
    txt(3580,2840,'+560 mm','white',11)
    for b in [3100,3660]:
        u,r=coordinates(b)
        if b==3660:
            a.plot(u,r,c=teal,lw=140*.505*7.5*72/800,alpha=.14,solid_capstyle='butt')
            a.plot(u,r,c=teal,lw=3)
            a.plot(b,2547,'o',c=teal)
        else:a.plot(u,r,c=ink,lw=1.6,ls='--')
    x=np.linspace(0,np.pi/2,50)
    a.plot(np.r_[4300,4450-150*np.cos(x),4800],np.r_[2300,2889.5+150*np.sin(x),3039.5],ls=(0,(3,2)),c=purple,lw=2.4)
    a.annotate('Bend at 3660',xy=(3660,2547),xytext=(3470,2465),color=teal,weight='bold',arrowprops=dict(arrowstyle='->',color=teal))
    a.annotate('Tracker',xy=(4300,2660),xytext=(4350,2560),color=purple,weight='bold',arrowprops=dict(arrowstyle='->',color=purple))
    a.annotate('',xy=(4500,2465),xytext=(4100,2465),arrowprops=dict(arrowstyle='<->',color=ink))
    txt(4400,2500,'400',ink,9)
    fig.text(.077,.834,'– –   Current bend at 3100',weight='bold')
    fig.text(.30,.834,'━━   Trial EM route',color=teal,weight='bold')
    fig.text(.495,.834,'■   Extra HCAL',color=brown,weight='bold')
    fig.text(.66,.834,'■   120 mm collector',color=purple,weight='bold')
    fig.text(.08,.161,'Short-layer half-lengths',weight='bold',size=12)
    fig.text(.08,.113,'3140–3540  →  3700–4100',weight='bold',size=14,color=brown)
    fig.text(.425,.161,'Additional active rows',weight='bold',size=12)
    fig.text(.425,.113,'2–3 per layer per end',weight='bold',size=14,color=teal)
    fig.text(.735,.161,'Straight lane reached at',weight='bold',size=12)
    fig.text(.735,.113,'|z| = 4399 mm',weight='bold',size=14)
    fig.text(.08,.043,'HCAL apothems. EM and tracker routes occupy different azimuths. The shifted vessel port and cooling connections need a mechanical check.',color=grey,fontsize=9.5)
    save(fig,'entry')


def overview(data):
    src=read(ROOT/"docs/layouts/LAYOUT-002-ADR014.json")
    p=read(ROOT/"docs/validation/compact-hcal/results.json")["profile"]
    fig=plt.figure(figsize=(14,6.5))
    fig.text(.065,.91,"HCAL Barrel coverage with the 3660 mm bend",weight="bold",size=20)
    fig.text(.065,.845,"Orange extensions follow the ECAL service path. The 400 mm EM opening and compact Endcaps stay fixed.",color=grey,fontsize=12)
    a=fig.add_axes([.065,.17,.89,.625])
    a.set(xlim=(-8750,8750),ylim=(0,6200),xlabel="z   [mm]",ylabel="R   [mm]")
    a.set_aspect("equal",adjustable="box")
    a.grid(color="#e0e9ef",lw=.7)
    def band(u,v,r,s,c):
        a.add_patch(Rectangle((min(u,v),r),abs(u-v),s-r,facecolor=c))
    for g in src["tracker"]:
        band(*(1000*g[f+"_m"] for f in ("z_min","z_max","r_min","r_max")),
             {"long":"#009999","short":"#ff9933","pixel":"#0066cc"}[g["component"].split("_")[0]])
    band(-3850,3850,1240,1640,"#b4bec7")
    a.plot([-4000,4000],[27.4]*2,color="#ffbb44")
    rows=src["barrel_r_h_mm"]
    for s in [-1,1]:
        for name in ("ecal_barrel","ecal_endcap","forward_core","collar"):
            e=src["envelopes"][name]
            band(*(s*u for u in e["u_mm"]),*e["radial_mm"],"#e8e89c" if name.startswith("ecal") else "#99ccff")
        for i,((r,h),top) in enumerate(zip(rows,[r for r,_ in rows[1:]]+[src["outer_mm"]],strict=True)):
            band(0,s*h,r,top,"#efb778")
            if i<11:
                band(s*h,s*data["screen"]["layers"][i]["new_mm"],r,top,"#ce6800")
        for u,r in zip(p["plates_u_mm"],p["apothems_mm"],strict=True):
            band(s*u,s*(u+43),300,r,"#efb778")
        band(s*p["full_front_mm"],s*p["rear_mm"],300,5710,"#efb778")
        u,r=coordinates(3660)
        a.plot(s*u,r,c=teal,lw=2.5)
        t=np.linspace(0,np.pi/2,48)
        u=np.r_[3650,4150+150*np.sin(t),4450-150*np.cos(t),5825+400*np.sin(t),6225]
        r=np.r_[850,1000-150*np.cos(t),2889.5+150*np.sin(t),3439.5-400*np.cos(t),5950]
        a.plot(s*u,r,c=purple,ls="--",lw=1.7)
        a.scatter(s*3650,850,marker="s",c=purple,s=18)
        for j,u in enumerate(p["coolant_turns_mm"]):
            r=(294,284)[j]
            a.plot(s*np.r_[6650,u+18*np.sin(t),u+18],np.r_[r,r+18*(1-np.cos(t)),5950],color="#255f90",lw=.85)
        for x,y,name in [(7340,3080,"HCAL Endcap"),(5070,1540,"ECAL Endcap")]:
            a.text(s*x,y,name,weight="bold",rotation=90,ha="center",va="center")
    for r,name in [(4500,"HCAL Barrel"),(2150,"ECAL Barrel"),(1400,"Solenoid")]:
        a.text(0,r,name,weight="bold",ha="center",va="center")
    fig.text(.07,.05,"━━  ECAL service",weight="bold",color=teal)
    fig.text(.23,.05,"– –  Tracker signal",weight="bold",color=purple)
    fig.text(.405,.05,"HCAL apothems. Routes occupy different azimuths. Tracker and magnet shown for context.",color=grey)
    save(fig,"layout")


def paths(data):
    fig=plt.figure(figsize=(13,7.7))
    fig.text(.075,.93,"The extra rows increase sampling near |η| = 1",size=20,weight="bold")
    fig.text(.075,.876,"Top row shows means over 49 azimuths and both signs. Lower row isolates the change at φ = 10°.",color=grey,size=11)
    for j,(key,title,units) in enumerate([("steel_lambda","Steel depth","Interaction lengths"),
                                          ("active_mm","Active scintillator","Path length [mm]")]):
        for i in (0,1):
            ax=fig.add_axes([.076+.482*j,.555-.392*i,.395,.223])
            ax.set_title(title if not i else "Gain at φ = 10°",loc="left",weight="bold",pad=10)
            ax.set(xlabel="|η|",ylabel=units)
            ax.grid(color="#e0e9ef",lw=.7)
            if not i:
                p=data["paths"]
                for k,c,style,name in [("before",grey,"--","#177"),("after",teal,"-","3660 mm")]:
                    ax.plot(p["eta"],p[key][k],style,color=c,label=name,lw=2)
            else:
                q=data["fine"]
                y=np.array(q["steel_mm" if not j else key]["delta_at_10"])/(1 if j else data["normal"]["lambda_mm"])
                ax.plot(q["eta"],y[0],color=purple,label="−z",lw=2.6)
                ax.plot(q["eta"],y[1],"--",color="#cc6600",label="+z",lw=1.7)
            ax.legend(ncol=2,frameon=False,loc="upper right",bbox_to_anchor=(1,1.27))
    fig.text(.075,.04,"The two steel curves coincide. Axial cassette phases shift the active crossings. These are finite geometric paths through the six calorimeter systems.",color=grey)
    save(fig,"paths")


if __name__=="__main__":
    data=read(OUT/"results.json")
    detail(data)
    overview(data)
    paths(data)
