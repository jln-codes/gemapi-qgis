"""Parcours normal du plugin sur le QGZ et la base locale, sans appel externe."""

import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsApplication, QgsProject
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.gui import QgsMapCanvas, QgsMessageBar

from gemapi_qgis import classFactory
from gemapi_qgis.assistant import load_catalog
from gemapi_qgis.plugin import dispatch_map_edit

ROOT = Path(__file__).resolve().parents[2]
DIST = demo_directory()


class Interface:
    def __init__(self):
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas(self.window)
        self.canvas.setRenderFlag(False)
        self.window.setCentralWidget(self.canvas)
        self.bar = QgsMessageBar(self.window)

    def mainWindow(self): return self.window
    def mapCanvas(self): return self.canvas
    def messageBar(self): return self.bar
    def addPluginToMenu(self, *_): pass
    def removePluginMenu(self, *_): pass


class PluginLifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], True)
        cls.app.initQgis()

    def setUp(self):
        folder = TemporaryDirectory(dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        demo = Path(folder.name)
        for name in ("prestations_demo.qgz", "montagny.sqlite"):
            shutil.copyfile(DIST / name, demo / name)
        shutil.copytree(DIST / "photos", demo / "photos")
        self.project = QgsProject.instance()
        self.assertTrue(self.project.read(str(demo / "prestations_demo.qgz")))
        self.addCleanup(self.project.clear)
        self.iface = Interface()
        self.plugin = classFactory(self.iface)
        self.plugin.initGui()
        self.addCleanup(self.plugin.unload)
        from gemapi_qgis.session_data import set_local_author
        db = self.plugin.session.connection()
        actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
        set_local_author(db.path, actor)
        self.db = self.plugin.session.connection()

    def test_draft_form_explicit_save_map_edit_and_delete(self):
        catalog = load_catalog(self.db, "ah_stockage")
        values = {field + "_id": catalog[field][0][0]
                  for field in ("type_prestation", "prestataire", "statut", "technicien")}
        values.update(date_debut="2027-03-01", date_fin="2027-03-05", designation="Brouillon de recette",
                      description="Projet fictif", quantite="12,50", unite="m²")
        parents = [("ah_stockage", catalog["patrimoine"][0][0])]
        form = self.plugin.open_creation_draft(values, parents)
        self.assertEqual(self.db.execute("SELECT count(*) FROM prestations").fetchone(), (100,))
        self.assertIsNone(form.geometry)
        form._save()
        self.assertTrue(form._save_completed, form.statusLabel.text())
        identifier = form.saved_prestation_id
        form._save()
        self.assertEqual(self.db.execute("SELECT count(*) FROM prestations").fetchone(), (101,))
        self.assertEqual(self.db.execute("SELECT quantite,mode,ST_Equals(geom,(SELECT geom FROM ah_stockage WHERE id=prestations_carte.ah_stockage_id)) FROM prestations_carte WHERE id=?", (identifier,)).fetchone(),
                         ("12.50", "PARENT", 1))
        self.assertEqual(self.db.execute("SELECT geom,origine_mesures,capture_le FROM prestations WHERE id=?", (identifier,)).fetchone(), (None,None,None))
        layer = self.project.mapLayersByName("prestations-polygones")[0]
        self.assertIn(identifier, {feature["id"] for feature in layer.getFeatures()})
        editor = dispatch_map_edit(self.iface, layer.id(), identifier)
        self.assertTrue(editor and editor.mode == "edit")
        self.assertEqual(editor._associations(), parents)
        editor.intituleEdit.setText("Révision de recette")
        editor._save()
        self.assertTrue(editor._save_completed, editor.statusLabel.text())
        self.plugin.show_management()
        manager = self.plugin.manage
        results = manager.prestationList
        for index in range(results.count()):
            if "Révision de recette" in results.item(index).text():
                results.setCurrentRow(index)
                break
        self.assertEqual(manager.selected_id(), identifier)
        from gemapi_qgis.lifecycle_dialog import Confirmation
        with patch.object(Confirmation, "exec_", new=lambda dialog: dialog.reject()):
            manager.delete_selected()
        self.assertEqual(self.db.execute("SELECT count(*) FROM prestations").fetchone(), (101,))
        with patch.object(Confirmation, "exec_", new=lambda dialog: dialog.apply()):
            manager.delete_selected()
        self.assertEqual(self.db.execute("SELECT count(*) FROM prestations").fetchone(), (100,))

    def test_site_children_and_relative_photo_form(self):
        self.plugin.show_creation()
        form = self.plugin.creation
        for family in ("ouvrages_particuliers", "cheminements", "vegetation"):
            catalog = load_catalog(self.db, family)
            self.assertTrue(catalog["patrimoine"])
            uid = catalog["patrimoine"][0][0]
            options = [item for item in form.objects if item[0] == family and uid in item[1]]
            self.assertEqual(len(options), 1)
            fields, fids = options[0][-1], options[0][3]
            self.assertTrue(fields.getFeature(fids[0]).hasGeometry())
        identifier = self.db.execute("SELECT prestation_id FROM photos WHERE prestation_id IS NOT NULL AND storage_key NOT LIKE 'photos/absente-%' LIMIT 1").fetchone()[0]
        form.reject()
        editor = self.plugin.open_prestation(identifier, origin="map")
        editor.photos.list.setCurrentRow(0)
        self.assertTrue(editor.photos.items[0]["storage_key"].startswith("photos/"))
        self.assertIsNotNone(editor.photos.preview.pixmap())
