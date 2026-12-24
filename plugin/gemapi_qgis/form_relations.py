"""Relations directes et consultation dans les listes natives de QGIS."""
import sqlite3

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QSize, QTimer
from qgis.PyQt.QtGui import QIcon, QImageReader, QPixmap
from qgis.PyQt.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QLabel,
                                 QPushButton, QTableWidget, QTableWidgetItem, QTabWidget,
                                 QVBoxLayout, QWidget, QInputDialog)
from qgis.core import QgsExpression, QgsFeatureRequest, QgsWkbTypes, QgsProject
from qgis.gui import QgsAttributeFormInterface, QgsAttributeEditorContext, QgsDualView
from .date_display import display_date
from .project_context import layer_path
from .form_catalog import FORM_TARGETS, LAYER_TABLE, RELATIONS, RELATION_TABS, TITLES
from .linked_objects import SUPPORTS
from .patrimony_forms import matching_layers, value
from .photo_paths import resolve_photo

CREATABLE_CHILDREN = ('prestations', *SUPPORTS, 'digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage', 'troncons_virtuels')

def sources(layer, family):
    if family == "troncons_virtuels":
        project = QgsProject.instance()
        relation = project.relationManager().relation("troncons_virtuels__digue_id")
        child = relation.referencingLayer()
        if (relation.isValid() and relation.referencedLayer() == layer
                and layer_path(child, project) == layer_path(layer, project)):
            return [child]
        return []
    variants = matching_layers(layer, LAYER_TABLE.get(family, family))
    # Le catalogue représente toutes les dimensions, en conservant son éventuel
    # filtre utilisateur. Ne jamais modifier subsetString ou sélection de couche.
    catalogues = [candidate for candidate in variants if not candidate.isSpatial()]
    if catalogues:
        return catalogues[:1]
    complete = [candidate for candidate in variants if not candidate.subsetString()]
    return complete[:1] or variants


def request_equal(field, key):
    return QgsFeatureRequest().setFilterExpression(QgsExpression.createFieldEqualityExpression(field, key))


def parent_field(table):
    if table in FORM_TARGETS:
        return FORM_TARGETS[table].fk
    return {'systemes': 'systeme_endiguement_id', 'ah': 'ah_id', 'observations': 'observation_id'}[table]


def related(layer, table, uid, family):
    if family not in RELATIONS.get(table, ()):
        return []
    request = request_equal(parent_field(table), uid)
    rows = {}
    for child in sources(layer, family):
        fields = child.fields()
        names = ('id','libelle','nom','designation','storage_key','date_photo',
                 'date_observation','type_prestation','commentaire','date_debut',
                 'ah_id','debut_m','fin_m')
        names += tuple(QgsExpression(child.displayExpression()).referencedColumns())
        if family != 'ah_sections':
            request.setFlags(QgsFeatureRequest.NoGeometry)
        request.setSubsetOfAttributes([k for k in names if fields.indexOf(k) >= 0], fields)
        for feature in child.getFeatures(request):
            rows[str(feature['id'])] = child, feature
    return list(rows.values())


def display(layer, feature):
    from .patrimoine import libelle_metier
    context = layer.createExpressionContext()
    context.setFeature(feature)
    label = QgsExpression(layer.displayExpression()).evaluate(context)
    return libelle_metier(label) or 'Sans désignation'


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
            self.family.addItem("Prestations directes" if child == 'prestations' else TITLES[child], child)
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
        bar = QHBoxLayout()
        bar.addWidget(self.family)
        bar.addWidget(self.count)
        bar.addStretch()
        actions = QHBoxLayout()
        for button in (self.open, self.create):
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
        item = self.listing.item(self.listing.currentRow(), 0)
        same_list = getattr(self, '_shown_relation', None) == (family, uid)
        selected = item.data(Qt.UserRole) if item is not None and same_list else None
        scroll = self.listing.verticalScrollBar().value() if same_list else 0
        self._shown_relation = family, uid
        self.create.setText('Gestion des tronçons…' if family == 'troncons_virtuels'
                            else 'Créer depuis cette fiche…')
        self.create.setVisible(family in CREATABLE_CHILDREN)
        self.create.setEnabled(bool(uid) and family in CREATABLE_CHILDREN)
        columns = ('Photographie', 'Date') if family == 'photos' else ('Désignation', 'Précisions')
        self.listing.setHorizontalHeaderLabels(columns)
        rows = related(self.form.layer(), self.table, uid, family) if uid else []
        self.rows = {str(f['id']): (layer, f) for layer, f in rows}
        self.listing.setRowCount(0)
        selected_row = None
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
                detail = display_date(value(feature, 'date_photo'))
            else:
                detail = (display_date(value(feature, 'date_observation')) or value(feature, 'type_prestation')
                          or value(feature, 'commentaire') or display_date(value(feature, 'date_debut')))
            cell.setData(Qt.UserRole, key)
            self.listing.setItem(row,0,cell)
            self.listing.setItem(row,1,QTableWidgetItem(str(detail or '')))
            if key == selected:
                selected_row = row
        self.count.setText(f'{len(rows)} objet' + ('s' if len(rows)>1 else '') if uid else
                           'Enregistrez le parent pour lui ajouter des objets.')
        if selected_row is not None:
            self.listing.selectRow(selected_row)
        elif rows and not same_list:
            self.listing.selectRow(0)
        self.listing.verticalScrollBar().setValue(scroll)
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
        expression = QgsExpression.createFieldEqualityExpression(parent_field(self.table), self.uid())
        # Une nouvelle table native ; aucun filtre ou brouillon préexistant réutilisé.
        dlg = iface.showAttributeTable(layer, expression)
        if dlg is None:
            return
        def position():
            if sip.isdeleted(dlg) or sip.isdeleted(layer):
                return
            dual = next((sip.cast(w, QgsDualView) for w in dlg.findChildren(QWidget)
                         if w.inherits('QgsDualView')), None)
            if dual is not None:
                dual.setView(QgsDualView.AttributeEditor)
                feature = next(layer.getFeatures(request_equal('id', key)), None)
                if feature is not None:
                    dual.setCurrentEditSelection([feature.id()])
            # Le passage au mode formulaire restaure la taille mémorisée par
            # QGIS : appliquer la taille de consultation après ce changement.
            window = dlg.window()  # QGIS peut renvoyer le dialogue contenu.
            screen = window.screen().availableGeometry()
            window.resize(min(1080, screen.width()-60), min(760, screen.height()-80))
        QTimer.singleShot(0, position)

    def create_child(self):
        from qgis.utils import iface
        from . import secteurs
        uid, child, layer = self.uid(), self.family.currentData(), self.form.layer()
        if not uid or child not in CREATABLE_CHILDREN:
            return
        if child == 'prestations':
            from .native_edit import ensure_saved
            from .plugin import _active_plugin
            try:
                ensure_saved(layer)
                if _active_plugin is None:
                    raise ValueError("Activez gemapi-qgis.")
                _active_plugin.open_creation_from_parent((self.table, str(uid)))
            except (ValueError, sqlite3.Error, RuntimeError) as error:
                iface.messageBar().pushWarning("Prestations", str(error))
        elif child == 'troncons_virtuels' and self.table=='digues':
            self.keep_dialog(secteurs.ouvrir(iface, layer.id(), uid))
        else:
            self.create_component(iface, child, uid)

    def create_component(self, iface, child, uid):
        from .digitize import GeometryCapture
        candidates = [layer for layer in matching_layers(self.form.layer(),child) if layer.isSpatial()]
        if not candidates or self.capture is not None:
            return
        kinds={QgsWkbTypes.PointGeometry:'Ponctuel',QgsWkbTypes.LineGeometry:'Linéaire',QgsWkbTypes.PolygonGeometry:'Surfacique'}
        by_kind={layer.geometryType():layer for layer in candidates}
        selected=next(iter(by_kind))
        if len(by_kind)>1:
            choices=[kinds[key] for key in sorted(by_kind)]
            choice,ok=QInputDialog.getItem(self,'Créer '+TITLES[child], 'Géométrie',choices,0,False)
            if not ok:return
            selected=next(key for key in by_kind if kinds[key]==choice)
        window = self.window() if self.window().isModal() else None
        layer = by_kind[selected]
        source=layer.source()
        kind = {QgsWkbTypes.PointGeometry:'point', QgsWkbTypes.PolygonGeometry:'polygon',
                QgsWkbTypes.LineGeometry:'line'}[layer.geometryType()]
        canvas = iface.mapCanvas()
        def completed(geom, message):
            self.capture = None
            if window is not None and not sip.isdeleted(window):
                window.show()
            if geom is None or sip.isdeleted(self) or sip.isdeleted(layer):
                return
            if QgsProject.instance().mapLayer(layer.id()) is not layer or layer.source()!=source or self.uid()!=uid:
                iface.messageBar().pushWarning('Création native','Le contexte a changé. Relancez la création depuis le parent.')
                return
            if not layer.isEditable() and not iface.vectorLayerTools().startEditing(layer):
                return
            if QgsWkbTypes.isMultiType(layer.wkbType()):geom.convertToMultiType()
            attributes={layer.fields().indexOf(parent_field(self.table)):uid}
            if child in SUPPORTS:
                attributes.update({layer.fields().indexOf(FORM_TARGETS[parent].fk):None
                                   for parent in SUPPORTS[child] if parent!=self.table})
            iface.vectorLayerTools().addFeature(layer, attributes, geom)
            self.refresh()
        self.capture = GeometryCapture(canvas,kind,completed,layer.crs())
        if window is not None:
            window.hide()
        self.capture.start()
        self.destroyed.connect(lambda *_, capture=self.capture: capture and capture.cancel(notify=False))
        iface.messageBar().pushInfo(TITLES[child],'Dessinez la géométrie sur la carte.')


def install(form, table):
    if table not in RELATION_TABS or hasattr(form, '_gemapi_relations'):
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
