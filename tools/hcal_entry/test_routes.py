"""Offline checks of the signed, trimmed ECAL sweep in the entry fixture."""
from collections import Counter
import importlib.util
import math
from pathlib import Path
import sys
import unittest

_spec = importlib.util.spec_from_file_location("entry_routes", Path(__file__).with_name("routes.py"))
routes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(routes)


def number(node, key):
    return float(node.get(key).split("*")[0])


def point_on_solid(node, t):
    """Reconstruct a centreline point from the actual XML primitive and pose."""
    if node.get("kind") == "torus":
        angle = number(node, "start")+t*number(node, "delta")
        local = [number(node, "major")*math.cos(angle), number(node, "major")*math.sin(angle), 0.]
    else:
        local = [0., 0., (t-.5)*number(node, "length")]
    return tuple(number(node, axis)+sum(v*number(node, f"a{i}{j}") for j, v in enumerate(local))
                 for i, axis in enumerate("xyz"))


class EntryRoutes(unittest.TestCase):
    def test_flat_imports_restored(self):
        previous = sys.path[:]
        modules = {name: sys.modules.get(name) for name in ("export", "model", "services")}
        routes._service.cache_clear()
        try:
            for name in modules:
                sys.modules[name] = self
            routes.detector()
            for name in modules:
                self.assertIs(sys.modules[name], self)
            self.assertEqual(sys.path, previous)
        finally:
            for name, value in modules.items():
                if value is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = value

    def test_stations(self):
        data = routes.summary()
        self.assertEqual(data["lines"], dict(barrel=168, endcap=168))
        self.assertEqual(data["shapes"], dict(torus=840, tube=672))
        self.assertEqual(data["pieces"], 1512)
        self.assertEqual(len(data["clip"]), 8)
        counts = Counter(i for i, *rest in routes.stations())
        self.assertEqual([counts[i] for i in range(16)], [14]+7*[10]+[14]+7*[10])

    def test_translation_and_fixed_exit(self):
        s = routes._service()
        barrel = routes.full_path("barrel")
        old = s.path("barrel", 5660, 5825)
        self.assertEqual(barrel[0]["start"], (3560., 2547., 0.))
        self.assertEqual(barrel[1]["start"], (3660., 2547., 0.))
        self.assertAlmostEqual(barrel[3]["start"][0], 4398.541637282557)
        self.assertAlmostEqual(barrel[3]["length_mm"], old[3]["length_mm"]-560)
        for p, q in zip(barrel[:3], old[:3]):
            for t in (0., .5, 1.):
                u, r, a = s.point(p, t)
                z, rho, b = s.point(q, t)
                self.assertAlmostEqual(u-z, 560)
                self.assertAlmostEqual(r, rho)
                self.assertAlmostEqual(a, b)
        self.assertEqual(barrel[4:], old[4:])
        self.assertEqual(routes.full_path("endcap"), s.path("endcap", 5660, 5825))

    def test_vessel_and_joint_clearance(self):
        s = routes._service()
        for row in routes.summary()["clip"]:
            source, radius = row["source"], row["radius_mm"]
            parts = routes.path(source, radius)
            self.assertAlmostEqual(row["r_mm"]-routes.WARM[source]-radius, 20.)
            for p, q in zip(parts, parts[1:]):
                self.assertLess(math.dist(s.point(p, 1.), q["start"]), 1e-9)
            self.assertLess(math.dist(s.point(parts[-1], 1.), (6225, 5950, math.pi/2)), 1e-9)
            # A ball of the jacket radius around each centreline point bounds
            # the entire local disk. Test both vessels, including their corners.
            for p in parts:
                n = math.ceil(p["length_mm"]/.5)
                for j in range(n+1):
                    u, r, _ = s.point(p, j/n)
                    for a, b, edge in ((0, 4100, 2641.7), (4500, 5660, 2949.)):
                        distance = math.hypot(max(a-u, u-b, 0), max(0, r-edge))
                        self.assertGreaterEqual(distance-radius, 20.-1e-8)
        for source, radius in (("barrel", 0), ("endcap", 51), ("bad", 20)):
            with self.assertRaises(ValueError):
                routes.path(source, radius)

    def test_signed_xml(self):
        s = routes._service()
        det = routes.detector()
        self.assertEqual(det.attrib, dict(name="EntryRoutes", id="18", type="nODDTrackerPanels"))
        self.assertEqual(len(det), 1512)
        self.assertEqual(len({p.get("name") for p in det}), len(det))
        nodes = iter(det)
        for _, _, phi, line in routes.stations():
            for side in (-1, 1):
                for part in routes.path(line["source"], line["radius_mm"]):
                    node = next(nodes)
                    self.assertEqual(node.get("material"), "Air")
                    self.assertAlmostEqual(number(node, "outer"), line["radius_mm"])
                    cols = [[number(node, f"a{i}{j}") for i in range(3)] for j in range(3)]
                    self.assertLess(math.dist(routes.cross(*cols[:2]), cols[2]), 1e-10)
                    for axis in cols:
                        self.assertAlmostEqual(math.hypot(*axis), 1.)
                    for t in (0., .25, .5, .75, 1.):
                        u, r, _ = s.point(part, t)
                        target = r*math.cos(phi), r*math.sin(phi), u*side
                        self.assertLess(math.dist(point_on_solid(node, t), target), 1e-8)
        self.assertIsNone(next(nodes, None))


if __name__ == "__main__":
    unittest.main()
