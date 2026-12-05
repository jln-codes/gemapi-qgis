"""Cache de session, auteur et invalidation après une écriture concurrente."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, QgsVectorLayer

from gemapi_app.session_data import SessionData
from gemapi_app.spatialite import connect, transaction

ROOT = Path(__file__).resolve().parents[2]


class LocalSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        cls.app.initQgis()

    def test_scope_and_cache_invalidation(self):
        with TemporaryDirectory(dir=ROOT / "audits") as folder:
            project = QgsProject.instance()
            self.addCleanup(project.clear)
            path = Path(folder) / "base locale.sqlite"
            shutil.copyfile(ROOT / "demo/legacy.sqlite", path)
            uri = QgsDataSourceUri()
            uri.setDatabase(str(path))
            uri.setDataSource("", "prestations", "")
            layer = QgsVectorLayer(uri.uri(False), "Prestations", "spatialite")
            self.assertTrue(layer.isValid())
            project.addMapLayer(layer, False)
            with patch("gemapi_app.session_data.local_author", return_value="Éditeur un") as author:
                session = SessionData(project)
                try:
                    first = session.connection()
                    self.assertIs(first, session.connection())
                    self.assertEqual(first.actor, "Éditeur un")
                    self.assertEqual(session.get("filters.years", lambda: (2027,)), (2027,))
                    self.assertEqual(session.get("filters.years", lambda: (2028,)), (2027,))
                    other = connect(path, "Éditeur deux", profile="patrimoine")
                    try:
                        with transaction(other):
                            other.execute("UPDATE digues SET commentaire='Changement externe'")
                    finally:
                        other.close()
                    self.assertEqual(session.get("filters.years", lambda: (2028,)), (2028,))
                    author.return_value = "Éditeur deux"
                    self.assertIsNot(session.connection(), first)
                    self.assertEqual(session.connection().actor, "Éditeur deux")
                finally:
                    session.close()
                    project.clear()
