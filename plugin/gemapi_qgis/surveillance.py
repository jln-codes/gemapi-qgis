"""Module Suivi du patrimoine : mêmes fiches pour l’accueil, la carte et les relations."""
from pathlib import Path
from sqlite3 import Error as SqlError
from uuid import UUID
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QDate, QItemSelectionModel, Qt, QObject, pyqtSignal
from qgis.PyQt.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QAbstractItemView, QDialogButtonBox, QTabWidget, QWidget, QComboBox, QCheckBox, QLineEdit,
    QTextBrowser, QMessageBox, QListWidget, QListWidgetItem, QInputDialog)
from qgis.core import QgsProject, QgsDataSourceUri, QgsGeometry, QgsCoordinateReferenceSystem
from qgis.gui import QgsMapLayerAction
from . import patrimoine
from .digitize import (GeometryCapture, KINDS, PatrimonyPointTool, append_geometry_part,
                       geometry_part_count, geometry_from_vertices, map_reference, restore_map_tool)
from .native_edit import ensure_saved, reload_saved_layer
from .session_data import business_table, source_path, connection_for_layer, installed_srid
from .surveillance_data import PARENTS, read_record, save, save_photo
from .surveillance_widgets import ParentSelector, Attributes, MapParentChoice, PendingPhotos
from .surveillance_media import pending, recover
from .feature_details import history, open_object, context, link
from .photo_gallery import Gallery
from .photo_paths import project_root
from .window_geometry import (freeze_fields, initialize_window, reveal, scroll_page,
                              show_recovered_coordinates, window_alive)

_dialogs = set()


def _track_dialog(dialog):
    # Qt peut détruire une fiche masquée pendant la création d'une prestation
    # sans émettre finished. Ne conserver ni sa connexion, ni un éditeur mort.
    def release():
        if dialog in _dialogs:
            _dialogs.discard(dialog)
            dialog.db.close()

    _dialogs.add(dialog)
    dialog.destroyed.connect(release)


def active_editors():
    return tuple(form for form in _dialogs if isinstance(form, (SurveillanceDialog, PhotoDialog))
                 and window_alive(form) and not form.retired)


class Events(QObject):
    changed = pyqtSignal(str)


events = Events()


def anchor_layer():
    for layer in QgsProject.instance().mapLayers().values():
        if layer.isValid() and layer.providerType() == 'spatialite' and business_table(QgsDataSourceUri(layer.source())) in PARENTS:
            ensure_saved(layer, layer.source(), for_write=False)
            return layer
    raise ValueError('Ouvrez un projet GEMAPI compatible.')


def refresh(db, tables):
    tables = set(tables)
    if tables != {'photos'}:
        tables.update(('desordres', 'observations', 'prestations_carte', 'prestations_fiches'))
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite':
            uri = QgsDataSourceUri(layer.source())
            if source_path(uri) == db.path and business_table(uri) in tables:
                reload_saved_layer(layer, update_extents=layer.isSpatial())
    from .plugin import _active_plugin
    if _active_plugin is not None:
        _active_plugin._refresh_saved_forms(db.path)
        _active_plugin._layouts_saved(tables, db.path)
    events.changed.emit(str(db.path))


class SurveillanceDialog(QDialog):
    saved = pyqtSignal(str, str)

    def __init__(self, iface, anchor, table, *, uid=None, parent=None):
        super().__init__(iface.mainWindow())
        ensure_saved(anchor, anchor.source())
        self.iface, self.anchor, self.source, self.table = iface, anchor, anchor.source(), table
        self.db = connection_for_layer(anchor, (*PARENTS, 'desordres', 'observations'))
        self.file_identity = (self.db.path.stat().st_dev, self.db.path.stat().st_ino)
        self.project_file = QgsProject.instance().fileName()
        self.uid, self.revision = uid, None
        self.geometry, self.capture, self.geometry_changed = None, None, False
        self.dialogs, self.committed, self.retired = set(), False, False
        self.history_offset = 0
        self.map_tool = self.previous_map_tool = self.map_choice = None
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle(('Modifier le désordre' if uid else 'Signaler un désordre') if table == 'desordres' else
                            ('Corriger une observation' if uid else 'Consigner une observation'))
        try:
            if uid:
                values = read_record(self.db, table, uid)
            else:
                field = 'date_debut' if table == 'desordres' else 'date_observation'
                values = {field: QDate.currentDate().toString('yyyy-MM-dd')}
            if uid:
                self.revision = values['version']; parent = patrimoine.parent(self.db, (table, uid))
                if values['geometry'] is not None:
                    self.geometry = QgsGeometry()
                    self.geometry.fromWkb(self.db.execute('SELECT AsBinary(?)', (values['geometry'],)).fetchone()[0])
            self.build(values, parent)
        except Exception:
            self.db.close(); raise
        initialize_window(self, "surveillance_editor", iface.mainWindow())
        self.initial_state = self.state()
        self.parent_selector.changed.connect(self.update_close_label)
        self.attributes.changed.connect(self.update_close_label)
        self.photos.changed.connect(self.update_close_label)
        if self.initial:
            self.initial.toggled.connect(self.update_close_label)
            self.observation.changed.connect(self.update_close_label)
        self.update_close_label()
        self.finished.connect(self.closed)
        events.changed.connect(self.on_change)
        _track_dialog(self)

    def layer(self): return self.anchor

    def on_change(self, path):
        if not self.retired and path == str(self.db.path):
            if self.uid and self.db.execute(f'SELECT 1 FROM {self.table} WHERE id=?', (self.uid,)).fetchone() is None:
                self.retire()
                return
            if self.table == 'observations' and self.uid and self.photos.edits() is None:
                self.photos.load(self.db, self.table, self.uid)
            self.refresh()

    def build(self, values, parent):
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget(); layout.addWidget(self.tabs)
        page = QWidget(); body = QVBoxLayout(page)
        self.parent_selector = ParentSelector(self.db, disorders=self.table=='observations', lineage=self.table=='desordres')
        self.parent_selector.context.anchorClicked.connect(self.navigate)
        self.parent_selector.set_parent(parent); body.addWidget(self.parent_selector)
        self.pick_parent = QPushButton('Choisir le patrimoine sur la carte…')
        self.pick_parent.clicked.connect(self.from_map)
        body.addWidget(self.pick_parent)
        self.attachment_note = QLabel()
        self.attachment_note.setWordWrap(True)
        body.addWidget(self.attachment_note)
        self.attributes = Attributes(self.db, self.table, values); body.addWidget(self.attributes); body.addStretch()
        self.tabs.addTab(scroll_page(page), 'Patrimoine et désordre' if self.table=='desordres' else 'Observation')
        self.initial = None
        if self.table == 'observations':
            self.locate = QPushButton("Localiser l'observation…")
            self.locate.clicked.connect(lambda: self.tabs.setCurrentIndex(self.location_index))
            body.insertWidget(body.count()-1, self.locate)
        self.build_location()
        if self.table == 'desordres':
            if not self.uid:
                page = QWidget(); body = QVBoxLayout(page)
                self.initial = QCheckBox('Renseigner une première observation (facultatif)')
                body.addWidget(self.initial); self.observation = Attributes(self.db,'observations')
                self.observation.setEnabled(False); self.initial.toggled.connect(self.observation.setEnabled)
                body.addWidget(self.observation); body.addStretch(); self.tabs.addTab(scroll_page(page),'Observation initiale')
        self.photos = PendingPhotos(self.db)
        self.photos.set_editable(not self.db.readonly)
        if self.table == 'observations' and self.uid:
            self.photos.load(self.db, self.table, self.uid)
        self.photos_index = self.tabs.addTab(scroll_page(self.photos),'Photographies')
        if self.table=='desordres':
            self.tabs.setTabEnabled(self.photos_index,False)
            if self.initial: self.initial.toggled.connect(lambda enabled:self.tabs.setTabEnabled(self.photos_index,enabled))
            else: self.tabs.removeTab(self.photos_index)
        self.history_browser = QTextBrowser(); self.history_browser.setOpenLinks(False)
        self.history_browser.anchorClicked.connect(self.navigate)
        self.history_index = self.tabs.addTab(self.history_browser,'Historique enregistré')
        self.gallery = Gallery(self,'observations')
        photo_actions=QHBoxLayout()
        self.registered_photo=QComboBox()
        self.registered_photo.setMinimumContentsLength(18)
        self.registered_photo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.edit_photo=QPushButton('Corriger les métadonnées…')
        self.delete_photo=QPushButton('Retirer la référence…')
        photo_actions.addWidget(self.registered_photo,1)
        photo_actions.addWidget(self.edit_photo);photo_actions.addWidget(self.delete_photo)
        self.gallery.layout().addLayout(photo_actions)
        self.edit_photo.clicked.connect(self.modify_photo)
        self.delete_photo.clicked.connect(self.remove_photo)
        self._gemapi_details = self  # Contrat de pagination de la galerie existante.
        self.gallery_index = self.tabs.addTab(self.gallery,'Galerie enregistrée')
        self.tabs.setTabVisible(self.history_index,self.table=='desordres' and bool(self.uid) or bool(parent and parent[0]=='desordres'))
        self.tabs.setTabVisible(self.gallery_index,self.table=='observations' and bool(self.uid))
        self.associated = None
        if self.table == 'desordres' and self.uid:
            page = QWidget()
            layout_associated = QVBoxLayout(page)
            self.associated = QTextBrowser()
            self.associated.setOpenLinks(False)
            self.associated.anchorClicked.connect(self.navigate)
            layout_associated.addWidget(self.associated)
            create = QPushButton('Créer une prestation associée…')
            create.setEnabled(not self.db.readonly)
            create.setToolTip('Présélectionner ce désordre et proposer son patrimoine principal.')
            create.clicked.connect(self.create_prestation)
            layout_associated.addWidget(create, alignment=Qt.AlignRight)
            self.associations_tab = page
            self.tabs.addTab(page, 'Prestations associées')
        self.tabs.currentChanged.connect(self.refresh)
        self.parent_selector.changed.connect(self.refresh)
        self.last_observation=QLabel();self.last_observation.setWordWrap(True)
        layout.addWidget(self.last_observation)
        self.message = QLabel(); self.message.setWordWrap(True); layout.addWidget(self.message)
        if self.uid and not self.db.readonly:
            from .lifecycle_dialog import menu_button
            layout.addWidget(menu_button(self, self.lifecycle), alignment=Qt.AlignRight)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.save); self.buttons.rejected.connect(self.reject); layout.addWidget(self.buttons)
        if self.db.readonly:
            self.buttons.button(QDialogButtonBox.Save).hide()
            self.message.setText('Base ouverte en lecture seule : aucun enregistrement possible.')
        self.refresh()

    def state(self):
        return repr((self.parent_selector.value(), self.attributes.values(),
            self.geometry.asWkt() if self.geometry else None,
            self.initial.isChecked() if self.initial else None,
            self.observation.values() if self.initial else None, self.photos.edits()))

    def check_context(self):
        if self.retired: raise ValueError('Le contexte a changé. Rouvrez ce parcours dans le projet actif.')
        ensure_saved(self.anchor, self.source)
        stat = self.db.path.stat()
        if self.file_identity != (stat.st_dev, stat.st_ino) or QgsProject.instance().fileName()!=self.project_file:
            raise ValueError('Le fichier du projet ou de la base a changé. Rouvrez ce parcours.')

    def lifecycle(self, operation):
        from .plugin import _active_plugin
        if self.retired or _active_plugin is None:
            return
        if self.has_draft():
            self.message.setText('Enregistrez ou abandonnez le brouillon avant cette opération.')
            return
        if _active_plugin.lifecycle_command(self, operation, ((self.table, self.uid),), layer=self.anchor,
                                            check=lambda _: self.check_context()):
            if not self.retired:
                self.accept()

    def from_map(self):
        try:
            self.check_context()
            canvas = self.iface.mapCanvas()
            self.previous_map_tool = canvas.mapTool()
            self.map_tool = PatrimonyPointTool(canvas, self.map_point, self.map_interrupted, self.map_cancelled)
            self.hide()
            canvas.setMapTool(self.map_tool)
            canvas.setFocus()
            if canvas.mapTool() is not self.map_tool:
                self.stop_map()
                raise ValueError('L’outil de sélection cartographique est indisponible.')
            self.iface.messageBar().pushInfo('Suivi du patrimoine', 'Cliquez près du patrimoine. Échap annule la sélection.')
        except (ValueError, OSError, RuntimeError) as error:
            self.stop_map()
            self.message.setText(str(error))

    def stop_map(self, *, restore=True, show=True):
        tool, self.map_tool = self.map_tool, None
        previous, self.previous_map_tool = self.previous_map_tool, None
        if tool is not None:
            if restore:
                restore_map_tool(self.iface.mapCanvas(), tool, previous)
            tool.deleteLater()
            if show:
                reveal(self)

    def suspend_map(self):
        self.stop_map(show=False)
        if self.capture is not None:
            capture, self.capture = self.capture, None
            capture.cancel(notify=False)
        if window_alive(self.map_choice):
            self.map_choice.hide()

    def resume(self):
        self.stop_map(show=False)
        reveal(self.map_choice)

    def pending_coordinates(self):
        return self.capture.pending_coordinates() if self.capture is not None else ''

    def map_interrupted(self, tool):
        if tool is self.map_tool:
            self.stop_map(restore=False)

    def map_cancelled(self, tool):
        if tool is self.map_tool:
            self.stop_map()

    def map_point(self, point, tool):
        if tool is not self.map_tool:
            return
        self.stop_map()
        try:
            self.check_context()
            reference = map_reference(self.iface.mapCanvas(), point, installed_srid(self.db))
            families = (*PARENTS, 'desordres') if self.table == 'observations' else tuple(PARENTS)
            choice = MapParentChoice(self, self.db, reference, families)
            self.map_choice = choice
            choice.finished.connect(self.map_choice_finished)
            choice.open()
            choice.radius.setFocus()
        except (ValueError, OSError, SqlError, RuntimeError) as error:
            self.message.setText(str(error))

    def map_choice_finished(self, result):
        choice, self.map_choice = self.map_choice, None
        if choice is not None and result == QDialog.Accepted and choice.value() is not None:
            try:
                self.check_context()
                self.parent_selector.set_parent(choice.value())
            except (ValueError, OSError, SqlError, RuntimeError) as error:
                self.message.setText(str(error))

    def build_location(self):
        page = QWidget(); geom = QVBoxLayout(page)
        self.kind = QComboBox()
        for key, name in KINDS.items(): self.kind.addItem(name,key)
        note = QLabel('Sans dessin, la localisation suit le patrimoine. Un dessin enregistré reste indépendant.')
        note.setWordWrap(True)
        geom.addWidget(note)
        geom.addWidget(self.kind)
        bar = QHBoxLayout()
        self.draw = QPushButton('Dessiner / redessiner'); self.append = QPushButton('Ajouter une partie')
        self.coordinates = QPushButton('Saisir des coordonnées…')
        for button in (self.draw,self.append,self.coordinates): bar.addWidget(button)
        geom.addLayout(bar)
        self.draw.clicked.connect(lambda: self.draw_geometry(False)); self.append.clicked.connect(lambda: self.draw_geometry(True))
        self.coordinates.clicked.connect(self.enter_coordinates)
        self.geometry_label = QLabel(); self.geometry_label.setWordWrap(True); geom.addWidget(self.geometry_label)
        help_label = QLabel('Accrochage et tracé selon les réglages QGIS. Échap conserve la géométrie précédente.')
        help_label.setWordWrap(True)
        geom.addWidget(help_label)
        if self.table in ('desordres','observations'):
            self.remove_location = QPushButton('Retirer la localisation propre')
            self.remove_location.clicked.connect(self.clear_location)
            geom.addWidget(self.remove_location)
        geom.addStretch()
        self.location_index = self.tabs.addTab(scroll_page(page),'Localisation')
        self.geometry_status()

    def clear_location(self):
        self.geometry = None
        self.geometry_changed = True
        self.geometry_status()
        self.refresh()

    def geometry_status(self):
        from qgis.core import QgsWkbTypes
        if self.table in ('desordres','observations'):
            self.remove_location.setEnabled(self.geometry is not None)
        self.geometry_label.setText(f'{QgsWkbTypes.displayString(self.geometry.wkbType())} · {geometry_part_count(self.geometry)} partie(s) · SCR de stockage EPSG:{installed_srid(self.db)}'
                                   if self.geometry else 'Localisation héritée du patrimoine.')
        if hasattr(self, 'initial_state'):
            self.update_close_label()

    def draw_geometry(self, append):
        try:
            self.check_context()
            if append and self.geometry is None: raise ValueError('Dessinez d’abord une première partie.')
            kind = ('point','line','polygon')[self.geometry.type()] if append else self.kind.currentData()
            def completed(geometry,message):
                self.capture = None
                try:
                    self.check_context()
                    if geometry is not None:
                        self.geometry = append_geometry_part(self.geometry,geometry) if append else geometry
                        self.geometry_changed = True; self.geometry_status()
                except (ValueError, RuntimeError) as error: message = str(error)
                self.message.setText(message)
                reveal(self)
            self.capture = GeometryCapture(self.iface.mapCanvas(),kind,completed,
                QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db)))
            self.hide(); self.capture.start()
        except (ValueError, RuntimeError) as error: self.message.setText(str(error))

    def enter_coordinates(self):
        from qgis.core import QgsPointXY
        text, ok = QInputDialog.getMultiLineText(self,'Coordonnées','Coordonnées X Y dans le SCR d’affichage, un sommet par ligne :')
        if not ok: return
        try:
            self.check_context()
            points = [QgsPointXY(*map(float,line.split())) for line in text.splitlines() if line.strip()]
            self.geometry = geometry_from_vertices(self.kind.currentData(),points,self.iface.mapCanvas().mapSettings().destinationCrs(),
                QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db)))
            self.geometry_changed = True; self.geometry_status()
        except (ValueError, TypeError, RuntimeError) as error: self.message.setText(str(error))

    def save(self):
        if self.committed:
            return
        try:
            self.check_context()
            root = project_root()
            allow_photos = self.table == 'observations' or self.initial and self.initial.isChecked()
            edits = self.photos.edits() if allow_photos else None
            if edits and root is None and any('source' in item for item in edits[1]):
                raise ValueError('Enregistrez le projet avant d’importer des photographies.')
            values, parent = self.attributes.values(), self.parent_selector.value()
            if warning := self.urgency_change(parent):
                if QMessageBox.question(self, 'Transférer', warning,
                                        QMessageBox.Yes | QMessageBox.Cancel,
                                        QMessageBox.Cancel) != QMessageBox.Yes:
                    return
                self.check_context()
                values['urgence_id'] = 'RefUrgence:99'
            uid, observation = save(self.db,self.table,values,parent,
                uid=self.uid,revision=self.revision,geometry=self.geometry if self.geometry_changed or not self.uid else None,
                remove_geometry=self.geometry_changed and self.geometry is None,
                initial=self.observation.values() if self.initial and self.initial.isChecked() else None,
                photo_edits=edits,media_root=root)
        except (ValueError, OSError, SqlError, RuntimeError) as error:
            self.message.setText(str(error)); return
        self.uid, self.committed = uid, True
        self.attachment_note.hide()
        if self.table == 'observations':
            self.photos.load(self.db, self.table, uid)
        self.buttons.button(QDialogButtonBox.Save).hide()
        self.buttons.button(QDialogButtonBox.Cancel).setText('Fermer')
        self.tabs.widget(0).setEnabled(False)
        for i in range(1,self.history_index): self.tabs.widget(i).setEnabled(False)
        self.message.setText('Enregistrement validé. L’historique et la galerie restent consultables.')
        self.tabs.setTabVisible(self.history_index,self.table=='desordres')
        self.tabs.setTabVisible(self.gallery_index,self.table=='observations' or bool(observation))
        self.gallery_uid = observation
        try:
            refresh(self.db,{'desordres','observations','photos'})
            self.saved.emit(self.table,uid)
        except (ValueError, RuntimeError, SqlError) as error:
            self.message.setText('Enregistrement validé ; actualisation incomplète : '+str(error))

    def urgency_change(self, parent):
        if self.table == 'observations' and parent and parent[0] != 'desordres':
            urgency = self.attributes.fields['urgence_id']
            if urgency.currentData() not in (None, 'RefUrgence:99'):
                return (f'L’urgence « {urgency.currentText()} » deviendra « Indéfini » à l’enregistrement. '
                        'Une observation directement rattachée au patrimoine exige cette valeur.')
        return ''

    def refresh(self,*_):
        if self.retired: return
        parent = self.parent_selector.value()
        if self.table == 'observations':
            disorder_parent = bool(parent and parent[0] == 'desordres')
            self.attributes.set_disorder_parent(disorder_parent)
            own_location = self.geometry is not None
            self.locate.setVisible(not disorder_parent or own_location)
            self.tabs.setTabVisible(self.location_index, not disorder_parent or own_location)
            note = self.urgency_change(parent)
            if disorder_parent and own_location:
                note = 'Retirez explicitement la localisation propre avant de rattacher cette observation à un désordre.'
            self.attachment_note.setText(note)
            self.attachment_note.setVisible(bool(note) and not self.committed)
        disorder = self.uid if self.table=='desordres' else (parent[1] if parent and parent[0]=='desordres' else None)
        from .feature_details import observation_rows, date_label
        latest=observation_rows(self.db,disorder,limit=1) if disorder else []
        self.last_observation.setText('Dernière observation : '+date_label(latest[0][1])+' · '+str(latest[0][2] or 'Sans désignation')+
            ' · Urgence de cette observation : '+str(latest[0][3] or 'Indéfini') if latest else '')
        if self.tabs.isTabVisible(self.history_index) != bool(disorder):
            self.tabs.setTabVisible(self.history_index, bool(disorder))
        if self.associated is not None and self.tabs.currentWidget() == self.associations_tab:
            from .feature_details import associated_html
            self.associated.setHtml(associated_html(self.db, self.table, self.uid))
        if self.tabs.currentIndex()==self.history_index and disorder:
            self.history_browser.setHtml(history(self.db,disorder,self.history_offset))
        if self.tabs.currentIndex()==self.gallery_index:
            uid = getattr(self,'gallery_uid',None) or (self.uid if self.table=='observations' else None)
            if uid:
                self.gallery.load(self.db,uid)
                selected=self.registered_photo.currentData()
                self.registered_photo.clear()
                from .photo_records import PHOTO_ORDER
                for key, name, captured in self.db.execute(f'''
                        SELECT id,v.designation,date_photo
                        FROM photos JOIN v_objets_patrimoine v ON v.famille='photos' AND v.objet_id=photos.id
                        WHERE observation_id=? ORDER BY {PHOTO_ORDER}''', (uid,)):
                    label = patrimoine.libelle_metier(name) or 'Photographie'
                    self.registered_photo.addItem(label + (f' · {date_label(captured)}' if captured else ''), key)
                if selected:self.registered_photo.setCurrentIndex(max(0,self.registered_photo.findData(selected)))
                available=self.registered_photo.count()>0 and not self.db.readonly
                self.edit_photo.setEnabled(available);self.delete_photo.setEnabled(available)

    def create_prestation(self):
        from .plugin import _active_plugin
        try:
            self.check_context()
            if _active_plugin is None:
                raise ValueError('Activez l’extension gemapi-qgis.')
            _active_plugin.open_creation_from_disorder(
                self.uid, patrimoine.parent(self.db, ('desordres', self.uid)))
        except (ValueError, SqlError, RuntimeError) as error:
            self.message.setText(str(error))

    def photo_context(self):
        self.check_context()
        if not self.committed and self.state()!=self.initial_state:
            raise ValueError('Enregistrez ou fermez le brouillon de l’observation avant de corriger ses photographies.')
        return self.registered_photo.currentData()

    def modify_photo(self):
        try:
            uid=self.photo_context()
            if uid:
                dialog=open_photo_editor(self.iface,self.anchor,uid,origin=self)
                self.dialogs.add(dialog)
                dialog.finished.connect(lambda:self.dialogs.discard(dialog))
        except (ValueError,OSError,SqlError,RuntimeError) as error:self.message.setText(str(error))

    def remove_photo(self):
        if self.has_draft():
            self.message.setText('Enregistrez ou abandonnez le brouillon avant cette opération.')
            return
        try:
            from .plugin import _active_plugin
            uid=self.photo_context()
            if uid and _active_plugin and _active_plugin.lifecycle_command(
                    self, 'delete', (('photos', uid),), layer=self.anchor, check=lambda _: self.check_context()):
                self.message.setText('Référence photographique supprimée. Le fichier physique est conservé.')
        except (ValueError,OSError,SqlError,RuntimeError) as error:self.message.setText(str(error))

    def navigate(self,url):
        if self.retired:
            return
        pieces = url.path().split('/',1)
        if len(pieces)!=2:return
        family,uid=pieces
        if family=='page': self.history_offset=int(uid); self.refresh()
        elif open_object(self,family,uid,self.dialogs) is None:
            self.message.setText("Fiche indisponible dans les couches du projet.")

    def has_draft(self):
        if self.committed:
            return False
        try:
            return bool(self.pending_coordinates()) or self.state() != self.initial_state
        except ValueError:
            return True

    def update_close_label(self):
        self.buttons.button(QDialogButtonBox.Cancel).setText('Annuler' if self.has_draft() else 'Fermer')

    def interaction_active(self):
        return any(tool is not None for tool in (self.map_tool, self.map_choice, self.capture))

    def reject(self):
        if self.has_draft() and QMessageBox.question(self,'Annuler la saisie',
            'Abandonner ce brouillon ? Aucun fichier original ne sera modifié.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
            return
        super().reject()

    def retire(self):
        if self.retired:
            return
        self.retired=True
        if not self.has_draft():
            self.reject()
            return
        coordinates = self.pending_coordinates()
        self.release_context()
        self.buttons.button(QDialogButtonBox.Save).hide()
        self.message.setText('Projet changé ou extension désactivée. Brouillon conservé à l’écran, écriture désactivée. Copiez les informations utiles avant de fermer.')
        freeze_fields(self.tabs)
        show_recovered_coordinates(self, coordinates)
        reveal(self)

    def release_context(self):
        self.parent_selector.object.timer.stop()
        events.changed.disconnect(self.on_change)
        self.suspend_map()
        if self.map_choice is not None: self.map_choice.reject()
        for dialog in tuple(self.dialogs):
            if window_alive(dialog) and not isinstance(dialog, PhotoDialog):
                dialog.close()
        self.db.close()
        _dialogs.discard(self)

    def closed(self,*_):
        if self in _dialogs:
            self.release_context()


def open_in_context(dialog, origin=None):
    from .plugin import _active_plugin
    plugin = _active_plugin
    if window_alive(origin) and origin is not dialog.iface.mainWindow() and origin.isVisible():
        origin.hide()

        def forget(*_):
            nonlocal origin
            origin = None

        def restore(*_):
            if not window_alive(origin):
                return
            if isinstance(origin, QDialog):
                origin.finished.disconnect(forget)
            if dialog.retired or (plugin is not None and (plugin._releasing_forms or plugin._unloading
                                                          or plugin._last_functional is not dialog)):
                return
            if plugin is not None and origin in plugin._functional_windows():
                plugin._show_functional(origin, activate=origin is not plugin.home)
            else:
                reveal(origin)

        if isinstance(origin, QDialog):
            origin.finished.connect(forget)
        dialog.finished.connect(restore)
    if plugin is not None:
        plugin._show_functional(dialog)
    else:
        reveal(dialog)
    return dialog


def available_editor(cls):
    for form in active_editors():
        if not isinstance(form, cls) or form.committed:
            continue
        if form.has_draft() or isinstance(form, SurveillanceDialog) and form.interaction_active():
            from .plugin import _active_plugin
            if _active_plugin is not None:
                _active_plugin._show_functional(form)
            else:
                reveal(form)
                if isinstance(form, SurveillanceDialog):
                    form.resume()
            raise ValueError('La fiche active a été ramenée au premier plan. Vous pouvez reprendre sa saisie.')
        form.reject()


def open_editor(iface, anchor, table, *, origin=None, **kwargs):
    available_editor(SurveillanceDialog)
    return open_in_context(SurveillanceDialog(iface, anchor, table, **kwargs), origin)


def open_photo_editor(iface, anchor, uid, *, origin=None):
    available_editor(PhotoDialog)
    return open_in_context(PhotoDialog(iface, anchor, uid), origin)


class SurveillanceHome(QDialog):
    def __init__(self, iface):
        super().__init__(iface.mainWindow())
        self.iface,self.anchor=iface,anchor_layer()
        self.db=connection_for_layer(self.anchor,PARENTS)
        self.source=self.anchor.source();self.offset=0;self.children=set()
        self.setWindowTitle('Suivi du patrimoine — Gérer les fiches')
        layout=QVBoxLayout(self)
        self.scope=ParentSelector(self.db);layout.addWidget(self.scope)
        self.scope.context.setMaximumHeight(55)
        self.scope.context.anchorClicked.connect(self.navigate)
        clear_scope = QPushButton('Effacer le filtre patrimonial')
        clear_scope.clicked.connect(lambda: self.scope.set_parent(None))
        layout.addWidget(clear_scope, alignment=Qt.AlignRight)
        filters=QHBoxLayout();self.family=QComboBox();self.family.addItem('Désordres','desordres');self.family.addItem('Observations','observations')
        self.search=QLineEdit();self.search.setPlaceholderText('Rechercher une désignation… Entrée pour rechercher');self.search.setClearButtonEnabled(True)
        filters.addWidget(self.family);filters.addWidget(self.search);layout.addLayout(filters)
        self.list=QListWidget();layout.addWidget(self.list)
        self.list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.count=QLabel();layout.addWidget(self.count)
        actions=QHBoxLayout()
        self.edit=QPushButton('Modifier');self.observe=QPushButton('Ajouter une observation');self.open=QPushButton('Consulter')
        self.delete=QPushButton('Supprimer…')
        from .lifecycle_dialog import menu_button
        cycle = menu_button(self, self.lifecycle)
        cycle.setEnabled(not self.db.readonly)
        reorganize=QPushButton('Réorganiser…')
        reorganize.setEnabled(not self.db.readonly)
        reorganize.clicked.connect(self.reorganize)
        self.prev=QPushButton('←');self.next=QPushButton('→')
        for button in (self.prev,self.next,self.edit,self.observe,self.open,reorganize,cycle,self.delete):actions.addWidget(button)
        layout.addLayout(actions)
        self.message=QLabel();self.message.setWordWrap(True);layout.addWidget(self.message)
        self.recovery=QPushButton('Examiner les imports interrompus…');layout.addWidget(self.recovery)
        close=QPushButton('Retour à l’accueil');close.clicked.connect(self.reject);layout.addWidget(close)
        self.edit.clicked.connect(self.modify);self.observe.clicked.connect(self.add_observation)
        self.open.clicked.connect(self.details);self.list.itemDoubleClicked.connect(self.details)
        self.delete.clicked.connect(self.remove)
        self.scope.changed.connect(self.reset);self.family.currentIndexChanged.connect(self.reset);self.search.returnPressed.connect(self.reset)
        self.prev.clicked.connect(lambda:self.page(-100));self.next.clicked.connect(lambda:self.page(100))
        self.recovery.clicked.connect(self.recover)
        self.finished.connect(self.closed);events.changed.connect(self.on_change)
        initialize_window(self, "surveillance_home", iface.mainWindow())
        _track_dialog(self);self.refresh()

    def layer(self):return self.anchor

    def reset(self,*_):self.offset=0;self.refresh()
    def page(self,delta):self.offset=max(0,self.offset+delta);self.refresh()

    def refresh(self,*_):
        family=self.family.currentData();parent=self.scope.value()
        source = f"{family} t JOIN v_objets_patrimoine v ON v.famille='{family}' AND v.objet_id=t.id"
        where='casefold(v.designation) LIKE casefold(?)';args=['%'+self.search.text().strip()+'%']
        if parent:
            # Les liens directs sont indexés ; aucun balayage du sous-arbre complet.
            where+=' AND id IN (SELECT objet_id FROM v_liens_patrimoine WHERE famille=? AND parent_famille=? AND parent_id=?)'
            args.extend((family,*parent))
        total=self.db.execute(f'SELECT count(*) FROM {source} WHERE '+where,args).fetchone()[0]
        order='date_observation DESC,' if family=='observations' else ''
        rows=self.db.execute(f'SELECT id,v.designation,count(*) OVER (PARTITION BY v.designation) FROM {source} WHERE '+where+f' ORDER BY {order}v.designation,id LIMIT 100 OFFSET ?',(*args,self.offset)).fetchall()
        same_family = family == getattr(self, '_listed_family', None)
        current = self.list.currentItem() if same_family else None
        selected = current.data(Qt.UserRole) if current else None
        selected_ids = {item.data(Qt.UserRole) for item in self.list.selectedItems()} if same_family else set()
        scroll = self.list.verticalScrollBar().value() if same_family else 0
        self._listed_family = family
        self.list.clear()
        for uid, name, count in rows:
            label = patrimoine.libelle_metier(name) or 'Sans désignation'
            context = patrimoine.contexte_designation(self.db, (family, uid)) if count > 1 else ''
            item = QListWidgetItem(f'{label} · {context}' if context else label)
            item.setData(Qt.UserRole, uid)
            self.list.addItem(item)
            if uid == selected:
                self.list.setCurrentItem(item, QItemSelectionModel.NoUpdate)
            item.setSelected(uid in selected_ids)
        self.list.verticalScrollBar().setValue(scroll)
        self.count.setText(f'{total} fiche(s)'+(' directement rattachée(s) au patrimoine choisi' if parent else '')+f' · affichage {self.offset+1 if rows else 0} à {self.offset+len(rows)}')
        self.prev.setEnabled(self.offset>0);self.next.setEnabled(self.offset+len(rows)<total)
        self.observe.setEnabled(family=='desordres')
        self.delete.setEnabled(not self.db.readonly)
        self.recovery.setVisible(bool(pending(project_root() or self.db.path.parent)))

    def on_change(self,path):
        if path==str(self.db.path):self.refresh()

    def keep(self,dialog):
        self.children.add(dialog);dialog.finished.connect(lambda:self.children.discard(dialog));return dialog

    def launch(self,table,**kwargs):
        try:
            ensure_saved(self.anchor,self.source)
            return self.keep(open_editor(self.iface,self.anchor,table,origin=self,**kwargs))
        except (ValueError,SqlError,RuntimeError) as error:self.message.setText(str(error))

    def chosen(self):
        item=self.list.currentItem()
        return (self.family.currentData(),item.data(Qt.UserRole)) if item else None

    def modify(self):
        chosen=self.chosen()
        if chosen:return self.launch(chosen[0],uid=chosen[1])

    def reorganize(self):
        from .plugin import _active_plugin
        chosen = self.chosen()
        if chosen and _active_plugin is not None:
            return _active_plugin.reorganize(*chosen, layer=self.anchor)

    def add_observation(self):
        chosen=self.chosen()
        if chosen and chosen[0]=='desordres':return self.launch('observations',parent=chosen)

    def remove(self):
        self.lifecycle('delete')

    def lifecycle(self, operation):
        from .plugin import _active_plugin
        roots = tuple((self.family.currentData(), item.data(Qt.UserRole)) for item in self.list.selectedItems())
        if roots and _active_plugin is not None:
            _active_plugin.lifecycle_command(self, operation, roots, layer=self.anchor,
                                             check=lambda _: ensure_saved(self.anchor, self.source))

    def details(self,*_):
        chosen=self.chosen()
        if chosen:open_object(self,*chosen,self.children)

    def navigate(self,url):
        pieces=url.path().split('/',1)
        if len(pieces)==2:open_object(self,*pieces,self.children)

    def recover(self):
        root=project_root() or self.db.path.parent;journals=pending(root)
        if QMessageBox.question(self,'Imports interrompus',
            f'{len(journals)} lot(s) à examiner. Retirer seulement les copies intactes sans référence en base ? Les fichiers référencés ou modifiés seront conservés.',
            QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:
            ensure_saved(self.anchor,self.source)
            # Réserver la base pendant la vérification des références et le nettoyage.
            from .spatialite import transaction
            with transaction(self.db):
                count=sum(recover(self.db,root,journal) for journal in journals)
            self.message.setText(f'{count} copie(s) inutilisée(s) retirée(s).');self.refresh()
        except (ValueError,OSError,SqlError) as error:self.message.setText(str(error))

    def closed(self,*_):
        self.scope.object.timer.stop()
        for child in tuple(self.children):
            if window_alive(child) and not isinstance(child, SurveillanceDialog):
                child.close()
        events.changed.disconnect(self.on_change);self.db.close();_dialogs.discard(self)


def dispatch(iface,layer_id,uid,operation,*,origin=None):
    layer=QgsProject.instance().mapLayer(layer_id)
    if layer is None:raise ValueError('La couche a été retirée.')
    family=business_table(QgsDataSourceUri(layer.source()));uid=str(UUID(str(uid)))
    from .suivi import destination
    destination(family, operation)
    if operation=='éditer' and family=='photos':
        return open_photo_editor(iface,layer,uid,origin=origin)
    if operation=='éditer':return open_editor(iface,layer,family,uid=uid,origin=origin)
    if operation=='photographier':return open_editor(iface,layer,'observations',uid=uid,origin=origin)
    return open_editor(iface,layer,'desordres' if operation=='signaler' else 'observations',parent=(family,uid),origin=origin)


def close_dialogs():
    for dialog in tuple(_dialogs):
        if not window_alive(dialog):
            continue
        if isinstance(dialog,(SurveillanceDialog,PhotoDialog)):
            dialog.retire()
        else:
            dialog.close()


class PhotoDialog(QDialog):
    """Correction des attributs d'une photo enregistrée, sans toucher à son fichier."""
    def __init__(self,iface,anchor,uid):
        super().__init__(iface.mainWindow())
        ensure_saved(anchor,anchor.source())
        self.iface,self.anchor,self.source=iface,anchor,anchor.source()
        self.db=connection_for_layer(anchor,(*PARENTS,'desordres','observations','photos'))
        self.uid=uid;self.retired=False;self.committed=False
        self.project_file=QgsProject.instance().fileName()
        stat=self.db.path.stat();self.identity=(stat.st_dev,stat.st_ino)
        try:record=read_record(self.db,'photos',uid)
        except Exception:self.db.close();raise
        self.revision=record['version']
        self.setAttribute(Qt.WA_DeleteOnClose);self.setWindowTitle('Corriger une photographie')
        layout=QVBoxLayout(self);layout.setContentsMargins(10,10,10,10);layout.setSpacing(8)
        note=QLabel('Correction des métadonnées. Le rattachement, la référence et le fichier sont conservés.');note.setWordWrap(True);layout.addWidget(note)
        if not record['storage_key']:
            layout.addWidget(QLabel('Fiche sans fichier associé.'))
        self.attributes=Attributes(self.db,'photos',record);layout.addWidget(scroll_page(self.attributes),1)
        self.initial_state=self.attributes.values()
        self.message=QLabel();self.message.setWordWrap(True);layout.addWidget(self.message)
        if not self.db.readonly:
            from .lifecycle_dialog import menu_button
            layout.addWidget(menu_button(self, self.lifecycle), alignment=Qt.AlignRight)
        self.buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.save);self.buttons.rejected.connect(self.reject);layout.addWidget(self.buttons)
        self.buttons.button(QDialogButtonBox.Save).setVisible(not self.db.readonly)
        self.attributes.changed.connect(self.update_close_label)
        self.update_close_label()
        initialize_window(self, "surveillance_photo", iface.mainWindow())
        self.finished.connect(self.closed);_track_dialog(self)

    def lifecycle(self, operation):
        from .plugin import _active_plugin
        if self.retired or _active_plugin is None:
            return
        if self.has_draft():
            self.message.setText('Enregistrez ou abandonnez le brouillon avant cette opération.')
            return
        if _active_plugin.lifecycle_command(self, operation, (('photos', self.uid),), layer=self.anchor,
                                            check=lambda _: ensure_saved(self.anchor, self.source)):
            self.committed = True
            self.accept()

    def save(self):
        try:
            if self.retired:raise ValueError('Le contexte a changé. Rouvrez la photographie.')
            ensure_saved(self.anchor,self.source);stat=self.db.path.stat()
            if self.project_file!=QgsProject.instance().fileName() or self.identity!=(stat.st_dev,stat.st_ino):
                raise ValueError('Le projet ou la base a changé. Rouvrez la photographie.')
            save_photo(self.db,self.uid,self.revision,self.attributes.values())
            self.committed=True;refresh(self.db,{'photos'});self.accept()
        except (ValueError,OSError,SqlError,RuntimeError) as error:self.message.setText(str(error))

    def has_draft(self):
        return not self.committed and self.attributes.values() != self.initial_state

    def update_close_label(self):
        self.buttons.button(QDialogButtonBox.Cancel).setText('Annuler' if self.has_draft() else 'Fermer')

    def reject(self):
        if self.has_draft():
            if QMessageBox.question(self,'Annuler la correction','Abandonner cette correction ?',
                    QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        super().reject()

    def retire(self):
        self.retired=True
        if not self.has_draft():
            self.reject()
            return
        self.closed()
        freeze_fields(self.attributes)
        self.buttons.button(QDialogButtonBox.Save).hide()
        self.message.setText('Projet changé ou extension désactivée. Copiez le brouillon utile puis fermez cette fiche.')
        reveal(self)

    def closed(self,*_):
        if self in _dialogs:
            self.db.close();_dialogs.discard(self)


class SurveillanceAction(QgsMapLayerAction):
    def __init__(self,iface,operation):
        labels={'signaler':'Suivi du patrimoine · Signaler un désordre','visiter':'Suivi du patrimoine · Consigner une observation','éditer':'Suivi du patrimoine · Modifier la fiche'}
        super().__init__(labels[operation],iface.mainWindow())
        self.operation=operation;self.iface=iface
        self.triggeredForFeature.connect(self.run)

    def canRunUsingLayer(self,layer,context=None):
        if layer is None or layer.providerType()!='spatialite':return False
        family=business_table(QgsDataSourceUri(layer.source()))
        return family in (('desordres','observations') if self.operation=='éditer' else
                          (*PARENTS,'desordres') if self.operation=='visiter' else PARENTS)

    def run(self,layer,feature,*_):
        try:return dispatch(self.iface,layer.id(),feature['id'],self.operation)
        except (ValueError,SqlError,RuntimeError) as error:self.iface.messageBar().pushWarning('Suivi du patrimoine',str(error))
