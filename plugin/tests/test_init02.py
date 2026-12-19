"""Recette sur modèle vierge et données fictives reconstruites, sans écrire dans dist."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from qgis.core import QgsApplication, QgsGeometry, QgsProject, QgsVectorLayerUtils

from model.generer import build
from plugin.tools.projet_qgis import generate
from gemapi_qgis.assistant import OBJECT_QUERIES
from gemapi_qgis.linked_objects import ALLOWED_KINDS, parent_query
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.patrimony_spatial import candidate_query
from gemapi_qgis.record import LINKED_OBJECTS, TARGETS
from gemapi_qgis.report_data import filter_option_queries, build_report_query, prepare_rows
from gemapi_qgis.spatialite import connect


class Init02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        cls.app.initQgis()

    def project(self, demo=False):
        root = Path(__file__).resolve().parents[2]
        tmp = TemporaryDirectory(dir=root / "audits")
        self.addCleanup(tmp.cleanup)
        database = build(Path(tmp.name) / "montagny.sqlite", demo=demo)
        qgz = database.with_suffix(".qgz")
        generate(qgz)
        project = QgsProject.instance()
        self.assertTrue(project.read(str(qgz)))
        self.addCleanup(project.clear)
        messages = []
        native = NativeEditing(messages.append, lambda: None, project)
        self.addCleanup(native.close)
        return project, database, messages

    def test_premieres_limites(self):
        project, database, messages = self.project()
        with closing(connect(database, "Recette", readonly=True)) as db:
            for name, table in (("Contour administratif", "contour_administratif"),
                                ("Bassin versant", "bassin_hydrographique")):
                layer, = project.mapLayersByName(name)
                geom = QgsGeometry.fromWkt("MULTIPOLYGON(((0 0,10 0,10 10,0 0)))")
                self.assertEqual(list(layer.getFeatures()), [])
                self.assertTrue(layer.startEditing())
                feature = QgsVectorLayerUtils.createFeature(layer, geom)
                self.assertEqual(feature["id"], 1)
                self.assertTrue(layer.addFeature(feature))
                self.assertTrue(layer.commitChanges(), layer.commitErrors())
                self.assertEqual(db.execute(f"SELECT id,ST_Area(geom),ST_SRID(geom) FROM {table}").fetchall(),
                                 [(1, 50.0, 2154)])
                self.assertTrue(layer.startEditing())
                duplicate = QgsVectorLayerUtils.createFeature(layer, geom)
                self.assertFalse(layer.addFeature(duplicate))
                self.assertTrue(layer.rollBack())
                edited = QgsGeometry.fromWkt("MULTIPOLYGON(((0 0,20 0,20 10,0 0)))")
                self.assertTrue(layer.startEditing())
                self.assertTrue(layer.changeGeometry(1, edited))
                self.assertTrue(layer.commitChanges())
                self.assertEqual(db.execute(f"SELECT ST_Area(geom) FROM {table}").fetchone(), (100.0,))
                self.assertTrue(layer.startEditing())
                self.assertTrue(layer.changeGeometry(1, geom))
                self.assertTrue(layer.rollBack())
                self.assertEqual(db.execute(f"SELECT ST_Area(geom) FROM {table}").fetchone(), (100.0,))
                self.assertTrue(layer.startEditing())
                self.assertTrue(layer.deleteFeature(next(layer.getFeatures()).id()))
                self.assertTrue(layer.commitChanges())
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone(), (0,))
            self.assertEqual(db.execute("SELECT count(*) FROM _ecriture").fetchone(), (0,))
            self.assertFalse(messages, messages)

    def test_catalogues_et_parents(self):
        project, database, _ = self.project(demo=True)
        with closing(connect(database, "Recette", readonly=True)) as db:
            options = filter_option_queries()
            families = {
                "parties_physiques": ("Parties physiques", 10), "structures_constitutives": ("Structures constitutives", 3),
                "ouvrages_hydrauliques": ("Ouvrages hydrauliques", 1), "ouvrages_particuliers": ("Ouvrages particuliers", 6),
                "equipements_mesure": ("Équipements de mesure", 2), "cheminements": ("Cheminements", 9),
                "vegetation": ("Végétation", 6),
            }
            self.assertEqual(set(LINKED_OBJECTS), set(families))
            for table, (label, expected) in families.items():
                parents = db.execute(parent_query(table)).fetchall()
                ids = {row[0] for row in parents}
                self.assertEqual(len(ids), expected)
                if table in ("ouvrages_particuliers", "cheminements", "vegetation"):
                    self.assertEqual({row[1] for row in parents},
                                     {"site_terrestre", "digues", "ah_ouvrage", "ah_stockage", "ah_sections"})
                for sql in (OBJECT_QUERIES[table], options[table]):
                    self.assertEqual({row[0] for row in db.execute(sql)}, ids)
                for child, kind, parent, name in parents:
                    self.assertEqual(bool(name), parent is not None)
                    wkt, = db.execute(f"SELECT AsText(ST_PointOnSurface(geometry)) FROM {table} WHERE id=?", (child,)).fetchone()
                    hits = db.execute(candidate_query(wkt, 1)).fetchall()
                    self.assertIn((table, child), {(r[0], r[1]) for r in hits})
                dimensions = {"point": "points", "line": "lignes", "polygon": "polygones"}
                kinds = ALLOWED_KINDS.get(table, dimensions)
                if len(kinds) > 1:
                    catalog, = project.mapLayersByName(f"{label} (fiches)")
                    self.assertEqual({f['id'] for f in catalog.getFeatures()}, ids)
                shown = []
                for kind in kinds:
                    layer, = project.mapLayersByName(f"{label} ({dimensions[kind]})" if len(kinds)>1 else label)
                    extent = layer.extent().buffered(0.001)
                    for feature in layer.getFeatures():
                        self.assertTrue(extent.contains(feature.geometry().boundingBox()), layer.name())
                        shown.append(feature["id"])
                self.assertCountEqual(shown, ids)
            records = {r["id"]: r for r in prepare_rows(db.execute(build_report_query({})).fetchall())}
            self.assertEqual(len(records), 100)
            seen = set()
            for table in families:
                field = TARGETS[table].fk
                for child, kind, parent_id, label in db.execute(parent_query(table)):
                    for uid, in db.execute(f"SELECT id FROM prestations WHERE {field}=?", (child,)):
                        row = records[uid]
                        if parent_id is None:
                            self.assertFalse(any(x["kind"] == kind for x in row["parents"]))
                            continue
                        self.assertIn(label, row["objects"])
                        self.assertTrue(any(x["kind"] == kind and x["id"] == parent_id for x in row["parents"]))
                        seen.add(kind)
            self.assertEqual(seen, {"site_terrestre", "digues", "ah_ouvrage", "ah_stockage", "ah_sections"})
