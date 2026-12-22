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
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.watercourse_labels import label_sql, labels_query_sql, location_label, QGIS_LABEL
from gemapi_qgis.report_data import filter_option_queries, build_report_query
from gemapi_qgis.sqlite_uri import sqlite_uri


class WatercourseLabels(unittest.TestCase):
    def test_sql_exposes_business_name_without_replacement(self):
        self.assertEqual(label_sql('c'), 'c.designation')
        self.assertEqual(labels_query_sql(), 'SELECT c.id,c.designation FROM cours_eau c ORDER BY 2,1')
        self.assertEqual(filter_option_queries()['cours_eau'], labels_query_sql())
        self.assertIn('admissible FROM _axes', labels_query_sql(qualifications=True))
        self.assertNotIn('generate_series(0,', build_report_query({}))
        self.assertEqual(location_label('La Lisière', ['ZEC Clairval1']), 'La Lisière (ZEC Clairval1)')
        self.assertEqual(QGIS_LABEL, '"designation"')

    def test_sources_only_contain_named_watercourses(self):
        path=ROOT/'demo'/'gpkg/cours_eau.gpkg'
        with sqlite3.connect(sqlite_uri(path.resolve())+'&immutable=1',uri=True) as db:
            rows=db.execute('SELECT id,nom FROM cours_eau').fetchall()
        self.assertEqual(len(rows),105)
        self.assertTrue(all(name and name.strip() for _,name in rows))
        self.assertEqual(len({uid for uid,_ in rows}),len(rows))


    def test_project_uses_business_designation_for_related_watercourses(self):
        dist = demo_directory()
        with ZipFile(dist / "prestations_demo.qgz") as z:
            root=E.fromstring(next(z.read(n) for n in z.namelist() if n.endswith('.qgs')))
        river, = [l for l in root.findall("./projectlayers/maplayer") if l.findtext("layername") == "Cours d'eau"]
        self.assertEqual(river.findtext("provider"), "spatialite")
        related = [r for r in root.findall("./relations/relation") if r.get("referencedLayer") == river.findtext("id")]
        self.assertTrue(any(r.find("fieldRef").get("referencingField") == "cours_eau_id" for r in related))
        self.assertEqual(river.findtext('previewExpression'), f"coalesce(nullif(trim({QGIS_LABEL}),''),'Cours d''eau')")
        self.assertFalse(any(f.get('name')=='libelle_cours_eau' for f in river.findall('expressionfields/field')))


if __name__=='__main__':unittest.main()
