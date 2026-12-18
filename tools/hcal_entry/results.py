"""Reduce two native six-collection traces, with separate overlay evidence."""
import hashlib
import json
import xml.etree.ElementTree as ET

import numpy as np

from entry import BASE, OUT, REFERENCE, ROOT, WORK, read
from routes import summary
from screen import check


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signatures(folder):
    doc = ET.parse(folder/"detector.xml")
    tags = ["readouts"]+[f"detectors/detector[@id='{k}']" for k in (10,11,13,14,15)]
    tags.append("detectors/detector[@id='16']/template[@unit]")
    return {tag:hashlib.sha256(b"".join(ET.tostring(q) for q in doc.findall(tag))).hexdigest()
            for tag in tags}


def compare():
    files = [p.parent/"compact.dat" for p in (BASE,WORK)]
    old,new = [np.loadtxt(path).reshape(2,411,55,7) for path in files]
    control = read(ROOT/"docs/validation/compact-hcal/results.json")["cases"]["stagger"]
    if sha(files[0])!=control["sha256"] or not np.array_equal(old[:,:,:,:3],new[:,:,:,:3]):
        raise ValueError("Different control or scan grid")
    if not np.isfinite(new).all():
        raise ValueError("Invalid ray")
    eta = old[0,:,0,1]
    window = (eta>=.8)&(eta<=1.2)
    length = read(WORK.parent/"compact-normal.json")["lambda_mm"]
    result = dict(sha256=[sha(p) for p in files],rays=2*411*55,regular=2*411*49,
                  eta=eta[window].tolist(),special_phi=old[0,0,49:,2].tolist())
    for key,col,div in [("steel_lambda",3,length),("active_mm",4,1.)]:
        a,b = [q[:,:,:,col]/div for q in (old,new)]
        diff = b-a
        if np.max(abs(diff[:,~window,:]))>1e-6 or diff.min() < -1e-6:
            raise ValueError("Unexpected path outside the new bands or loss")
        regular = diff[:,:,:49]
        gains = regular>1e-6
        etas = eta[np.nonzero(gains)[1]]
        mean = regular.mean(axis=(0,2))
        def curve(v):
            return v[:,:,:49].mean(axis=(0,2))[window].round(6).tolist()
        result[key] = dict(increased=int(gains.sum()),decreased=int((regular< -1e-6).sum()),
                           range=[float(etas.min()),float(etas.max())],
                           peak_mean=float(mean.max()),peak_eta=float(eta[mean.argmax()]),
                           peak_single=float(regular.max()),before=curve(a),after=curve(b),
                           signed_gains=[int(g.sum()) for g in gains],
                           special_max_abs=np.abs(diff[:,:,49:]).max(axis=(0,1)).round(7).tolist())
    result["minimum_regular_steel_through_3"] = float(new[:,eta<=3,:49,3].min()/length)
    return result


def fine():
    files = [WORK.parent/(name+".dat") for name in ("before","after")]
    old,new = [np.loadtxt(path).reshape(2,311,8,7) for path in files]
    if not np.isfinite(new).all() or not np.array_equal(old[:,:,:,:3],new[:,:,:,:3]):
        raise ValueError("Fine grid mismatch")
    result = dict(rays=2*311*8,sha256=[sha(p) for p in files],
                  phi=old[0,0,:,2].tolist(),eta=old[0,:,0,1].tolist())
    for name,col in (("steel_mm",3),("active_mm",4)):
        d = new[:,:,:,col]-old[:,:,:,col]
        if d.min() < -1e-6 or np.max(abs(d[:,:,[2,6]]))>1e-6:
            raise ValueError("Loss or change at the exact seam")
        result[name] = dict(gains_by_angle=(d>1e-6).sum(axis=1).tolist(),
                            delta_at_10=d[:,:,0].round(6).tolist())
    return result


def main():
    from ports import report
    OUT.mkdir(exist_ok=True,parents=True)
    joint = WORK.parent/"joint/F1"
    keep = signatures(BASE)
    if signatures(WORK)!=keep or sha(BASE/"materials.xml")!=sha(WORK/"materials.xml"):
        raise ValueError("Unexpected change to unaffected geometry")
    result = dict(reference=REFERENCE,unchanged=keep,compact_sha256=sha(WORK/"detector.xml"),
                  parent_sha256=sha(BASE/"detector.xml"),screen=check(),routes=summary(),ports=report(),
                  paths=compare(),fine=fine(),normal=read(WORK.parent/"compact-normal.json"),
                  overlay=read(joint/"overlaps.json"),overlay_sha256=sha(joint/"detector.xml"),
                  tracker_inputs=read(joint/"manifest.json")["panel_inputs"])
    for name in ("audit","readback","overlaps","keys"):
        result[name] = read(WORK/(name+".json"))
    if any(result[k]["findings"] for k in ("overlaps","overlay")):
        raise ValueError("Native overlap findings")
    (OUT/"results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
