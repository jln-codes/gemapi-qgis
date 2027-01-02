"""QGIS entry point for prestation management and reports."""
from contextlib import closing
from pathlib import Path
from sqlite3 import Error as SqlError
import traceback
from uuid import UUID

from qgis.PyQt import uic
from qgis.PyQt.QtCore import QEvent, QFileSystemWatcher, QObject, Qt, QTimer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QDockWidget, QInputDialog, QMenu, QMessageBox, QSizePolicy, QTextBrowser, QToolBar, QToolButton
from qgis.core import QgsDataSourceUri, QgsMessageLog, QgsProject, Qgis

from .browser_connection import refresh_browser, register_project_databases
from .creation import CreationDialog
from qgis.gui import QgsGui

from .management import ManageDialog
from .window_geometry import CompactHomePositioner, reveal, window_alive
from .perf import profiled
from .session_data import SessionData
from .session_data import ANCHORS, _connection_info, business_table, local_author, set_local_author, source_path, writable_database
from .permissions import prestation_permissions
from .native_edit import DERIVED_PROJECT_MESSAGE, NativeEditing, EDIT_SESSION_MESSAGE, reload_saved_layer
from .native_layouts import TRIGGERS, refresh_content, synchronize
from .spatialite import connect, create_technician, technician_name


_active_plugin = None


def resolve_map_prestation(project, layer_id, prestation_id):
    """Accept only a business UUID from this project's prestation view."""
    layer = project.mapLayer(str(layer_id))
    if layer is None or not layer.isValid() or layer.providerType() != "spatialite":
        raise ValueError("La couche de prestation n'est plus disponible.")
    uri = QgsDataSourceUri(layer.source())
    if business_table(uri) != "prestations_carte":
        raise ValueError("Cette action est réservée à prestations_carte.")
    if source_path(uri, project) != _connection_info(project):
        raise ValueError("La couche utilise une autre connexion SpatiaLite.")
    return str(UUID(str(prestation_id)))


def dispatch_map_edit(iface, layer_id, prestation_id):
    """Entry point for the three explicit prestations_carte QGIS actions."""
    try:
        plugin = _active_plugin
        if plugin is None or plugin.iface is not iface or plugin._unloading:
            raise ValueError("Le plugin gemapi-qgis n'est pas actif.")
        from .project_context import current
        project = QgsProject.instance()
        if current(project).path is None:
            return None
        uid = resolve_map_prestation(project, layer_id, prestation_id)
        return plugin.open_prestation(uid, origin="map")
    except Exception as error:
        if hasattr(iface, "messageBar"):
            message = (str(error) if isinstance(error, ValueError) else
                       "Impossible d'ouvrir la prestation. Vérifiez la connexion SpatiaLite.")
            iface.messageBar().pushMessage("gemapi-qgis", message,
                                           level=Qgis.Warning, duration=12)
        return None


TOOLBAR_NAME = "gemapi_qgis_toolbar"

class SigMilieuxUX(QObject):
    menu_name = "gemapi-qgis"

    @profiled("plugin.init")
    def __init__(self, iface):
        super().__init__()
        self.iface = iface
        self.action = None
        self.toolbar = None
        self.reparent_dialog = None
        self.browser_action = None
        self.logo_action = None
        self.author_action = None
        self.regeneration_action = None
        self.recreation_action = None
        self.layouts_timer = None
        self._layout_changes = set()
        self._layouts_pending = False
        self.terrain = None
        self.terrain_actions = []
        self.help_dock = None
        self.home = None
        self._home_positioner = None
        self.manage = None
        self.creation = None
        # BEGIN GEMAPI
        self.assistant = None
        # END GEMAPI
        self.report = None
        self.surveillance = None
        self.surveillance_actions = []
        self._creation_origin = None
        self._unloading = False
        self._releasing_forms = False
        self._map_after_save = False
        self._switching_windows = False
        self._window_timer = QTimer(self, singleShot=True)
        self._window_timer.timeout.connect(self._sync_action_state)
        self._last_functional = None
        self.session = SessionData(fixed=True)
        self.context = None
        self._retired_forms = set()
        self._discard_confirmed = False
        self.demo = None
        self._watched_layers = {}
        self.browser_timer = None
        self.native_editing = None
        self._forms_presentation = None

    @profiled("plugin.init_gui")
    def initGui(self):
        global _active_plugin
        if self.action is not None:
            return
        _active_plugin = self
        from .patrimony_forms import activate
        self._forms_presentation = activate()
        self.native_editing = NativeEditing(
            lambda message: self.iface.messageBar().pushMessage("gemapi-qgis", message, level=Qgis.Critical),
            self._native_saved, self.session.project, committed=self._layouts_saved)

        self.layouts_timer = QTimer(self)
        self.layouts_timer.setSingleShot(True)
        self.layouts_timer.timeout.connect(self._sync_layouts)
        self.browser_timer = QTimer(self.iface.mainWindow())
        self.browser_timer.setSingleShot(True)
        self.browser_timer.timeout.connect(self._refresh_project)
        self.files = QFileSystemWatcher(self)
        self.files.fileChanged.connect(self._schedule_browser_update)
        self.files.directoryChanged.connect(self._schedule_browser_update)
        self.session.project.aboutToBeCleared.connect(self._project_closing)
        self.session.project.layersRemoved.connect(self._schedule_browser_update)
        self.session.project.fileNameChanged.connect(self._schedule_browser_update)
        self.session.project.layersAdded.connect(self._watch_layers)
        self.session.project.layersWillBeRemoved["QStringList"].connect(self._unwatch_layers)
        self._watch_layers(self.session.project.mapLayers().values())
        from .demo_lifetime import lifetime
        self.demo = lifetime()
        self.session.project.readProject.connect(self._schedule_browser_update)
        self.session.project.layersAdded.connect(self._schedule_browser_update)

        metadata = Path(__file__).with_name("metadata.txt").read_text(encoding="utf-8")
        version = next((line.partition("=")[2].strip() for line in metadata.splitlines()
                        if line.startswith("version=")), "inconnue")
        QgsMessageLog.logMessage(
            f"Plugin chargé : version {version} ; chemin {Path(__file__).resolve()}",
            "gemapi-qgis", Qgis.Info)
        icon = QIcon(str(Path(__file__).parent / "icons" / "icon.png"))
        self.action = QAction(icon, "", self.iface.mainWindow())
        self.action.setObjectName("gemapi_qgis_home")
        self.action.setToolTip(self.menu_name)
        self.action.setCheckable(True)
        self.action.triggered.connect(self._toggle_interface)
        self.author_action = QAction("Technicien actif…", self.iface.mainWindow())
        self.author_action.setObjectName("gemapi_qgis_author_action")
        self.author_action.triggered.connect(self.set_author)
        self.iface.addPluginToMenu(self.menu_name, self.author_action)
        self.browser_action = QAction("Afficher la base dans l’explorateur", self.iface.mainWindow())
        self.browser_action.setObjectName("gemapi_qgis_browser_action")
        self.browser_action.triggered.connect(lambda: self._register_browser_connections(reveal=True))
        self.iface.addPluginToMenu(self.menu_name, self.browser_action)
        from .report_logo import choose_logo
        self.logo_action = QAction("Choisir le logo des rapports…", self.iface.mainWindow())
        self.logo_action.setObjectName("gemapi_qgis_logo_action")
        self.logo_action.triggered.connect(lambda: choose_logo(self.iface.mainWindow()))
        self.iface.addPluginToMenu(self.menu_name, self.logo_action)
        self.regeneration_action = QAction("Régénérer le projet maître…", self.iface.mainWindow())
        self.regeneration_action.setObjectName("gemapi_qgis_regeneration_action")
        self.regeneration_action.triggered.connect(self._regenerate_project)
        self.iface.addPluginToMenu(self.menu_name, self.regeneration_action)
        self.recreation_action = QAction("Créer un projet depuis une base existante…", self.iface.mainWindow())
        self.recreation_action.setObjectName("gemapi_qgis_recreation_action")
        self.recreation_action.triggered.connect(self._recreate_project)
        self.iface.addPluginToMenu(self.menu_name, self.recreation_action)
        from .terrain.desktop import TerrainCommands
        self.terrain = TerrainCommands(self)
        for label, callback in (
                ("Préparer un projet terrain…", self.terrain.export_project),
                ("Réintégrer une collecte…", self.terrain.import_project)):
            action = QAction(label, self.iface.mainWindow())
            action.setObjectName(f"{__package__}_{callback.__name__}")
            action.triggered.connect(callback)
            self.iface.addPluginToMenu(self.menu_name, action)
            self.terrain_actions.append(action)
        window = self.iface.mainWindow()
        self.toolbar = window.findChild(QToolBar, TOOLBAR_NAME)
        if self.toolbar is None:
            self.toolbar = QToolBar(self.menu_name, window)
            self.toolbar.setObjectName(TOOLBAR_NAME)
            window.addToolBar(self.toolbar)
        self.toolbar.setToolButtonStyle(Qt.ToolButtonIconOnly)
        self.toolbar.addAction(self.action)
        button = self.toolbar.widgetForAction(self.action)
        if isinstance(button, QToolButton):
            menu = QMenu(button)
            menu.aboutToShow.connect(lambda: self._window_menu(menu))
            button.setMenu(menu)
            button.setPopupMode(QToolButton.MenuButtonPopup)
        self.toolbar.show()
        self._refresh_project()

    def _schedule_browser_update(self, *args):
        if not self._unloading:
            self.browser_timer.start(80)

    def _watch_layers(self, layers):
        for layer in layers:
            layer.dataSourceChanged.connect(self._schedule_browser_update)
            self._watched_layers[layer.id()] = layer

    def _unwatch_layers(self, identifiers):
        for identifier in identifiers:
            layer = self._watched_layers.pop(identifier, None)
            if layer is not None:
                layer.dataSourceChanged.disconnect(self._schedule_browser_update)

    def _release_forms(self):
        from sys import modules
        self._releasing_forms = True
        try:
            self.close_reparent(invalidate=True)
            for module in ("secteurs", "surveillance"):
                actions = modules.get(__package__ + "." + module)
                if actions is not None:
                    actions.close_dialogs()
            self._release_primary_forms()
        finally:
            self._releasing_forms = False

    def _release_primary_forms(self):
        if self.creation is not None:
            form = self.creation
            if not self._discard_confirmed and form.has_draft():
                # La fermeture native est déjà effective. Garder les saisies
                # visibles si leur abandon n’a pas été explicitement confirmé.
                self.creation = None
                self._keep_retired(form)
            else:
                self._dispose_creation()
        for field in ("assistant", "report", "manage"):
            form = getattr(self, field)
            if form is None:
                continue
            setattr(self, field, None)
            # BEGIN GEMAPI
            if field == "assistant":
                if form.has_draft_data():
                    self._keep_retired(form)
                    continue
                form.cancel_request()
            # END GEMAPI
            if field == "report":
                form.shutdown()
            else:
                form.close()
            form.deleteLater()
        self._creation_origin = None
        self._map_after_save = False
        self._last_functional = self.home

    def _keep_retired(self, form):
        self._retired_forms.add(form)
        form.finished.connect(lambda _, f=form: self._forget_retired(f))
        form.destroyed.connect(lambda *_, f=form: self._retired_forms.discard(f))
        form.retire()

    def _forget_retired(self, form):
        self._retired_forms.discard(form)
        form.deleteLater()

    def _project_closing(self):
        self.layouts_timer.stop()
        self._layout_changes.clear()
        self._layouts_pending = False
        visible = any(window_alive(w) and w.isVisible() for w in
                      (self.creation, self.assistant, self.manage, self.report))
        project = self.session.project
        self._release_forms()
        self.session.close()
        self.session = SessionData(project, fixed=True)
        self.context = None
        if visible and self.home is not None:
            self._show_home()
        self._schedule_browser_update()

    def _refresh_project(self):
        from .project_context import current, is_derived_database
        project = self.session.project
        context = current(project)
        self.native_editing.sync_layers(project.mapLayers().values())
        watched = set(self.files.files()) | set(self.files.directories())
        desired = {str(context.path)} if context.path is not None else set()
        if watched - desired:
            self.files.removePaths(sorted(watched - desired))
        if desired - watched:
            self.files.addPaths(sorted(desired - watched))
        if self.context != context:
            if self.context is not None and self.context.path is not None:
                self._project_closing()
            self.context = context
            if context.path is not None:
                self._layouts_pending = True
                self.layouts_timer.start(0)
            if context.path is not None and not self._temporary_database():
                self._register_browser_connections()
        active = context.path is not None
        writable = active and writable_database(context.path)
        author_name = None
        if active:
            try:
                with closing(connect(context.path, readonly=True)) as db:
                    author_name = technician_name(db, local_author(context.path), active=True)
            except (OSError, SqlError, ValueError):
                pass
        self.author_action.setEnabled(active)
        self.logo_action.setEnabled(active)
        self.regeneration_action.setEnabled(active and Path(project.fileName()).suffix.lower() == ".qgz"
                                            and not is_derived_database(context.path, project))
        for action in self.terrain_actions:
            action.setEnabled(active)
        self.author_action.setText("Technicien actif…" + (" · " + author_name if author_name else ""))
        self.browser_action.setEnabled(active and not self._temporary_database())
        if self.home is not None:
            self.home.prestationsGroup.setVisible(active)
            self.home.surveillanceGroup.setVisible(active)
            self.home.projectGroup.setVisible(not active)
            for button in (self.home.newBaseButton, self.home.openBaseButton, self.home.demoButton):
                button.setVisible(not active)
            for button in (self.home.manageButton, self.home.reportButton, self.home.assistantButton, self.home.surveillanceButton):
                button.setVisible(active)
            self.home.reorganizeButton.setVisible(active)
            self.home.reorganizeButton.setEnabled(writable)
            self.home.createButton.setVisible(active)
            self.home.createButton.setEnabled(writable)
            identity = ("Technicien actif : " + author_name if author_name
                        else "Technicien actif : à sélectionner")
            self.home.contextLabel.setText(identity if active else context.reason)
            self.home.contextLabel.setToolTip("Menu Extensions → gemapi-qgis → Technicien actif…" if active else "")
            self.home.contextLabel.setVisible(active or bool(context.reason))
            self._home_positioner.reposition()

    def _temporary_database(self):
        from .demo_storage import root_path
        return bool(self.context and self.context.path and self.context.path.is_relative_to(root_path()))

    def _start_project(self, command):
        from .project_open import NewProjectDialog, choose_project, open_in_qgis
        path = None
        try:
            if command == "new":
                form = NewProjectDialog(self.iface.mainWindow())
                if not form.exec():
                    return
                path = form.build()
            elif command == "open":
                path = choose_project(self.iface.mainWindow())
            else:
                path = self.demo.prepare()
            if not path or not self._confirm_project_switch():
                return
            if open_in_qgis(self.iface, path):
                self._refresh_project()
                self._show_home()
                if command == "demo":
                    self.iface.messageBar().pushInfo("gemapi-qgis", "Démonstration temporaire : vos modifications ne seront pas conservées après fermeture du projet.")
        except Exception as error:
            QgsMessageLog.logMessage(traceback.format_exc(), "gemapi-qgis", Qgis.Warning)
            if isinstance(error, FileExistsError):
                message = "La destination existe déjà. Choisissez un autre nom."
            else:
                message = str(error) if isinstance(error, (ValueError, OSError)) else "Impossible d’ouvrir le projet. Consultez le journal gemapi-qgis."
            self.iface.messageBar().pushWarning("gemapi-qgis", message)
        finally:
            self._discard_confirmed = False
            if command == "demo" and path:
                self.demo.finish(path)

    def _recreate_project(self):
        from .project_open import recreate_project
        try:
            recreate_project(self.iface, before_switch=self._confirm_project_switch)
        finally:
            self._discard_confirmed = False

    def _regenerate_project(self):
        from .project_open import regenerate_project
        regenerate_project(self.iface, check_drafts=self._check_regeneration_drafts)

    def _check_regeneration_drafts(self):
        from .secteurs import has_open_editor
        for window in (*self._functional_windows(), *self._retired_forms):
            if window_alive(window) and any(
                check() for name in ("has_draft", "has_draft_data", "interaction_active")
                if callable(check := getattr(window, name, None))
            ):
                reveal(window)
                raise ValueError("Terminez ou fermez le brouillon ouvert avant de régénérer le maître.")
        if has_open_editor():
            raise ValueError("Terminez ou fermez la gestion des tronçons avant de régénérer le maître.")

    def _confirm_project_switch(self):
        if self.creation is not None and self.creation.has_draft():
            self._show_functional(self.creation)
            if not self.creation._confirm_abandon():
                return False
        self._discard_confirmed = self.creation is not None
        return True

    def _register_browser_connections(self, reveal=False):
        try:
            names = register_project_databases(self.session.project)
            if names:
                refresh_browser(self.iface, names, reveal)
            elif reveal:
                raise ValueError("Le projet ne contient aucune couche SpatiaLite GEMAPI compatible.")
        except Exception as error:
            message = f"Connexion de l’explorateur : {error}"
            QgsMessageLog.logMessage(message, "gemapi-qgis", Qgis.Warning)
            if reveal:
                self.iface.messageBar().pushWarning("gemapi-qgis", message)

    def unload(self):
        global _active_plugin
        if self._unloading:
            return
        self._unloading = True
        for action in self.surveillance_actions:
            QgsGui.mapLayerActionRegistry().removeMapLayerAction(action)
            action.deleteLater()
        self.surveillance_actions.clear()
        from .patrimony_forms import deactivate
        deactivate()
        if self._forms_presentation is not None:
            self._forms_presentation.close()
            self._forms_presentation = None
        self._release_forms()
        if self.browser_timer is not None:
            self.session.project.aboutToBeCleared.disconnect(self._project_closing)
            self.session.project.layersRemoved.disconnect(self._schedule_browser_update)
            self.session.project.fileNameChanged.disconnect(self._schedule_browser_update)
            self.session.project.layersAdded.disconnect(self._watch_layers)
            self.session.project.layersWillBeRemoved["QStringList"].disconnect(self._unwatch_layers)
            self._unwatch_layers(tuple(self._watched_layers))
            self.session.project.readProject.disconnect(self._schedule_browser_update)
            self.session.project.layersAdded.disconnect(self._schedule_browser_update)
            self.files.deleteLater()
            self.browser_timer.stop()
            self.browser_timer.deleteLater()
            self.browser_timer = None
        if _active_plugin is self:
            _active_plugin = None
        if self.home is not None:
            self.home.close()
            self.home.deleteLater()
            self.home = None
        if self.help_dock is not None:
            self.iface.mainWindow().removeDockWidget(self.help_dock)
            self.help_dock.close()
            self.help_dock.deleteLater()
            self.help_dock = None
        for action in self.terrain_actions:
            self.iface.removePluginMenu(self.menu_name, action)
            action.deleteLater()
        self.terrain_actions.clear()
        self.terrain = None
        if self.layouts_timer is not None:
            self.layouts_timer.stop()
            self.layouts_timer.deleteLater()
            self.layouts_timer = None
        if self.regeneration_action is not None:
            self.iface.removePluginMenu(self.menu_name, self.regeneration_action)
            self.regeneration_action.deleteLater()
            self.regeneration_action = None
        if self.recreation_action is not None:
            self.iface.removePluginMenu(self.menu_name, self.recreation_action)
            self.recreation_action.deleteLater()
            self.recreation_action = None
        if self.logo_action:
            self.iface.removePluginMenu(self.menu_name, self.logo_action)
            self.logo_action.deleteLater()
            self.logo_action = None
        if self.browser_action:
            self.iface.removePluginMenu(self.menu_name, self.browser_action)
            self.browser_action.deleteLater()
            self.browser_action = None
        if self.author_action:
            self.iface.removePluginMenu(self.menu_name, self.author_action)
            self.author_action.deleteLater()
            self.author_action = None
        if self.action:
            self.toolbar.removeAction(self.action)
            self.action.deleteLater()
            self.action = None
        if self.toolbar is not None:
            if not self.toolbar.actions():
                self.iface.mainWindow().removeToolBar(self.toolbar)
                self.toolbar.setParent(None)
                self.toolbar.deleteLater()
            self.toolbar = None
        if self.session is not None:
            if self.native_editing is not None:
                self.native_editing.close()
                self.native_editing = None
            self.session.close()
        if self.demo is not None:
            self.demo.refresh()

    def set_author(self, *_):
        window = self.iface.mainWindow()
        title = "Technicien actif"
        try:
            project = self.session.project
            path = _connection_info(project)
            if any(layer.providerType() == 'spatialite' and layer.isEditable()
                   and source_path(QgsDataSourceUri(layer.source()), project) == path
                   for layer in project.mapLayers().values()):
                raise ValueError(EDIT_SESSION_MESSAGE)
            with closing(connect(path, local_author(path), readonly=not writable_database(path))) as db:
                rows = db.execute(
                    "SELECT id, trim(coalesce(prenom || ' ', '') || nom), cree_le "
                    "FROM techniciens WHERE actif=1 ORDER BY nom, prenom, cree_le, id"
                ).fetchall()
                if not rows:
                    if db.readonly:
                        raise ValueError("Aucun technicien actif dans cette base en lecture seule.")
                    if db.execute("SELECT 1 FROM techniciens LIMIT 1").fetchone():
                        raise ValueError("Aucun technicien actif dans cette base.")
                    nom, ok = QInputDialog.getText(window, title, "Nom du premier technicien")
                    if not ok:
                        return
                    prenom, ok = QInputDialog.getText(window, title, "Prénom du premier technicien")
                    if not ok:
                        return
                    uid = create_technician(db, nom, prenom)
                else:
                    from .date_display import display_timestamp
                    names = [name for _, name, _ in rows]
                    labels = [f"{name} · inscrit le {display_timestamp(created)}"
                              if names.count(name) > 1 else name for _, name, created in rows]
                    # Les inscriptions d'homonymes peuvent partager la même minute.
                    occurrences = {}
                    repeated = {label for label in labels if labels.count(label) > 1}
                    for index, label in enumerate(labels):
                        if label in repeated:
                            occurrences[label] = occurrences.get(label, 0) + 1
                            labels[index] = f"{label} · homonyme {occurrences[label]}"
                    selected = next((i for i, (key, _, _) in enumerate(rows) if key == db.actor), 0)
                    choice, ok = QInputDialog.getItem(window, title, "Technicien pour cette base", labels, selected, False)
                    if not ok:
                        return
                    uid = rows[labels.index(choice)][0]
            set_local_author(path, uid)
            self.session.clear("technicien")
            self._refresh_project()
        except (OSError, SqlError, ValueError) as error:
            self.iface.messageBar().pushWarning(title, str(error))

    def close_reparent(self, *_, invalidate=False):
        dialog = self.reparent_dialog
        if not window_alive(dialog):
            return
        if invalidate and dialog.has_draft():
            self.reparent_dialog = None
            self._keep_retired(dialog)
        else:
            dialog.reject()

    def _reparent_available(self):
        dialog = self.reparent_dialog
        if not window_alive(dialog):
            return
        if dialog.has_draft():
            self._show_functional(dialog)
            raise ValueError("La fiche de rattachement ou de reclassement a été ramenée au premier plan.")
        dialog.reject()

    def reorganize(self, family=None, uid=None, layer=None):
        from .reorganization import Reorganization
        try:
            if layer is not None and (self.session.project.mapLayer(layer.id()) is not layer
                    or source_path(QgsDataSourceUri(layer.source())) != self.session.connection().path):
                raise ValueError("La fiche ne correspond pas au projet actif.")
            self._reparent_available()
            dialog = Reorganization(self, family, uid)
            self._track_window("reparent_dialog", dialog)
            dialog.finished.connect(lambda *_: self._reparent_closed(dialog))
            dialog.finished.connect(dialog.deleteLater)
            self._show_functional(dialog)
            return dialog
        except (ValueError, OSError, SqlError) as error:
            self.iface.messageBar().pushWarning("Réorganiser", str(error))

    def open_reparent(self, layer, table, uid):
        from .reparent_dialog import ReparentDialog
        try:
            db = self.session.connection()
            if layer is not None and (self.session.project.mapLayer(layer.id()) is not layer or source_path(QgsDataSourceUri(layer.source())) != db.path):
                raise ValueError("La couche ne correspond pas à la base active.")
            self._reparent_available()
            dialog = ReparentDialog(self.iface, self.session, table, uid)
            self._track_window("reparent_dialog", dialog)
            dialog.finished.connect(lambda *_: self._reparent_closed(dialog))
            dialog.saved.connect(lambda family: self._patrimony_saved(family, db))
            self._show_functional(dialog)
            return dialog
        except (ValueError, OSError, SqlError) as error:
            self.iface.messageBar().pushWarning("Rattachement", str(error))

    def _reparent_closed(self, dialog):
        if self.reparent_dialog is dialog:
            self.reparent_dialog = None
            if not self._releasing_forms and self._last_functional is dialog and self.home is not None:
                self._show_home()

    def _refresh_saved_forms(self, path):
        if self._forms_presentation is not None:
            self._forms_presentation.refresh_saved(path)

    def lifecycle_command(self, parent, operation, roots, *, layer=None, check=None):
        from .lifecycle_dialog import Confirmation
        from .native_edit import check_linked_write
        from .project_context import layer_path

        try:
            db = self.session.connection()

            def guard():
                check_linked_write(self.session, db)
                project = self.session.project
                if layer is not None and (project.mapLayer(layer.id()) is not layer or layer_path(layer, project) != db.path):
                    raise ValueError('La fiche ne correspond plus au projet actif.')
                if check is not None:
                    check(db)

            guard()
            dialog = Confirmation(parent, db, operation, roots, guard)
            dialog.exec_()
            families = dialog.applied
            dialog.deleteLater()
        except (ValueError, SqlError, OSError, RuntimeError) as error:
            self.iface.messageBar().pushWarning('Cycle de vie', str(error))
            return False
        if not families:
            return False
        self._layouts_saved(families, db.path)
        self.session.invalidate_native()
        try:
            from .lifecycle_dialog import form_family
            for candidate in self.session.project.mapLayers().values():
                if not candidate.isValid() or layer_path(candidate, self.session.project) != db.path:
                    continue
                family = form_family(candidate)
                if (family in families
                        or ('prestations' in families and family.startswith('prestations_'))
                        or ('troncons_virtuels' in families and candidate.providerType() == 'virtual')):
                    reload_saved_layer(candidate, update_extents=True)
            if self.creation is not None:
                from .linked_objects import SUPPORTS
                if families - SUPPORTS.keys():
                    self.creation._load_objects()
                for family in families & SUPPORTS.keys():
                    self.creation.refresh_linked_objects(family)
            if self.manage is not None:
                self.manage.refresh(force=True)
            if self.report is not None:
                self.report._invalidate()
            self._refresh_saved_forms(db.path)
            from .surveillance import events
            events.changed.emit(str(db.path))
            self.iface.mapCanvas().refresh()
        except (ValueError, SqlError, OSError, RuntimeError) as error:
            self.iface.messageBar().pushWarning('Opération enregistrée', f'Actualisation incomplète. {error}')
        else:
            self.iface.messageBar().pushInfo('Cycle de vie', 'L’opération a été enregistrée.')
        return True

    def _layouts_saved(self, tables, path=None):
        if (not self._unloading and self.context is not None and self.context.path is not None
                and (path is None or path == self.context.path)):
            self._layout_changes.update(tables)
            self._layouts_pending |= bool(TRIGGERS.intersection(tables))
            self.layouts_timer.start(80)

    def _sync_layouts(self, *, restore=False):
        from .project_context import current
        if self._unloading or self.context is None or self.context.path is None:
            return
        context = current(self.session.project)
        if context != self.context:
            return
        try:
            refresh_content(self.session.project, context.path, self._layout_changes)
            self._layout_changes.clear()
            if self._layouts_pending or restore:
                synchronize(self.session.project, context.path, restore=restore)
                self._layouts_pending = False
        except Exception as error:
            QgsMessageLog.logMessage(traceback.format_exc(), self.menu_name, Qgis.Warning)
            self.iface.messageBar().pushWarning(self.menu_name, f"Mises en page : {error}")

    def _native_saved(self):
        self.session.invalidate_native()
        from .session_data import _connection_info
        try:
            path = _connection_info(self.session.project)
        except ValueError:
            return
        QTimer.singleShot(0, lambda: self._refresh_saved_forms(path))

    def _patrimony_saved(self, table, db, *, previous=None, locate=None):
        self._layouts_saved({table, previous}, db.path)
        self.session.invalidate_native()
        destination = None
        try:
            for layer in self.session.project.mapLayers().values():
                if layer.providerType() != "spatialite" or not layer.isValid():
                    continue
                uri = QgsDataSourceUri(layer.source())
                if (previous or business_table(uri) in ANCHORS or business_table(uri) == table) and source_path(uri) == db.path:
                    reload_saved_layer(layer, update_extents=True)
                    if locate and business_table(uri) == table and uri.geometryColumn() == locate[1]:
                        from .form_relations import request_equal
                        feature = next(layer.getFeatures(request_equal('id', locate[0])), None)
                        if feature is not None:
                            layer.select(feature.id())
                            destination = layer.name()
            if self.creation is not None:
                if previous:
                    self.creation.refresh_linked_objects(previous)
                self.creation.refresh_linked_objects(table)
            if self.manage is not None:
                self.manage.refresh(force=True)
            if self.report is not None:
                self.report._invalidate()
            self._refresh_saved_forms(db.path)
            self.iface.mapCanvas().refresh()
        except Exception as error:
            self.iface.messageBar().pushWarning("Objet enregistré", f"Actualisation incomplète : {error}")
        else:
            message = (f"La modification a été enregistrée et l’objet sélectionné dans {destination}."
                       if destination else "La modification a été enregistrée.")
            self.iface.messageBar().pushInfo("Objets liés", message)

    @profiled("plugin.open_home")
    def show_dialog(self, *_):
        if self.home is None:
            self._track_window("home", uic.loadUi(str(Path(__file__).with_name("home.ui"))))
            for button in (self.home.createButton, self.home.manageButton,
                           self.home.reorganizeButton, self.home.reportButton, self.home.helpButton):
                button.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
            self._home_positioner = CompactHomePositioner(self.home, self.iface.mapCanvas(), self.iface.mainWindow())
            self.home.createButton.clicked.connect(self.show_creation)
            self.home.manageButton.clicked.connect(self.show_management)
            self.home.reorganizeButton.clicked.connect(lambda: self.reorganize())
            self.home.reportButton.clicked.connect(self.show_report)
            self.home.surveillanceButton.clicked.connect(self.show_surveillance)
            self.home.signalButton.clicked.connect(lambda:self.start_surveillance('desordres'))
            self.home.visitButton.clicked.connect(lambda:self.start_surveillance('observations'))
            self.home.helpButton.clicked.connect(self.show_help)
            # BEGIN GEMAPI
            self.home.assistantButton.clicked.connect(self.show_assistant)
            # END GEMAPI
            self.home.newBaseButton.clicked.connect(lambda: self._start_project("new"))
            self.home.openBaseButton.clicked.connect(lambda: self._start_project("open"))
            self.home.demoButton.clicked.connect(lambda: self._start_project("demo"))
        self._refresh_project()
        self._show_home()

    def _functional_windows(self):
        from .surveillance import active_editors
        return tuple(w for w in (self.home, self.creation, self.manage, self.report, self.assistant,
                                 self.help_dock, self.surveillance, self.reparent_dialog, *active_editors())
                     if window_alive(w))

    def _window_menu(self, menu):
        menu.clear()
        menu.addAction("Accueil de l’extension", self.show_dialog)
        for window in self._functional_windows():
            if window is not self.home and not getattr(window, "_save_completed", False):
                menu.addAction(window.windowTitle(), lambda checked=False, w=window: self._show_functional(w))

    def _track_window(self, field, window, finished=None):
        setattr(self, field, window)

        def forget(*_):
            if getattr(self, field) is window:
                setattr(self, field, None)
            if self._last_functional is window:
                self._last_functional = None
            if not self._unloading and window_alive(self._window_timer):
                self._window_timer.start(0)

        window.destroyed.connect(forget)
        if finished is not None:
            window.finished.connect(lambda result: finished(result) if getattr(self, field) is window else None)

    def _track_creation(self, dialog):
        self._track_window("creation", dialog, self._creation_closed)
        dialog.saved.connect(lambda uid: self._prestation_saved(uid) if self.creation is dialog else None)

    def show_surveillance(self, *_):
        from .surveillance import SurveillanceHome
        from sqlite3 import Error as SqlError
        try:
            if self.surveillance is None:
                self._track_window("surveillance", SurveillanceHome(self.iface), self._surveillance_closed)
            self._show_functional(self.surveillance)
            return self.surveillance
        except (ValueError, RuntimeError, SqlError, OSError) as error:
            self.iface.messageBar().pushWarning('Suivi du patrimoine', str(error))

    def start_surveillance(self,table):
        from .surveillance import anchor_layer,open_editor
        try:
            dialog=open_editor(self.iface,anchor_layer(),table,origin=self.home)
            return dialog
        except (ValueError,RuntimeError,SqlError,OSError) as error:
            self.iface.messageBar().pushWarning('Suivi du patrimoine',str(error))

    def _surveillance_closed(self, *_):
        closed, self.surveillance = self.surveillance, None
        if closed is not None:
            closed.deleteLater()
        if (self.home is not None and self._last_functional is closed
                and not self._unloading and not self._releasing_forms):
            self._show_home()

    def eventFilter(self, watched, event):
        if not self._unloading and event.type() in (QEvent.Show, QEvent.Hide, QEvent.Close, QEvent.WindowStateChange):
            self._window_timer.start(0)
        return False

    def _sync_action_state(self):
        if self.action is not None:
            self.action.setChecked(not self._unloading and any(
                window.isVisible() for window in self._functional_windows()))

    def _toggle_interface(self, checked):
        if checked:
            previous = self._last_functional
            if (window_alive(previous) and previous in self._functional_windows() and
                    not getattr(previous, "_save_completed", False)):
                self._show_functional(previous, activate=previous is not self.home)
                if previous is self.home:
                    self._refresh_project()
            else:
                self.show_dialog()
        else:
            self._switching_windows = True
            try:
                for window in self._functional_windows():
                    window.hide()
            finally:
                self._switching_windows = False
        self._sync_action_state()

    def _show_functional(self, window, activate=True):
        if not window_alive(window):
            return
        others = [other for other in self._functional_windows() if other is not window]
        drafting = next((other for other in others
                         if hasattr(other, "pending_coordinates") and other.pending_coordinates()), None)
        if drafting is not None:
            self._last_functional = drafting
            reveal(drafting)
            self.iface.messageBar().pushWarning(self.menu_name,
                "Une numérisation est en cours. Terminez-la sur la carte ou utilisez Échap pour l’annuler.")
            self._sync_action_state()
            return
        # BEGIN GEMAPI
        if window is self.creation and self.assistant is not None:
            window.addAction(self.assistant.new_action)
        # END GEMAPI
        window.installEventFilter(self)
        self._last_functional = window
        self._switching_windows = True
        try:
            for other in others:
                if hasattr(other, "suspend_map"):
                    other.suspend_map()
                other.hide()
            reveal(window, activate=activate)
            if hasattr(window, "resume"):
                window.resume()
        finally:
            self._switching_windows = False
        self._sync_action_state()

    def _show_home(self):
        self._map_after_save = False
        self._show_functional(self.home, activate=False)
        self._home_positioner.reposition()

    def _prestation_saved(self, _uid):
        from .session_data import _connection_info
        try:
            path = _connection_info(self.session.project)
        except ValueError:
            path = None
        if path is not None:
            self._refresh_saved_forms(path)
            from .surveillance import events
            events.changed.emit(str(path))
        if self._creation_origin == "native":
            return
        # The form refreshes its data and focuses the map after this synchronous hide.
        # BEGIN GEMAPI
        if self._creation_origin == "assistant" and self.assistant is not None:
            self.assistant.prestation_saved()
        # END GEMAPI
        self._switching_windows = True
        try:
            for window in self._functional_windows():
                if window is not None:
                    window.hide()
        finally:
            self._switching_windows = False
        self._map_after_save = True
        QTimer.singleShot(0, self._home_after_save)

    def _home_after_save(self):
        if self._unloading or not self._map_after_save:
            return
        if self.home is None:
            self.show_dialog()
        else:
            self._show_home()
        self._map_after_save = True

    def _dispose_creation(self):
        """Release a saved form, or a form whose abandonment has been confirmed."""
        old, self.creation = self.creation, None
        old.shutdown()
        old.deleteLater()

    def _require_replaceable_prestation(self):
        if self.creation is not None and self.creation.has_draft():
            self._show_functional(self.creation)
            raise ValueError("Le brouillon de prestation a été ramené au premier plan. Vous pouvez reprendre sa saisie.")

    # BEGIN GEMAPI
    def show_assistant(self, *_):
        if self.assistant is None:
            from .assistant_dialog import AssistantDialog
            origin = self.session

            def open_draft(values, associations):
                origin.connection()  # Révoquée même si une nouvelle base porte les mêmes UUID.
                return self.open_creation_draft(values, associations)

            self._track_window("assistant", AssistantDialog(origin, open_draft, self.iface.mainWindow(),
                               before_new=self._authorize_new_assistant_prestation), self._assistant_closed)
        self._map_after_save = False
        self._show_functional(self.assistant)

    def _authorize_new_assistant_prestation(self, pending):
        form = self.creation
        form_dirty = form is not None and form.has_draft()
        if form_dirty:
            self._show_functional(form)
            if not form._confirm_abandon():
                return False
        elif pending:
            self._show_functional(self.assistant)
            if not self.assistant.confirm_new_prestation():
                if form is not None:
                    self._show_functional(form)
                return False
        if form is not None:
            self._dispose_creation()
            self._creation_origin = None
        self._map_after_save = False
        self._show_functional(self.assistant)
        return True

    def _assistant_closed(self, _result):
        if not self._unloading and self._last_functional is self.assistant:
            if self.home is None:
                self.show_dialog()
            else:
                self._show_home()

    def open_creation_draft(self, values, associations):
        if not prestation_permissions(self.session.connection())["insert"]:
            raise ValueError("Le fichier de la base locale est en lecture seule.")
        if self.creation is not None and self.creation._save_completed:
            if self.creation._saved_scope_generation != self.session.scope_generation:
                self._dispose_creation()
        if self.creation is not None and not self.creation._save_completed:
            self._require_replaceable_prestation()
            self._dispose_creation()
        dialog = self.creation
        fresh = dialog is None
        if fresh:
            dialog = CreationDialog(self.iface, self.iface.mainWindow(), session=self.session)
        try:
            dialog.mode = "create"
            dialog.load_draft(values, associations)
        except Exception:
            if fresh:
                dialog.deleteLater()
            raise
        if fresh:
            self._track_creation(dialog)
        self._creation_origin = "assistant"
        dialog.backButton.setText("Retour à l'assistant IA")
        self._map_after_save = False
        self._show_functional(dialog)
        return dialog

    # END GEMAPI
    @profiled("plugin.open_help")
    def show_help(self, *_):
        if self.help_dock is None:
            dock = QDockWidget("Aide — gemapi-qgis", self.iface.mainWindow())
            dock.setObjectName("gemapi_qgis_help")
            content = QTextBrowser(dock)
            content.setOpenExternalLinks(True)
            content.setMarkdown(Path(__file__).with_name("help.md").read_text(encoding="utf-8"))
            dock.setWidget(content)
            self.iface.mainWindow().addDockWidget(Qt.RightDockWidgetArea, dock)
            self._track_window("help_dock", dock)
            dock.visibilityChanged.connect(self._help_visibility_changed)
        self._show_functional(self.help_dock)

    def _help_visibility_changed(self, visible):
        if not visible and not self._switching_windows and not self._unloading and self.home is not None:
            self._show_home()

    @profiled("plugin.open_manager")
    def show_management(self, *_):
        self._map_after_save = False
        if self.home is not None:
            self.home.hide()
        if self.manage is not None:
            self.manage.refresh()
            self._show_functional(self.manage)
            return
        self._track_window("manage", ManageDialog(parent=self.iface.mainWindow(), session=self.session),
                           self._management_closed)
        self.manage.newButton.clicked.connect(self.show_creation)
        self.manage.openButton.clicked.connect(self.show_existing)
        self.manage.backButton.clicked.connect(self.manage.reject)
        if self.home is not None:
            self.home.hide()
        self._show_functional(self.manage)

    def _management_closed(self, _result):
        closed, self.manage = self.manage, None
        if closed is not None:
            closed.deleteLater()
        if self.home is not None and self._last_functional is closed and not self._unloading:
            self._show_home()

    @profiled("plugin.open_creation")
    def show_creation(self, *_):
        try:
            from .project_context import is_derived_database
            if not prestation_permissions(self.session.connection())["insert"]:
                project = self.session.project
                if is_derived_database(_connection_info(project), project):
                    raise ValueError(DERIVED_PROJECT_MESSAGE)
                raise ValueError("Le fichier de la base locale est en lecture seule.")
        except Exception as error:
            if hasattr(self.iface, "messageBar"):
                message = str(error) if isinstance(error, ValueError) else "Connexion SpatiaLite indisponible."
                self.iface.messageBar().pushMessage("gemapi-qgis", message, level=Qgis.Warning, duration=12)
            return
        origin = "manager" if self.manage is not None and self.manage.isVisible() else "home"
        if self.creation is not None and not self.creation._save_completed and self.creation.mode != "create":
            if self.creation.has_draft():
                self._show_functional(self.creation)
                return
            self._dispose_creation()
        if self.creation is not None and self.creation._save_completed:
            if self.creation._saved_scope_generation != self.session.scope_generation:
                self._dispose_creation()
            else:
                self.creation.mode = "create"
                self.creation._reset()
                self.creation._filter_objects()
                self.creation._set_editable(True)
                self.creation.statusLabel.clear()
                self._creation_origin = origin
        if self.creation is None:
            self._track_creation(CreationDialog(self.iface, self.iface.mainWindow(), session=self.session))
            self._creation_origin = origin
        self._map_after_save = False
        self._show_functional(self.creation)

    def open_creation_from_disorder(self, uid, parent):
        self.open_creation_from_parent(parent, disorder=uid)

    def open_creation_from_parent(self, parent, *, disorder=None):
        if not prestation_permissions(self.session.connection())["insert"]:
            raise ValueError("Base en lecture seule.")
        self._require_replaceable_prestation()
        self.show_creation()
        if self.creation is not None:
            if disorder:
                self.creation.preselect_disorder(disorder, parent)
            else:
                self.creation.select_principal(parent)

    def open_native_prestation(self, form, parent, *, disorder=None):
        from qgis.PyQt import sip
        from .native_edit import check_contextual_creation, contextual_parent
        uid = check_contextual_creation(form)
        layer = form.layer()
        project = self.session.project
        source, filename = layer.source(), project.fileName()
        self.open_creation_from_parent(parent, disorder=disorder)
        dialog = self.creation
        if dialog is None:
            return
        dialog._saved_snapshot = dialog._snapshot()
        origin = form.window()
        if self._last_functional is not dialog or origin is self.iface.mainWindow() or not origin.isVisible():
            return
        self._creation_origin = "native"
        origin.hide()
        origin_open = True

        def forget(*_):
            nonlocal origin_open
            origin_open = False

        def restore(*_):
            dialog.saved.disconnect(restore)
            dialog.finished.disconnect(restore)
            if window_alive(origin) and hasattr(origin, "finished"):
                origin.finished.disconnect(forget)

            def back():
                if (not origin_open or not window_alive(origin) or sip.isdeleted(form) or sip.isdeleted(layer)
                        or self._unloading or self._releasing_forms or project.fileName() != filename
                        or project.mapLayer(layer.id()) is not layer or layer.source() != source):
                    return
                try:
                    same = contextual_parent(form) == uid
                except ValueError:
                    return
                if same:
                    reveal(origin)
            QTimer.singleShot(0, back)

        if hasattr(origin, "finished"):
            origin.finished.connect(forget)
        dialog.saved.connect(restore)
        dialog.finished.connect(restore)

    @profiled("plugin.open_existing")
    def show_existing(self, *_):
        if self.manage is None or not self.manage.selected_id():
            return
        try:
            return self.open_prestation(self.manage.selected_id(), origin="manager")
        except Exception as error:
            self.manage.statusLabel.setText(
                str(error) if isinstance(error, ValueError) else
                "Impossible d'ouvrir la prestation. Vérifiez la connexion SpatiaLite.")
            return None

    @profiled("plugin.open_prestation")
    def open_prestation(self, prestation_id, origin="manager"):
        uid = str(UUID(str(prestation_id)))
        connection = self.session.connection()
        rights = prestation_permissions(connection)
        if not rights["select"]:
            raise ValueError("La base locale est illisible.")
        if origin == "map" and not rights["update"]:
            raise ValueError("Modification non autorisée. Utilisez le formulaire QGIS pour consulter la prestation.")
        mode = "edit" if rights["update"] else "view"
        if self.creation is not None and self.creation._save_completed:
            if self.creation._saved_scope_generation == self.session.scope_generation:
                self.creation.mode = mode
                try:
                    self.creation.load_existing(connection, uid)
                except Exception:
                    self.creation._save_completed = True
                    raise ValueError("Impossible de recharger la prestation ; la fiche périmée reste masquée.") from None
                self._creation_origin = origin
                self.creation.backButton.setText("Retour à QGIS" if origin == "map" else "Annuler et revenir à la gestion")
                self._map_after_save = False
                if self.home is not None:
                    self.home.hide()
                if self.manage is not None:
                    self.manage.hide()
                self._show_functional(self.creation)
                return self.creation
            self._dispose_creation()
        if self.creation is not None:
            if self.creation.current_prestation_id == uid:
                if self.creation.mode == "edit" and not rights["update"]:
                    self._require_replaceable_prestation()
                else:
                    self._show_functional(self.creation)
                    return self.creation
            self._require_replaceable_prestation()
            self._dispose_creation()
        mode = "edit" if rights["update"] else "view"
        dialog = CreationDialog(self.iface, self.iface.mainWindow(), mode=mode,
                                session=self.session)
        try:
            dialog.load_existing(connection, uid)
        except Exception:
            QgsMessageLog.logMessage(
                f"Ouverture de la prestation :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            dialog.deleteLater()
            message = "Impossible de charger cette prestation ou ses rattachements. Vérifiez l’accès à la base locale."
            if origin == "manager" and self.manage is not None:
                self.manage.statusLabel.setText(message)
            raise ValueError(message)
        self._track_creation(dialog)
        self._creation_origin = origin
        self._map_after_save = False
        if self.manage is not None:
            self.manage.hide()
        if self.home is not None:
            self.home.hide()
        if origin == "map":
            dialog.backButton.setText("Retour à QGIS")
        self._show_functional(dialog)
        return dialog

    @profiled("plugin.return_manager")
    def _creation_closed(self, _result):
        if self.creation is None:
            return
        closed, self.creation = self.creation, None
        origin, self._creation_origin = self._creation_origin, None
        save_completed = bool(closed and getattr(closed, "_save_completed", False))
        if closed is not None:
            closed.deleteLater()
        if self._unloading or save_completed or self._last_functional is not closed:
            return
        # BEGIN GEMAPI
        if origin == "assistant" and self.assistant is not None:
            self.show_assistant()
            return
        # END GEMAPI
        if origin == "native":
            return
        if origin == "map":
            if self.home is not None:
                self._show_home()
            return
        if origin == "manager" and self.manage is not None:
            self.manage.refresh()
            self._show_functional(self.manage)
        elif self.home is not None:
            self._show_home()

    @profiled("plugin.open_report")
    def show_report(self, *_, family=None, selection=None):
        if self.report is not None:
            if family is not None:
                self.report.configure_family(family, selection)
            self._show_functional(self.report)
            return
        from .report_dialog import ReportDialog
        self._track_window("report", ReportDialog(self.iface, self.iface.mainWindow(), session=self.session,
                           family=family or "prestations", selection=selection), self._report_closed)
        if self.home is not None:
            self.home.hide()
        self._show_functional(self.report)

    def _report_closed(self, _result):
        closed, self.report = self.report, None
        if closed is not None:
            closed.deleteLater()
        if self.home is not None and self._last_functional is closed and not self._unloading:
            self._show_home()
