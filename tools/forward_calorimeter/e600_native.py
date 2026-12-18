"""TGeo forward packages with both signed placements and curved coolant lines."""
from array import array
import math

import e600_collar
import model
from native import Builder, MM, component_checks


def coolant(b, assembly, c, front, core=False):
    """Axial takeoff, opposing circular bends and neck up to the radial handoff."""
    R = b.R
    tube = c["thermal"]
    start = tube["pipe_radius_mm"]
    radius, target = 18., 294.
    sign = math.copysign(1., target-start)
    angle = math.acos(max(0., 1-abs(start-target)/(2*radius)))
    lead = 25-radius*math.sin(angle)
    straight = max(0., abs(start-target)-2*radius)
    # The outer line turns first. A later turn would cross the inner line.
    entry, turn_u = (8980., 9053.) if core else (front+440., 8993.)
    neck = start if core else target
    segments = [] if core else [(lead, 0), (0, sign*angle), (straight, 0), (0, -sign*angle)]
    start_u = entry if core else front+490-lead
    segments += [(turn_u-start_u, 0), (0, math.pi/2), (5950-neck-radius, 0)]
    component = "core" if core else "collar"
    probes = []
    for i, deg in enumerate(tube["pipe_phi_deg"]):
        phi = math.radians(deg)
        co, si = math.cos(phi), math.sin(phi)
        u, r, a = entry, start, 0.
        for j, (length, turn) in enumerate(segments):
            if not length and not turn:
                continue
            s = math.copysign(1., turn)
            ca, sa = math.cos(a), math.sin(a)
            tangent = (sa*co, sa*si, ca)
            if turn:
                uc, rc = u-s*radius*sa, r+s*radius*ca
                x, y, z = (-s*ca*co, -s*ca*si, s*sa), tangent, (-s*si, s*co, 0.)
                u, r = uc+s*radius*math.sin(a+turn), rc-s*radius*math.cos(a+turn)
                a += turn
            else:
                uc, rc = u+length*ca/2, r+length*sa/2
                x, y, z = (-si, co, 0.), (-ca*co, -ca*si, sa), tangent
                u, r = u+length*ca, r+length*sa
            rot = R.TGeoRotation()
            rot.SetMatrix(array("d", (v for row in zip(x, y, z) for v in row)))
            mat = R.TGeoCombiTrans(rc*co*MM, rc*si*MM, uc*MM, rot)
            b.keep.extend((rot, mat))
            for key, ri, ro in [("aluminium", 2., 3.), ("water", 0., 2.)]:
                name = f"bridge_{component}_{i}_{j}_{key}"
                shape = (R.TGeoTorus(name, radius*MM, ri*MM, ro*MM, 0., abs(math.degrees(turn)))
                         if turn else R.TGeoTube(name, ri*MM, ro*MM, length*MM/2))
                v = b.volume(name, shape, component, key, "collector", c)
                assembly.AddNode(v, 1, mat)
                if key == "water":
                    mid = a-turn/2
                    up = uc+s*radius*math.sin(mid) if turn else uc
                    rp = rc-s*radius*math.cos(mid) if turn else rc
                    probes.append((name, rp*co, rp*si, up))
        if not math.isclose(r, 5950.) or not math.isclose(u, turn_u+radius) or not math.isclose(a, math.pi/2):
            raise ValueError("Coolant endpoint mismatch")
    return probes


def forward(R, tag, front):
    g = R.TGeoManager("E600", "DES039 forward assembly")
    b = Builder(R, g)
    world = b.box("world", (13000., 13000., 20000.), "world", "air", "world")
    g.SetTopVolume(world)
    common = model.build()
    objects = [(b.component(common, "core", 8980-4850), 4850, common)]
    bridge = b.assembly("collector")
    probes = coolant(b, bridge, common["config"], 4850, core=True)
    if tag != "core":
        m = (e600_collar.narrow() if tag == "F2" else
             model.build(model.collar_config(model.load_config())))
        objects.append((b.component(m, "collar", 440), front, m))
        probes.extend(coolant(b, bridge, m["config"], front))
    for side in (-1, 1):
        b.place(world, bridge, 1 if side > 0 else 2, negative=side < 0)
    for obj, z, _ in objects:
        for side in (-1, 1):
            b.place(world, obj, 1 if side > 0 else 2, z=side*z, negative=side < 0)
    # Minimum apothems form conservative cylindrical guards. No mass credit.
    guards = [(300, 6340, 8930), (301, 4500, 5660)]
    if tag == "F3":
        guards[1:] = [(470, 4500, 4910), (301, 4910, 5660)]
    for i, (inner, lo, hi) in enumerate(guards):
        v = b.tube(f"guard{i}", inner, 700., hi-lo, "guard", "envelope_guard", "guard", None)
        for side in (-1, 1):
            b.place(world, v, 1 if side > 0 else 2, z=side*(lo+hi)/2)
    g.CloseGeometry()
    for name, x, y, u in probes:
        for side in (-1, 1):
            node = g.FindNode(x*MM, side*y*MM, side*u*MM)
            if not node or str(node.GetVolume().GetName()) != name:
                raise ValueError((name, g.GetPath()))
    for obj, _, m in objects:
        errors = component_checks(b, obj, m)["errors"]
        if errors:
            raise ValueError(errors)
    for v in g.GetListOfVolumes():
        name = str(v.GetName())
        role = b.roles.get(name)
        if name.startswith("core_" if tag == "core" else "collar_"):
            R.e600.mark(v, role in {"matrix_half", "buffer", "silica_core"}, role == "silica_core")
    g.CheckOverlaps(.001*MM)
    count = g.GetListOfOverlaps().GetEntries()
    if count:
        g.PrintOverlaps()
        raise ValueError(f"{count} native overlaps")
    return g, MM, dict(overlaps=count, tolerance_mm=.001, coolant_probes=2*len(probes),
                       ledger_checks=len(objects)), (b, objects[-1][2])
