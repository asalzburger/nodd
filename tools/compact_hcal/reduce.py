"""Collect compact native receipts. Raw scans and generated XML stay local."""
import hashlib
import xml.etree.ElementTree as ET

import numpy as np

from layout import BASE, ROOT, STUDY, OUT, REVISION, ROOT_LAMBDA, profile, read, write


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def retained(folder):
    doc = ET.parse(folder/"detector.xml")
    return {v.get("id"):hashlib.sha256(ET.tostring(v)).hexdigest()
            for v in doc.findall("detectors/detector") if v.get("id") not in ("14","15")}


def reduce_grid(raw, parent):
    a = np.loadtxt(raw).reshape(2,411,55,7)
    if not np.array_equal(a[:,:,:,:3],parent[:,:,:,:3]) or not np.isfinite(a).all():
        raise ValueError(raw)
    grid = a[:,:,0,1][0]
    dep = a[:,:,:49,3]/ROOT_LAMBDA
    active = a[:,:,:49,4]
    diff = dep-parent[:,:,:49,3]/ROOT_LAMBDA
    mask = grid<=3
    sector = dep[:,mask,:]
    def location(field):
        i,j,k = np.unravel_index(field.argmin(),field.shape)
        return dict(value=float(field[i,j,k]),side=int(a[i,j,k,0]),
                    eta=float(grid[j]),phi=float(a[i,j,k,2]))
    def rounded(v):
        return v.round(5).tolist()
    special = []
    for i in range(49,55):
        data = a[:,mask,i,3]/ROOT_LAMBDA
        special.append(dict(phi=float(a[0,0,i,2]),min_lambda=float(data.min()),
                            below=int((data<8).sum()),zero=int((data==0).sum())))
    return dict(sha256=sha(raw),rows=int(a.size//7),regular_through_3=dict(
        count=sector.size,below=int((sector<8).sum()),minimum=location(sector),
        worst_delta=location(diff[:,mask,:]),min_active_mm=location(active[:,mask,:]),
        mean_active_mm=float(active[:,mask,:].mean())),
        special_through_3=special,curves=dict(eta=grid.tolist(),
        min_lambda=rounded(dep.min(axis=(0,2))),median_lambda=rounded(np.median(dep,axis=(0,2))),
        mean_active_mm=rounded(active.mean(axis=(0,2))),
        min_active_mm=rounded(active.min(axis=(0,2))),
        seam_lambda=rounded(a[:,:,50,3].min(axis=0)/ROOT_LAMBDA)))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    original = retained(BASE)
    if set(original)!={"10","11","13","16"}:
        raise ValueError(original.keys())
    parent = np.loadtxt(STUDY/"parent.dat").reshape(2,411,55,7)
    ref = read(ROOT/"docs/validation/hcal-interface/results.json")["selected"]["audit"]["14"]
    result = dict(reference=REVISION,unchanged_xml=original,profile=profile(),
                  original_kg=ref["total_kg"],cases={})
    for case,folder,name in [("control",BASE,"parent"),("aligned",STUDY/"F1","compact"),
                             ("stagger",STUDY/"stagger/F1","compact")]:
        root = STUDY if case=="control" else folder.parent
        if retained(folder)!=original or sha(folder/"materials.xml")!=sha(BASE/"materials.xml"):
            raise ValueError("Inherited geometry changed")
        data = reduce_grid(root/(name+".dat"),parent)
        data["normal"] = read(root/(name+"-normal.json"))
        data["compact_sha256"] = sha(folder/"detector.xml")
        result["cases"][case] = data
        if case=="control":
            continue
        for key in ("audit","overlaps","readback","ledger"):
            data[key] = read(folder/(key+".json"))
        if data["overlaps"]["findings"] or data["ledger"].pop("profile")!=profile():
            raise ValueError(case)
        if case=="stagger":
            cuts = read(folder/"cuts.json")
            if len(cuts)!=128:
                raise ValueError("Missing cut directions")
            data["cuts"] = dict(rays=301*len(cuts),worst=min(cuts,key=lambda r:r["min_lambda"]),
                                below=sum(r["below"] for r in cuts))
            joint = root/"joint/F1"
            data["joint"] = dict(inputs=read(joint/"manifest.json")["panel_inputs"],
                                 overlap=read(joint/"overlaps.json"))
            if data["joint"]["overlap"]["findings"]:
                raise ValueError("Joint overlap")
        print(case,data["regular_through_3"],data["special_through_3"])
    write(OUT/"results.json",result)


if __name__=="__main__":
    main()
