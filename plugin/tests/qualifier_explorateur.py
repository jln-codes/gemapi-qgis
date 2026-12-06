"""Parcours du panneau Explorateur natif sur la copie jetable ouverte dans Desktop."""
from pathlib import Path
import time

from qgis.core import QgsDataSourceUri, QgsProject, QgsProviderRegistry
from qgis.PyQt.QtCore import QMetaObject, QTimer, Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QAbstractItemView, QDockWidget, QFileDialog, QMenu, QTreeView


def wait_for(predicate, label):
    end = time.monotonic() + 15
    while time.monotonic() < end:
        value = predicate()
        if value:
            return value
        QTest.qWait(80)
    raise AssertionError(label)


def exercise(iface, plugin, captures):
    project = QgsProject.instance()
    initial = Path(project.fileName())
    metadata = QgsProviderRegistry.instance().providerMetadata("spatialite")

    def names(path):
        return [name for name, conn in metadata.connections(False).items()
                if Path(QgsDataSourceUri(conn.uri()).database()).resolve() == path]

    captures.mkdir(parents=True, exist_ok=True)
    iface.mainWindow().resize(1350, 960)
    original = initial.parent / "montagny.sqlite"
    if plugin:
        wait_for(lambda: names(original), "Connexion automatique à la première ouverture")
        assert names(original) == ["GEMAPI — montagny"]
    else:
        assert not metadata.connections(False)
    if plugin:
        assert iface.addProject(str(initial))
        QTest.qWait(300)
    else:
        assert Path(project.homePath()) == initial.parent
    # Fermer le projet avant le déplacement, notamment pour Windows.
    iface.newProject(False)
    moved = initial.parent.with_name("Montagny relocalisé")
    initial.parent.rename(moved)
    assert iface.addProject(str(moved / initial.name))
    path = moved / "montagny.sqlite"
    if plugin:
        expected, = wait_for(lambda: names(path), "Connexion automatique après déplacement")
        assert names(original) == ["GEMAPI — montagny"] and expected != names(original)[0]
        plugin.browser_action.trigger()
    dock = iface.mainWindow().findChild(QDockWidget, "Browser")
    assert dock is not None, [d.objectName() for d in iface.mainWindow().findChildren(QDockWidget)]
    if not plugin:
        dock.show()
        dock.raise_()
    dock.setMinimumWidth(390)
    QTest.qWait(250)
    assert dock.isVisible(), dock.objectName()
    tree = dock.findChild(QTreeView)
    model = tree.model()
    browser = iface.browserModel()

    def children(parent):
        return {model.index(i, 0, parent).data(): model.index(i, 0, parent) for i in range(model.rowCount(parent))}
    def click_item(index):
        tree.scrollTo(index)
        box = tree.visualRect(index)
        assert tree.viewport().rect().contains(box.center()) and dock.isVisible()
        QTest.mouseClick(tree.viewport(), Qt.LeftButton, Qt.NoModifier, box.center())
        QTest.mouseDClick(tree.viewport(), Qt.LeftButton, Qt.NoModifier, box.center())

    root = model.mapFromSource(browser.findPath("spatialite:"))
    assert root.isValid()
    if not plugin:
        from qgis.core import QgsDirectoryItem
        assert Path(project.homePath()) == moved and not metadata.connections(False)
        home, = [idx for idx in (browser.index(i, 0) for i in range(browser.rowCount()))
                 if isinstance(browser.dataItem(idx), QgsDirectoryItem)
                 and Path(browser.dataItem(idx).dirPath()).resolve() == moved]
        home = model.mapFromSource(home)
        tree.expand(home)
        database = wait_for(lambda: children(home).get("montagny.sqlite"), "Fichier dans le dossier du projet")
        tree.expand(database)
        entries = wait_for(lambda: children(database), "Tables sous le fichier SQLite")
        print("Dossier du projet", list(entries)[:25], flush=True)
        layer_name = "observations"
        present = set(project.mapLayers())
        click_item(entries[layer_name])
        added_ids = wait_for(lambda: set(project.mapLayers())-present, "Ajout depuis le dossier du projet")
        additions = {project.mapLayer(i).name(): project.mapLayer(i) for i in added_ids}
        assert set(additions) <= {"observations", "photos"}, additions
        layer = additions["observations"]
        if "photos" in additions:
            assert additions["photos"].featureCount() == 215
        assert layer.isValid() and layer.featureCount() == 161
        print("Accès par fichier", layer.name(), layer.providerType(), layer.featureCount(), flush=True)
        tree.scrollTo(home, QAbstractItemView.PositionAtTop)
        QTest.qWait(250)
        assert dock.grab().save(str(captures / "dossier-projet.png"))
        project.removeMapLayers(list(added_ids))
        tree.collapse(home)
        tree.scrollTo(root)
        tree.setCurrentIndex(root)
        # Utiliser le menu et le sélecteur de fichiers de QGIS comme sur un poste vierge.
        QApplication.setAttribute(Qt.AA_DontUseNativeDialogs, True)

        def choose_file():
            dialog = QApplication.activeModalWidget()
            if isinstance(dialog, QFileDialog):
                dialog.selectFile(str(path))
                QMetaObject.invokeMethod(dialog, "accept", Qt.QueuedConnection)
            else:
                QTimer.singleShot(100, choose_file)
        def new_connection():
            menu = QApplication.activePopupWidget()
            if not isinstance(menu, QMenu):
                QTimer.singleShot(100, new_connection)
                return
            print("Menu SpatiaLite", [a.text() for a in menu.actions()], flush=True)
            action = next(a for a in menu.actions() if "connexion" in a.text().lower() or "new connection" in a.text().lower())
            QTimer.singleShot(100, choose_file)
            QTest.mouseClick(menu, Qt.LeftButton, Qt.NoModifier, menu.actionGeometry(action).center())
        QTimer.singleShot(150, new_connection)
        tree.customContextMenuRequested.emit(tree.visualRect(root).center())
        expected, = wait_for(lambda: names(path), "Connexion créée par le dialogue QGIS")
        print("Connexion manuelle", expected, flush=True)
    assert iface.addProject(str(moved / initial.name))
    QTest.qWait(300)
    assert names(path) == [expected] and len(metadata.connections(False)) == (2 if plugin else 1)
    root = model.mapFromSource(browser.findPath("spatialite:"))
    tree.expand(root)
    connection = wait_for(lambda: children(root).get(expected), expected)
    tree.expand(connection)
    wait_for(lambda: "observations" in children(connection), "Tables visibles")
    iface.mainWindow().resize(1350, 960)
    dock.setMinimumWidth(370)
    tree.setCurrentIndex(connection)
    tree.scrollTo(root, QAbstractItemView.PositionAtTop)
    QTest.qWait(350)
    captures.mkdir(parents=True, exist_ok=True)
    assert dock.grab().save(str(captures / "connexion.png"))

    def layers(table):
        return [layer for layer in project.mapLayers().values() if layer.providerType() == "spatialite"
                and QgsDataSourceUri(layer.source()).table() == table]

    def double_click(table, count):
        assert not layers(table), table
        index = children(connection)[table]
        click_item(index)
        layer, = wait_for(lambda: layers(table), f"Double-clic dans l’explorateur : {table}")
        assert layer.isValid() and layer.featureCount() == count
        assert Path(QgsDataSourceUri(layer.source()).database()).resolve() == path
        return layer

    original_layer, = layers("bassin_hydrographique")
    original_id = original_layer.id()
    project.removeMapLayer(original_id)
    assert not layers("bassin_hydrographique")
    restored = double_click("bassin_hydrographique", 1)
    assert restored.id() != original_id
    double_click("observations", 161)
    iface.setActiveLayer(restored)
    tree.setCurrentIndex(children(connection)["bassin_hydrographique"])
    tree.scrollTo(root, QAbstractItemView.PositionAtTop)
    legend = iface.layerTreeView()
    for group in project.layerTreeRoot().findGroups():
        group.setExpanded(group.name() == "Objets liés")
    legend.scrollToTop()
    QTest.qWait(350)
    assert legend.grab().save(str(captures / "legende.png"))
    node = project.layerTreeRoot().findLayer(restored.id())
    parent = node.parent()
    while parent is not None:
        parent.setExpanded(True)
        parent = parent.parent()
    index = legend.node2index(node)
    legend.setCurrentIndex(index)
    legend.scrollTo(index, QAbstractItemView.PositionAtCenter)
    QTest.qWait(250)
    assert legend.viewport().rect().contains(legend.visualRect(index).center())
    # Deux panneaux de la même fenêtre, à la suite, pour rendre le résultat du double-clic lisible.
    from qgis.PyQt.QtGui import QPainter, QPixmap
    panels = [dock.grab(), legend.grab()]
    image = QPixmap(sum(p.width() for p in panels), max(p.height() for p in panels))
    image.fill(Qt.white)
    painter = QPainter(image)
    painter.drawPixmap(0, 0, panels[0])
    painter.drawPixmap(panels[0].width(), 0, panels[1])
    painter.end()
    assert image.save(str(captures / "reajout.png"))
    print(f"Explorateur visible : {expected}, {len(children(connection))} entrées ; "
          "bassin supprimé puis réajouté, observations ajoutées (161).", flush=True)
