"""Independent IP-ray stress test aimed directly at every shifted cut."""
import math

from native_check import ROOT_LAMBDA, SYSTEMS, TRACE, WORK, scan, write


def seams(folder, R, dd4hep, detector, g, mm):
    if not R.gInterpreter.Declare(TRACE):
        raise RuntimeError("Trace compilation")
    steel = g.GetMaterial("Steel235")
    out = []
    for side in (-1,1):
        for k in range(64):
            phi = (k+.5)*360/64
            samples = []
            for i in range(301):
                eta = i/100
                row = R.compactz.ray(g,mm,steel,side,eta,math.radians(phi))
                samples.append((row[0]/ROOT_LAMBDA,eta))
            low, eta = min(samples)
            out.append(dict(side=side,phi=phi,min_lambda=low,eta=eta,
                            below=sum(x<8 for x,_ in samples)))
    write(folder/"cuts.json",out)
    print(min(x["min_lambda"] for x in out),sum(x["below"] for x in out))


if __name__=="__main__":
    scan.run("F1",seams,work=WORK.parent,systems=SYSTEMS)
