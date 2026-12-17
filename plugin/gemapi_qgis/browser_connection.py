"""Inscrire les bases du projet dans l’explorateur SpatiaLite du profil QGIS."""
from pathlib import Path

from qgis.core import QgsDataSourceUri, QgsProviderRegistry

from .demo_storage import root_path


def register_project_databases(project):
    from .project_context import current
    context = current(project)
    if context.path is None or context.path.is_relative_to(root_path()):
        return []
    path = context.path

    provider = QgsProviderRegistry.instance().providerMetadata("spatialite")
    connections = provider.connections(False)
    existing = {Path(QgsDataSourceUri(conn.uri()).database()).resolve(): name
                for name, conn in connections.items()}
    names = {name.casefold() for name in connections}
    if path in existing:
        return [existing[path]]
    base = f"gemapi-qgis — {path.stem}"
    name = base
    suffix = 2
    while name.casefold() in names:
        name = f"{base} ({suffix})"
        suffix += 1
    uri = QgsDataSourceUri()
    uri.setDatabase(str(path))
    conn = provider.createConnection(uri.uri(False), {})
    provider.saveConnection(conn, name)
    return [name]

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
