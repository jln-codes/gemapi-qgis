"""Tester le fournisseur natif sur des projets de noms et de dossiers différents."""
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, QgsProviderRegistry, QgsVectorLayer
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gemapi_app.browser_connection import register_project_databases

ROOT = Path(__file__).resolve().parents[2]


class BrowserConnections(unittest.TestCase):
    def test_connections_in_isolated_profile(self):
        # Une instance dédiée isole les paramètres du fournisseur des profils de travail.
        import os
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as work:
            env = dict(os.environ, XDG_CONFIG_HOME=work, QGIS_CUSTOM_CONFIG_PATH=work,
                       QT_QPA_PLATFORM="offscreen")
            subprocess.run([sys.executable, __file__, work], env=env, check=True)


def exercise(work):
    app = QgsApplication([], False, str(work))
    app.setOrganizationName("GEMAPI-QGIS-test")
    app.setApplicationName("Recette-explorateur")
    app.initQgis()
    meta = QgsProviderRegistry.instance().providerMetadata("spatialite")
    assert not meta.connections(False)
    def remember(name, path):
        uri = QgsDataSourceUri()
        uri.setDatabase(str(path))
        conn = meta.createConnection(uri.uri(False), {})
        meta.saveConnection(conn, name)

    def visit(path):
        project = QgsProject()
        project.setFileName(str(path.parent / "inventaire local.qgz"))
        uri = QgsDataSourceUri()
        uri.setDatabase(str(path))
        uri.setDataSource("", "communes", "geom", "", "ROWID")
        layer = QgsVectorLayer(uri.uri(False), "Collectivités", "spatialite")
        assert layer.isValid()
        project.addMapLayer(layer)
        added = register_project_databases(project)
        project.clear()
        return added

    def saved():
        return {name: Path(QgsDataSourceUri(conn.uri()).database()).resolve() for name, conn in meta.connections(False).items()}
    from gemapi_app.database_builder import build_database
    reference = build_database(work / "modele.sqlite")
    personal = work / "collection personnelle.sqlite"
    shutil.copyfile(reference, personal)
    with closing(sqlite3.connect(personal)) as db:
        db.execute("PRAGMA application_id=1")
    remember("GEMAPI — inventaire", personal)
    assert not visit(personal)
    first = work / "inventaire.sqlite"
    shutil.copyfile(reference, first)
    assert visit(first) == visit(first) == ["GEMAPI — inventaire (2)"]
    second = work / "Dossier déplacé" / first.name
    second.parent.mkdir()
    first.rename(second)
    assert visit(second) == visit(second) == ["GEMAPI — inventaire (3)"]
    assert saved() == {"GEMAPI — inventaire": personal.resolve(), "GEMAPI — inventaire (2)": first.resolve(),
                       "GEMAPI — inventaire (3)": second.resolve()}
    third = work / "territoire.sqlite"
    shutil.copyfile(second, third)
    remember("Mes collectivités", third)
    before = saved()
    assert visit(third) == ["Mes collectivités"] and saved() == before


if __name__ == "__main__":
    import sys
    exercise(Path(sys.argv[1]))
