"""Ajout natif avec saisie préalable dans les tables attributaires GEMAPI."""
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QEvent, QObject, QTimer
from qgis.PyQt.QtWidgets import QAction, QApplication, QDockWidget, QToolBar, QWidget
from qgis.core import Qgis, QgsDataSourceUri, QgsVectorLayerUtils
from qgis.gui import QgsAttributeEditorContext, QgsDualView

from .cartography import ROOT_EXTENTS
from .form_layout import ACTIVE_REFERENCES, STRUCTURAL
from .linked_objects import SUPPORTS
from .session_data import _connection_info, source_path


TABLES = {*ACTIVE_REFERENCES, 'statuts_prestations', *STRUCTURAL, *SUPPORTS,
          'cours_eau', 'communes', 'contour_administratif', 'bassin_hydrographique'}


def eligible(project, layer):
    if (not layer or layer.providerType() != 'spatialite' or layer.readOnly()
            or project.mapLayer(layer.id()) is not layer
            or project.readEntry('gemapi', 'interface', '')[0] != 'desktop'
            or project.transactionMode() != Qgis.TransactionMode.AutomaticGroups):
        return False
    uri = QgsDataSourceUri(layer.source())
    try:
        return uri.table() in TABLES and source_path(uri, project) == _connection_info(project)
    except (OSError, ValueError):
        return False


def create(project, layer):
    from qgis.utils import iface
    if sip.isdeleted(layer) or not eligible(project, layer) or not layer.isEditable():
        iface.messageBar().pushWarning("Création", "Vérifiez la couche et sa session d’édition.")
        return
    family = QgsDataSourceUri(layer.source()).table()
    if layer.isSpatial() and family not in ROOT_EXTENTS:
        # Les autres couches géographiques exigent une géométrie.
        iface.setActiveLayer(layer)
        action = iface.actionAddFeature()
        if iface.activeLayer() != layer or not action.isEnabled():
            iface.messageBar().pushWarning("Création", "Activez la couche géographique et son outil de dessin.")
            return
        iface.mapCanvas().setFocus()
        action.trigger()
        iface.messageBar().pushInfo("Création", "Dessinez la géométrie sur la carte puis renseignez la fiche.")
        return
    if family in SUPPORTS:
        iface.messageBar().pushInfo("Création", "Pour créer un composant, utilisez sa couche de points, "
                                    "de lignes ou de polygones, ou la fiche de son parent.")
        return
    # Conserver les valeurs par défaut de la couche et de son fournisseur.
    # La fiche appelle layer.addFeature() seulement à la validation.
    feature = QgsVectorLayerUtils.createFeature(layer)
    dialog = iface.getFeatureForm(layer, feature)
    dialog.setMode(QgsAttributeEditorContext.AddFeatureMode)
    try:
        dialog.exec_()
    finally:
        if not sip.isdeleted(dialog):
            dialog.deleteLater()


class TableCreation(QObject):
    """Substituer uniquement l'action de barre de table, sans modifier les préférences QGIS."""
    def __init__(self, parent):
        super().__init__(parent)
        from qgis.utils import iface
        self.project = parent.project
        self.bindings = {}
        self.window = iface.mainWindow() if iface is not None else None
        if self.window is not None:
            self.window.installEventFilter(self)
        app = QApplication.instance()
        # Un filtre global oblige SIP à convertir les destinataires de tous
        # les événements Qt, y compris les objets internes en destruction.
        app.focusChanged.connect(self.focus_changed)
        for widget in app.allWidgets():
            if widget.inherits('QgsAttributeTableDialog'):
                self.install(widget)

    def eventFilter(self, watched, event):
        # Une table ancrée peut être affichée sans prendre le focus.
        if event.type() == QEvent.ChildPolished and isinstance(event.child(), QDockWidget):
            QTimer.singleShot(0, self.install_docked)
        return False

    def install_docked(self):
        if self.window is None or sip.isdeleted(self.window):
            return
        for dock in self.window.findChildren(QDockWidget):
            widget = dock.widget()
            if widget and widget.inherits('QgsAttributeTableDialog'):
                self.install(widget)

    def focus_changed(self, previous, widget):
        while widget is not None:
            if widget.inherits('QgsAttributeTableDialog'):
                self.install(widget)
                return
            widget = widget.parentWidget()

    def install(self, table):
        key = sip.unwrapinstance(table)
        if key in self.bindings:
            return
        original = table.findChild(QAction, 'mActionAddFeature')
        if not original:
            return
        bar = next((b for b in table.findChildren(QToolBar) if original in b.actions()), None)
        dual = next((sip.cast(w, QgsDualView) for w in table.findChildren(QWidget)
                     if w.inherits('QgsDualView')), None)
        if bar is None or dual is None or dual.masterModel() is None:
            return
        layer = dual.masterModel().layer()
        if not eligible(self.project, layer):
            return
        title = "Ajouter une entité par formulaire…"
        family = QgsDataSourceUri(layer.source()).table()
        if family in ROOT_EXTENTS:
            title = "Ajouter une fiche sans emprise…"
        elif layer.isSpatial():
            title = "Dessiner une entité sur la carte…"
        elif family in SUPPORTS:
            title = "Comment créer un composant géographique ?"
        action = QAction(original.icon(), title, bar)
        action.setObjectName('gemapi_table_add')
        action.setShortcutContext(original.shortcutContext())
        action.setShortcuts(original.shortcuts())
        original.setShortcuts([])
        action.triggered.connect(lambda: create(self.project, layer))

        def sync():
            action.setEnabled(original.isEnabled())

        original.changed.connect(sync)
        bar.insertAction(original, action)
        bar.removeAction(original)
        sync()
        self.bindings[key] = bar, original, action, sync
        table.destroyed.connect(lambda: self.bindings.pop(key, None))

    def close(self):
        QApplication.instance().focusChanged.disconnect(self.focus_changed)
        if self.window is not None and not sip.isdeleted(self.window):
            self.window.removeEventFilter(self)
        self.window = None
        for bar, original, action, sync in self.bindings.values():
            if any(sip.isdeleted(obj) for obj in (bar, original, action)):
                continue
            original.changed.disconnect(sync)
            original.setShortcuts(action.shortcuts())
            bar.insertAction(action, original)
            bar.removeAction(action)
            action.deleteLater()
        self.bindings.clear()
