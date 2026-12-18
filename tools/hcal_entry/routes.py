"""External ECAL jacket witness for the DES-046 entry study.

Only the two vessel-exterior parts are exported. Air sweeps test space
claims in an overlap fixture and do not represent service material.
"""
from collections import Counter
from functools import lru_cache
import importlib
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
WARM = {"barrel": 2641.7, "endcap": 2949.}
SHIFT, EXIT, BACK = 560., 5825., 5660.


@lru_cache(maxsize=1)
def _service():
    # Isolate the legacy flat-module imports from the calling exporter, in
    # particular tracker_panels/model.py and each local export.py.
    names = ("sector_model", "coupled_geometry", "model", "export", "materials",
             "compact_prototype", "barrel_geometry", "barrel_export", "barrel_services",
             "endcap_geometry", "endcap_export", "endcap_services", "services")
    saved = {k: sys.modules.pop(k) for k in names if k in sys.modules}
    old = sys.path[:]
    try:
        sys.path.insert(0, str(ROOT/"tools/hcal_response"))
        service = importlib.import_module("sector_model")
    finally:
        sys.path[:] = old
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(saved)
    if (service.BUS, service.BEND, service.CLEAR) != (3039.5, 400., 20.):
        raise ValueError("Service reference changed")
    return service


def full_path(source):
    """Reference centrelines in (u=abs(z), R, tangent from +u), including launch."""
    service = _service()
    if source not in WARM:
        raise ValueError("Unknown source")
    pieces = service.path(source, BACK, EXIT)
    if source == "barrel":
        # Translate the launch, both arcs and the start of the axial run.
        # The exit arc and the radial run stay at their original coordinates.
        axial = pieces[3]
        for p in pieces[:4]:
            u, r, a = p["start"]
            p["start"] = (u+SHIFT, r, a)
        axial["length_mm"] -= SHIFT
        if (axial["turn"] or axial["length_mm"] <= 0 or
                pieces[1]["start"] != (3660., 2547., 0.)):
            raise ValueError("Unexpected barrel reference path")
    return pieces


def path(source, radius_mm):
    """Trim the first arc at a full jacket radius plus clearance beyond its vessel."""
    service = _service()
    if not 0 < radius_mm <= 50:
        raise ValueError("Jacket radius outside the station contract")
    pieces = full_path(source)
    if source == "barrel":
        pieces.pop(0)  # The initial axial run lies inside the cryostat.
    arc = pieces[0]
    target = WARM[source]+service.CLEAR+radius_mm
    if not arc["start"][1] < target < service.point(arc, 1.)[1]:
        raise ValueError("Clipping radius outside the first outward arc")
    # R is monotone on this arc. Keep the exterior side of the crossing.
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo+hi)/2
        if service.point(arc, mid)[1] < target:
            lo = mid
        else:
            hi = mid
    pieces[0] = dict(start=service.point(arc, hi), turn=arc["turn"]*(1-hi),
                     length_mm=arc["length_mm"]*(1-hi))
    return pieces


def stations():
    """Azimuth is global on both ends. The two utility sectors are distinct."""
    service = _service()
    for index in range(16):
        kind = {0: "barrel", 8: "endcap"}.get(index, "ordinary")
        for j, line in enumerate(service.routes(kind)):
            yield index, j, index*math.tau/16+line["phi_rad"], line


def cross(a, b):
    return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))


def pose(piece, phi, side):
    """Local torus +X points from bend centre to start, +Y runs along the line."""
    def xyz(u, r):
        return r*math.cos(phi), r*math.sin(phi), side*u

    service = _service()
    u, r, angle = piece["start"]
    tangent = xyz(math.cos(angle), math.sin(angle))
    if piece["turn"]:
        sign = math.copysign(1., piece["turn"])
        du, dr = sign*math.sin(angle), -sign*math.cos(angle)
        centre = xyz(u-service.BEND*du, r-service.BEND*dr)
        x, y = xyz(du, dr), tangent
        return centre, (x, y, cross(x, y))
    centre = xyz(*service.point(piece, .5)[:2])
    x = (-math.sin(phi), math.cos(phi), 0.)
    return centre, (x, cross(tangent, x), tangent)


def detector():
    """Create an independent detector element for the nODDTrackerPanels factory."""
    det = ET.Element("detector", name="EntryRoutes", id="18", type="nODDTrackerPanels")
    for sector, index, phi, line in stations():
        radius = line["radius_mm"]
        pieces = path(line["source"], radius)
        for side, tag in ((-1, "N"), (1, "P")):
            for i, piece in enumerate(pieces):
                name = f"Entry_{tag}_{sector:02d}_{index:02d}_{line['source']}_{i}"
                node = ET.SubElement(det, "piece", name=name, material="Air", outer=f"{radius:.17g}*mm",
                                     start="0*rad")
                if piece["turn"]:
                    node.attrib.update(kind="torus", major=f"{_service().BEND}*mm",
                                       delta=f"{abs(piece['turn']):.17g}*rad")
                else:
                    node.attrib.update(kind="tube", inner="0*mm", length=f"{piece['length_mm']:.17g}*mm",
                                       end=f"{math.tau:.17g}*rad")
                centre, axes = pose(piece, phi, side)
                for k, v in zip("xyz", centre):
                    node.set(k, f"{v:.17g}*mm")
                for j, axis in enumerate(axes):
                    for k, v in enumerate(axis):
                        node.set(f"a{k}{j}", f"{v:.17g}")
    return det


def summary():
    """Counts cover both signs. Per-radius clipping records refer to a single line."""
    lines, shapes, cuts = Counter(), Counter(), {}
    for _, _, _, line in stations():
        source, radius = line["source"], line["radius_mm"]
        pieces = path(source, radius)
        lines[source] += 2
        for p in pieces:
            shapes["torus" if p["turn"] else "tube"] += 2
        u, r, _ = pieces[0]["start"]
        cuts[source, radius] = dict(source=source, radius_mm=radius, u_mm=u, r_mm=r,
                                    external_length_mm=sum(p["length_mm"] for p in pieces))
    return dict(lines=dict(lines), shapes=dict(shapes), pieces=sum(shapes.values()),
                clip=[cuts[k] for k in sorted(cuts)], shift_mm=SHIFT,
                barrel_join_u_mm=full_path("barrel")[3]["start"][0], exit_turn_u_mm=EXIT)
