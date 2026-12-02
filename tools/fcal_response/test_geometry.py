"""Physical-fibre/source contracts for the isolated DES039 response export."""
import copy
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from export import (DESCRIPTOR, MATERIAL_NAMES, compact_xml, export, materials_xml,
                    record_inventory, recorded_geometry, source_modules)
from native import annulus_step_length


class FCALGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geometry = recorded_geometry()
        cls.source, _ = source_modules()

    def test_exact_source_finite_ids_and_proper_negative_frame(self):
        g = self.geometry; fibres = g["model"]["fibres"]
        self.assertEqual(len(fibres), 24324)
        self.assertEqual(len(g["cells"]), 48648)
        self.assertEqual(len({c["cell_id"] for c in g["cells"]}), 48648)
        self.assertEqual(g["front_mm"], 4850)
        for plus, minus, fibre in zip(g["cells"][:len(fibres)], g["cells"][len(fibres):], fibres):
            self.assertEqual(plus["cell_id"], self.source.fibre_id(g["model"], fibre, 1))
            self.assertEqual(minus["cell_id"], self.source.fibre_id(g["model"], fibre, -1))
            x, y, z = plus["centre_mm"]
            self.assertEqual(minus["centre_mm"], [x, -y, -z])
            self.assertEqual(plus["axis"], [0, 0, 1])
            self.assertEqual(minus["axis"], [0, 0, -1])
            self.assertEqual(plus["radius_mm"], .3)
            self.assertEqual(plus["length_mm"], 1100 if fibre["population"] else 1200)

    def test_native_record_preserves_short_tungsten_plugs_and_nested_holes(self):
        g = self.geometry; volumes = g["volumes"]
        matrices = [v for v in volumes.values() if v["role"] == "matrix_half"]
        self.assertEqual(len(matrices), 2)
        placements = [p for v in matrices for p in v["placements"]]
        matrix_z = next(p["centre_mm"][2] for p in volumes[g["body"]]["placements"]
                        if p["ref"] == matrices[0]["name"])
        self.assertEqual(len(placements), len(g["model"]["fibres"]))
        for p in placements:
            fibre = g["model"]["fibres"][p["number"]-1]
            self.assertEqual(p["ids"], {k: fibre["index"] if k == "fibre" else fibre[k]
                                         for k in ("sector", "ring", "population", "fibre")})
            hole = volumes[p["ref"]]
            self.assertEqual(hole["shape"]["rmax"], .45)
            self.assertAlmostEqual(matrix_z+p["centre_mm"][2]-hole["shape"]["length"]/2, fibre["z0_mm"])
            buffer = volumes[hole["placements"][0]["ref"]]
            silica = volumes[buffer["placements"][0]["ref"]]
            self.assertEqual((buffer["role"], silica["role"]), ("buffer", "silica_core"))
            self.assertAlmostEqual(buffer["shape"]["rmax"], .4)
            self.assertAlmostEqual(silica["shape"]["rmax"], .3)

    def test_full_passive_inventory_and_negative_volume_control(self):
        ledger = record_inventory(self.geometry)
        counts = ledger["physical_counts_per_end"]
        self.assertEqual(counts["silicon_pixel"], 1536)
        self.assertEqual(counts["sensor_cartridge"], 96)
        self.assertEqual(counts["structural_aluminium"], 10)
        self.assertEqual(counts["coolant_wall"], 2)
        self.assertEqual(counts["coolant_water"], 2)
        for key in ("tungsten", "fused_silica", "buffer_proxy", "air_insertion_gap"):
            self.assertAlmostEqual(ledger["exclusive_material_mm3_per_end"][key],
                                   self.geometry["inventory_per_end"]["volumes_mm3"][key], places=3)
        changed = copy.deepcopy(self.geometry)
        core = next(v for v in changed["volumes"].values() if v["role"] == "silica_core")
        core["shape"]["rmax"] = .5
        with self.assertRaisesRegex(ValueError, "exceeds mother"):
            record_inventory(changed)

    def test_compact_sensitive_scope_world_and_original_side_rotation(self):
        doc = compact_xml(self.geometry)
        self.assertEqual(doc.findtext("readouts/readout/id"), DESCRIPTOR)
        self.assertEqual(doc.find("readouts/readout/segmentation").get("type"), "NoSegmentation")
        self.assertIsNone(doc.find("fields"))
        det = doc.find("detectors/detector")
        self.assertEqual(det.get("id"), "10")
        self.assertEqual(det.get("world_material"), "FCALVacuum")
        self.assertEqual(len(det.findall("volume[@role='silica_core']")), 2)
        self.assertEqual({p.get("z") for p in det.findall("side")}, {"4850*mm", "-4850*mm"})
        minus = det.find("side[@side='2']")
        self.assertEqual([float(minus.get("a"+str(i)+str(i))) for i in range(3)], [1, -1, -1])

    def test_material_recipes_use_original_densities_and_atomic_fractions(self):
        doc = materials_xml(self.geometry["model"]["config"])
        self.assertGreaterEqual(len(doc.findall("element")), 92)
        self.assertEqual(doc.find("element[@name='FCALW']/atom").get("value"), "183.84")
        quartz = doc.find("material[@name='FCAL_fused_silica']")
        self.assertEqual(float(quartz.find("D").get("value")), 2.2)
        fractions = {x.get("ref"): float(x.get("n")) for x in quartz.findall("fraction")}
        self.assertAlmostEqual(fractions["FCALSi"], 28.0855/(28.0855+2*15.999))
        self.assertAlmostEqual(sum(fractions.values()), 1.)
        self.assertLess(float(doc.find("material[@name='FCALVacuum']/D").get("value")), 1e-24)

    def test_export_byte_determinism_and_hashes(self):
        with TemporaryDirectory() as directory:
            first, second = Path(directory)/"first", Path(directory)/"second"
            a = export(first); b = export(second)
            self.assertEqual(a, b)
            for name in ("detector.xml", "materials.xml", "expected.json"):
                self.assertEqual((first/name).read_bytes(), (second/name).read_bytes())
            self.assertEqual(set(a["export_sha256"]), {"detector.xml", "materials.xml"})

    def test_annulus_step_clips_vacuum_seam_diagnostic(self):
        envelope = (10, 20, 2, 4)
        self.assertAlmostEqual(annulus_step_length([3, 0, 0], [0, 0, 1], 0, 30, envelope), 10)
        self.assertEqual(annulus_step_length([1, 0, 0], [0, 0, 1], 0, 30, envelope), 0)
        self.assertEqual(annulus_step_length([5, 0, 0], [0, 0, 1], 0, 30, envelope), 0)
        self.assertAlmostEqual(annulus_step_length([-5, 0, 15], [1, 0, 0], 0, 10, envelope), 4)


if __name__ == "__main__":
    unittest.main()
