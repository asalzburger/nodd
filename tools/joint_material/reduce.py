"""Validate original geantino records and retain only map bins, profiles and receipts."""
from pathlib import Path
import json
import numpy as np

from campaign import BASE, HERE, N, ROOT, TARGETS, grid, sha

OUT = ROOT/"docs/validation/joint-material"
ROLES = ["world","bore","wall","sensors","passive","signals",
         "ecal_b","ecal_e","hcal_13","hcal_16","hcal_e","fcal"]
M = N*N
ETA = (np.arange(N)+.5)*10/N-5
PHI = (np.arange(N)+.5)*360/N
F = 42


def load(path):
    return json.loads(path.read_text())


def require(ok, what):
    if not ok:
        raise ValueError(what)


def stats(x):
    if not x.size:
        return dict(n=0)
    return dict(n=len(x),mean=float(x.mean()),minimum=float(x.min()),
                maximum=float(x.max()),positive=int((x>0).sum()),
                p01=float(np.quantile(x,.01)),median=float(np.median(x)),
                p95=float(np.quantile(x,.95)),p99=float(np.quantile(x,.99)))


def read_run(label, case):
    p = BASE/label/case
    run, scan = load(p/"run.json"), load(p/"scan.json")
    n=run["events"]
    require(run["case"]==case and scan["events"]==n and scan["roles"]==ROLES,"Run identity")
    require(not run["exit_code"] and not any(run["messages"].values()), "Transport diagnostic")
    require(run["minimum_free"]>=run["reserve"],"Storage reserve")
    require(run["threads"]==scan["threads"] and bool(scan.get("carrier_roots"))==run["region"],
            "Worker or region mismatch")
    for name in ["budget.bin","scan.json","directions.bin"]:
        require(sha(p/name)==run["sha256"][name],"File changed "+name)
    for name in ["Scan.cpp","CMakeLists.txt","campaign.py"]:
        require(sha(HERE/name)==run["sha256"][name],"Source changed "+name)
    expected = {s["id"]:s["count"] for s in run["systems"]}
    require(dict(scan["placements"])==expected,"Missing placement")
    require(all(0<count<=expected[k] for k,count in scan["distinct_sensitive"]),"Placement coverage")
    directions=grid(run["mode"])
    require(n==len(directions) and np.array_equal(directions,np.fromfile(p/"directions.bin",dtype="<f8").reshape(-1,3)),
            "Direction mismatch")
    a=np.memmap(p/"budget.bin",dtype="<f8",mode="r").reshape(n,F)
    require(np.isfinite(a).all() and a.min()>=0,"Invalid value")
    require(np.all(a[:,39]==1) and a[:,34].max()<1e-4 and a[:,35].min()>0,"World exits")
    require(np.all(np.isin(a[:,30],[0,10,11])) and np.all((a[:,31]>0)==(a[:,30]>0)),"First active layer")
    require(np.all(a[:,26:28]<=a[:,24:26]+1e-10),"Upstream exceeds total")
    mask=a[:,37].astype(np.uint32)
    require(np.array_equal((mask & ((1<<10)|(1<<11)))!=0,a[:,30]>0),"Sensitive mask mismatch")
    delta=np.abs(a[:,2:24].reshape(n,11,2).sum(axis=1)-a[:,24:26]).max(axis=0)
    require(max(delta)<1e-8,"Disjoint ownership failure")
    # At |eta|<=5 the Be tube is traversed radially before its +/-4 m end.
    wall=(0 if case=="A" else .8)/np.hypot(directions[:,0],directions[:,1])
    err=float(np.abs(a[:,32]-wall).max())
    require(err<1e-5,"Wrong Be wall path")
    if case!="A":
        pred=wall[:,None]/np.array(scan["wall_lengths_mm"])
        require(np.abs(a[:,4:6]-pred).max()<1e-7,"Be material closure")
    require((case=="C") or not a[:,10:12].any(),"Unexpected services")
    report=dict(run=run,scan=scan,ownership_max=delta.tolist(),max_wall_error_mm=err,
                max_path_error_mm=float(a[:,34].max()),steps=int(a[:,35].sum()),
                zero_steps=int(a[:,36].sum()),sensitive_steps=int(a[:,38].sum()),
                bytes=(p/"budget.bin").stat().st_size)
    return a,report


def values(a):
    return dict(detector=a[:,24:26],ecal=a[:,12:14]+a[:,14:16],
                hcal=a[:,16:18]+a[:,18:20]+a[:,20:22],fcal=a[:,22:24],
                tracker=a[:,2:10].reshape(-1,4,2).sum(axis=1),signals=a[:,10:12])


def peak(x):
    i,j=divmod(int(np.argmax(x)),N)
    return dict(eta=float(ETA[i]),phi_deg=float(PHI[j]),value=float(x.max()))


def paired(a,b,role,upstream):
    common=(a[:,30]>0)&(b[:,30]>0)
    total=b[:,24:26]-a[:,24:26]
    pre=b[:,26:28]-a[:,26:28]
    t=np.abs(total-role)
    u=np.abs(pre[common]-upstream[common])
    return dict(detector_residual_max=t.max(axis=0).tolist(),
                detector_above_1e_6=int((t.max(axis=1)>1e-6).sum()),
                pre_residual_max=u.max(axis=0).tolist(),
                pre_above_1e_6=int((u.max(axis=1)>1e-6).sum()),
                common=int(common.sum()),entry_changes=int((a[:,30]!=b[:,30]).sum()),
                entrance_delta_mm=float(np.abs(b[common,31]-a[common,31]).max()),
                pre_X0=stats(pre[common,0]),pre_lambda=stats(pre[common,1]))


def summaries(a):
    enter=a[:,30]>0
    info=dict(first_ecal=int(enter.sum()),first_barrel=int((a[:,30]==10).sum()),
              first_endcap=int((a[:,30]==11).sum()),missing=int((~enter).sum()),
              fcal_sensitive_only_vs_ecal=int(((~enter)&((a[:,37].astype(int)&(1<<15))!=0)).sum()),
              before_X0=stats(a[enter,26]),before_lambda=stats(a[enter,27]))
    parts={v:a[:,2*i:2*i+2] for i,v in enumerate(ROLES)}
    parts.update(values(a))
    info["material"]={k:[stats(v[:,0]),stats(v[:,1])] for k,v in parts.items()}
    return info


def coverage(a):
    # Calorimeter-only quantities stay comparable even where upstream
    # services hide thin calorimeter directions in the full detector sum.
    ids=(10,11,13,14,15,16)
    active=(a[:,37].astype(np.uint32)&sum(1<<i for i in ids))!=0
    depth=a[:,13:24:2].sum(axis=1)
    low=depth<1
    i,j=np.where(low.reshape(N,N))
    minimum=int(np.argmin(depth))
    eta=np.abs(np.repeat(ETA,N))
    bounds=(0,1.25,1.6,2.9,3.25,3.6,4.,5.)
    bands=[]
    for lo,hi in zip(bounds,bounds[1:]):
        m=(eta>=lo)&(eta<hi)
        lar=m&(a[:,30]>0)
        bands.append(dict(abs_eta=[lo,hi],n=int(m.sum()),no_sensitive=int((m&~active).sum()),
                          below_one=int((m&low).sum()),pre_X0=stats(a[lar,26]),
                          signals_X0=stats(a[m,10]),calo_lambda=stats(depth[m])))
    return dict(no_sensitive=int((~active).sum()),below_one=int(low.sum()),
                below_one_missed=int((low&~active).sum()),bands=bands,
                below_one_phi_deg=np.round(PHI[np.unique(j)],5).tolist(),
                below_one_abs_eta=([float(abs(ETA[i]).min()),float(abs(ETA[i]).max())] if i.size else []),
                minimum=dict(eta=float(ETA[minimum//N]),phi_deg=float(PHI[minimum%N]),
                             calo_lambda=float(depth[minimum])))


def binned(x,ybins=100,xbins=100,how="mean",mask=None):
    # Native order is eta then phi. Map rows run from negative to positive eta.
    def blocks(a):
        return a.reshape(ybins,N//ybins,xbins,N//xbins)
    if how=="max":
        return blocks(x).max(axis=(1,3))
    if mask is None:
        return blocks(x).mean(axis=(1,3))
    counts=blocks(mask).sum(axis=(1,3))
    return np.divide(blocks(x*mask).sum(axis=(1,3)),counts,
                     out=np.full(counts.shape,-1.),where=counts>0)


def profile(a):
    data=a.reshape(200,-1)
    return data.mean(axis=1)


def array(a):
    return np.round(a,5).tolist()


def maps(cases):
    a,b,c=cases
    valid=(c[:,30]>0)
    data=values(c)
    atlas=dict(total_X0=array(binned(c[:,24])),total_lambda=array(binned(c[:,25])),
               before_X0=array(binned(c[:,26],mask=valid)),
               entries=np.rint(binned(valid)*100).astype(int).tolist(),
               signal_max_X0=array(binned(c[:,10],how="max")))
    mean={key:[array(profile(val[:,0])),array(profile(val[:,1]))] for key,val in data.items()}
    for i,key in enumerate(ROLES):
        if key not in mean:
            mean[key]=[array(profile(c[:,2*i+k])) for k in range(2)]
    mask=c[:,37].astype(np.uint32)
    crossings={}
    for key,ids in dict(tracker=range(1,8),ecal=(10,11),hcal=(13,14,16),fcal=(15,)).items():
        hit=(mask & sum(1<<i for i in ids))!=0
        crossings[key]=np.rint(binned(hit)*100).astype(int).tolist()
    upstream={}
    for case,rows in zip("ABC",cases,strict=True):
        ok=rows[:,30]>0
        counts=ok.reshape(200,-1).sum(axis=1)
        upstream[case]=dict(count=counts.tolist(),mean_X0=array(binned(rows[:,26],200,1,mask=ok).ravel()),
                            mean_lambda=array(binned(rows[:,27],200,1,mask=ok).ravel()))
    # For service details retain 0.02 in |eta| and 1.8 degrees in phi.
    detail=[]
    for side in (-1,1):
        x=c[:,10].reshape(N,N)[(ETA*side>=1.6)&(ETA*side<2.6)][::side]
        detail.append(array(x.reshape(50,2,200,5).max(axis=(1,3))))
    return dict(atlas=atlas,crossings=crossings,mean=mean,upstream=upstream,service_max_X0=detail,
                hcal_p01_lambda=array(np.quantile(data["hcal"][:,1].reshape(200,-1),.01,axis=1)))


def targets(rows):
    base=2*len(TARGETS)
    focus=[]
    for j,(name,eta,phi) in enumerate(TARGETS):
        for end,sign in enumerate((1,-1)):
            i=2*j+end
            hits=[s[i] for s in rows]
            c=hits[2]
            focus.append(dict(name=name,eta=eta*sign,phi_deg=phi,
                              upstream_X0=[float(r[26]) if r[30] else None for r in hits],
                              signals_X0=float(c[10]),signals_before_X0=float(c[28]) if c[30] else None,
                              ecal_X0=float(c[12]+c[14]),hcal_lambda=float(c[17]+c[19]+c[21]),
                              fcal_X0=float(c[22]),total_lambda=float(c[25])))
    c=rows[2][base:]
    seam=dict(hcal_lambda=array((c[:,17]+c[:,19]+c[:,21]).reshape(4,101)[:2]),
              fcal_X0=array(c[:,22].reshape(4,101)[2:]))
    return dict(points=focus,seams=seam)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    report=dict(status="DRAFT / PROTOTYPE",cases={},controls={})
    full,aim=[],[]
    for case in "ABC":
        a,r=read_run("main",case)
        require(r["run"]["mode"]=="production" and r["run"]["threads"]>1,"Wrong grid")
        require({s[0] for s in r["scan"]["distinct_sensitive"]}=={s[0] for s in r["scan"]["placements"]},
                "An entire readout was missed")
        full.append(a[:M])
        aim.append(a[M:])
        report["cases"][case]=r
        r["regular"]=summaries(a[:M])
    for case in "AC":
        small,r=read_run("control",case)
        main_run=report["cases"][case]["run"]
        for key in ("compact","libraries","geant4","datasets"):
            require(r["run"][key]==main_run[key],"Control input mismatch")
        require(r["run"]["threads"]==1 and r["run"]["mode"]=="targets","Wrong serial control")
        main_rows=aim["ABC".index(case)]
        require(np.array_equal(main_rows,small),"Serial target replay failed")
        r["matched"]=len(small)
        report["controls"][case]=r
    require(len({v["run"]["sha256"]["directions.bin"] for v in report["cases"].values()})==1,
            "Grid seeds do not match")
    a,b,c=full
    report["pairs"]={"B-A":paired(a,b,values(b)["tracker"],b[:,40:42]),
                     "C-B":paired(b,c,c[:,10:12],c[:,28:30])}
    for key,rows in zip("ABC",full,strict=True):
        report["cases"][key]["regular"]["coverage"]=coverage(rows)
        mask=rows[:,37].astype(np.uint32)
        report["cases"][key]["regular"]["sensitive_directions"]={
            i:int(((mask & (1<<i))!=0).sum()) for i,_ in report["cases"][key]["scan"]["placements"]}
    signal=c[:,10]
    valid=(c[:,30]>0)
    report["signal_coverage"]=dict(positive=stats(signal[signal>0]),
        before=stats(c[valid & (c[:,28]>0),28]),no_ecal=int(((signal>0)&~valid).sum()),
        above_half=int((signal>.5).sum()),after=int((valid&(signal>c[:,28]+1e-9)).sum()))
    report["navigation_differences"]={}
    for key,x,y in [("B-A",a,b),("C-B",b,c)]:
        changed=x[:,37].astype(np.uint32)^y[:,37].astype(np.uint32)
        report["navigation_differences"][key]=dict(
            calo_mask=int(((changed & 0xfc00)!=0).sum()),
            thin_mask=int(((x[:,13:24:2].sum(axis=1)<1)!=(y[:,13:24:2].sum(axis=1)<1)).sum()),
            tracker_mask=int(((changed & 0xfe)!=0).sum()),
            max_calo_depth_delta=np.max(np.abs(x[:,13:24:2].sum(axis=1)-y[:,13:24:2].sum(axis=1))).item())
    for key,rows in zip("ABC",full,strict=True):
        i=np.flatnonzero(rows[:,36])
        report["cases"][key]["regular"]["zero_step_events"]=dict(
            number=len(i),max_per_event=int(rows[:,36].max()),
            first_20=[dict(event=int(j),eta=round(float(ETA[j//N]),3),
                           phi_deg=round(float(PHI[j%N]),2),steps=int(rows[j,36])) for j in i[:20]])
    report["signal_peaks"]=[peak(np.where(np.repeat(ETA*side>0,N),c[:,10],-1.)) for side in (-1,1)]
    report["sides"]={s:summaries(x)["material"]["signals"] for s,x in
                     [("negative",c[:M//2]),("positive",c[M//2:])]}
    report["grid"]={"eta":[-5,5,N],"phi_deg":[0,360,N],"regular_per_case":M,
                    "targets_per_case":len(aim[0]),"step_mm_limit":None}
    for name,data in [("results",report),("maps",maps(full)),("targets",targets(aim))]:
        (OUT/(name+".json")).write_text(json.dumps(data,indent=None if name=="maps" else 2,
                                                  separators=(",",":") if name=="maps" else None,
                                                  allow_nan=False)+"\n")
    print("Checked",3*M,"grid geantinos",report["signal_peaks"])
    print("Closure",[(k,v["detector_above_1e_6"],v["entry_changes"]) for k,v in report["pairs"].items()])


if __name__=="__main__":
    main()
