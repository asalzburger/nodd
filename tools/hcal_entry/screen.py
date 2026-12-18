"""Envelope and row arithmetic for the fixed 3660 mm bend, in mm."""
import math
from entry import ROOT, SHIFT, SHORT, bound, lengths, profile, read
from routes import full_path, stations


def rows(h, phase):
    # 20 flange, 80 equipment and half of a 240 mm cassette.
    return 1+2*((h-220-abs(phase))//260)


def layers():
    before = profile("retain")[16]
    tracker = read(ROOT/"tools/tracker_panels/inputs.json")
    r0 = tracker["side_radius_mm"]-tracker["bend_mm"]
    u0 = tracker["crossing_u_mm"]+tracker["bend_mm"]
    out = []
    for i,(r,h0,h) in enumerate(zip(SHORT,before,lengths(),strict=True)):
        phase = (-60,-20,20,60)[i%4]
        # Distance to the quadrant u<=h+120, R>=r. The nearest jacket
        # lies on a bend or on its tangent when the normal is axial.
        t = math.hypot(u0-h-120,max(0,r-r0))-tracker["bend_mm"]-tracker["jacket_mm"]/2
        if h>bound(r)+SHIFT or t<tracker["allowance_mm"]:
            raise ValueError(i)
        out.append(dict(layer=i,front_mm=r,old_mm=h0,new_mm=h,phase_mm=phase,
                        old_rows=rows(h0,phase),new_rows=rows(h,phase),
                        tracker_skin_mm=t,collector_limit_mm=bound(r)+SHIFT+120))
    return out


def check():
    import numpy as np
    from routes import _service
    data = layers()
    # Sample both complete EM centrelines at <=0.1 mm. Discount half
    # the maximum spacing to bound the unsampled arc distance.
    points = []
    for source in ("barrel","endcap"):
        for p in full_path(source):
            n = math.ceil(p["length_mm"]/.1)
            points.extend(_service().point(p,i/n)[:2] for i in range(n+1))
    u,r = np.array(points).T
    for layer in data:
        d = np.hypot(np.maximum(0,u-layer["new_mm"]-120),np.maximum(0,layer["front_mm"]-r))
        layer["em_skin_lower_mm"] = float(d.min())-50-.05
        if layer["em_skin_lower_mm"]<20:
            raise ValueError(layer)
    cfg = read(ROOT/"tools/tracker_panels/inputs.json")
    # Entire radial half-plane at each tracker slot. Independent of u.
    margins = []
    for slot in cfg["slots"]:
        a = slot*math.tau/16+cfg["offset_mm"]/cfg["side_radius_mm"]
        for _,_,b,line in stations():
            delta = min(abs(math.remainder(a-b,math.tau)),math.pi/2)
            start = full_path(line["source"])[0]["start"][1]
            margins.append(start*math.sin(delta)-line["radius_mm"]-
                           cfg["jacket_mm"]/2-cfg["allowance_mm"])
    if min(margins)<0:
        raise ValueError("Tracker azimuth conflict")
    return dict(layers=data,pairs_per_end=len(margins),min_angular_residual_mm=min(margins))
