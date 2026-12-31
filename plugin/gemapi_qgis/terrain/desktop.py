"""Commandes terrain du menu Extensions de l’édition active."""
from pathlib import Path
import sqlite3

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QFileDialog, QInputDialog, QMessageBox, QProgressDialog


class TerrainCommands:
    def __init__(self, plugin):
        self.plugin = plugin
        self.iface = plugin.iface
        self.window = self.iface.mainWindow()

    def context(self):
        from .package import require_exchange_model
        require_exchange_model()
        from ..project_context import current, layer_path
        from ..photo_paths import project_root
        from ..native_edit import ensure_saved
        project = QgsProject.instance()
        context = current(project)
        if not context.path:
            raise ValueError(context.reason or 'Ouvrez un projet GEMAPI 926.')
        anchor = next(layer for layer in project.mapLayers().values()
                      if layer.providerType() == 'spatialite' and layer_path(layer, project) == context.path)
        ensure_saved(anchor, for_write=False)
        root = project_root()
        if root is None:
            raise ValueError('Enregistrez le QGZ et son dossier avant le transfert.')
        return context.path, root, anchor

    def make_permanent(self, source):
        from ..photo_paths import project_file
        from ..project_open import open_in_qgis
        from ..session_data import local_author, set_local_author
        from ..spatialite import connect
        from contextlib import closing
        from .permanent import copy_demo, existing_demo, require_saved_demo
        project = QgsProject.instance()
        if QMessageBox.question(self.window, 'Conserver Montagny',
                                'Créer une copie permanente du projet ouvert pour cette mission ?',
                                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Yes) != QMessageBox.Yes:
            return False
        require_saved_demo(self.plugin, project)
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
            from ..demo_storage import recognized
            from ..session_data import local_author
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
            progress.setWindowTitle(self.plugin.menu_name)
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
            QMessageBox.information(self.window, self.plugin.menu_name, f'Transférez ce ZIP vers QField.\n{path}')
        except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.critical(self.window, self.plugin.menu_name, str(exc))

    def choose_return(self):
        choice = QMessageBox(QMessageBox.Question, self.plugin.menu_name,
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
            from ..native_edit import DERIVED_PROJECT_MESSAGE
            from ..project_context import is_derived_database
            from .package import locate_receipt, open_return
            source, root, anchor = self.context()
            if is_derived_database(source, QgsProject.instance()):
                raise ValueError(DERIVED_PROJECT_MESSAGE)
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
            QMessageBox.critical(self.window, self.plugin.menu_name, str(exc))

    def return_collection(self, source, root, anchor, folder, receipt):
        from ..cartography import sector_database
        from ..native_edit import ensure_saved, reload_saved_layer
        from ..project_context import layer_path
        from ..session_data import business_table, local_author
        from .heritage import FAMILIES
        from .transfer import integrate, preview
        anchor_source = anchor.source()
        plan = preview(source, root, folder, receipt)
        if plan.conflicts or plan.errors or not plan.steps:
            QMessageBox.information(self.window, 'Bilan de réintégration', plan.summary())
            return
        box = QMessageBox(QMessageBox.Question, 'Bilan de réintégration', plan.summary(), parent=self.window)
        if plan.sections and plan.recoveries:
            label = 'Confirmer le bilan et réintégrer le lot'
        elif plan.sections:
            label = 'Confirmer les bornes et réintégrer le lot'
        else:
            label = 'Confirmer la reprise et réintégrer le lot' if plan.recoveries else 'Réintégrer le lot'
        apply = box.addButton(label, QMessageBox.AcceptRole)
        cancel = box.addButton('Annuler', QMessageBox.RejectRole)
        if plan.recoveries or plan.sections:
            box.setTextFormat(Qt.PlainText)
            box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() != apply:
            return
        actor = local_author(source)
        integrate(source, root, folder, receipt, actor, plan, accept_recoveries=bool(plan.recoveries),
                  accept_sections=bool(plan.sections),
                  ensure_saved=lambda: ensure_saved(anchor, anchor_source))
        changed = {step['table'] for step in plan.steps}
        if changed & {'prestations', 'digues'}:
            changed.update(('prestations_fiches', 'prestations_carte'))
        if 'digues' in changed:
            changed.add('desordres')
        project = QgsProject.instance()
        for layer in project.mapLayers().values():
            if (layer.providerType() == 'spatialite' and layer_path(layer, project) == source
                    and business_table(QgsDataSourceUri(layer.source())) in changed):
                reload_saved_layer(layer, update_extents=True)
            elif ('digues' in changed and layer.providerType() == 'virtual' and sector_database(layer.source())
                  and layer_path(layer, project) == source):
                reload_saved_layer(layer, update_extents=True)
        if self.plugin.session:
            self.plugin.session.invalidate_native()
            self.plugin._refresh_saved_forms(source)
            self.plugin._layouts_saved(changed, source)
        if changed.intersection((*FAMILIES, 'photos')):
            from ..surveillance import events
            events.changed.emit(str(source))
        self.iface.mapCanvas().refresh()
        QMessageBox.information(self.window, 'Collecte réintégrée', 'Les écritures du bilan ont été enregistrées.')
