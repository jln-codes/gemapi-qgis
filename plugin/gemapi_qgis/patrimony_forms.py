"""Sélecteur de parent intégré à QgsAttributeForm, sans écriture SQL directe."""
from collections import Counter
from pathlib import Path
from weakref import WeakSet

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QTimer, QObject, QEvent
from qgis.PyQt.QtWidgets import (QComboBox, QFormLayout, QGroupBox, QLabel,
                                QPlainTextEdit, QTextEdit, QWidget)
from qgis.core import NULL, QgsDataSourceUri, QgsProject, QgsVectorLayer
from qgis.gui import (QgsAttributeForm, QgsAttributeFormInterface, QgsAttributeEditorContext,
                      QgsEditorWidgetWrapper)

from .linked_objects import SUPPORTS, AUTONOMOUS
from .record import TARGETS

_selectors = WeakSet()


def value(feature, field):
    if field not in feature.fields().names(): return None
    result = feature[field]
    return None if result is None or result == NULL or result == '' else result


def active():
    from .plugin import _active_plugin
    return _active_plugin is not None and not _active_plugin._unloading


def matching_layers(layer, table):
    """Lire les couches du même fichier, avec leur tampon/transaction QGIS."""
    if sip.isdeleted(layer): return []
    database = Path(QgsDataSourceUri(layer.source()).database()).resolve()
    return [candidate for candidate in QgsProject.instance().mapLayers().values()
            if isinstance(candidate, QgsVectorLayer) and candidate.providerType() == 'spatialite'
            and QgsDataSourceUri(candidate.source()).table() == table
            and Path(QgsDataSourceUri(candidate.source()).database()).resolve() == database]


def parent_rows(layer, table):
    ah_names = {}
    for candidate in matching_layers(layer, 'ah'):
        ah_names.update({str(f['id']): value(f, 'nom') or 'AH sans nom' for f in candidate.getFeatures()})
    rows = {}
    for candidate in matching_layers(layer, table):
        for feature in candidate.getFeatures():
            uid = value(feature, 'id')
            if not uid: continue  # No persistent identity usable by a foreign key yet.
            label = value(feature, TARGETS[table].name) or value(feature, 'designation')
            label = str(label or (TARGETS[table].label + ' sans désignation'))
            if table.startswith('ah_'):
                label += ' — ' + ah_names.get(str(value(feature, 'ah_id')), 'AH sans nom')
            rows[str(uid)] = label
    counts = Counter(rows.values())
    return sorted(((uid, label + (' · réf. ' + uid[:8] if counts[label] > 1 else ''))
                   for uid, label in rows.items()), key=lambda pair: pair[1].casefold())


class ParentSelector(QWidget):
    def __init__(self, form, layer, table, parent):
        super().__init__(parent)
        self.setObjectName('gemapi_parent_selector')
        self.form, self.layer, self.table = form, layer, table
        self.supports = SUPPORTS[table]
        self.busy = False
        self.family, self.parent_object = QComboBox(self), QComboBox(self)
        self.family.setObjectName('gemapi_parent_family')
        self.parent_object.setObjectName('gemapi_parent_object')
        for combo in (self.family, self.parent_object):
            combo.setMinimumWidth(280)
            combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(28)
        self.family.addItem('Choisir une famille…', None)
        for table_name in self.supports:
            self.family.addItem(TARGETS[table_name].label, table_name)
        if table in AUTONOMOUS:
            self.family.addItem('Objet autonome', 'autonomous')
        self.message = QLabel(self); self.message.setWordWrap(True)
        self.message.setStyleSheet('color: #874400;')
        layout = QFormLayout(self); layout.setContentsMargins(0, 0, 0, 0)
        layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        layout.addRow('Famille du patrimoine', self.family)
        layout.addRow('Patrimoine de rattachement', self.parent_object)
        layout.addRow(self.message)
        self.family.currentIndexChanged.connect(self.family_changed)
        self.parent_object.currentIndexChanged.connect(self.parent_changed)
        self.form.modeChanged.connect(self.update_enabled)
        self.form.widgetValueChanged.connect(self.schedule_validation)
        self.validation_timer = QTimer(self)
        self.validation_timer.setSingleShot(True)
        self.validation_timer.timeout.connect(self.sync_validation)
        self.layer.destroyed.connect(self.validation_timer.stop)
        _selectors.add(self)

    def update_enabled(self, *_):
        if sip.isdeleted(self.layer):
            self.setEnabled(False)
            return
        editable = self.layer.isEditable() and self.form.mode() in (
            QgsAttributeEditorContext.SingleEditMode, QgsAttributeEditorContext.AddFeatureMode,
            QgsAttributeEditorContext.IdentifyMode)
        self.setEnabled(editable and active())
        if self.form.mode() == QgsAttributeEditorContext.MultiEditMode:
            self.message.setText('Rattachement : modifier les fiches une par une.')

    def restore(self, feature):
        if sip.isdeleted(self.layer): return
        self.busy = True
        present = [(table, value(feature, TARGETS[table].fk)) for table in self.supports
                   if value(feature, TARGETS[table].fk) is not None]
        family = present[0][0] if len(present) == 1 else None
        if not present and self.table in AUTONOMOUS and feature.isValid() and feature.id() >= 0:
            family = 'autonomous'
        self.family.setCurrentIndex(max(0, self.family.findData(family)))
        self.populate(present[0][1] if len(present) == 1 else None)
        self.busy = False
        self.message.setText('Plusieurs rattachements présents : choisissez un seul parent.' if len(present) > 1 else '')
        self.update_enabled()
        self.schedule_validation()

    def populate(self, selected=None):
        self.parent_object.blockSignals(True)
        self.parent_object.clear()
        family = self.family.currentData()
        self.parent_object.addItem('Choisir un patrimoine…', None)
        if family in self.supports:
            for uid, label in parent_rows(self.layer, family):
                self.parent_object.addItem(label, uid)
            if selected and self.parent_object.findData(str(selected)) < 0:
                self.parent_object.addItem('Parent indisponible — rattachement à vérifier', str(selected))
            self.parent_object.setCurrentIndex(max(0, self.parent_object.findData(str(selected))))
        self.parent_object.setEnabled(family in self.supports)
        self.parent_object.blockSignals(False)

    def write_values(self, family, uid):
        # Only the form's temporary feature changes. Cancel never edits the layer.
        for table in self.supports:
            name = TARGETS[table].fk
            self.form.changeAttribute(name, uid if table == family and uid else NULL)
            # Hidden stores QVariant faithfully but does not emit a change itself.
            # Notify QGIS so constraints, dirty state and dependent widgets update.
            for wrapper in self.form.findChildren(QgsEditorWidgetWrapper):
                if wrapper.field().name() == name: wrapper.emitValueChanged()

    def family_changed(self, *_):
        if self.busy or not active(): return
        self.populate()
        self.write_values(None, None)
        self.message.setText('Choisissez explicitement le patrimoine de rattachement.'
                             if self.family.currentData() in self.supports else '')
        self.sync_validation()

    def parent_changed(self, *_):
        if self.busy or not active(): return
        self.write_values(self.family.currentData(), self.parent_object.currentData())
        self.message.setText('')
        self.sync_validation()

    def schedule_validation(self, *_):
        self.validation_timer.start(0)

    def sync_validation(self):
        if sip.isdeleted(self.layer): return
        valid = self.validate(self.form.currentFormFeature())
        first = TARGETS[self.supports[0]].fk
        for wrapper in self.form.findChildren(QgsEditorWidgetWrapper):
            if wrapper.field().name() == first:
                wrapper.updateConstraint(QgsEditorWidgetWrapper.ConstraintResultPass if valid
                                         else QgsEditorWidgetWrapper.ConstraintResultFailHard,
                                         '' if valid else self.message.text())
        if valid: self.message.clear()

    def validate(self, feature):
        if sip.isdeleted(self.layer): return False
        if not active():
            self.message.setText('Extension désactivée : fermez puis rouvrez la fiche après activation.')
            return False
        family, uid = self.family.currentData(), self.parent_object.currentData()
        present = {t: str(value(feature, TARGETS[t].fk)) for t in self.supports
                   if value(feature, TARGETS[t].fk) is not None}
        if family == 'autonomous' and self.table in AUTONOMOUS and not present:
            return True
        if family in self.supports and uid and present == {family: str(uid)}:
            if str(uid) in dict(parent_rows(self.layer, family)):
                return True
        self.message.setText('Choisissez une famille et un patrimoine existant (ou Objet autonome si autorisé).')
        return False


class ParentInterface(QgsAttributeFormInterface):
    def __init__(self, form, selector):
        super().__init__(form)
        self.selector = selector

    def featureChanged(self):
        self.selector.restore(self.feature())

    def acceptChanges(self, feature):
        return self.selector.validate(feature)


def deactivate():
    for selector in tuple(_selectors):
        if not sip.isdeleted(selector):
            selector.setEnabled(False)
            selector.message.setText('Extension désactivée : fermez puis rouvrez cette fiche après activation.')


def install(dialog, layer, feature):
    if not active(): return  # The permanent native notice stays visible.
    form = dialog if isinstance(dialog, QgsAttributeForm) else dialog.findChild(QgsAttributeForm)
    if form is None: return
    for widget in form.findChildren(QTextEdit) + form.findChildren(QPlainTextEdit):
        widget.setMaximumHeight(76)
    form.setMinimumWidth(660)
    if not hasattr(form, '_gemapi_form_sizing'):
        form._gemapi_form_sizing = FormSizing(form)
        form.installEventFilter(form._gemapi_form_sizing)
    QTimer.singleShot(0, lambda: fit_form(form))
    table = QgsDataSourceUri(layer.source()).table()
    if table not in SUPPORTS: return
    if form.findChild(ParentSelector): return
    group = next(g for g in form.findChildren(QGroupBox) if g.title() == 'Rattachement')
    selector = ParentSelector(form, layer, table, group)
    group.layout().addWidget(selector, 0, 0, 1, 2)
    controller = ParentInterface(form, selector)
    form.addInterface(controller)
    form._gemapi_parent_interface = controller
    selector.restore(feature)
    for label in group.findChildren(QLabel):
        if 'Le rattachement nécessite' in label.text(): label.hide()


class FormSizing(QObject):
    def eventFilter(self, watched, event):
        if event.type() == QEvent.Show:
            QTimer.singleShot(0, lambda: fit_form(watched))
        return False


def fit_form(form):
    if sip.isdeleted(form): return
    window = form.window()
    if window is form: return
    screen = window.screen().availableGeometry()
    if not window.inherits('QgsAttributeDialog'): return
    groups = [group for group in form.findChildren(QGroupBox)
              if group.isVisibleTo(form) and group.title() in (
                  'Identification', 'Rattachement', 'Caractéristiques', 'Informations complémentaires')]
    height = sum(group.sizeHint().height() for group in groups) + 145
    window.resize(min(780, screen.width()-60), min(max(360, height), screen.height()-80))
