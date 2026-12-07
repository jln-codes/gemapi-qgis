"""Contrôle hors ligne des widgets de rattachement du projet livré."""
import unittest
import os
import sys
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


sys.path.insert(0, str(ROOT / "plugin"))
from gemapi_qgis.record import LINKED_OBJECTS, TARGETS


def project_nodes():
    path = Path(os.environ.get("GEMAPI_RECETTE_DIST", ROOT / "dist")) / "prestations_demo.qgz"
    with ZipFile(path) as z:
        return ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.qgs'))))


class NativeUx(unittest.TestCase):
    def test_demo_references_each_child_family(self):
        root = project_nodes()
        sources = {n.findtext('id'): n for n in root.findall('./projectlayers/maplayer')}
        relations = {r.get('id'):r for r in root.findall('./relations/relation')}
        checked = 0
        for layer in sources.values():
            if layer.findtext('layername') not in ('prestations_fiches','prestations-points','prestations-lignes','prestations-polygones'):
                continue
            for family, spec in TARGETS.items():
                fk = spec.fk
                widget = layer.find(f"./fieldConfiguration/field[@name='{fk}']/editWidget")
                checked += 1
                self.assertEqual(widget.get('type'), 'RelationReference')
                relation = relations[widget.find(".//Option[@name='Relation']").get('value')]
                self.assertEqual(relation.get('referencingLayer'), layer.findtext('id'))
                key, = relation.findall('fieldRef')
                self.assertEqual((key.get('referencingField'), key.get('referencedField')), (fk, 'id'))
                target = sources[relation.get('referencedLayer')]
                if family in LINKED_OBJECTS:
                    self.assertEqual(target.get('readOnly'), '1')
                self.assertIn(f'table="{family}"', target.findtext('datasource'))
                self.assertNotIn('site_terrestre_id IS NOT NULL', target.findtext('datasource'))

        self.assertEqual(checked, 4 * len(TARGETS))

    def test_every_reference_widget_uses_its_own_foreign_key(self):
        root = project_nodes()
        relations = {r.get("id"): r for r in root.findall("./relations/relation")}
        for layer in root.findall("./projectlayers/maplayer"):
            for field in layer.findall("./fieldConfiguration/field"):
                widget = field.find("editWidget")
                if widget.get("type") == "RelationReference":
                    with self.subTest(layer=layer.findtext("layername"), field=field.get("name")):
                        relation = relations[widget.find(".//Option[@name='Relation']").get("value")]
                        self.assertEqual(relation.get("referencingLayer"), layer.findtext("id"))
                        self.assertEqual(relation.find("fieldRef").get("referencingField"), field.get("name"))



if __name__=='__main__':unittest.main()
