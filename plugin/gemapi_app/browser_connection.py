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
        return []

    provider = QgsProviderRegistry.instance().providerMetadata("spatialite")
    connections = provider.connections(False)
    existing = {Path(QgsDataSourceUri(conn.uri()).database()).resolve(): name
                for name, conn in connections.items()}
    names = {name.casefold() for name in connections}
    registered = []
    for path in sorted(paths):
        try:
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
                if (db.execute("PRAGMA application_id").fetchone()[0],
                    db.execute("PRAGMA user_version").fetchone()[0]) != (APPLICATION_ID, VERSION):
                    continue
        except sqlite3.Error:
            continue
        if path in existing:
            registered.append(existing[path])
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
        registered.append(name)
    return registered

def refresh_browser(iface, names, reveal=False):
    """Actualiser aussi une racine déjà peuplée au moment de l’ouverture."""
    model = iface.browserModel()
    if not model.initialized():
        model.initialize()
    root = model.findPath("spatialite:")
    if not root.isValid():
        raise ValueError("La rubrique SpatiaLite est indisponible dans cet explorateur.")
    visible_names = {model.index(i, 0, root).data() for i in range(model.rowCount(root))}
    if model.canFetchMore(root):
        model.fetchMore(root)
    elif not set(names).issubset(visible_names):
        model.refresh(root)
    if reveal:
        from qgis.PyQt.QtWidgets import QDockWidget, QTreeView
        # Desktop expose ces panneaux par leurs noms Qt stables, même lorsque
        # leur classe C++ spécialisée est enveloppée comme simple QDockWidget.
        docks = [iface.mainWindow().findChild(QDockWidget, key) for key in ("Browser", "Browser2")]
        dock = next((d for d in docks if d and d.isVisible() and not d.visibleRegion().isEmpty()), docks[0])
        if dock is None:
            raise ValueError("Le panneau Explorateur est indisponible.")
        dock.show()
        dock.raise_()
        tree = dock.findChild(QTreeView)
        proxy = tree.model()
        index = proxy.mapFromSource(root)
        if not index.isValid():
            raise ValueError("SpatiaLite est masqué par le filtre du panneau Explorateur.")
        tree.expand(index)
        target = next((proxy.index(i, 0, index) for i in range(proxy.rowCount(index))
                       if proxy.index(i, 0, index).data() in names), index)
        tree.setCurrentIndex(target)
        tree.scrollTo(target)
