"""Recette du QGZ de référence et de la synchronisation sur des copies fictives."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qgis.core import QgsDataSourceUri
from projet_qgis import archive, canonical, compare, digest
from plugin.tools.demo_reference import demo_directory
from plugin.gemapi_qgis.cartography import apply_charter, spatialize_roots
from plugin.gemapi_qgis.spatialite import EDITION
from subprocess import run


class ProjetDemo(unittest.TestCase):
    def test_groupes_et_couleurs_par_geometrie(self):
        REFERENCE=demo_directory()/'prestations_demo.qgz'
        project = archive(REFERENCE)["root"]
        tree = project.find("layer-tree-group")
        groups = [g.get("name") for g in tree.findall("layer-tree-group")]
        self.assertIn("Composants du patrimoine", groups)
        self.assertNotIn("Milieux naturels", groups)
        children = tree.findall("layer-tree-group[@name='Composants du patrimoine']/layer-tree-layer")
        self.assertEqual([n.get("name") for n in children], ["Équipements de mesure", "Cheminements"])
        children = tree.findall("layer-tree-group[@name='Composants du patrimoine']/layer-tree-group/layer-tree-layer")
        self.assertEqual(len(children), 22)
        self.assertEqual([n.get("name") for n in children if n.get("name").startswith("Réseaux et équipements")],
                         [f"Réseaux et équipements ({kind})" for kind in ("points", "lignes", "polygones", "fiches")])
        self.assertEqual(any(n.get("name") == "Milieux naturels" for n in tree.iter("layer-tree-layer")), EDITION == "gemapi")
        from xml.etree import ElementTree as ET
        template=ET.parse(Path(__file__).resolve().parents[2]/'demo/projet/montagny.qgs.in')
        from plugin.gemapi_qgis.project_template import complete_template, construction_application
        construction_application()
        complete_template(template.getroot())
        spatialize_roots(template.getroot())
        apply_charter(template.getroot())
        expected={l.findtext('id'):l for l in template.findall('projectlayers/maplayer')}
        for layer in project.findall('projectlayers/maplayer'):
            identifier = layer.findtext('id')
            if identifier not in expected:
                self.assertEqual(layer.findtext('flags/Private'), '1')
                continue
            self.assertEqual(canonical(layer.find('renderer-v2')),canonical(expected[identifier].find('renderer-v2')))

    def test_generation_et_synchronisation(self):
        REFERENCE=demo_directory()/'prestations_demo.qgz'
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]/'audits') as tmp:
            first, second = (Path(tmp) / name for name in ("premier.qgz", "second.qgz"))
            script = Path(__file__).resolve().parents[1] / "tools/projet_qgis.py"
            from shutil import copyfile
            copyfile(REFERENCE.with_name("montagny.sqlite"), Path(tmp) / "montagny.sqlite")
            for path in (first, second):
                run([sys.executable, str(script), "--generer", str(path)], check=True)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertNotEqual(run([sys.executable, str(script), "--generer", str(first)], check=False).returncode, 0)
            reference, built = archive(REFERENCE), archive(first)
            self.assertEqual({e.filename: b for e,b in reference["members"] if e.filename.endswith(".db")},
                             {e.filename: b for e,b in built["members"] if e.filename.endswith(".db")})
            layers = built["root"].findall("./projectlayers/maplayer")
            self.assertEqual(sum(l.findtext("provider") in ("spatialite", "virtual") for l in layers), 74 if EDITION == "gemapi" else 71)
            for element in built["root"].iter():
                for value in (*element.attrib.values(),element.text or ""):
                    if value.startswith(("dbname=", "service=")):
                        uri = QgsDataSourceUri(value)
                        self.assertEqual(uri.database(), "./montagny.sqlite")
                        self.assertFalse(any((uri.password(),uri.username(),uri.host(),uri.service(),uri.authConfigId())))
            # Exercer l'application d'une différence graphique et sa sauvegarde.
            from zipfile import ZipFile
            original = archive(second)
            with ZipFile(second, 'w') as output:
                for entry,data in original["members"]:
                    if entry.filename == original["name"]:
                        self.assertIn(b"<layername>",data)
                        data = data.replace(b"<layername>",b"<layername>Test ",1)
                    output.writestr(entry,data)
            previous = digest(second)
            plan = compare(first,second)
            self.assertTrue(plan.pending)
            backup = plan.apply(Path(tmp)/"sauvegardes")
            self.assertEqual(digest(backup), previous)
            self.assertFalse(compare(first,second).pending)


if __name__ == "__main__":
    unittest.main()
