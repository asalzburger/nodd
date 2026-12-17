"""Independent ROOT TGeo construction and navigation of the ECAL exit fixture."""
from array import array
import math

import ROOT as geo

from sector_model import BEND, KINDS, OUT, WORK, case, point, rounded, routes, write

MM = .1  # ROOT lengths in cm
geo.gROOT.SetBatch(True)


def managed(obj):
    """Keep registered objects alive under the ROOT manager."""
    geo.SetOwnership(obj, False)
    return obj


def cross(a, b):
    return tuple(a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3] for i in range(3))


def pose(piece, phi, side, offset):
    """Transform a local torus (+X start, +Y tangent) or tube (+Z tangent)."""
    c, s = math.cos(phi), math.sin(phi)

    def vector(u, r):
        return (r*c, r*s, side*u)

    def position(u, r):
        x, y, z = vector(u, r)
        return ((x+offset)*MM, y*MM, z*MM)

    u, r, a = piece["start"]
    tangent = vector(math.cos(a), math.sin(a))
    if piece["turn"]:
        sign = math.copysign(1., piece["turn"])
        du, dr = sign*math.sin(a), -sign*math.cos(a)
        centre = position(u-BEND*du, r-BEND*dr)
        x, y = vector(du, dr), tangent
        z = cross(x, y)
    else:
        centre = position(*point(piece, .5)[:2])
        x, z = (-s, c, 0.), tangent
        y = cross(z, x)
    rotation = geo.TGeoRotation()
    rotation.SetMatrix(array('d', (v for row in zip(x, y, z) for v in row)))
    matrix = geo.TGeoCombiTrans(*centre, rotation)
    geo.SetOwnership(rotation, False)
    geo.SetOwnership(matrix, False)
    return matrix, position


def solid(name, medium, piece, inner, outer):
    if piece["turn"]:
        shape = geo.TGeoTorus(name, BEND*MM, inner*MM, outer*MM,
                              0., abs(math.degrees(piece["turn"])))
    else:
        shape = geo.TGeoTube(name, inner*MM, outer*MM, piece["length_mm"]*MM/2)
    return managed(geo.TGeoVolume(name, managed(shape), medium))


def build():
    manager = geo.TGeoManager("Sector", "PROTOTYPE isolated annular clearance fixtures")
    def medium(name, number, density, a=0, z=0):
        return managed(geo.TGeoMedium(name, number, managed(geo.TGeoMaterial(name, a, z, density))))

    empty = medium("EnvelopeOnly", 1, 0.)
    core = medium("PrototypeNitrogenTwoPhase", 2, .02, 14.007, 7)
    mix = geo.TGeoMixture("lArCaloSteel", 3, 7.84)
    for i, (a, z, fraction) in enumerate([(55.845, 26, .7175), (51.9961, 24, .19),
                                           (58.6934, 28, .0925)]):
        mix.DefineElement(i, a, z, fraction)
    steel = managed(geo.TGeoMedium("Steel", 3, managed(mix)))
    world = manager.MakeBox("World", empty, 6000, 700, 1100)
    manager.SetTopVolume(world)
    probes, masses = [], {}
    n = 0
    for j, (pair, width) in enumerate((p, w) for p in "CDE" for w in (500, 550, 600)):
        record, paths = case(pair, width, 120)
        key, offset = f"{pair}-{width}", (j-4)*13000.
        masses[key] = [0., 0.]
        for side in (-1, 1):
            for label, low, high, front, depth in [
                    ("HCAL", 3130., 5950., 2800., record["H_mm"]+120.-2800.),
                    ("Cap", 300., 5950., record["HCAL_front_mm"], 2590.)]:
                block = manager.MakeTube(f"{label}_{j}_{side}", empty, low*MM, high*MM, depth*MM/2)
                shift = managed(geo.TGeoTranslation(offset*MM, 0, side*(front+depth/2)*MM))
                world.AddNode(block, 1, shift)
            for kind, station in zip(KINDS, (1, 0, 8)):
                for line in routes(kind):
                    phi = line["phi_rad"]+station*math.pi/8
                    nitrogen = line["name"].startswith("N2")
                    for part in paths[line["source"]]:
                        n += 1
                        matrix, position = pose(part, phi, side, offset)
                        jacket = solid(f"J{n}", empty, part, 0., line["radius_mm"])
                        world.AddNode(jacket, 1, matrix)
                        if nitrogen:
                            for i, (mat, lo, hi) in enumerate([(steel, 9., 10.), (core, 0., 9.)]):
                                child = solid(f"M{i}_{n}", mat, part, lo, hi)
                                jacket.AddNode(child, 1)
                                masses[key][i] += child.GetShape().Capacity()*mat.GetMaterial().GetDensity()/1000
                        epsilon = .01/part["length_mm"]
                        for f in (epsilon, .5, 1-epsilon):
                            xyz = position(*point(part, f)[:2])
                            probes.append((xyz, f"M1_{n}" if nitrogen else f"J{n}"))
                            if nitrogen:
                                x, y, z = xyz
                                probes.append(((x-.95*math.sin(phi), y+.95*math.cos(phi), z), f"M0_{n}"))
        for got, what in zip(masses[key], ("steel", "core")):
            if not math.isclose(got, 6*record[f"N2_station_{what}_kg"], rel_tol=1e-9):
                raise ValueError((key, what, got))
    manager.CloseGeometry()
    for xyz, expected in probes:
        node = manager.FindNode(*xyz)
        if not node or node.GetVolume().GetName() != expected:
            raise ValueError((expected, manager.GetPath(), xyz))
    WORK.mkdir(parents=True, exist_ok=True)
    manager.CheckOverlaps(.01*MM)
    overlaps = manager.GetListOfOverlaps().GetEntries()
    if overlaps:
        manager.PrintOverlaps()
        raise ValueError(f"{overlaps} flagged overlaps")
    manager.Export(str(WORK/"exit.root"))
    write(OUT/"native.json", rounded(dict(ROOT=geo.gROOT.GetVersion(), segments=n,
          successful_probes=len(probes), overlap_tolerance_mm=.01, flagged_overlaps=overlaps, six_station_steel_core_kg=masses)))


if __name__ == "__main__":
    build()
