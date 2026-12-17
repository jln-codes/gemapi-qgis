"""Conservative watercourse display grouping using fictitious geometries only."""

import sys
import unittest
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from qgis.core import QgsApplication, QgsDataSourceUri, QgsFeature, QgsGeometry, QgsVectorLayer

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'plugin')]
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.hydro_groups import build_options, search_key  # noqa: E402


class HydroGroupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication([], False)
        cls.app.initQgis()
        uri = QgsDataSourceUri()
        uri.setDatabase(str(demo_directory() / "montagny.sqlite"))
        uri.setDataSource("", "cours_eau", "geom", "", "rowid")
        cls.demo = QgsVectorLayer(uri.uri(False), "cours_eau", "spatialite")
        assert cls.demo.isValid()

    @classmethod
    def tearDownClass(cls):
        cls.demo = None
        # A later test module may use QGIS and GDAL in this same interpreter.
        # exitQgis() clears GDAL drivers and a second shutdown can crash Qt.

    def test_montagny_names_and_identity(self):
        before = {str(f["id"]): bytes(f.geometry().asWkb()) for f in self.demo.getFeatures()}
        options = build_options(self.demo.getFeatures())
        self.assertEqual(len(before), 105)
        self.assertEqual({uid for option in options for uid in option.ids}, set(before))
        self.assertEqual(sum("maras" in option.search for option in options), 1)
        self.assertEqual(before, {str(f["id"]): bytes(f.geometry().asWkb())
                                  for f in self.demo.getFeatures()})

    def test_missing_names_are_rejected(self):
        for name in (None, "", "  ", "\t\n"):
            layer = QgsVectorLayer("MultiLineString?crs=EPSG:3950&field=id:string&field=designation:string", "fiction", "memory")
            feature = QgsFeature(layer.fields()); feature['id'] = str(uuid5(NAMESPACE_URL, 'missing-name'))
            feature['designation'] = name
            feature.setGeometry(QgsGeometry.fromWkt('MULTILINESTRING((0 0,10 0))'))
            layer.dataProvider().addFeatures([feature])
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'obligatoire'):
                build_options(layer.getFeatures())

    def test_confluence_duplicates_and_distinct_business_names_are_not_joined(self):
        layer = QgsVectorLayer("MultiLineString?crs=EPSG:3950", "fiction", "memory")
        layer.dataProvider().addAttributes(self.demo.fields().toList())
        layer.updateFields()
        cases = (
            ("a", "Ruisseau fictif", "MULTILINESTRING((0 0,10 0))"),
            ("b", "Ruisseau fictif", "MULTILINESTRING((10 0,20 0))"),
            ("c", "Affluent fictif", "MULTILINESTRING((10 0,10 10))"),
            ("d", "Même tracé fictif", "MULTILINESTRING((100 0,110 0))"),
            ("e", "Même tracé fictif", "MULTILINESTRING((100 0,110 0))"),
            ("f", "Branche fictive F", "MULTILINESTRING((200 0,210 0))"),
            ("h", "Deux biefs", "MULTILINESTRING((300 0,310 0))"),
            ("i", "Deux biefs", "MULTILINESTRING((310 0,320 0))"),
            ("g", "Branche fictive G", "MULTILINESTRING((210 0,220 0))"),
        )
        features = []
        for key, name, wkt in cases:
            feature = QgsFeature(layer.fields())
            feature.setAttribute("id", str(uuid5(NAMESPACE_URL, "ux-hydro-" + key)))
            feature.setAttribute("designation", name)
            feature.setAttribute("type_ecoulement", "ruisseau")
            feature.setAttribute("source", "DEMO_TEST")
            feature.setGeometry(QgsGeometry.fromWkt(wkt))
            features.append(feature)
        self.assertTrue(layer.dataProvider().addFeatures(features)[0])
        options = build_options(layer.getFeatures())
        self.assertEqual(len(options), 8)
        self.assertEqual([len(o.ids) for o in options if "Deux biefs" in o.label], [2])
        self.assertEqual(len([o for o in options if "Ruisseau fictif" in o.label]), 2)
        self.assertEqual(len([o for o in options if "Même tracé fictif" in o.label]), 2)
        self.assertEqual(len([o for o in options if "Branche fictive" in o.label]), 2)


if __name__ == "__main__":
    unittest.main()
