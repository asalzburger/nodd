"""Small regression and table-closure tests using only committed evidence."""
import hashlib
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "docs/validation/coupled-calorimeters"


def load(name):
    return json.loads((BASE / name).read_text())


class CoupledMaps(unittest.TestCase):
    report = load("results.json")
    layouts = report["layouts"]
    models = report["components"]

    def test_standalone_vector_figures(self):
        directory = BASE / "figures"
        readme = (BASE / "README.md").read_text()
        pngs = {p.stem for p in directory.glob("*.png")}
        self.assertEqual(len(pngs), 8)
        self.assertEqual(pngs, {p.stem for p in directory.glob("*.svg")})
        for stem in sorted(pngs):
            with self.subTest(figure=stem):
                self.assertIn(f"(figures/{stem}.svg)", readme)
                root = ET.parse(directory / (stem + ".svg")).getroot()
                self.assertIn("viewBox", root.attrib)
                self.assertFalse(root.findall(".//{*}image"))
                self.assertTrue(root.findall(".//{*}path"))
                ids = {el.get("id") for el in root.iter() if el.get("id")}
                for node in root.findall(".//{*}use"):
                    ref = node.get("{http://www.w3.org/1999/xlink}href", "")
                    self.assertTrue(ref.startswith("#") and ref[1:] in ids)
                panels = sum(key.startswith("grid-") for key in ids)
                expected = {"layouts": 0, "interfaces": 0, "profiles": 0, "forward": 10}
                self.assertEqual(panels, expected.get(stem, 15))

    def test_provenance(self):
        for name, digest in self.report["sources"].items():
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(self.models["e1000"]["compact"],
                         load("../lar-restored/native-controls.json")["material"]["compact_sha256"])
        self.assertEqual(self.models["e400"]["compact"],
                         load("../lar-gap400/material-rays.json")["combined_sha256"])
        self.assertEqual(self.models["h6260"]["compact"],
                         load("../hcal50-edge/native.json")["execution"]["compact_sha256"])
        for tag, count in [("e400", 405), ("h6260", 88)]:
            replay = self.models[tag]["reference_check"]
            self.assertEqual(replay["rays"], count)
            self.assertLess(replay["max_abs_difference"], 1.e-6)

    def test_layouts_and_tables(self):
        rows = (BASE / "README.md").read_text().splitlines()
        self.assertEqual(list(self.layouts), list("ABCDE"))
        for key, d in self.layouts.items():
            h = d["half_mm"]
            inventory = self.models[f"h{h}"]["inventory"]
            self.assertEqual(h - 20 - ((inventory["rows"]-1)*130 + 60 + 120), 80)
            med = d["phi_medians"]
            record = [d["gap_mm"], h, inventory["rows"], 2*(6260-h),
                      f'{med["1.4"]["sampling_X0"]:.2f}', f'{med["0.94"]["pair_lambda"]:.2f}',
                      f'{med["3.2"]["sampling_X0"]:.2f}']
            line, = [s for s in rows if s.startswith("| " + key + " ·")]
            self.assertTrue(line.endswith("| " + " | ".join(map(str, record)) + " |"))
            modes = d["modes"]
            for name in ["scan", "minus", "plus", "turn"]:
                self.assertEqual(modes[name]["directions"], 401*97)
            r = modes["scan"]
            self.assertEqual(r["joint_at_abs_eta_le_3"], 0)
            self.assertGreater(r["min_sampling_X0_abs_eta_le_3"], 25.)
            self.assertIn(f'| {key} | {r["first_joint_abs_eta"]:.2f} | {r["joint_count"]} | '
                          f'{r["first_both_zero_abs_eta"]:.2f} | {r["both_zero_active_count"]} | '
                          f'{modes["minus"]["joint_count"]} / {modes["plus"]["joint_count"]} | '
                          f'{modes["turn"]["joint_count"]} |', rows)
            for c in (11.25, 191.25):
                for offset in (0., .005, -.005, .04, -.04):
                    self.assertEqual(d["eta094_seam_scint_mm"][str(c+offset)], 0.)

    def test_common_geometry(self):
        for group, fields in [("BCE", ["sampling_X0", "LAr_mm"]),
                              ("AB", ["HCAL_lambda", "scint_mm"]),
                              ("CD", ["HCAL_lambda", "scint_mm"])]:
            first = self.layouts[group[0]]["phi_medians"]
            for key in group[1:]:
                for eta, values in first.items():
                    for field in fields:
                        self.assertEqual(values[field], self.layouts[key]["phi_medians"][eta][field])
        for key, steel in zip("ABCDE", [2651.572534, 2651.572534, 2412.490138, 2412.490138, 2193.963808]):
            self.assertAlmostEqual(self.layouts[key]["eta094_phi10"]["steel_mm"], steel, places=5)


if __name__ == "__main__":
    unittest.main()
