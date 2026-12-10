"""Consultation des enfants directs, avec une seule fiche QGIS par fenêtre."""
from collections import Counter
from sqlite3 import Error as SqlError
from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtGui import QIcon, QImageReader, QPixmap
from qgis.PyQt.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QLabel,
                                 QPushButton, QTableWidget, QTableWidgetItem, QTabWidget,
                                 QVBoxLayout, QWidget)
from qgis.core import QgsExpression, QgsFeatureRequest, QgsWkbTypes
from qgis.gui import QgsAttributeFormInterface, QgsAttributeEditorContext
from .form_catalog import FORM_TARGETS, LAYER_TABLE, RELATIONS, TITLES
from .linked_objects import AUTONOMOUS, SUPPORTS, free_objects
from .patrimony_forms import matching_layers, value
from .photo_paths import resolve_photo


def sources(layer, family):
    variants = matching_layers(layer, LAYER_TABLE.get(family, family))
    complete = [candidate for candidate in variants if not candidate.subsetString()]
    return complete[:1] or variants


def request_equal(field, key):
    return QgsFeatureRequest().setFilterExpression(QgsExpression.createFieldEqualityExpression(field, key))


def parent_field(table):
    if table in FORM_TARGETS:
        return FORM_TARGETS[table].fk
    return {'systemes': 'systeme_endiguement_id', 'ah': 'ah_id', 'observations': 'observation_id'}[table]


def related(layer, table, uid, family):
    if table == 'systemes' and family == 'troncons_virtuels':
        digues = related(layer, table, uid, 'digues')
        if not digues:
            return []
        keys = ','.join(QgsExpression.quotedString(str(feature['id'])) for _, feature in digues)
        request = QgsFeatureRequest().setFilterExpression(f'"digue_id" IN ({keys})')
    else:
        request = request_equal(parent_field(table), uid)
    rows = {}
    for child in sources(layer, family):
        fields = child.fields()
        names = ('id','libelle','nom','intitule','designation','storage_key','date_photo',
                 'date_observation','observateur','type_prestation','commentaire','date_debut',
                 'ah_id','debut_m','fin_m')
        if family != 'ah_sections':
            request.setFlags(QgsFeatureRequest.NoGeometry)
        request.setSubsetOfAttributes([k for k in names if fields.indexOf(k) >= 0], fields)
        for feature in child.getFeatures(request):
            rows[str(feature['id'])] = child, feature
    return list(rows.values())


def display(layer, feature):
    context = layer.createExpressionContext()
    context.setFeature(feature)
    label = QgsExpression(layer.displayExpression()).evaluate(context)
    return str(label or 'Sans désignation')


class RelationEvents(QgsAttributeFormInterface):
    def __init__(self, form, panel):
        super().__init__(form)
        self.panel = panel

    def featureChanged(self):
        self.panel.refresh()


class Relations(QWidget):
    def __init__(self, form, table, tabs):
        super().__init__(tabs)
        self.form, self.table, self.tabs = form, table, tabs
        self.dialogs = set()
        self.capture = None
        self.family = QComboBox(self)
        self.family.setObjectName('gemapi_child_family')
        for child in RELATIONS[table]:
            self.family.addItem(TITLES[child], child)
        self.count = QLabel(self)
        self.listing = QTableWidget(0, 2, self)
        self.listing.setObjectName('gemapi_children')
        self.listing.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.listing.setSelectionMode(QAbstractItemView.SingleSelection)
        self.listing.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.listing.verticalHeader().hide()
        self.listing.horizontalHeader().setStretchLastSection(True)
        self.listing.setColumnWidth(0, 275)
        self.open = QPushButton('Ouvrir la fiche', self)
        self.open.setObjectName('gemapi_open_child')
        self.create = QPushButton('Créer depuis cette fiche…', self)
        self.create.setObjectName('gemapi_add_child')
        self.attach = QPushButton('Rattacher un objet libre…', self)
        self.attach.setObjectName('gemapi_attach_child')
        bar = QHBoxLayout()
        bar.addWidget(self.family)
        bar.addWidget(self.count)
        bar.addStretch()
        actions = QHBoxLayout()
        for button in (self.open, self.create, self.attach):
            actions.addWidget(button)
        actions.addStretch()
        layout = QVBoxLayout(self)
        layout.addLayout(bar)
        layout.addWidget(self.listing)
        layout.addLayout(actions)
        self.family.currentIndexChanged.connect(self.refresh)
        self.listing.itemSelectionChanged.connect(self.selection_changed)
        self.listing.itemDoubleClicked.connect(self.open_child)
        self.open.clicked.connect(self.open_child)
        self.create.clicked.connect(self.create_child)
        self.attach.clicked.connect(self.attach_child)
        self.tabs.currentChanged.connect(self.refresh)

    def uid(self):
        if not self.form.layer() or self.form.mode() == QgsAttributeEditorContext.AddFeatureMode:
            return None
        return value(self.form.feature(), 'id')

    def refresh(self, *_):
        if self.tabs.currentWidget() is not self:
            return
        family = self.family.currentData()
        uid = self.uid()
        self.create.setEnabled(bool(uid) and not (self.table == 'systemes' and family == 'troncons_virtuels'))
        self.attach.setVisible(family in AUTONOMOUS)
        self.attach.setEnabled(bool(uid))
        columns = ('Photographie', 'Date') if family == 'photos' else ('Désignation', 'Précisions')
        self.listing.setHorizontalHeaderLabels(columns)
        rows = related(self.form.layer(), self.table, uid, family) if uid else []
        self.rows = {str(f['id']): (layer, f) for layer, f in rows}
        self.listing.setRowCount(0)
        for label, key in sorted((display(layer, f), str(f['id'])) for layer, f in rows):
            _, feature = self.rows[key]
            row = self.listing.rowCount()
            self.listing.insertRow(row)
            cell = QTableWidgetItem(label)
            if family == 'photos':
                path = resolve_photo(value(feature, 'storage_key'))
                if path:
                    reader = QImageReader(str(path))
                    reader.setAutoTransform(True)
                    reader.setScaledSize(reader.size().scaled(90, 62, Qt.KeepAspectRatio))
                    cell.setIcon(QIcon(QPixmap.fromImage(reader.read())))
                    self.listing.setIconSize(QSize(90,62))
                    self.listing.setRowHeight(row,66)
                detail = value(feature,'date_photo')
            else:
                detail = next((value(feature, k) for k in ('date_observation', 'type_prestation',
                              'commentaire','date_debut') if value(feature,k)), '')
            cell.setData(Qt.UserRole, key)
            self.listing.setItem(row,0,cell)
            self.listing.setItem(row,1,QTableWidgetItem(str(detail or '')))
        self.count.setText(f'{len(rows)} objet' + ('s' if len(rows)>1 else '') if uid else
                           'Enregistrez le parent pour lui ajouter des objets.')
        if rows:
            self.listing.selectRow(0)
        self.selection_changed()

    def selection_changed(self):
        self.open.setEnabled(bool(self.listing.selectedItems()))

    def keep_dialog(self, dlg):
        if dlg is not None:
            self.dialogs.add(dlg)
            def closed(*_):
                self.dialogs.discard(dlg)
                if not sip.isdeleted(self):
                    self.refresh()
            dlg.finished.connect(closed)
        return dlg

    def open_child(self, *_):
        from qgis.utils import iface
        row = self.listing.currentRow()
        if row < 0:
            return
        key = self.listing.item(row,0).data(Qt.UserRole)
        layer, _ = self.rows[key]
        family = self.family.currentData()
        if family == 'prestations':
            from .plugin import _active_plugin
            _active_plugin.open_prestation(key)
            return
        # Le catalogue complet assure l'unicité. Ouvrir la variante spatiale
        # lorsqu'elle existe pour garder la numérisation native disponible.
        candidates = [candidate for candidate in matching_layers(layer, LAYER_TABLE.get(family,family))
                      if candidate.isSpatial() and candidate != layer]
        for candidate in (*candidates, layer):
            feature = next(candidate.getFeatures(request_equal('id', key)), None)
            if feature is not None:
                layer = candidate
                break
        else:
            self.refresh()
            return
        dlg = self.keep_dialog(iface.getFeatureForm(layer, feature))
        dlg.setObjectName('gemapi_child_dialog')
        dlg.setAttribute(Qt.WA_DeleteOnClose)
        dlg.show()

    def attach_child(self):
        from qgis.PyQt.QtWidgets import QInputDialog
        from .plugin import _active_plugin
        family, uid = self.family.currentData(), self.uid()
        if not uid or family not in AUTONOMOUS or self.table not in SUPPORTS[family]:
            return
        layer = self.form.layer()
        try:
            choices = dict(free_objects(_active_plugin.session.connection(), family))
        except (ValueError, OSError, SqlError) as error:
            self.count.setText(str(error))
            return
        if not choices:
            self.count.setText('Aucun objet libre de cette famille.')
            return
        counts = Counter(choices.values())
        ordered = sorted(choices, key=lambda key: (choices[key],key))
        labels = [choices[key] if counts[choices[key]] == 1
                  else choices[key] + ' · réf. ' + key[:8] for key in ordered]
        choice, ok = QInputDialog.getItem(self, 'Rattacher un objet libre', 'Objet à rattacher', labels, 0, False)
        if ok:
            self.keep_dialog(_active_plugin.open_reparent(layer, family, ordered[labels.index(choice)], (self.table, uid)))

    def prefill_linked(self, plugin, family, uid):
        dlg = self.keep_dialog(plugin.open_linked(family, layer=self.form.layer()))
        if dlg is not None:
            dlg.parent_kind.setCurrentIndex(dlg.parent_kind.findData(self.table))
            dlg.parent_object.setCurrentIndex(dlg.parent_object.findData(uid))

    def create_child(self):
        from qgis.utils import iface
        from .plugin import _active_plugin
        from . import linear_dialog, secteurs, suivi
        uid, child, layer = self.uid(), self.family.currentData(), self.form.layer()
        if not uid:
            return
        if layer.isModified():
            iface.messageBar().pushWarning('Relations', 'Enregistrez ou annulez les modifications de la fiche parente.')
            return
        if child in SUPPORTS:
            self.prefill_linked(_active_plugin, child, uid)
        elif child in ('desordres', 'observations', 'photos'):
            op = {'desordres':'signaler', 'observations':'visiter', 'photos':'photographier'}[child]
            self.keep_dialog(suivi.ouvrir(iface, layer.id(), str(uid), op))
        elif child == 'troncons_virtuels' and self.table=='digues':
            self.keep_dialog(secteurs.ouvrir(iface, layer.id(), uid))
        elif child in ('digues', 'ah_sections'):
            anchors = sources(layer,child)
            if anchors:
                dlg = self.keep_dialog(linear_dialog.dispatch(iface,'create',anchors[0].id(),
                                       uid if child=='ah_sections' else None,child))
                if dlg is not None:
                    dlg.parent.setCurrentIndex(dlg.parent.findData(uid))
        elif child in ('ah_ouvrage', 'ah_stockage'):
            self.create_component(iface, child, uid)
        elif child == 'prestations':
            if _active_plugin.creation is not None:
                iface.messageBar().pushWarning('Prestation', 'Terminez la prestation déjà ouverte.')
                return
            _active_plugin.show_creation()
            dlg = _active_plugin.creation
            if dlg is not None:
                dlg._add_selection(self.table,(str(uid),),display(layer,self.form.feature()))
                dlg._active_patrimony_family = self.table
                dlg._update_position_state()
                dlg._filter_objects()
                dlg._update_geometry_status()
                dlg._update_save_state()

    def create_component(self, iface, child, uid):
        from .digitize import GeometryCapture
        candidates = sources(self.form.layer(),child)
        if not candidates or self.capture is not None:
            return
        window = self.window() if self.window().isModal() else None
        layer = candidates[0]
        kind = {QgsWkbTypes.PointGeometry:'point', QgsWkbTypes.PolygonGeometry:'polygon',
                QgsWkbTypes.LineGeometry:'line'}[layer.geometryType()]
        canvas = iface.mapCanvas()
        def completed(geom, message):
            self.capture = None
            if window is not None and not sip.isdeleted(window):
                window.show()
            if geom is None or sip.isdeleted(self) or sip.isdeleted(layer):
                return
            if not layer.isEditable() and not iface.vectorLayerTools().startEditing(layer):
                return
            iface.vectorLayerTools().addFeature(layer, {layer.fields().indexOf('ah_id'):uid}, geom)
            self.refresh()
        self.capture = GeometryCapture(canvas,kind,completed,layer.crs())
        if window is not None:
            window.hide()
        self.capture.start()
        self.destroyed.connect(lambda *_, capture=self.capture: capture and capture.cancel(notify=False))
        iface.messageBar().pushInfo(TITLES[child],'Dessinez la géométrie sur la carte.')


def install(form, table):
    if table not in RELATIONS or hasattr(form, '_gemapi_relations'):
        return
    for tabs in form.findChildren(QTabWidget):
        index = next((i for i in range(tabs.count()) if tabs.tabText(i)=='Relations'), -1)
        if index < 0:
            continue
        placeholder = tabs.widget(index)
        current = tabs.currentIndex()
        tabs.removeTab(index)
        panel = Relations(form, table, tabs)
        tabs.insertTab(index, panel, 'Relations')
        tabs.setCurrentIndex(current)
        # QGIS conserve des références aux conteneurs natifs pendant les
        # changements d'entité. La page masquée suit la durée de vie du formulaire.
        placeholder.hide()
        form._gemapi_relations = panel
        controller = RelationEvents(form,panel)
        form.addInterface(controller)
        form._gemapi_relation_interface = controller
        panel.refresh()
        return
