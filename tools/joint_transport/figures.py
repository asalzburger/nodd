"""Render selected saved-hit projections and readout coverage from reduced data."""
import json
import math
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"docs/validation/joint-transport"
INK, MUTED, RULE = "#142e45", "#455f73", "#d6e1eb"
COLOURS = ["#0066cc", "#ff9933", "#009999", "#cccc00", "#cc6600", "#99ccff"]
LABELS = ["Pixels","Short strips","Long strips","ECAL","HCAL","FCAL"]
SYSTEMS = [1,2,3,4,5,6,7,10,11,13,16,14,15]
NAMES = ["Pixel Barrel","Pixel Endcap −","Pixel Endcap +","Short strips B","Short strips E",
         "Long strips B","Long strips E","ECAL Barrel","ECAL Endcap","HCAL Barrel · 13",
         "HCAL Barrel · 16","HCAL Endcap","FCAL"]
GROUP = dict(zip(SYSTEMS,(0,0,0,1,1,2,2,3,3,4,4,4,5),strict=True))


def read(path):
    return json.loads(path.read_text())


class Figure:
    def __init__(self,title,subtitle,height):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{height}" viewBox="0 0 1800 {height}">',
                      f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>',
                      '<rect width="100%" height="100%" fill="white"/>',
                      '<g font-family="Helvetica,Arial,sans-serif">']
        self.text(60,61,title,40,700)
        self.text(1740,57,"nODD    /    GEANT4    ·    PROTOTYPE",20,700,"end","#006d66")
        self.text(60,104,subtitle,23,400,"start",MUTED)

    def text(self,x,y,text,size=19,weight=400,anchor="start",fill=INK):
        self.items.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" fill="{fill}" '
                          f'font-size="{size}" font-weight="{weight}">{escape(str(text))}</text>')

    def box(self,x,y,w,h,c,opacity=1,stroke="none"):
        self.items.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                          f'fill="{c}" fill-opacity="{opacity}" stroke="{stroke}"/>')

    def save(self,name):
        return "\n".join(self.items+["</g></svg>"])+"\n"


def events(data):
    f = Figure("Through the tracker and calorimeters",
               "Four 50 GeV primaries from the interaction point   ·   Configuration C   ·   Positive z projection   ·   Zero field",1540)
    for x,colour,name in zip((62,285,569,854,1088,1320),COLOURS,LABELS,strict=True):
        f.box(x,136,25,17,colour)
        f.text(x+37,152,name,21,700)
    d = read(ROOT/"docs/layouts/LAYOUT-002-ADR014.json")
    entry = read(ROOT/"docs/validation/hcal-entry/results.json")["screen"]["layers"]
    compact = read(ROOT/"docs/validation/compact-hcal/results.json")["profile"]
    rows = d["barrel_r_h_mm"]
    for layer in entry:
        rows[layer["layer"]][1] = layer["new_mm"]
    for j,panel in enumerate(data):
        primary = panel["primary"]
        species = {11:"Electron",13:"Muon",22:"Photon",-211:"Pion  π⁻"}[primary["pdg"]]
        x = 100+870*(j%2)
        y = 755+655*(j//2)
        scale = .088
        f.text(x,y-555,f'{species}    /    event {primary["event"]}',26,700)
        f.text(x+748,y-555,f'η = {primary["eta"]:.3f}    φ = {primary["phi_deg"]:g}°',21,400,"end",MUTED)
        f.box(x,y-528,748,528,"#f8fbfd",1,RULE)
        for tick in range(0,8500,2000):
            f.box(x+tick*scale,y-528,1,528,RULE)
            f.text(x+tick*scale,y+23,tick,16,400,"middle",MUTED)
        for tick in range(0,6100,1500):
            f.box(x,y-tick*scale,748,1,RULE)
            f.text(x-11,y-tick*scale+6,tick,16,400,"end",MUTED)
        f.text(x-11,y-548,"R [mm]",16,400,"end",MUTED)
        f.text(x+748,y+46,"z [mm]",16,400,"end",MUTED)
        def band(a,b,lo,hi,group,alpha=.18):
            f.box(x+scale*a,y-scale*hi,max(1,scale*(b-a)),max(1,scale*(hi-lo)),COLOURS[group],alpha)
        for g in d["tracker"]:
            if g["z_max_m"]>0:
                band(max(0,1000*g["z_min_m"]),1000*g["z_max_m"],1000*g["r_min_m"],
                     1000*g["r_max_m"],GROUP[g["system"]],.32)
        for key in ("ecal_barrel","ecal_endcap","forward_core","collar"):
            env = d["envelopes"][key]
            band(*env["u_mm"],*env["radial_mm"],3 if key.startswith("ecal") else 5,.23)
        for (r,h),hi in zip(rows,[r for r,h in rows[1:]]+[5720],strict=True):
            band(0,h,r,hi,4)
        band(compact["full_front_mm"],compact["rear_mm"],300,5710,4)
        for u,r in zip(compact["plates_u_mm"],compact["apothems_mm"],strict=True):
            band(u,u+43,300,r,4)
        for sid,z,r,energy in sorted(panel["bins"],key=lambda b:b[-1]):
            size = 1.7+1.65*math.log10(1+energy*40)
            f.items.append(f'<circle cx="{x+z*scale:.2f}" cy="{y-r*scale:.2f}" r="{size:.2f}" '
                           f'fill="{COLOURS[GROUP[sid]]}" stroke="{INK}" stroke-width=".65" fill-opacity=".87"/>')
        f.text(x+730,y-494,f'{panel["hits"]:,} saved hits   ·   {panel["outside"]:,} outside view',19,700,"end")
    f.text(60,1490,"Markers show positive-z hit positions in 10 × 10 mm bins. Size grows logarithmically with deposited energy in each system.",21,700)
    f.text(60,1521,"Shading shows tracker bounds and calorimeter envelopes. Services and pipe are present in transport. Deposits are uncalibrated.",20,400,"start",MUTED)
    return f.save("events")


def coverage(data):
    f = Figure("Which readouts recorded hits?",
               "Configuration C   ·   Each entry counts events with at least one hit out of 8 at that pointing   ·   Four species × two ends",1115)
    case = data["cases"]["C"]
    names = {s["id"]:s["readout"] for s in data["systems"]}
    f.text(62,190,"Readout",21,700)
    for j,(name,eta,phi) in enumerate(data["points"]):
        x = 321+89*j
        f.text(x,160,f"{eta:.3f}".rstrip("0").rstrip("."),18,700,"middle")
        f.text(x,192,f"{phi:.2f}".rstrip("0").rstrip(".")+"°",16,400,"middle",MUTED)
    f.text(253,160,"|η|",19,700,"end")
    f.text(253,192,"φ",19,700,"end")
    for i,(sid,name) in enumerate(zip(SYSTEMS,NAMES,strict=True)):
        y = 217+57*i+(18 if i>=7 else 0)
        c = COLOURS[GROUP[sid]]
        f.box(62,y+10,8,30,c)
        f.text(83,y+32,name,20,700)
        for j,n in enumerate(case["events_with_hits_by_point"][names[sid]]):
            x = 321+89*j
            f.box(x-42,y,84,50,"#f2f5f8")
            if n:
                f.box(x-42,y,84,50,c,n/8 if GROUP[sid]==0 else n/10)
            f.text(x,y+33,n,22,700,"middle","white" if GROUP[sid]==0 and n>=6 else INK)
    f.text(62,1024,"B and E indicate Barrel and Endcap. HCAL Barrel systems 13 and 16 use the same technology. The two pixel ends are separate.",21,700)
    f.text(62,1065,"Positive entries may include secondaries. Empty collections are retained. These fixed directions do not measure efficiency.",21,400,"start",MUTED)
    return f.save("coverage")


if __name__=="__main__":
    (OUT/"events.svg").write_text(events(read(OUT/"projections.json")))
    (OUT/"coverage.svg").write_text(coverage(read(OUT/"results.json")))
