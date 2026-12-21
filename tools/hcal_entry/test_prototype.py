"""Offline regression checks for the two composite layout drawings."""
import unittest
import xml.etree.ElementTree as ET

from prototype import capture, outputs, stations, INPUT, read


class PrototypeViews(unittest.TestCase):
    def test_snapshot(self):
        for path, expected in outputs().items():
            self.assertEqual(path.read_text(), expected)
            if path.suffix == ".svg":
                ET.fromstring(expected)
                self.assertEqual(path.with_suffix(".png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertTrue(path.with_suffix(".pdf").read_bytes().startswith(b"%PDF-"))

    def test_stack(self):
        d, _, m = capture()
        parent = read(INPUT)
        self.assertEqual(sum(g["count"] for g in d["tracker"]), 46682)
        rows = m["barrel_r_h_mm"]
        self.assertEqual(rows[11:], parent["barrel_r_h_mm"][11:])
        self.assertEqual([h-q[1] for (_, h), q in zip(rows[:11], parent["barrel_r_h_mm"])], [560]*11)
        self.assertEqual(m["full_endcap_u_mm"], [6316, 8304])
        self.assertEqual([u for u, r in m["plates_u_r_mm"]], list(range(5800, 6316, 43)))
        self.assertEqual(6316-max(h for r,h in rows), 316)

    def test_independent_lanes(self):
        d, cfg, m = capture()
        self.assertEqual(m["bend_u_mm"], 3660)
        self.assertEqual(m["panel_u_r_mm"], [3650, 850])
        self.assertEqual(set(dict(m["tracker_slot_phi_deg"])), set(range(16))-{0, 8})
        self.assertEqual(len(list(stations())), 168)
        self.assertIn([4300, 1000], d["prototype"]["tracker_mm"])
        for points in (d["route_mm"], d["prototype"]["tracker_mm"], d["prototype"]["endcap_mm"]):
            self.assertIn([5825, cfg["side_radius_mm"]], points)
            self.assertEqual(points[-1], [6225, 5950])
