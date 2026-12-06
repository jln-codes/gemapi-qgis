"""Business names and static QGZ configuration, without a QGIS qualification run."""
import sqlite3
import os
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'plugin'))
from gemapi_app.watercourse_labels import label_sql, labels_query_sql, location_label, QGIS_LABEL
from gemapi_app.report_data import filter_option_queries, build_report_query


class WatercourseLabels(unittest.TestCase):
    def test_sql_exposes_business_name_without_replacement(self):
        self.assertEqual(label_sql('c'), 'c.nom')
        self.assertEqual(labels_query_sql(), 'SELECT c.id,c.nom FROM cours_eau c ORDER BY 2,1')
        self.assertEqual(filter_option_queries()['cours_eau'], labels_query_sql())
        self.assertIn('admissible FROM _axes', labels_query_sql(qualifications=True))
        self.assertNotIn('generate_series(0,', build_report_query({}))
        self.assertEqual(location_label('La Lisière', ['ZEC Clairval1']), 'La Lisière (ZEC Clairval1)')
        self.assertEqual(QGIS_LABEL, '"nom"')

    def test_sources_only_contain_named_watercourses(self):
        path=ROOT/'demo'/'gpkg/cours_eau.gpkg'
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
            rows=db.execute('SELECT id,nom FROM cours_eau').fetchall()
        self.assertEqual(len(rows),105)
        self.assertTrue(all(name and name.strip() for _,name in rows))
        self.assertEqual(len({uid for uid,_ in rows}),len(rows))


    def test_projects_keep_relations_and_plain_name_expression(self):
        dist = Path(os.environ.get("GEMAPI_RECETTE_DIST", ROOT / "dist"))
        with ZipFile(dist / "prestations_demo.qgz") as z:
            root=E.fromstring(next(z.read(n) for n in z.namelist() if n.endswith('.qgs')))
        river, = [l for l in root.findall("./projectlayers/maplayer") if l.findtext("layername") == "Cours d'eau"]
        self.assertEqual(river.findtext("provider"), "spatialite")
        related = [r for r in root.findall("./relations/relation") if r.get("referencedLayer") == river.findtext("id")]
        self.assertTrue(any(r.find("fieldRef").get("referencingField") == "cours_eau_id" for r in related))
        expression_fields=[field for field in root.findall('.//expressionfields/field')
                           if field.get('name')=='libelle_cours_eau']
        self.assertTrue(expression_fields)
        self.assertTrue(all(f.get('expression')==QGIS_LABEL for f in expression_fields))


if __name__=='__main__':unittest.main()
