"""Offline tests for joint detector system and material ownership."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from geometry import ACTIVE, add_tracker_materials, split_collection, systems, write_xml


class GeometryTest(unittest.TestCase):
    def test_atomic_write(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "detector.xml"
            path.write_text("original")
            with self.assertRaises(TypeError):
                write_xml(path, ET.Element("bad", attr=object()))
            self.assertEqual(path.read_text(), "original")
            self.assertEqual(list(path.parent.iterdir()), [path])
            root = ET.Element("lccdd")
            write_xml(path, root)
            self.assertEqual(path.read_bytes(), ET.tostring(root, encoding="utf-8", xml_declaration=True))

    def test_pixel_clone_keeps_identical_encoding_and_segmentation(self):
        doc = ET.fromstring("""
            <lccdd><readouts>
              <readout name="PixelEndcapHits">
                <segmentation type="CartesianGridXY" grid_size_x="0.05*mm"/>
                <id>system:5,layer:4</id>
              </readout>
            </readouts><detectors>
              <detector id="2" name="PixelEndcapN" readout="PixelEndcapHits"/>
              <detector id="3" name="PixelEndcapP" readout="PixelEndcapHits"/>
            </detectors></lccdd>""")
        split_collection(doc)
        original, clone = doc.find("readouts")
        self.assertEqual([d.get("readout") for d in doc.find("detectors")],
                         ["PixelEndcapHits", "PixelEndcap3Hits"])
        self.assertEqual(clone.get("name"), "PixelEndcap3Hits")
        clone.set("name", original.get("name"))
        self.assertEqual(ET.tostring(original), ET.tostring(clone))

    def test_systems(self):
        doc = ET.fromstring("<lccdd><readouts/><detectors/></lccdd>")
        for i in ACTIVE:
            name = f"Collection{i}"
            ET.SubElement(doc.find("readouts"), "readout", name=name)
            ET.SubElement(doc.find("detectors"), "detector", id=str(i), readout=name)
        def add(i):
            ET.SubElement(doc.find("detectors"), "detector", id=str(i))

        add(0)
        self.assertEqual(len(systems(doc, False)), 13)
        add(17)
        self.assertEqual(len(systems(doc, True)), 13)
        with self.assertRaisesRegex(ValueError, "system"):
            systems(doc, False)
        add(18)
        with self.assertRaisesRegex(ValueError, "system"):
            systems(doc, True)

    def test_nested_materials_keep_their_source_recipes(self):
        # CFRP has the same symbolic fractions in both sources but a different epoxy.
        xml = """<materials>
            <material name="Epoxy"><D value="1.2"/><composite n="1" ref="C"/></material>
            <material name="CFRP"><D value="1.73"/><fraction n="1" ref="Epoxy"/></material>
            <material name="Common"><D value="2"/><fraction n="1" ref="CFRP"/></material>
            </materials>"""
        base = ET.fromstring(xml)
        tracker = ET.fromstring(xml.replace('value="1.2"', 'value="2"'))
        doc = ET.fromstring('<lccdd><detectors><piece material="CFRP" tube_material="Common" name="Epoxy"/></detectors></lccdd>')
        rename = add_tracker_materials(base, tracker, doc)
        self.assertEqual(set(rename), {"Epoxy", "CFRP", "Common"})
        self.assertEqual(doc.find("detectors/piece").attrib,
                         dict(material="Tracker_CFRP", tube_material="Tracker_Common", name="Epoxy"))
        for prefix in ("", "Tracker_"):
            self.assertEqual(base.find(f"material[@name='{prefix}CFRP']/fraction").get("ref"), prefix+"Epoxy")

    def test_conflicting_world_medium_is_rejected(self):
        def material(value):
            return ET.fromstring(f'<materials><material name="Air"><D value="{value}"/></material></materials>')
        with self.assertRaisesRegex(ValueError, "common medium"):
            add_tracker_materials(material(1), material(2), None)
