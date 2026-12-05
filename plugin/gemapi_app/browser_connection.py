"""Inscrire les bases du projet dans l’explorateur SpatiaLite du profil QGIS."""
from contextlib import closing
from pathlib import Path
import sqlite3

from qgis.core import QgsDataSourceUri, QgsProviderRegistry, QgsVectorLayer

from .spatialite import APPLICATION_ID, VERSION


def register_project_databases(project):
    paths = set()
    for layer in project.mapLayers().values():
        if isinstance(layer, QgsVectorLayer) and layer.providerType() == "spatialite" and layer.isValid():
            filename = QgsDataSourceUri(layer.source()).database()
            if filename:
                path = Path(project.pathResolver().readPath(filename)).resolve()
                if path.is_file():
                    paths.add(path)
    if not paths:
        return False

    provider = QgsProviderRegistry.instance().providerMetadata("spatialite")
    connections = provider.connections(False)
    existing = {Path(QgsDataSourceUri(conn.uri()).database()).resolve() for conn in connections.values()}
    names = {name.casefold() for name in connections}
    added = False
    for path in sorted(paths - existing):
        try:
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
                if (db.execute("PRAGMA application_id").fetchone()[0],
                    db.execute("PRAGMA user_version").fetchone()[0]) != (APPLICATION_ID, VERSION):
                    continue
        except sqlite3.Error:
            continue
        base = f"GEMAPI — {path.stem}"
        name = base
        suffix = 2
        while name.casefold() in names:
            name = f"{base} ({suffix})"
            suffix += 1
        uri = QgsDataSourceUri()
        uri.setDatabase(str(path))
        conn = provider.createConnection(uri.uri(False), {})
        provider.saveConnection(conn, name)
        names.add(name.casefold())
        added = True
    return added
