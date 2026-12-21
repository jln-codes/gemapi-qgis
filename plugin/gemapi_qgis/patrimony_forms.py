"""Sélecteur de parent intégré à QgsAttributeForm, sans écriture SQL directe."""
from collections import Counter
import sqlite3
from pathlib import Path
from weakref import WeakSet

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QTimer, QObject, QEvent, QSignalBlocker
from qgis.PyQt.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateTimeEdit, QFormLayout, QGroupBox, QLabel,
                                QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser, QWidget, QSplitter)
from qgis.core import (NULL, QgsAction, QgsFieldConstraints, QgsDataSourceUri, QgsDefaultValue, QgsProject, QgsVectorLayer, QgsFeature,
                       Qgis, QgsMessageLog, QgsFeatureRequest, QgsEditorWidgetSetup, QgsAttributeEditorContainer,
                       QgsAttributeEditorField, QgsAttributeEditorTextElement)
from qgis.gui import (QgsDateTimeEdit, QgsFilterLineEdit, QgsAttributeForm, QgsAttributeFormInterface, QgsAttributeEditorContext,
                      QgsEditorWidgetWrapper, QgsEditorWidgetFactory, QgsGui)

from .linked_objects import SUPPORTS as LINKED_SUPPORTS
from .form_catalog import FORM_SUPPORTS as SUPPORTS, FORM_TARGETS as TARGETS, TITLES, CANONICAL_LAYER_TITLES
from .cartography import SECTOR_VIEW
from .project_context import owns_layer
from .spatialite import EDITION
from .session_data import business_table
from .form_layout import (ACTIVE_CHECKBOX, ACTIVE_REFERENCES, NOTICE, PARENT_WIDGET,
                          PRESENTATION_WIDGET, STRUCTURAL, TRACE, field_label,
                          VALIDATION_CHECKBOX, VALIDATION_VALUES)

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
    candidates = matching_layers(layer, table)
    complete = [candidate for candidate in candidates if not candidate.subsetString()]
    rows = {}
    for candidate in (complete[:1] or candidates):
        fields = candidate.fields()
        from qgis.core import QgsExpression
        expression = QgsExpression(candidate.displayExpression())
        names = set(expression.referencedColumns()) | {'id', TARGETS[table].name, 'designation'}
        names = [name for name in names if fields.indexOf(name) >= 0]
        request = QgsFeatureRequest()
        if table != 'ah_sections':
            request.setFlags(QgsFeatureRequest.NoGeometry)
        request.setSubsetOfAttributes(names, fields)
        for feature in candidate.getFeatures(request):
            uid = value(feature, 'id')
            if not uid:
                continue
            label = value(feature, TARGETS[table].name) or value(feature, 'designation')
            if not label:
                context = candidate.createExpressionContext()
                context.setFeature(feature)
                label = expression.evaluate(context)
            rows[str(uid)] = str(label or (TARGETS[table].label + ' sans désignation'))
    counts = Counter(rows.values())
    return sorted(((uid, label + (' · réf. ' + uid[:8] if counts[label] > 1 else ''))
                   for uid, label in rows.items()), key=lambda pair: pair[1].casefold())


class ParentSelector(QWidget):
    def __init__(self, form, layer, table, parent, wrapper):
        super().__init__(parent)
        self.setObjectName('gemapi_parent_selector')
        self.form, self.layer, self.table = form, layer, table
        self.wrapper = wrapper
        self.retired = False
        self.supports = SUPPORTS[table]
        self.busy = False
        self.family, self.parent_object = QComboBox(self), QComboBox(self)
        self.family.setObjectName('gemapi_parent_family')
        self.parent_object.setObjectName('gemapi_parent_object')
        for combo in (self.family, self.parent_object):
            combo.setMinimumWidth(145)
            combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(15)
        self.family.addItem('Choisir une famille…', None)
        for table_name in self.supports:
            self.family.addItem(TARGETS[table_name].label, table_name)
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
        self.validation_timer = QTimer(self)
        self.validation_timer.setSingleShot(True)
        self.validation_timer.timeout.connect(self.sync_validation)
        self.form.widgetValueChanged.connect(self.schedule_validation)
        self.layer.destroyed.connect(self.validation_timer.stop)
        _selectors.add(self)

    def update_enabled(self, *_):
        if sip.isdeleted(self.layer):
            self.setEnabled(False)
            return
        editable = self.layer.isEditable() and self.form.mode() in (
            QgsAttributeEditorContext.SingleEditMode, QgsAttributeEditorContext.AddFeatureMode,
            QgsAttributeEditorContext.IdentifyMode)
        self.setEnabled(editable and active() and not self.retired)
        staged = self.wrapper.formFeature().id() < 0
        can_select = (self.table not in LINKED_SUPPORTS or staged
                      or self.form.mode() == QgsAttributeEditorContext.AddFeatureMode)
        self.family.setEnabled(can_select)
        self.parent_object.setEnabled(can_select and self.family.currentData() in self.supports)
        hint = '' if can_select else 'Utilisez l’action de transfert.'
        self.family.setToolTip(hint)
        self.parent_object.setToolTip(hint)
        if self.form.mode() == QgsAttributeEditorContext.MultiEditMode:
            self.message.setText('Rattachement : modifier les fiches une par une.')

    def restore(self, feature):
        if sip.isdeleted(self.layer): return
        self.busy = True
        present = [(table, value(feature, TARGETS[table].fk)) for table in self.supports
                   if value(feature, TARGETS[table].fk) is not None]
        family = present[0][0] if len(present) == 1 else None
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
        # Native multi-field signal: QGIS owns dirty state, Cancel and persistence.
        self.wrapper.owned_values = [uid if table == family and uid else NULL
                                     for table in self.supports]
        self.wrapper.emitValueChanged()

    def family_changed(self, *_):
        if self.busy or not active() or self.retired: return
        self.populate()
        self.write_values(None, None)
        self.message.setText('Choisissez explicitement le patrimoine de rattachement.'
                             if self.family.currentData() in self.supports else '')
        self.sync_validation()

    def parent_changed(self, *_):
        if self.busy or not active() or self.retired: return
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
        if not active() or self.retired:
            self.message.setText('Extension désactivée : fermez puis rouvrez la fiche après activation.')
            return False
        family, uid = self.family.currentData(), self.parent_object.currentData()
        present = {t: str(value(feature, TARGETS[t].fk)) for t in self.supports
                   if value(feature, TARGETS[t].fk) is not None}
        if family in self.supports and uid and present == {family: str(uid)}:
            from qgis.core import QgsExpression
            request = QgsFeatureRequest().setFilterExpression(QgsExpression.createFieldEqualityExpression('id', str(uid)))
            request.setFlags(QgsFeatureRequest.NoGeometry)
            request.setNoAttributes()
            request.setLimit(1)
            if any(next(parent.getFeatures(request), None) is not None
                   for parent in matching_layers(self.layer, family)):
                return True
        self.message.setText('Choisissez une famille et un patrimoine existant.')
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
    factory = QgsGui.editorWidgetRegistry().factories().get(PARENT_WIDGET)
    if factory is not None:
        factory.owners.pop(EDITION, None)
    for selector in tuple(_selectors):
        if not sip.isdeleted(selector):
            selector.retired = True
            selector.setEnabled(False)
            selector.message.setText('Extension désactivée : fermez puis rouvrez cette fiche après activation.')
            selector.sync_validation()


class MissingValues(QgsAttributeFormInterface):
    """Présentation locale des champs absents, sans préférence QGIS globale."""
    def featureChanged(self):
        QTimer.singleShot(0, self.present)

    def present(self):
        if sip.isdeleted(self):
            return
        form = self.form()
        if form is None or sip.isdeleted(form):
            return
        feature = form.currentFormFeature()
        for editor in form.findChildren(QDateTimeEdit):
            # SIP expose parfois l'éditeur de QGIS sous son type de base Qt.
            if not editor.inherits('QgsDateTimeEdit'):
                continue
            widget = sip.cast(editor, QgsDateTimeEdit)
            widget.setNullRepresentation('Indéfini')
            if widget.isNull():
                widget.displayNull()
        for widget in form.findChildren(QComboBox):
            name = widget.objectName()
            if feature.fields().indexOf(name) < 0 or widget.count() == 0:
                continue
            if widget.itemData(0) != NULL:
                continue
            # Garder le couple valeur/FK et les index de l'éditeur natif. Quand
            # l'ancienne FK Indéfini est renseignée, elle reste sélectionnable.
            undefined = next((i for i in range(1, widget.count())
                              if widget.itemText(i) == 'Indéfini'), None)
            label = 'Indéfini' if name not in TRACE else '—'
            with QSignalBlocker(widget):
                widget.setPlaceholderText(label)
                widget.setItemText(0, label)
                if widget.currentIndex() == -1 and feature[name] == NULL:
                    widget.setCurrentIndex(0)
                if undefined is not None and hasattr(widget.view(), 'setRowHidden'):
                    has_reference = widget.currentIndex() == undefined
                    widget.view().setRowHidden(0, has_reference)
                    widget.view().setRowHidden(undefined, not has_reference)
        # Ne toucher ni à une chaîne métier présente ni aux signaux des wrappers.
        for widget in form.findChildren(QgsFilterLineEdit) + form.findChildren(QPlainTextEdit):
            name = widget.objectName()
            if feature.fields().indexOf(name) < 0:
                continue
            text = widget.text() if isinstance(widget, QgsFilterLineEdit) else widget.toPlainText()
            absent = form.feature()[name] == NULL and text == 'NULL'
            if name in TRACE and isinstance(widget, QgsFilterLineEdit):
                # L'éditeur natif lit le texte brut pour sérialiser NULL.
                # Masquer uniquement l'affichage du marqueur en lecture seule.
                widget.setEchoMode(widget.NoEcho if absent else widget.Normal)
                continue
            if absent:
                with QSignalBlocker(widget):
                    if isinstance(widget, QgsFilterLineEdit):
                        widget.setNullValue('')
                        widget.setValue(None)
                    else:
                        widget.clear()
                    widget.setPlaceholderText('Indéfini')


def format_form(form):
    if not hasattr(form, '_gemapi_missing_values'):
        form._gemapi_missing_values = MissingValues(form)
        form.addInterface(form._gemapi_missing_values)
    form._gemapi_missing_values.present()
    for widget in form.findChildren(QTextEdit) + form.findChildren(QPlainTextEdit):
        if not isinstance(widget, QTextBrowser):
            widget.setMaximumHeight(76)
    if not hasattr(form, '_gemapi_form_sizing'):
        form._gemapi_form_sizing = FormSizing(form)
        form.installEventFilter(form._gemapi_form_sizing)
    QTimer.singleShot(0, lambda: fit_form(form))


class ParentWrapper(QgsEditorWidgetWrapper):
    """One primary FK and its alternatives, saved atomically by QgsAttributeForm."""
    def __init__(self, layer, field, editor, parent, enabled=True):
        super().__init__(layer, field, editor, parent)
        uri = QgsDataSourceUri(layer.source())
        self.table = business_table(uri)
        self.fields_owned = [TARGETS[t].fk for t in SUPPORTS.get(self.table, ())]
        self.configuration_valid = bool(self.fields_owned and
                                        layer.fields().at(field).name() == self.fields_owned[0] and
                                        all(name in layer.fields().names() for name in self.fields_owned))
        if not self.configuration_valid:
            # Preserve the actual field value if QGIS requests it from the fallback.
            self.fields_owned = [layer.fields().at(field).name()]
            QgsMessageLog.logMessage(
                f'Rattachement indisponible : {layer.name()} / {uri.table()} / {self.fields_owned[0]}',
                'GEMAPI', Qgis.Warning)
        self.owned_values = [NULL] * len(self.fields_owned)
        self.selector = None
        self.available = enabled

    def additionalFields(self):
        return self.fields_owned[1:]

    def additionalFieldValues(self):
        return self.owned_values[1:]

    def value(self):
        return self.owned_values[0] if self.owned_values else NULL

    def valid(self):
        return self.configuration_valid

    def createWidget(self, parent):
        if not self.configuration_valid:
            label = QLabel('Rattachement indisponible : configuration non prise en charge.', parent)
            label.setWordWrap(True)
            label.setEnabled(False)
            return label
        form = parent
        while form is not None and not form.inherits('QgsAttributeForm'):
            form = form.parentWidget()
        if form is None or not self.available or not active():
            label = QLabel(NOTICE if not self.available else 'Rattachement : ouvrir le formulaire.', parent)
            label.setWordWrap(True)
            return label
        form = sip.cast(form, QgsAttributeForm)
        self.selector = ParentSelector(form, self.layer(), self.table, parent, self)
        controller = ParentInterface(form, self.selector)
        form.addInterface(controller)
        form._gemapi_parent_interface = controller
        return self.selector

    def setFeature(self, feature):
        # updateValues is not exposed by QGIS 3.44's Python bindings.
        # setFeature IS virtual and provides every FK, including relation defaults.
        if not feature.fields().count():
            feature = QgsFeature(self.layer().fields())  # Empty selection during native table teardown.
        self.setFormFeature(feature)
        self.owned_values = [value(feature, name) if value(feature, name) is not None else NULL
                             for name in self.fields_owned]
        self.restore_selector()

    def setValue(self, primary):
        if not self.owned_values:
            return
        self.owned_values[0] = NULL if primary is None or primary == NULL or primary == '' else primary
        self.restore_selector()

    def restore_selector(self):
        if self.selector is not None:
            feature = QgsFeature(self.formFeature())
            if not feature.fields().count(): return
            for name, val in zip(self.fields_owned, self.owned_values):
                feature.setAttribute(name, val)
            self.selector.restore(feature)

    def setEnabled(self, enabled):
        if self.selector is not None:
            self.selector.update_enabled()
        else:
            super().setEnabled(False)


class ProjectWidgetFactory(QgsEditorWidgetFactory):
    """QGIS conserve la fabrique commune jusqu'à la fermeture du profil."""

    def __init__(self, title):
        super().__init__(title)
        self.owners = {}

    def callback(self, layer):
        return next((create for owns, create in self.owners.values() if owns(layer)), None)

    def configWidget(self, layer, field, parent):
        return None

    def fieldScore(self, layer, field):
        return 0


class ParentFactory(ProjectWidgetFactory):
    def __init__(self):
        super().__init__('Famille et patrimoine')

    def create(self, layer, field, editor, parent):
        callback = self.callback(layer)
        if callback is not None:
            return callback(layer, field, editor, parent)
        return ParentWrapper(layer, field, editor, parent, enabled=False)


class ComponentNameWrapper(QgsEditorWidgetWrapper):
    """Laisser le modèle attribuer le nom quand la saisie est vide.

    Sous QGIS 3.44, TextEdit sérialise le texte brut même si la représentation
    locale de NULL du QgsFilterLineEdit est une chaîne vide.
    """
    def createWidget(self, parent):
        return QLineEdit(parent)

    def initWidget(self, editor):
        editor.setPlaceholderText('Automatique si vide à la création')
        editor.textChanged.connect(self.emitValueChanged)

    def valid(self):
        return isinstance(self.widget(), QLineEdit)

    def value(self):
        text = self.widget().text()
        return text if text.strip() else NULL

    def setValue(self, text):
        with QSignalBlocker(self.widget()):
            self.widget().setText('' if text is None or text == NULL else str(text))


class FeatureFactory(ProjectWidgetFactory):
    def __init__(self):
        super().__init__('Fiche patrimoniale')

    def create(self, layer, field, editor, parent):
        callback = self.callback(layer)
        if callback is not None:
            wrapper = callback(layer, field, editor, parent)
            if wrapper is not None:
                return wrapper
        return QgsGui.editorWidgetRegistry().factories()['TextEdit'].create(layer, field, editor, parent)


class ObservationAfterCreate(QgsAttributeFormInterface):
    """Retenir le choix avant que QGIS ne quitte AddFeatureMode."""
    def __init__(self, form, choice, enqueue):
        super().__init__(form)
        self.choice = choice
        self.enqueue = enqueue
        self.requested = False
        form.featureSaved.connect(self.saved)

    def acceptChanges(self, feature):
        self.requested = (self.form().mode() == QgsAttributeEditorContext.AddFeatureMode
                          and self.choice.isChecked())
        return True

    def saved(self, feature):
        if self.requested:
            self.requested = False
            self.choice.setChecked(False)
            uid = value(feature, 'id')
            if uid and active():
                self.enqueue(self.form().layer(), str(uid))


class FormsPresentation(QObject):
    """Presentation only, supplied by the plugin instead of project Python."""
    def __init__(self, parent):
        super().__init__(parent)
        self.forms = {}
        self._operational = {}
        self._observations = {}
        self._observation_layers = {}
        self._observation_dialog = None
        self.project = QgsProject.instance()
        from .table_creation import TableCreation
        self.table_creation = TableCreation(self)
        self.project.aboutToBeCleared.connect(self.clear_observation_requests)
        self.project.layersAdded.connect(self.configure_loaded_forms)
        self.project.layersWillBeRemoved['QStringList'].connect(self.release_operations)
        self.configure_loaded_forms(self.project.mapLayers().values())

    def close(self):
        self.table_creation.close()
        self.clear_observation_requests()
        self.project.aboutToBeCleared.disconnect(self.clear_observation_requests)
        factory = QgsGui.editorWidgetRegistry().factories().get(PRESENTATION_WIDGET)
        if factory is not None:
            factory.owners.pop(EDITION, None)
        for form in self.forms.values():
            if not sip.isdeleted(form):
                form.removeEventFilter(self)
                choice = getattr(form, '_gemapi_observation_after_create', None)
                if choice is not None:
                    choice.setChecked(False)
                    choice.hide()
                panel = getattr(form, '_gemapi_relations', None)
                if panel is not None:
                    panel.setEnabled(False)
                details = getattr(form, '_gemapi_details', None)
                if details is not None:
                    details.close()
        for layer in self._operational.values():
            if not sip.isdeleted(layer):layer.editingStopped.disconnect(self._operation_stopped)
        self._operational.clear()
        self.project.layersAdded.disconnect(self.configure_loaded_forms)
        self.project.layersWillBeRemoved['QStringList'].disconnect(self.release_operations)
        self.deleteLater()

    def owns(self, layer):
        return owns_layer(layer, self.project)

    def feature_editor(self, layer, field, editor, parent):
        if (layer.fields().at(field).name() == 'designation'
                and QgsDataSourceUri(layer.source()).table() in LINKED_SUPPORTS):
            return ComponentNameWrapper(layer, field, editor, parent)
        form = parent
        while form is not None and not form.inherits('QgsAttributeForm'):
            form = form.parentWidget()
        if form is not None:
            self.attach(sip.cast(form, QgsAttributeForm))
        return None

    def refresh_saved(self, path):
        from .session_data import source_path
        for form in tuple(self.forms.values()):
            if sip.isdeleted(form) or not form.layer() or not form.isVisible():
                continue
            if source_path(QgsDataSourceUri(form.layer().source()), self.project) != path:
                continue
            details = getattr(form, '_gemapi_details', None)
            if details is not None:
                details.schedule()
            summary = getattr(form, '_gemapi_summary', None)
            if summary is not None:
                summary.featureChanged()
            relations = getattr(form, '_gemapi_relations', None)
            if relations is not None:
                relations.refresh()

    def _operation_stopped(self):
        from .session_data import business_table
        for layer in self._operational.values():
            if (not sip.isdeleted(layer) and self.project.mapLayer(layer.id()) is layer and not layer.isEditable()
                    and business_table(QgsDataSourceUri(layer.source())) in ('prestations','prestations_fiches','prestations_carte','desordres','observations','photos')):
                layer.setReadOnly(True)

    def release_operations(self,identifiers):
        for key in identifiers:
            self.release_observation_requests(key)
            layer=self._operational.pop(key,None)
            if layer is not None and not sip.isdeleted(layer):layer.editingStopped.disconnect(self._operation_stopped)

    def protect_operations(self,layers):
        from .session_data import business_table
        role=self.project.readEntry('gemapi','interface','')[0]
        if role and role!='desktop':return
        known=role=='desktop' or any(isinstance(l,QgsVectorLayer) and l.fields().indexOf('id')>=0 and
            l.editorWidgetSetup(l.fields().indexOf('id')).type()==PRESENTATION_WIDGET for l in self.project.mapLayers().values())
        if not known:return
        for layer in layers:
            if not isinstance(layer,QgsVectorLayer) or layer.providerType()!='spatialite':continue
            if business_table(QgsDataSourceUri(layer.source())) not in ('prestations','prestations_fiches','prestations_carte','desordres','observations','photos'):continue
            if layer.id() not in self._operational:
                self._operational[layer.id()]=layer
                layer.editingStopped.connect(self._operation_stopped)
            if not layer.isEditable():layer.setReadOnly(True)
            else:
                from qgis.utils import iface
                if iface is not None:
                    iface.messageBar().pushWarning('Lecture seule Desktop',
                        'Terminez ou annulez explicitement la session native en cours. Cette couche opérationnelle sera ensuite consultative.')

    def configure_loaded_forms(self, layers):
        layers = tuple(layer for layer in layers if owns_layer(layer, self.project, include_sectors=True))
        self.protect_operations(layers)
        role = self.project.readEntry('gemapi', 'interface', '')[0]
        if role and role != 'desktop':
            return
        desktop = role == 'desktop'
        for layer in layers:
            if not isinstance(layer, QgsVectorLayer):
                continue
            table = SECTOR_VIEW if layer.providerType() == 'virtual' else QgsDataSourceUri(layer.source()).table()
            # Adapter les couches métier du projet chargé, y compris les QGZ 921
            # déjà enregistrés. Cette définition ne s'applique qu'à l'insertion.
            valid = layer.fields().indexOf('valid')
            if valid >= 0:
                default = layer.defaultValueDefinition(valid)
                if default.expression() != '1' or default.applyOnUpdate():
                    layer.setDefaultValueDefinition(valid, QgsDefaultValue('1', False))
                nullable = not bool(layer.fields().at(valid).constraints().constraints()
                                    & QgsFieldConstraints.ConstraintNotNull)
                widget_type, options = ('ValueMap', VALIDATION_VALUES) if nullable else ('CheckBox', VALIDATION_CHECKBOX)
                setup = layer.editorWidgetSetup(valid)
                if setup.type() != widget_type or setup.config() != options:
                    layer.setEditorWidgetSetup(valid, QgsEditorWidgetSetup(widget_type, options))
            title = CANONICAL_LAYER_TITLES.get(table)
            if title and layer.name() != title:
                layer.setName(title)
            for name in ('ah_id', 'ah_ouvrage_id', 'ah_section_id', 'ah_stockage_id'):
                index = layer.fields().indexOf(name)
                if index >= 0 and layer.attributeAlias(index) != field_label(name, table):
                    layer.setFieldAlias(index, field_label(name, table))
            # Les champs calculés enregistrés dans les QGZ 921 portent aussi
            # les libellés de famille. Conserver intégralement leurs expressions
            # et leurs identifiants, en actualisant les seules chaînes de présentation.
            for field in ('gemapi_parent', 'gemapi_parent_family'):
                index = layer.fields().indexOf(field)
                if index < 0:
                    continue
                expression = layer.expressionField(index)
                updated = expression
                for old, family in (('Digue', 'digues'), ('Section AH', 'ah_sections'),
                                    ('Stockage AH', 'ah_stockage'), ('Zone de stockage AH', 'ah_stockage'),
                                    ('Ouvrage AH', 'ah_ouvrage'), ('Aménagement hydraulique', 'ah'),
                                    ('Ouvrage hydraulique', 'ouvrages_hydrauliques')):
                    updated = updated.replace(f"'{old}'", f"'{TITLES[family]}'")
                if updated != expression:
                    layer.updateExpressionField(index, updated)
            if table in ('digues', 'qgis_troncons_virtuels_carte'):
                self.rename_sector_actions(layer)
            config = layer.editFormConfig()
            if desktop and table in ACTIVE_REFERENCES and not layer.isEditable():
                self.upgrade_active_reference(layer, table, config)
    @staticmethod
    def rename_sector_actions(layer):
        manager = layer.actions()
        for action in manager.actions():
            if '.secteurs import ouvrir' not in action.command():
                continue
            name = short = 'Gestion des tronçons…'
            if name == action.name() and short == action.shortTitle():
                continue
            defaults = [scope for scope in action.actionScopes()
                        if manager.defaultAction(scope).id() == action.id()]
            updated = QgsAction(action.id(), action.type(), name, action.command(),
                                action.iconPath(), action.capture(), short,
                                action.actionScopes(), action.notificationMessage())
            updated.setEnabledOnlyWhenEditable(action.isEnabledOnlyWhenEditable())
            updated.setExpressionContextScope(action.expressionContextScope())
            manager.removeAction(action.id())
            manager.addAction(updated)
            for scope in defaults:
                manager.setDefaultAction(scope, action.id())

    def configure_group_titles(self):
        tree = self.project.layerTreeRoot()
        group = tree.findGroup('Digues et tronçons virtuels')
        if group is not None:
            group.setName('Digues et tronçons')
        manager = self.project.relationManager()
        for relation in manager.relations().values():
            name = relation.name()
            for old, new in (('Tronçons virtuels', 'Tronçons'), ('Sections AH', 'Cours d’eau AH'),
                             ('Section AH', 'Cours d’eau AH'), ('Stockages hydrauliques', 'Zones de stockage AH'),
                             ('Stockage AH', 'Zone de stockage AH')):
                name = name.replace(old, new)
            for layer, side in ((relation.referencingLayer(), 'source'),
                                (relation.referencedLayer(), 'cible')):
                if layer is None:
                    continue
                family = QgsDataSourceUri(layer.source()).table()
                if family == 'ah_ouvrage':
                    if side == 'source':
                        name = name.replace('Ouvrages hydrauliques →', 'Ouvrages AH →')
                    else:
                        name = name.replace('→ Ouvrages hydrauliques', '→ Ouvrages AH')
            if name != relation.name():
                relation.setName(name)
                manager.addRelation(relation)

    def upgrade_active_reference(self, layer, table, config):
        names = layer.fields().names()
        if not {'id', *ACTIVE_REFERENCES[table]}.issubset(names):
            return
        active = names.index('actif')
        if (layer.defaultValueDefinition(active).expression() == '1'
                and layer.editorWidgetSetup(active).type() == 'CheckBox'):
            return
        layer.setDefaultValueDefinition(active, QgsDefaultValue('1'))
        layer.setEditorWidgetSetup(active, QgsEditorWidgetSetup('CheckBox', ACTIVE_CHECKBOX))
        layer.setEditorWidgetSetup(names.index('id'), QgsEditorWidgetSetup('Hidden', {}))
        config.clearTabs()
        config.setLayout(Qgis.AttributeFormLayout.DragAndDrop)
        for title, fields in (('Fiche', ACTIVE_REFERENCES[table]), ('Traçabilité', TRACE[1:])):
            page = QgsAttributeEditorContainer(title, config.invisibleRootContainer())
            for name in (name for name in fields if name in names):
                index = names.index(name)
                page.addChildElement(QgsAttributeEditorField(name, index, page))
                if not layer.attributeAlias(index):
                    layer.setFieldAlias(index, field_label(name))
                if name in TRACE:
                    config.setReadOnly(index, True)
            config.addTab(page)
        layer.setEditFormConfig(config)

    def attach(self, form):
        key = sip.unwrapinstance(form)
        if key not in self.forms:
            self.forms[key] = form
            form.destroyed.connect(lambda *_, k=key: self.forms.pop(k, None))
            form.installEventFilter(self)
            if form.isVisible():
                QTimer.singleShot(0, lambda: self.present(form))

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Show:
            form = self.forms.get(sip.unwrapinstance(watched))
            if form is not None:
                QTimer.singleShot(0, lambda: self.present(form))
        return False

    def present(self, form):
        if sip.isdeleted(self) or sip.isdeleted(form) or not active() or not form.layer():
            return
        from . import form_relations
        uri = QgsDataSourceUri(form.layer().source())
        table = 'desordres' if business_table(uri) == 'desordres' else uri.table()
        form_relations.install(form, table)
        if table in ('systemes', 'ah'):
            from . import admin_dashboard
            admin_dashboard.install(form, table)
        else:
            from . import feature_details
            feature_details.install(form, table)
        details = getattr(form, '_gemapi_details', None)
        if details is not None:
            details.schedule()
        summary = getattr(form, '_gemapi_summary', None)
        if summary is not None:
            summary.featureChanged()
        relations = getattr(form, '_gemapi_relations', None)
        if relations is not None:
            relations.refresh()
        window = form.window()
        if window.inherits('QgsAttributeDialog') and table in TITLES:
            window.setWindowTitle(TITLES[table])
        self.offer_observation(form)
        format_form(form)
        if form.findChild(ParentSelector):
            for label in form.findChildren(QLabel):
                if NOTICE == label.text():
                    label.hide()


    def offer_observation(self, form):
        from .session_data import business_table
        from .surveillance_data import PARENTS
        layer = form.layer()
        if layer.providerType() != 'spatialite' or business_table(QgsDataSourceUri(layer.source())) not in PARENTS:
            return
        if hasattr(form, '_gemapi_observation_after_create'):
            return
        choice = QCheckBox('Ajouter une observation après l’enregistrement des modifications QGIS', form)
        choice.setObjectName('gemapi_observation_after_create')
        choice.setToolTip('Enregistrez la fiche puis terminez explicitement la session d’édition QGIS. '
                          'Une observation pré-rattachée s’ouvrira. Vous pourrez y ajouter des photographies.')
        form._gemapi_observation_after_create = choice
        form.layout().insertWidget(0, choice)

        def update(*_):
            creation = (active() and layer.isEditable() and
                        form.mode() == QgsAttributeEditorContext.AddFeatureMode)
            choice.setVisible(creation)
            if not creation:
                choice.setChecked(False)

        controller = ObservationAfterCreate(form, choice, self.queue_observation)
        form.addInterface(controller)
        form._gemapi_observation_controller = controller
        form.modeChanged.connect(update)
        update()

    def queue_observation(self, layer, uid):
        from .native_edit import ensure_saved
        from qgis.utils import iface
        if sip.isdeleted(self) or not active():
            return
        key = layer.id()
        self._observations[(key, uid)] = layer.source()
        if key not in self._observation_layers:
            layer.editingStopped.connect(self.schedule_observations)
            self._observation_layers[key] = layer
        try:
            ensure_saved(layer)
        except ValueError:
            iface.messageBar().pushInfo('Suivi du patrimoine',
                'L’observation s’ouvrira après la fin de la session d’édition QGIS.')
        else:
            self.schedule_observations()

    def release_observation_requests(self, key):
        layer = self._observation_layers.pop(key, None)
        if layer is not None and not sip.isdeleted(layer):
            layer.editingStopped.disconnect(self.schedule_observations)
        for request in tuple(self._observations):
            if request[0] == key:
                del self._observations[request]

    def clear_observation_requests(self):
        for key in tuple(self._observation_layers):
            self.release_observation_requests(key)
        self._observation_dialog = None

    def schedule_observations(self):
        QTimer.singleShot(0, self.open_next_observation)

    def open_next_observation(self):
        from qgis.utils import iface
        from .native_edit import ensure_saved
        from .session_data import business_table, connection_for_layer
        from .surveillance import SurveillanceDialog, _dialogs, dispatch
        from .surveillance_data import PARENTS
        if sip.isdeleted(self) or not active() or not self._observations or self._observation_dialog is not None:
            return
        # Une saisie de suivi déjà ouverte garde la priorité jusqu'à sa fermeture.
        for dialog in _dialogs:
            if isinstance(dialog, SurveillanceDialog) and not dialog.retired and not dialog.committed:
                self._observation_dialog = dialog
                dialog.finished.connect(self.observation_closed)
                return
        for (key, uid), source in tuple(self._observations.items()):
            layer = self.project.mapLayer(key)
            if layer is None or layer.source() != source:
                self.release_observation_requests(key)
                continue
            try:
                ensure_saved(layer, source)
            except ValueError:
                continue
            # Après annulation, aucune ligne ne doit être lue dans le tampon natif.
            family = business_table(QgsDataSourceUri(source))
            try:
                db = connection_for_layer(layer, PARENTS)
                try:
                    exists = db.execute(f'SELECT 1 FROM {family} WHERE id=?', (uid,)).fetchone()
                finally:
                    db.close()
                del self._observations[(key, uid)]
                if not any(request[0] == key for request in self._observations):
                    self.release_observation_requests(key)
                if exists:
                    dialog = dispatch(iface, key, uid, 'visiter')
                    self._observation_dialog = dialog
                    dialog.finished.connect(self.observation_closed)
                    return
            except (ValueError, OSError, RuntimeError, sqlite3.Error) as error:
                iface.messageBar().pushWarning('Suivi du patrimoine', str(error))
                return

    def observation_closed(self, *_):
        self._observation_dialog = None
        self.schedule_observations()


def activate():
    registry = QgsGui.editorWidgetRegistry()
    factory = registry.factories().get(PARENT_WIDGET)
    if factory is None:
        factory = ParentFactory()
        if not registry.registerWidget(PARENT_WIDGET, factory):
            raise RuntimeError('Enregistrement du sélecteur patrimonial refusé par QGIS.')
    presentation = FormsPresentation(QApplication.instance())
    factory.owners[EDITION] = (presentation.owns, ParentWrapper)
    feature_factory = registry.factories().get(PRESENTATION_WIDGET)
    if feature_factory is None:
        feature_factory = FeatureFactory()
        if not registry.registerWidget(PRESENTATION_WIDGET, feature_factory):
            raise RuntimeError('Enregistrement des fiches patrimoniales refusé par QGIS.')
    feature_factory.owners[EDITION] = (presentation.owns, presentation.feature_editor)
    return presentation


class FormSizing(QObject):
    def eventFilter(self, watched, event):
        if event.type() == QEvent.Show:
            form = sip.cast(watched, QgsAttributeForm)
            QTimer.singleShot(0, lambda: fit_form(form))
        return False


def fit_form(form):
    if sip.isdeleted(form): return
    window = form.window()
    splitter = form.parentWidget()
    while splitter is not None and not isinstance(splitter, QSplitter):
        splitter = splitter.parentWidget()
    if splitter is not None and splitter.count() == 2 and not splitter.property('gemapi_navigation'):
        for index in range(2):
            pane = splitter.widget(index)
            if pane.inherits('QgsFeatureListView') or any(w.inherits('QgsFeatureListView') for w in pane.findChildren(QWidget)):
                if splitter.sizes()[index] < 145:
                    sizes = [max(120, splitter.width() - 230)] * 2
                    sizes[index] = min(225, max(120, splitter.width() // 3))
                    splitter.setSizes(sizes)
                splitter.setProperty('gemapi_navigation', True)
                break
    if window is form or form.property('gemapi_initial_size'):
        return
    screen = window.screen().availableGeometry()
    if not window.inherits('QgsAttributeDialog'): return
    form.setProperty('gemapi_initial_size', True)
    if QgsDataSourceUri(form.layer().source()).table() in ('systemes', 'ah'):
        window.resize(min(910, screen.width()-60), min(625, screen.height()-80))
        return
    groups = [group for group in form.findChildren(QGroupBox)
              if group.isVisibleTo(form) and group.title() in (
                  'Identification', 'Rattachement', 'Caractéristiques', 'Informations complémentaires')]
    height = sum(group.sizeHint().height() for group in groups) + 145
    window.resize(min(780, screen.width()-60), min(max(360, height), screen.height()-80))
