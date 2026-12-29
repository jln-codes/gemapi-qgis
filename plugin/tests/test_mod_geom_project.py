"""Recette du QGZ déplacé et des écritures natives QGIS sur une copie de Montagny."""

from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest
import os
from uuid import uuid4
from zipfile import ZipFile
from xml.etree import ElementTree

from plugin.tools.demo_reference import demo_directory
from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsFeatureRequest,
                       QgsGeometry, QgsProject, QgsVariantUtils,
                       QgsVectorLayer, QgsVectorLayerUtils)

from gemapi_qgis.cartography import sector_database
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.plugin import resolve_map_prestation
from gemapi_qgis.photo_paths import resolve_photo
from gemapi_qgis.session_data import SessionData
from gemapi_qgis.spatialite import connect, transaction

ROOT = Path(__file__).resolve().parents[2]


class NativeProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], True)
        cls.app.initQgis()

    def setUp(self):
        folder = TemporaryDirectory(prefix="Montagny déplacé ", dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        dist = demo_directory()
        for name in ("prestations_demo.qgz", "montagny.sqlite"):
            shutil.copyfile(dist / name, self.directory / name)
        shutil.copytree(dist / "photos", self.directory / "photos")
        self.path = self.directory / "montagny.sqlite"
        self.project = QgsProject.instance()
        self.assertTrue(self.project.read(str(self.directory / "prestations_demo.qgz")))
        self.addCleanup(self.project.clear)
        self.db = connect(self.path, "qualification SQL", timeout=0.1)
        self.addCleanup(self.db.close)
        self.session = SessionData(self.project)
        self.addCleanup(self.session.close)
        self.messages = []
        self.native = NativeEditing(self.messages.append, self.session.invalidate_native, self.project)
        self.addCleanup(self.native.close)

    def layer(self, name):
        return self.project.mapLayersByName(name)[0]

    def test_project_relations_layers_photos_and_numerical_fields(self):
        self.assertEqual(self.project.transactionMode(), Qgis.TransactionMode.AutomaticGroups)
        self.assertEqual(self.session.connection().path, self.path)
        vector_layers = [layer for layer in self.project.mapLayers().values()
                         if isinstance(layer, QgsVectorLayer)]
        from check_project_900 import check_project
        layer_count, _ = check_project(self.project)
        self.assertEqual(len(vector_layers), layer_count - 1)
        self.assertTrue(self.layer("OpenStreetMap").isValid())
        self.assertTrue(all(any(relation.referencingLayer() is layer or relation.referencedLayer() is layer
                                for relation in self.project.relationManager().relations().values())
                            for layer in (self.layer("Parties physiques (fiches)"),
                                          self.layer("Structures constitutives (fiches)"))))
        self.assertTrue(all(relation.isValid() for relation in self.project.relationManager().relations().values()))
        self.assertEqual([self.layer("prestations-" + name).featureCount()
                          for name in ("points", "lignes", "polygones")], [34, 33, 33])
        self.assertEqual(len(self.project.layoutManager().layouts()), 1)
        widgets = []
        photo_widgets = set()
        for layer in vector_layers:
            with self.subTest(layer=layer.name()):
                self.assertTrue(layer.isValid())
                if layer.name() == "Tronçons":
                    self.assertEqual(layer.providerType(), "virtual")
                    self.assertEqual(Path(sector_database(layer.source())), self.path)
                else:
                    self.assertEqual(Path(QgsDataSourceUri(layer.source()).database()), self.path)
                    self.assertEqual(layer.providerType(), "spatialite")
                features = list(layer.getFeatures())
                self.assertEqual(len({feature.id() for feature in features}), len(features))
                for idx in range(layer.fields().count()):
                    setup = layer.editorWidgetSetup(idx)
                    if setup.type() in ("RelationReference", "ValueRelation", "ExternalResource"):
                        widgets.append(setup.type())
                    if setup.type() == "ExternalResource":
                        photo_widgets.add((layer.name(), layer.fields()[idx].name()))
        self.assertTrue(widgets.count("RelationReference") > 0)
        # Chaque widget a sa propre FK vérifiée indépendamment dans test_qgis_native_ux.
        self.assertEqual(photo_widgets, {("Photographies", "storage_key")})
        self.assertFalse(self.messages)
        map_layer = self.layer("prestations-points")
        feature = next(map_layer.getFeatures())
        self.assertEqual(resolve_map_prestation(self.project, map_layer.id(), feature["id"]), feature["id"])
        # La quantité décimale reste du texte exact. Le stockage expose une aire QGIS calculée.
        for layer, name, expression in ((self.layer("ah_stockage"), "surface_ha_numerique", '"surface_ha_numerique"'),
                                        (map_layer, "quantite", 'to_real("quantite")')):
            values = [(f["id"], float(f[name])) for f in layer.getFeatures()
                      if not QgsVariantUtils.isNull(f[name])]
            self.assertTrue(values)
            threshold = min(value for _, value in values)
            criteria = QgsFeatureRequest().setFilterExpression(f"{expression} > {threshold!r}")
            self.assertEqual({f["id"] for f in layer.getFeatures(criteria)},
                             {uid for uid, value in values if value > threshold})
        paths = self.db.execute("SELECT DISTINCT storage_key FROM photos")
        found, missing = set(), set()
        for (reference,) in paths:
            if reference and resolve_photo(reference) is None:
                self.assertRegex(reference, r"^photos/absente-test-pdf-[0-9a-f-]{36}-[12]\.jpg$")
                missing.add(reference)
            elif reference:
                found.add(reference)
        self.assertEqual(len(missing), 20)
        self.assertEqual(found, {"photos/photo_" + format + ".jpg" for format in ("16x9","4x3","1x1","3x4","9x16")})
        with ZipFile(self.project.fileName()) as archive:
            xml = archive.read("prestations_demo.qgs")
        definition = ElementTree.fromstring(xml)
        for source in definition.findall("projectlayers/maplayer[@type='vector']/datasource"):
            self.assertEqual(sector_database(source.text) if source.text.startswith("?layer=") else
                             QgsDataSourceUri(source.text).database(), "./montagny.sqlite")
        for residual in (b"postgres", b"libpq", b"service=", b"gemapi_demo", b"authcfg="):
            self.assertNotIn(residual, xml.lower())

    def test_territory_group(self):
        from qgis.PyQt.QtCore import Qt
        project = QgsProject()
        self.assertTrue(project.read(str(self.directory / "prestations_demo.qgz")))
        group = project.layerTreeRoot().findGroup("Territoire")
        self.assertEqual([node.name() for node in group.children()],
                         ["Contour administratif", "Bassin versant"])
        for node, table, color in zip(group.children(), ("contour_administratif", "bassin_hydrographique"),
                                      ("#de1414", "#000000")):
            layer = node.layer()
            self.assertTrue(node.itemVisibilityChecked())
            self.assertTrue(layer.isValid())
            self.assertFalse(layer.readOnly())
            self.assertEqual(QgsDataSourceUri(layer.source()).table(), table)
            self.assertEqual(layer.featureCount(), 1)
            surface = next(layer.getFeatures())["surface_km2_numerique"]
            self.assertEqual(surface, round(self.db.execute(f"SELECT surface_km2 FROM {table}").fetchone()[0], 2))
            self.assertIn("surface_km2_numerique", {column.name for column in layer.attributeTableConfig().columns()
                                                    if not column.hidden})
            style = layer.renderer().symbol().symbolLayer(0)
            self.assertEqual(style.brushStyle(), Qt.NoBrush)
            self.assertEqual(style.strokeColor().name(), color)
            self.assertAlmostEqual(style.strokeWidth(), 0.9)
        project.clear()

    def test_native_table_and_digitized_geometry_commit_without_plugin_forms(self):
        systems, ah, works = map(self.layer, ("Systèmes d’endiguement", "ah", "ah_ouvrage"))
        original = next(systems.getFeatures())
        fid, identifier = original.id(), original["id"]
        self.assertTrue(systems.startEditing())
        self.assertTrue(systems.changeAttributeValue(fid, systems.fields().indexOf("commentaire"), "Table native"))
        self.assertTrue(ah.isEditable() and works.isEditable())
        self.assertEqual(self.db.execute("SELECT commentaire FROM systemes WHERE id=?", (identifier,)).fetchone(),
                         (None,))
        with self.assertRaisesRegex(sqlite3.OperationalError, "locked"):
            with transaction(self.db):
                pass

        storage = self.layer("ah_stockage")
        basin = next(storage.getFeatures())
        polygon = QgsGeometry.fromWkt("POLYGON((833450 6508420,833550 6508420,833550 6508520,833450 6508520,833450 6508420))")
        self.assertTrue(storage.changeGeometry(basin.id(), polygon))
        self.assertTrue(storage.changeAttributeValue(basin.id(), storage.fields().indexOf("designation"), "Stockage redessiné"))
        parent = next(ah.getFeatures())
        old = next(works.getFeatures())
        geometry = QgsGeometry.fromWkt("LINESTRING(833455 6508420,833465 6508430)")
        fields = works.fields()
        drawn = QgsVectorLayerUtils.createFeature(works, geometry, {
            fields.indexOf("ah_id"): parent["id"], fields.indexOf("designation"): "Ouvrage numérisé",
        })
        new_id = drawn["id"]
        self.assertTrue(works.addFeature(drawn))
        self.assertTrue(works.changeGeometry(old.id(), geometry))
        self.assertTrue(systems.commitChanges(False), systems.commitErrors())
        self.assertEqual(self.db.execute("SELECT commentaire,version,modifie_par FROM systemes WHERE id=?",
                                         (identifier,)).fetchone(),
                         ("Table native", original["version"] + 1, self.session.connection().actor))
        self.assertEqual(self.db.execute("SELECT designation,surface_m2,surface_ha,surface_km2 FROM ah_stockage WHERE id=?",
                                         (basin["id"],)).fetchone(),
                         ("Stockage redessiné", polygon.area(), polygon.area() / 10000.0, polygon.area() / 1000000.0))
        self.assertEqual(self.db.execute("SELECT ah_id,ST_Length(geom) FROM ah_ouvrage WHERE id=?",
                                         (new_id,)).fetchone(), (parent["id"], geometry.length()))
        self.assertEqual(self.db.execute("SELECT AsWKT(geom,17) FROM ah_ouvrage WHERE id=?",
                                         (old["id"],)).fetchone()[0].replace(" ", ""),
                         geometry.asWkt().upper().replace(" ", ""))

        # L’édition reste ouverte après Enregistrer, y compris le contexte et l’annulation native.
        self.assertTrue(systems.isEditable())
        self.assertTrue(systems.changeAttributeValue(fid, systems.fields().indexOf("commentaire"), "À annuler"))
        systems.undoStack().undo()
        self.assertEqual(systems.getFeature(fid)["commentaire"], "Table native")
        self.assertTrue(works.changeGeometry(old.id(), old.geometry()))
        self.assertTrue(works.rollBack())
        self.assertEqual(self.db.execute("SELECT AsWKT(geom,17) FROM ah_ouvrage WHERE id=?",
                                         (old["id"],)).fetchone()[0].replace(" ", ""),
                         geometry.asWkt().upper().replace(" ", ""))
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(self.db.execute("SELECT count(*) FROM _ecriture").fetchone(), (0,))
        self.assertFalse(self.messages)

    def test_native_territory_areas(self):
        from qgis.core import QgsCoordinateReferenceSystem

        self.project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
        for label, table in (("Contour administratif", "contour_administratif"),
                             ("Bassin versant", "bassin_hydrographique")):
            layer = self.layer(label)
            self.assertTrue(layer.startEditing())
            item = next(layer.getFeatures())
            figure = QgsGeometry.fromWkt("MULTIPOLYGON(((830000 6500000,831000 6500000,831000 6501000,"
                                         "830000 6501000,830000 6500000)))")
            self.assertTrue(layer.changeGeometry(item.id(), figure))
            self.assertTrue(layer.changeAttributeValue(item.id(), layer.fields().indexOf("nom"), "Périmètre redessiné"))
            self.assertEqual(layer.getFeature(item.id())["surface_km2_numerique"], 1.0)
            self.assertTrue(layer.commitChanges(), layer.commitErrors())
            self.assertEqual(self.db.execute(f"SELECT nom,surface_km2 FROM {table}").fetchall(),
                             [("Périmètre redessiné", 1.0)])
        self.assertFalse(self.messages)

    def test_native_fk_immediate_and_digue_without_hydro_reference(self):
        digues = self.layer("Digues")
        systems = self.layer("Systèmes d’endiguement")
        self.assertTrue(digues.startEditing())
        name = digues.fields().indexOf("designation")
        parent = digues.fields().indexOf("systeme_endiguement_id")
        geometry = QgsGeometry.fromWkt("LINESTRING(833455 6508420,833465 6508430)")
        invalid = QgsVectorLayerUtils.createFeature(digues, geometry, attributes={
            name: "Orpheline immédiate", parent: "e518f196-5dd6-4e31-b574-0e22c978fe66",
        })
        self.assertFalse(digues.addFeature(invalid))
        without_reference = QgsVectorLayerUtils.createFeature(digues, geometry, attributes={
            name: "Digue sans repère", parent: next(systems.getFeatures())["id"],
        })
        self.assertTrue(digues.addFeature(without_reference))
        self.assertTrue(digues.commitChanges())
        self.app.processEvents()
        self.assertFalse(digues.isEditable())
        self.assertFalse(self.messages)
        self.assertEqual(self.db.execute("SELECT cours_eau_id,ST_Length(geom) FROM digues WHERE id=?",
                                         (without_reference["id"],)).fetchone(), (None, geometry.length()))
        self.assertIsNone(self.db.execute("SELECT id FROM digues WHERE id=?", (invalid["id"],)).fetchone())
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(self.db.execute("SELECT count(*) FROM _ecriture").fetchone(), (0,))

    def test_writable_view_fid_prototype(self):
        # Sonde jetable du fournisseur. Les vues distribuées sont en lecture seule.
        with closing(sqlite3.connect(self.path)) as db:
            db.enable_load_extension(True)
            db.load_extension("mod_spatialite")
            db.executescript("""
                CREATE VIEW _sonde_ouvrage AS
                SELECT id,designation,milieu_naturel_id,type_id,geom_points AS geometry,rowid AS qgis_fid
                FROM ouvrages_particuliers WHERE milieu_naturel_id IS NOT NULL AND geom_points IS NOT NULL;
                INSERT INTO views_geometry_columns VALUES
                    ('_sonde_ouvrage','geometry','qgis_fid','ouvrages_particuliers','geom_points',0);
                CREATE TRIGGER _sonde_insert INSTEAD OF INSERT ON _sonde_ouvrage BEGIN
                    INSERT INTO ouvrages_particuliers(date_debut,id,designation,milieu_naturel_id,geom_points,type_id)
                    VALUES ('2024-01-01',NEW.id,NEW.designation,NEW.milieu_naturel_id,NEW.geometry,NEW.type_id);
                END;
            """)
        source = QgsDataSourceUri(self.layer("ah_ouvrage").source())
        source.setDataSource("", "_sonde_ouvrage", "geometry", "", "qgis_fid")
        layer = QgsVectorLayer(source.uri(False), "Sonde FID", "spatialite")
        self.assertTrue(layer.isValid())
        self.project.addMapLayer(layer, False)
        initial = next(layer.getFeatures())
        self.assertTrue(layer.startEditing())
        identifier = str(uuid4())
        feature = QgsVectorLayerUtils.createFeature(layer, initial.geometry(), {
            layer.fields().indexOf("id"): identifier,
            layer.fields().indexOf("designation"): "Sonde d’insertion",
            layer.fields().indexOf("milieu_naturel_id"): initial["milieu_naturel_id"],
            layer.fields().indexOf("type_id"): initial["type_id"],
        })
        self.assertTrue(layer.addFeature(feature))
        self.assertTrue(layer.commitChanges())
        actual, parent, kind = self.db.execute("""SELECT rowid,milieu_naturel_id,GeometryType(geom_points)
            FROM ouvrages_particuliers WHERE id=?""", (identifier,)).fetchone()
        self.assertEqual((parent, kind), (initial["milieu_naturel_id"], "MULTIPOINT"))
        self.assertEqual(layer.getFeature(actual)["id"], identifier)
        print(f"Vue éditable : FID annoncé {feature.id()}, FID persisté {actual}")
        self.assertNotEqual(actual, initial.id())
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM _ecriture").fetchone(), (0,))


if __name__ == "__main__":
    unittest.main()
