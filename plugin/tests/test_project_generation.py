"""Recette du QGZ de référence et de la synchronisation sur des copies fictives."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from qgis.core import QgsDataSourceUri
from projet_qgis import REFERENCE, archive, canonical, compare, digest
from subprocess import run


class ProjetDemo(unittest.TestCase):
    def test_groupes_et_couleurs_par_geometrie(self):
        project = archive(REFERENCE)["root"]
        tree = project.find("layer-tree-group")
        groups = [g.get("name") for g in tree.findall("layer-tree-group")]
        self.assertIn("Objets liés", groups)
        self.assertNotIn("Milieux terrestres", groups)
        children = [n.get("name") for n in tree.findall("layer-tree-group[@name='Objets liés']/layer-tree-layer")]
        self.assertIn("sites_terrestres", [n.get("name") for n in tree.findall("layer-tree-layer")])
        colors = {"Mobilier": ("#BC5A16", "#A94A13", "#D9914E"),
                  "Cheminements": ("#685589", "#5B5384", "#9587B1"),
                  "Végétation": ("#33A02C", "#33A02C", "#3B965A")}
        self.assertEqual(len(children), 9)
        for family, palette in colors.items():
            for kind, color in zip(("points", "lignes", "polygones"), palette):
                name = f"{family} ({kind})"
                self.assertIn(name, children)
                layer, = [l for l in project.findall("projectlayers/maplayer") if l.findtext("layername") == name]
                prop = "line_color" if kind == "lignes" else "color"
                value = layer.find(f"renderer-v2/symbols/symbol/layer/Option/Option[@name='{prop}']").get("value")
                rgb = tuple(int(v) for v in value.split(",")[:3])
                self.assertEqual("#%02X%02X%02X" % rgb, color)

    def test_generation_et_synchronisation(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = (Path(tmp) / name for name in ("premier.qgz", "second.qgz"))
            script = Path(__file__).resolve().parents[1] / "tools/projet_qgis.py"
            from shutil import copyfile
            copyfile(REFERENCE.with_name("montagny.sqlite"), Path(tmp) / "montagny.sqlite")
            for path in (first, second):
                run([sys.executable, str(script), "--generer", str(path)], check=True)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertNotEqual(run([sys.executable, str(script), "--generer", str(first)], check=False).returncode, 0)
            reference, built = archive(REFERENCE), archive(first)
            self.assertEqual(canonical(reference["root"]), canonical(built["root"]))
            self.assertEqual({e.filename: b for e,b in reference["members"] if e.filename.endswith(".db")},
                             {e.filename: b for e,b in built["members"] if e.filename.endswith(".db")})
            layers = built["root"].findall("./projectlayers/maplayer")
            self.assertEqual(sum(l.findtext("provider")=="spatialite" for l in layers), 35)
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
