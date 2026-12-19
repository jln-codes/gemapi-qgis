"""Contrôle hors ligne des widgets de rattachement du projet livré."""
import unittest
import sys
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


sys.path.insert(0, str(ROOT / "plugin"))
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.record import TARGETS


def project_nodes():
    path = demo_directory() / "prestations_demo.qgz"
    with ZipFile(path) as z:
        return ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.qgs'))))


class NativeUx(unittest.TestCase):
    def test_demo_references_each_child_family(self):
        root = project_nodes()
        sources = {n.findtext('id'): n for n in root.findall('./projectlayers/maplayer')}
        relations = root.findall('./relations/relation')
        checked = 0
        for layer in sources.values():
            if layer.findtext('layername') not in ('Prestations (fiches)','prestations-points','prestations-lignes','prestations-polygones'):
                continue
            for family, spec in TARGETS.items():
                fk = spec.fk
                widget = layer.find(f"./fieldConfiguration/field[@name='{fk}']/editWidget")
                checked += 1
                self.assertEqual(widget.get('type'), 'Hidden')
                self.assertIsNone(layer.find(f".//attributeEditorField[@name='{fk}']"))
                candidates = [sources[r.get('referencedLayer')] for r in relations
                              if r.get('referencingLayer') == layer.findtext('id') and
                              r.find(f"fieldRef[@referencingField='{fk}'][@referencedField='id']") is not None]
                self.assertTrue(any(f'table="{family}"' in target.findtext('datasource') and
                                    'site_terrestre_id IS NOT NULL' not in target.findtext('datasource')
                                    for target in candidates), (layer.findtext('layername'), fk))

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
