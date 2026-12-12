"""Commandes Desktop de l'extension complémentaire."""
from pathlib import Path
import sqlite3

from qgis import utils
from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, QgsSettings
from qgis.PyQt.QtWidgets import (QAction, QFileDialog, QInputDialog, QMenu, QMessageBox, QToolBar, QToolButton)


class TerrainPlugin:
    menu_name = 'GEMAPI Terrain'
    toolbar_name = 'gemapi_qgis_toolbar'

    def __init__(self, iface):
        self.iface = iface
        self.window = iface.mainWindow()

    def initGui(self):
        self.menu = QMenu(self.menu_name, self.window)
        self.actions = []
        for label, callback in (
                ('Préparer un projet terrain…', self.export_project),
                ('Réintégrer une collecte…', self.import_project)):
            action = QAction(label, self.window)
            action.triggered.connect(callback)
            self.iface.addPluginToMenu(self.menu_name, action)
            self.menu.addAction(action)
            self.actions.append(action)
        self.toolbar = self.window.findChild(QToolBar, self.toolbar_name)
        if self.toolbar is None:
            self.toolbar = QToolBar('gemapi-qgis', self.window)
            self.toolbar.setObjectName(self.toolbar_name)
            self.window.addToolBar(self.toolbar)
        self.button = QToolButton(self.toolbar)
        self.button.setText('Terrain')
        self.button.setToolTip(self.menu_name)
        self.button.setIcon(QgsApplication.getThemeIcon('/mActionMapTips.svg'))
        self.button.setMenu(self.menu)
        self.button.setPopupMode(QToolButton.InstantPopup)
        self.toolbar_action = self.toolbar.addWidget(self.button)
        self.toolbar.show()

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.menu_name, action)
            action.deleteLater()
        self.toolbar.removeAction(self.toolbar_action)
        self.toolbar_action.deleteLater()
        self.button.deleteLater()
        self.menu.deleteLater()
        if not self.toolbar.actions():
            self.window.removeToolBar(self.toolbar)
            self.toolbar.setParent(None)
            self.toolbar.deleteLater()

    def context(self):
        if not utils.isPluginLoaded('gemapi_qgis') or utils.pluginMetadata('gemapi_qgis', 'version') != '0.9.18':
            raise ValueError('Activez gemapi-qgis 0.9.18 dans QGIS.')
        from gemapi_qgis.project_context import current, layer_path
        from gemapi_qgis.photo_paths import project_root
        from gemapi_qgis.native_edit import ensure_saved
        project = QgsProject.instance()
        context = current(project)
        if not context.path:
            raise ValueError(context.reason or 'Ouvrez un projet GEMAPI 908.')
        anchor = next(layer for layer in project.mapLayers().values()
                      if layer.providerType() == 'spatialite' and layer_path(layer, project) == context.path)
        ensure_saved(anchor)
        root = project_root()
        if root is None:
            raise ValueError('Enregistrez le QGZ et son dossier avant le transfert.')
        return context.path, root, anchor

    def export_project(self):
        try:
            from gemapi_qgis.demo_storage import root_path
            from gemapi_qgis.session_data import local_author
            from .package import prepare
            source, root, _ = self.context()
            if source.is_relative_to(root_path()):
                raise ValueError('La démo temporaire disparaît à la fermeture. Ouvrez une copie durable du dossier '
                                 'Montagny pour préparer un aller-retour.')
            collector, ok = QInputDialog.getText(self.window, self.menu_name, 'Nom de l’agent terrain', text=local_author())
            if not ok:
                return
            name, _ = QFileDialog.getSaveFileName(self.window, 'Choisir le nom du ZIP terrain',
                                                   str(root.with_name(root.name + '-terrain.zip')), 'Projet QField (*.zip)')
            if not name:
                return
            path = Path(name).with_suffix('.zip')
            destination, receipt = prepare(source, root, path.with_suffix(''), collector, zip_path=path)
            QgsSettings().setValue('gemapi_terrain/dernier_bordereau', str(receipt))
            QMessageBox.information(self.window, self.menu_name,
                                    f'Transférez le ZIP vers QField.\n{path}\n\n'
                                    f'Conservez ce bordereau au bureau.\n{receipt}\n\n'
                                    f'Copie autonome préparée dans {destination}.')
        except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.critical(self.window, self.menu_name, str(exc))

    def import_project(self):
        try:
            from gemapi_qgis.native_edit import ensure_saved
            from gemapi_qgis.project_context import layer_path
            from gemapi_qgis.session_data import business_table, local_author
            from .transfer import integrate, preview
            source, root, anchor = self.context()
            anchor_source = anchor.source()
            folder = QFileDialog.getExistingDirectory(self.window, 'Dossier complet exporté depuis QField')
            if not folder:
                return
            receipt, _ = QFileDialog.getOpenFileName(self.window, 'Bordereau conservé au départ',
                                                     QgsSettings().value('gemapi_terrain/dernier_bordereau', '', type=str),
                                                     'Bordereau de départ (*.reception.json)')
            if not receipt:
                return
            plan = preview(source, root, folder, receipt)
            if plan.conflicts or plan.errors or not plan.steps:
                QMessageBox.information(self.window, 'Bilan de réintégration', plan.summary())
                return
            box = QMessageBox(QMessageBox.Question, 'Bilan de réintégration', plan.summary(), parent=self.window)
            apply = box.addButton('Réintégrer le lot', QMessageBox.AcceptRole)
            box.addButton('Annuler', QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() != apply:
                return
            actor = local_author()
            journal = integrate(source, root, folder, receipt, actor, plan,
                                ensure_saved=lambda: ensure_saved(anchor, anchor_source))
            project = QgsProject.instance()
            for layer in project.mapLayers().values():
                if (layer.providerType() == 'spatialite' and layer_path(layer, project) == source
                        and business_table(QgsDataSourceUri(layer.source())) in
                        ('photos', 'prestations', 'prestations_fiches', 'prestations_carte')):
                    layer.reload()
                    layer.updateExtents(True)
                    layer.triggerRepaint()
            main = utils.plugins.get('gemapi_qgis')
            if main and main.session:
                main.session.invalidate_native()
                main._refresh_saved_forms(source)
            self.iface.mapCanvas().refresh()
            QMessageBox.information(self.window, 'Collecte réintégrée', str(journal))
        except (ValueError, TypeError, KeyError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.critical(self.window, self.menu_name, str(exc))
