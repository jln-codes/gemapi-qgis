"""Cache de session, auteur et invalidation après une écriture concurrente."""

from contextlib import closing
from pathlib import Path
from gemapi_qgis.database_builder import build_database
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, QgsVectorLayer

from gemapi_qgis.session_data import SessionData
from gemapi_qgis.spatialite import connect, create_technician, transaction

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
            build_database(path)
            with closing(connect(path)) as db:
                initial = create_technician(db, 'Premier', 'Technicien')
                db.actor = initial
                replacement = create_technician(db, 'Second', 'Technicien')
            uri = QgsDataSourceUri()
            uri.setDatabase(str(path))
            uri.setDataSource("", "prestations", "")
            layer = QgsVectorLayer(uri.uri(False), "Prestations", "spatialite")
            self.assertTrue(layer.isValid())
            project.addMapLayer(layer, False)
            with patch("gemapi_qgis.session_data.local_author", return_value=initial) as author:
                session = SessionData(project)
                try:
                    first = session.connection()
                    self.assertIs(first, session.connection())
                    self.assertEqual(first.actor, initial)
                    self.assertEqual(session.get("filters.years", lambda: (2027,)), (2027,))
                    self.assertEqual(session.get("filters.years", lambda: (2028,)), (2027,))
                    other = connect(path, replacement)
                    try:
                        with transaction(other):
                            other.execute("UPDATE systemes SET commentaire='Changement externe'")
                    finally:
                        other.close()
                    self.assertEqual(session.get("filters.years", lambda: (2028,)), (2028,))
                    author.return_value = replacement
                    self.assertIsNot(session.connection(), first)
                    self.assertEqual(session.connection().actor, replacement)
                finally:
                    session.close()
                    project.clear()
