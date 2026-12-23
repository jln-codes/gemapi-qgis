"""Chemin annoncé et publication exclusive d’un projet Desktop."""
from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from qgis.PyQt.QtWidgets import QApplication, QFileDialog, QLabel, QPlainTextEdit, QPushButton

from plugin.gemapi_qgis import project_service
from plugin.gemapi_qgis.cartography import spatialize_roots
from plugin.gemapi_qgis.project_resources import resource_path
from qgis.core import QgsDataSourceUri
from plugin.gemapi_qgis.project_open import NewProjectDialog


class ProjectDialog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.form = NewProjectDialog(None)
        self.addCleanup(self.form.close)

    def test_compact_dialog_and_creation(self):
        other = self.root / "Autre projet"
        other.mkdir()
        (other / "original").write_text("intact")
        form = self.form
        self.assertIn("Dossier de travail", [w.text() for w in form.findChildren(QLabel)])
        browse = next(w for w in form.findChildren(QPushButton) if w.text() == "Parcourir…")
        self.assertFalse(form.createButton.isEnabled())
        with patch.object(QFileDialog, "getExistingDirectory", return_value=str(self.root)):
            browse.click()
        form.project_name.setText("Autre projet")
        self.assertFalse(form.createButton.isEnabled())
        self.assertIn("existe déjà", form.problem.text())
        with self.assertRaisesRegex(ValueError, "existe déjà"):
            form.build()
        form.project_name.setText("Rivière d’été")
        expected = self.root / "Rivière d’été" / "Rivière d’été.qgz"
        self.assertFalse(form.findChildren(QPlainTextEdit))
        self.assertNotIn("Projet à créer", [w.text() for w in form.findChildren(QLabel)])
        self.assertTrue(form.createButton.isEnabled())
        self.assertFalse(expected.parent.exists())
        self.assertEqual(form.build(), expected)
        self.assertTrue(expected.is_file())
        self.assertTrue(expected.with_suffix(".sqlite").is_file())
        self.assertEqual((other / "original").read_text(), "intact")
        with self.assertRaisesRegex(ValueError, "existe déjà"):
            form.build()

    def test_reject_invalid_destination_and_race(self):
        form = self.form
        form.folder.setText(str(self.root))
        for name in ("", " ", "nul", "../Autre", "Sous/dossier", "nom.", "nom "):
            form.project_name.setText(name)
            self.assertFalse(form.createButton.isEnabled(), name)
        form.project_name.setText("Essai")
        form.folder.setText(str(self.root / "Absent"))
        self.assertFalse(form.createButton.isEnabled())
        self.assertIn("dossier de travail", form.problem.text())
        form.folder.setText(str(self.root))
        publish = project_service._publish_folder

        def concurrent(staged, destination):
            destination.mkdir()
            publish(staged, destination)

        with patch.object(project_service, "_publish_folder", concurrent):
            with self.assertRaisesRegex(ValueError, "existe déjà"):
                form.build()
        self.assertTrue((self.root / "Essai").is_dir())
        self.assertFalse(list((self.root / "Essai").iterdir()))
        self.assertFalse(list(self.root.glob(".gemapi-*")))

    def test_spatialize_roots_preserves_custom_layer_and_relations(self):
        root = ET.parse(resource_path("project.qgs.in")).getroot()
        layers = root.find("projectlayers")
        roots = [layer for layer in layers if layer.findtext("provider") == "spatialite"
                 and QgsDataSourceUri(layer.findtext("datasource")).table() in ("systemes", "ah")]
        self.assertEqual(len(roots), 2)
        custom = deepcopy(roots[0])
        custom.find("id").text = "copie_personnelle"
        layers.append(custom)
        expected = ET.tostring(custom)
        relations = ET.tostring(root.find("relations"))
        spatialize_roots(root)
        self.assertEqual(ET.tostring(custom), expected)
        self.assertEqual(ET.tostring(root.find("relations")), relations)
        for layer in roots:
            self.assertEqual(QgsDataSourceUri(layer.findtext("datasource")).geometryColumn(), "geom")
        after = ET.tostring(root)
        spatialize_roots(root)
        self.assertEqual(ET.tostring(root), after)
