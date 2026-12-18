"""Commandes Desktop de l'extension complémentaire."""
from pathlib import Path
import sqlite3

from qgis import utils
from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (QAction, QFileDialog, QInputDialog, QMenu, QMessageBox,
                                QProgressDialog, QToolBar, QToolButton)


class QFieldPlugin:
    menu_name = 'gemapi-qfield'
    toolbar_name = 'gemapi_qgis_toolbar'

    def __init__(self, iface):
        self.iface = iface
        self.window = iface.mainWindow()
        self.actions = []

    def initGui(self):
        menu_icon = QIcon()
        self.menu = QMenu(self.menu_name, self.window)
        for label, callback in (
                ('Préparer un projet terrain…', self.export_project),
                ('Réintégrer une collecte…', self.import_project)):
            action = QAction(menu_icon, label, self.window)
            action.setObjectName(f"gemapi_qfield_{callback.__name__}")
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
        self.button.setText('QField')
        self.button.setToolTip(self.menu_name)
        self.button.setObjectName("gemapi_qfield_menu")
        self.button.setIcon(menu_icon if not menu_icon.isNull()
                            else QgsApplication.getThemeIcon('/mActionMapTips.svg'))
        self.button.setMenu(self.menu)
        self.button.setPopupMode(QToolButton.InstantPopup)
        self.toolbar_action = self.toolbar.addWidget(self.button)
        self.toolbar.show()

        project = QgsProject.instance()
        self.availability = QTimer(self.window)
        self.availability.setSingleShot(True)
        self.availability.timeout.connect(self.update_availability)
        self.project_signals = (project.cleared, project.readProject, project.layersAdded, project.layersRemoved)
        for signal in self.project_signals:
            signal.connect(self.schedule_availability)
        self.update_availability()

    def schedule_availability(self, *_):
        self.availability.start(0)

    def desktop_available(self):
        return (utils.isPluginLoaded('gemapi_qgis')
                and utils.pluginMetadata('gemapi_qgis', 'version') == '0.9.46')

    def update_availability(self):
        enabled = False
        if self.desktop_available():
            from gemapi_qgis.project_context import current
            enabled = current(QgsProject.instance()).path is not None
        self.button.setEnabled(enabled)
        for action in self.actions:
            action.setEnabled(enabled)

    def unload(self):
        if not self.actions:
            return
        for signal in self.project_signals:
            signal.disconnect(self.schedule_availability)
        self.availability.stop()
        self.availability.deleteLater()
        for action in self.actions:
            self.iface.removePluginMenu(self.menu_name, action)
            action.deleteLater()
        self.actions.clear()
        self.toolbar.removeAction(self.toolbar_action)
        self.toolbar_action.deleteLater()
        self.button.deleteLater()
        self.menu.deleteLater()
        if not self.toolbar.actions():
            self.window.removeToolBar(self.toolbar)
            self.toolbar.setParent(None)
            self.toolbar.deleteLater()

    def context(self):
        if not self.desktop_available():
            raise ValueError('Activez gemapi-qgis 0.9.46 pour le modèle 919. '
                             'Terminez les anciennes missions avec leurs extensions de départ.')
        from .package import require_exchange_model
        require_exchange_model()
        from gemapi_qgis.project_context import current, layer_path
        from gemapi_qgis.photo_paths import project_root
        from gemapi_qgis.native_edit import ensure_saved
        project = QgsProject.instance()
        context = current(project)
        if not context.path:
            raise ValueError(context.reason or 'Ouvrez un projet GEMAPI 919.')
        anchor = next(layer for layer in project.mapLayers().values()
                      if layer.providerType() == 'spatialite' and layer_path(layer, project) == context.path)
        ensure_saved(anchor)
        root = project_root()
        if root is None:
            raise ValueError('Enregistrez le QGZ et son dossier avant le transfert.')
        return context.path, root, anchor

    def make_permanent(self, source):
        from gemapi_qgis.photo_paths import project_file
        from gemapi_qgis.project_open import open_in_qgis
        from gemapi_qgis.session_data import local_author, set_local_author
        from gemapi_qgis.spatialite import connect
        from contextlib import closing
        from .permanent import copy_demo, existing_demo, require_saved_demo
        main = utils.plugins['gemapi_qgis']
        project = QgsProject.instance()
        if QMessageBox.question(self.window, 'Conserver Montagny',
                                'Créer une copie permanente du projet ouvert pour cette mission ?',
                                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Yes) != QMessageBox.Yes:
            return False
        require_saved_demo(main, project)
        parent = QFileDialog.getExistingDirectory(self.window, 'Dossier parent de la copie de Montagny')
        if not parent:
            return False
        name, ok = QInputDialog.getText(self.window, 'Conserver Montagny', 'Nom du dossier', text='Montagny')
        if not ok:
            return False
        name = name.strip()
        if not name or Path(name).name != name or name in ('.', '..') or any(char in name for char in '\\:'):
            raise ValueError('Saisissez un nom de dossier simple.')
        destination = Path(parent) / name
        existing = existing_demo(destination)
        author = local_author(source)
        if existing:
            choice = QMessageBox(QMessageBox.Question, 'Copie permanente de Montagny',
                                 'Ce dossier contient déjà une copie permanente de Montagny.', parent=self.window)
            reuse = choice.addButton('Utiliser le projet existant', QMessageBox.AcceptRole)
            replace = choice.addButton('Remplacer par une nouvelle démonstration', QMessageBox.ActionRole)
            choice.addButton(QMessageBox.Cancel)
            choice.setDefaultButton(reuse)
            choice.exec()
            if choice.clickedButton() == reuse:
                if author and not local_author(existing.database):
                    with closing(connect(existing.database, readonly=True)) as db:
                        if db.execute('SELECT 1 FROM techniciens WHERE id=? AND actif=1', (author,)).fetchone():
                            set_local_author(existing.database, author)
                return open_in_qgis(self.iface, existing.project)
            if choice.clickedButton() != replace:
                return False
            missions = (' Le dossier contient des missions. Pour réintégrer un retour déjà en circulation, '
                        'ouvrez le projet de sauvegarde avec ses bordereaux.' if existing.has_missions else '')
            if QMessageBox.question(
                    self.window, 'Confirmer le remplacement de Montagny',
                    'Une nouvelle copie du projet ouvert prendra cette place. La copie précédente, avec ses '
                    'données et photographies, sera conservée intégralement dans un dossier de sauvegarde voisin.'
                    + missions + '\n\nVous pouvez annuler et choisir une autre destination.',
                    QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) != QMessageBox.Yes:
                return False
        previous_author = local_author(existing.database) if existing else None
        qgz, saved = copy_demo(source, project_file(), destination, replace=existing)
        if saved:
            if previous_author:
                set_local_author(saved / existing.database.name, previous_author)
            QMessageBox.information(self.window, 'Montagny sauvegardé',
                                    f'La copie précédente complète est conservée dans ce dossier.\n{saved}')
        set_local_author(qgz.parent / source.name, author or '')
        return open_in_qgis(self.iface, qgz)

    def export_project(self):
        try:
            from gemapi_qgis.demo_storage import recognized
            from gemapi_qgis.session_data import local_author
            from .package import prepare_mission
            from .preparation import DepartureDialog, PreparationCancelled
            source, root, _ = self.context()
            if recognized(source.parent):
                if not self.make_permanent(source):
                    return
                source, root, _ = self.context()
            dialog = DepartureDialog(self.window, source, root, self.iface.mapCanvas())
            if not dialog.exec():
                return
            progress = QProgressDialog('Lecture du projet', 'Annuler', 0, 0, self.window)
            progress.setWindowTitle(self.menu_name)
            progress.setWindowModality(Qt.WindowModal)
            progress.setMinimumDuration(0)
            progress.show()

            def checkpoint(label):
                if label != progress.labelText():
                    progress.setLabelText(label)
                QgsApplication.processEvents()
                if progress.wasCanceled():
                    raise PreparationCancelled()

            try:
                path = prepare_mission(source, root, local_author(source), dialog.title.text(),
                                       progress=checkpoint, **dialog.options)
            except PreparationCancelled:
                return
            finally:
                progress.close()
            QMessageBox.information(self.window, self.menu_name, f'Transférez ce ZIP vers QField.\n{path}')
        except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.critical(self.window, self.menu_name, str(exc))

    def choose_return(self):
        choice = QMessageBox(QMessageBox.Question, self.menu_name,
                             'Choisissez le format de la collecte retournée.', parent=self.window)
        zip_button = choice.addButton('ZIP QField…', QMessageBox.AcceptRole)
        folder_button = choice.addButton('Dossier QField…', QMessageBox.AcceptRole)
        choice.addButton(QMessageBox.Cancel)
        choice.exec()
        if choice.clickedButton() == zip_button:
            name, _ = QFileDialog.getOpenFileName(self.window, 'ZIP retourné depuis QField', '', 'Collecte QField (*.zip)')
            return name
        if choice.clickedButton() == folder_button:
            return QFileDialog.getExistingDirectory(self.window, 'Dossier complet exporté depuis QField')
        return None

    def import_project(self):
        try:
            from .package import locate_receipt, open_return
            source, root, anchor = self.context()
            selected = self.choose_return()
            if not selected:
                return
            with open_return(selected) as folder:
                receipt = locate_receipt(root, folder)
                if receipt is None:
                    name, _ = QFileDialog.getOpenFileName(
                        self.window, 'Bordereau introuvable · sélectionner le bordereau de cette mission',
                        str(root), 'Bordereau GEMAPI (*.json)')
                    if not name:
                        return
                    receipt = Path(name)
                self.return_collection(source, root, anchor, folder, receipt)
        except (ValueError, TypeError, KeyError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.critical(self.window, self.menu_name, str(exc))

    def return_collection(self, source, root, anchor, folder, receipt):
        from gemapi_qgis.native_edit import ensure_saved
        from gemapi_qgis.project_context import layer_path
        from gemapi_qgis.session_data import business_table, local_author
        from .heritage import FAMILIES
        from .transfer import integrate, preview
        anchor_source = anchor.source()
        plan = preview(source, root, folder, receipt)
        if plan.conflicts or plan.errors or not plan.steps:
            QMessageBox.information(self.window, 'Bilan de réintégration', plan.summary())
            return
        box = QMessageBox(QMessageBox.Question, 'Bilan de réintégration', plan.summary(), parent=self.window)
        label = 'Confirmer la reprise et réintégrer le lot' if plan.recoveries else 'Réintégrer le lot'
        apply = box.addButton(label, QMessageBox.AcceptRole)
        cancel = box.addButton('Annuler', QMessageBox.RejectRole)
        if plan.recoveries:
            box.setTextFormat(Qt.PlainText)
            box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() != apply:
            return
        actor = local_author(source)
        integrate(source, root, folder, receipt, actor, plan, accept_recoveries=bool(plan.recoveries),
                  ensure_saved=lambda: ensure_saved(anchor, anchor_source))
        changed = {step['table'] for step in plan.steps}
        if 'prestations' in changed:
            changed.update(('prestations_fiches', 'prestations_carte'))
        project = QgsProject.instance()
        for layer in project.mapLayers().values():
            if (layer.providerType() == 'spatialite' and layer_path(layer, project) == source
                    and business_table(QgsDataSourceUri(layer.source())) in changed):
                layer.reload()
                layer.updateExtents(True)
                layer.triggerRepaint()
        main = utils.plugins.get('gemapi_qgis')
        if main and main.session:
            main.session.invalidate_native()
            main._refresh_saved_forms(source)
        if changed.intersection((*FAMILIES, 'photos')):
            from gemapi_qgis.surveillance import events
            events.changed.emit(str(source))
        self.iface.mapCanvas().refresh()
        QMessageBox.information(self.window, 'Collecte réintégrée', 'Les écritures du bilan ont été enregistrées.')
