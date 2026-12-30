"""Sélecteur de parent intégré à QgsAttributeForm, sans écriture SQL directe."""
import sqlite3
from pathlib import Path
from weakref import WeakSet
from uuid import uuid4

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QTimer, QObject, QEvent, QSignalBlocker, QCoreApplication
from qgis.PyQt.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateTimeEdit, QDialogButtonBox, QFormLayout, QGroupBox, QLabel,
                                QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser, QWidget, QSplitter, QPushButton)
from qgis.core import (NULL, QgsDataSourceUri, QgsDefaultValue, QgsFieldConstraints, QgsProject, QgsVectorLayer, QgsFeature,
                       Qgis, QgsMessageLog, QgsFeatureRequest, QgsAttributeEditorTextElement)
from qgis.gui import (QgsDateTimeEdit, QgsFilterLineEdit, QgsAttributeForm, QgsAttributeFormInterface, QgsAttributeEditorContext,
                      QgsEditorWidgetWrapper, QgsEditorWidgetFactory, QgsGui)

from .linked_objects import SUPPORTS as LINKED_SUPPORTS
from .patrimony_picker import PatrimonyResults
from .form_catalog import FORM_SUPPORTS as SUPPORTS, FORM_TARGETS as TARGETS, TITLES
from .cartography import SECTOR_VIEW
from .project_context import owns_layer
from .spatialite import EDITION, utc_now
from .session_data import business_table
from .form_layout import (ACTIVE_REFERENCES, NOTICE, PARENT_WIDGET,
                          PRESENTATION_WIDGET, STRUCTURAL, TRACE)

_selectors = WeakSet()
PASTE_TRACE_CHECKS = {
    'id': '''regexp_match("id", '^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$') > 0''',
    'cree_par': '$id >= 0 OR "cree_par" IS NULL',
    'modifie_par': '$id >= 0 OR "modifie_par" IS NULL',
    'date_modification': '$id >= 0 OR "date_modification" IS NULL',
}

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
    project = QgsProject.instance()
    candidates = [candidate for candidate in project.mapLayers().values()
            if isinstance(candidate, QgsVectorLayer) and candidate.providerType() == 'spatialite'
            and QgsDataSourceUri(candidate.source()).table() == table
            and Path(QgsDataSourceUri(candidate.source()).database()).resolve() == database]
    from .project_context import canonical_layer
    standard = [candidate for candidate in candidates if canonical_layer(candidate, project, database)]
    return standard or candidates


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
    from .patrimoine import libelle_metier
    return sorted(((uid, libelle_metier(label)) for uid, label in rows.items()),
                  key=lambda pair: pair[1].casefold())


class ParentSelector(QWidget):
    def __init__(self, form, layer, table, parent, wrapper):
        super().__init__(parent)
        self.setObjectName('gemapi_parent_selector')
        self.form, self.layer, self.table = form, layer, table
        self.wrapper = wrapper
        self.retired = False
        self.supports = SUPPORTS[table]
        self.busy = False
        self.parent_identity, self.parent_label = None, None
        self.catalog = {}
        self.family, self.search = QComboBox(self), QLineEdit(self)
        self.parent_object = PatrimonyResults(self.search, self.filtered_rows,
                                              lambda _, uid: self.catalog.get(uid), self)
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
        layout.addRow('Recherche', self.search)
        layout.addRow('Patrimoine de rattachement', self.parent_object)
        self.current_parent = QLabel(self)
        self.current_parent.setTextFormat(Qt.PlainText)
        self.current_parent.setWordWrap(True)
        layout.addRow(self.current_parent)
        layout.addRow(self.message)
        self.family.currentIndexChanged.connect(self.family_changed)
        self.parent_object.chosen.connect(self.parent_changed)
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
        mode = self.form.mode()
        staged = self.wrapper.formFeature().id() < 0
        fixing_paste = mode == QgsAttributeEditorContext.FixAttributeMode and staged
        editable = self.layer.isEditable() and (fixing_paste or mode in (
            QgsAttributeEditorContext.SingleEditMode, QgsAttributeEditorContext.AddFeatureMode,
            QgsAttributeEditorContext.IdentifyMode))
        self.setEnabled(editable and active() and not self.retired)
        surveillance = self.table in ('desordres', 'observations')
        can_select = (self.table not in LINKED_SUPPORTS and not surveillance or staged
                      or mode == QgsAttributeEditorContext.AddFeatureMode)
        self.family.setEnabled(can_select)
        self.parent_object.setEnabled(can_select and self.family.currentData() in self.supports)
        self.search.setEnabled(self.parent_object.isEnabled())
        hint = ('' if can_select else 'Utilisez « Modifier dans l’extension… ».' if surveillance
                else 'Utilisez « Transférer… ».')
        self.family.setToolTip(hint)
        self.parent_object.setToolTip(hint)
        if self.form.mode() == QgsAttributeEditorContext.MultiEditMode:
            self.message.setText('Rattachement : modifier les fiches une par une.')

    def restore(self, feature):
        if sip.isdeleted(self.layer): return
        self.busy = True
        present = [(table, value(feature, TARGETS[table].fk)) for table in self.supports
                   if value(feature, TARGETS[table].fk) is not None]
        self.parent_identity = (present[0][0], str(present[0][1])) if len(present) == 1 else None
        family = self.parent_identity[0] if self.parent_identity else None
        self.family.setCurrentIndex(max(0, self.family.findData(family)))
        self.populate()
        self.busy = False
        self.message.setText('Plusieurs rattachements présents : choisissez un seul parent.' if len(present) > 1 else '')
        self.update_enabled()
        self.schedule_validation()

    def filtered_rows(self, family, text, limit):
        search = text.casefold()
        rows = ((uid, label) for uid, label in self.catalog.items() if search in label.casefold())
        from itertools import islice
        return list(islice(rows, limit))

    def populate(self):
        family = self.family.currentData()
        self.catalog = dict(parent_rows(self.layer, family)) if family in self.supports else {}
        selected = self.parent_identity[1] if self.parent_identity and self.parent_identity[0] == family else None
        self.parent_object.set_family(family, selected)
        if selected:
            self.parent_label = self.catalog.get(selected)
        self.show_retained_parent()

    def show_retained_parent(self):
        retained = self.parent_identity and self.parent_identity[0] != self.family.currentData()
        if retained:
            family, _ = self.parent_identity
            label = self.parent_label or 'Parent à vérifier'
            self.current_parent.setText(f'Rattachement conservé · {TARGETS[family].label} — {label}')
        self.current_parent.setVisible(bool(retained))

    def write_values(self, family, uid):
        # Native multi-field signal: QGIS owns dirty state, Cancel and persistence.
        self.wrapper.owned_values = [uid if table == family and uid else NULL
                                     for table in self.supports]
        self.wrapper.emitValueChanged()

    def family_changed(self, *_):
        if self.busy or not active() or self.retired: return
        self.populate()
        self.update_enabled()
        self.sync_validation()

    def parent_changed(self, uid):
        if self.busy or not active() or self.retired: return
        self.parent_identity = self.family.currentData(), uid
        self.parent_label = self.catalog.get(uid)
        self.write_values(*self.parent_identity)
        self.show_retained_parent()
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
        family, uid = self.parent_identity or (None, None)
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
        # QGIS peut reconstruire les champs du formulaire après un changement de style.
        if not sip.isdeleted(self.selector) and not sip.isdeleted(self.selector.family):
            self.selector.restore(self.feature())

    def acceptChanges(self, feature):
        if sip.isdeleted(self.selector) or sip.isdeleted(self.selector.family):
            return super().acceptChanges(feature)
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

    def prepare_paste(self, form):
        if form.mode() != QgsAttributeEditorContext.FixAttributeMode:
            return
        layer = form.layer()
        from .project_context import canonical_layer
        if not active() or not layer or not canonical_layer(layer, QgsProject.instance()):
            return
        feature = form.feature()
        if feature.id() >= 0:
            return
        source_id = value(feature, 'id')
        # Le formulaire natif est réutilisé pour chaque objet du lot.
        if source_id is not None and source_id in getattr(self, '_paste_ids', ()):
            return
        key = str(uuid4())
        self._paste_ids = source_id, key
        prepared = QgsFeature(feature)
        defaults = {'id': key, 'cree_le': utc_now(), 'version': 1,
                    'cree_par': NULL, 'modifie_par': NULL, 'date_modification': NULL}
        for field, initial in defaults.items():
            if field in feature.fields().names():
                prepared.setAttribute(field, initial)
        # Les champs de traçabilité ne sont pas éditables dans le formulaire.
        # Remplacer uniquement la copie temporaire, avant sa validation native.
        form.setFeature(prepared)

    def present(self):
        if sip.isdeleted(self):
            return
        form = self.form()
        if form is None or sip.isdeleted(form):
            return
        self.prepare_paste(form)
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
    form._gemapi_form_sizing.schedule()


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
        self.pending_refresh = {}
        self._operational = {}
        self._observations = {}
        self._observation_layers = {}
        self._observation_dialog = None
        self.project = QgsProject.instance()
        from .table_creation import TableCreation
        self.table_creation = TableCreation(self)
        self.project.aboutToBeCleared.connect(self.clear_observation_requests)
        self.project.aboutToBeCleared.connect(self.pending_refresh.clear)
        self.project.layersAdded.connect(self.configure_loaded_forms)
        self.project.layersWillBeRemoved['QStringList'].connect(self.release_operations)
        self.configure_loaded_forms(self.project.mapLayers().values())

    def close(self):
        self.table_creation.close()
        self.clear_observation_requests()
        self.project.aboutToBeCleared.disconnect(self.clear_observation_requests)
        self.project.aboutToBeCleared.disconnect(self.pending_refresh.clear)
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
                if panel is not None and not sip.isdeleted(panel):
                    if panel.capture is not None:
                        panel.capture.cancel()
                    panel.setEnabled(False)
                details = getattr(form, '_gemapi_details', None)
                if details is not None:
                    details.close()
                lifecycle = getattr(form, '_gemapi_lifecycle', None)
                if lifecycle is not None:
                    lifecycle.hide()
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
        for key, form in tuple(self.forms.items()):
            if sip.isdeleted(form) or not form.layer():
                continue
            layer = form.layer()
            if source_path(QgsDataSourceUri(layer.source()), self.project) != path:
                continue
            uid = value(form.feature(), 'id')
            if uid is not None:
                self.pending_refresh[key] = (layer.id(), layer.source(), str(uid))
            if form.isVisible():
                self.reload_form(form, key)

    def reload_form(self, form, key):
        identity = self.pending_refresh.get(key)
        if identity is None:
            return
        layer = form.layer()
        feature = form.feature()
        if not layer or (layer.id(), layer.source(), str(value(feature, 'id'))) != identity:
            self.pending_refresh.pop(key, None)
            return
        if layer.isEditable() or form.mode() not in (QgsAttributeEditorContext.SingleEditMode,
                                                    QgsAttributeEditorContext.IdentifyMode):
            return
        self.pending_refresh.pop(key, None)
        from .form_relations import request_equal
        fresh = next(layer.getFeatures(request_equal('id', identity[2])), None)
        if fresh is None:
            # Un reclassement peut avoir retiré cette identité de la couche.
            from qgis.utils import iface
            if iface is not None:
                iface.messageBar().pushInfo('Fiche patrimoniale', 'Cette fiche ne figure plus dans la couche actuelle.')
        elif fresh != feature:
            form.setFeature(fresh)
        lifecycle = getattr(form, '_gemapi_lifecycle', None)
        if lifecycle is not None:
            if fresh is None:
                lifecycle.hide()
            else:
                lifecycle.featureChanged()
        self.refresh_details(form)

    @staticmethod
    def refresh_details(form):
        details = getattr(form, '_gemapi_details', None)
        if details is not None:
            details.schedule()
        summary = getattr(form, '_gemapi_summary', None)
        if summary is not None:
            summary.featureChanged()
        relations = getattr(form, '_gemapi_relations', None)
        if relations is not None and not sip.isdeleted(relations):
            relations.refresh()

    def _operation_stopped(self):
        from .session_data import business_table
        for layer in self._operational.values():
            if (not sip.isdeleted(layer) and self.project.mapLayer(layer.id()) is layer and not layer.isEditable()
                    and business_table(QgsDataSourceUri(layer.source())) in ('prestations','prestations_fiches','prestations_carte','desordres','observations','photos')):
                if not layer.readOnly():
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
            if not layer.isEditable():
                if not layer.readOnly():
                    layer.setReadOnly(True)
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
        from .project_context import canonical_layer
        for layer in layers:
            if not isinstance(layer, QgsVectorLayer) or layer.isEditable() or not canonical_layer(layer, self.project):
                continue
            # Seuls les défauts métier indispensables à la création sont
            # rétablis automatiquement. Les formulaires graphiques appartiennent au projet.
            table = SECTOR_VIEW if layer.providerType() == 'virtual' else QgsDataSourceUri(layer.source()).table()
            if table in (*STRUCTURAL, *LINKED_SUPPORTS) and layer.providerType() == 'spatialite':
                for name in TRACE:
                    index = layer.fields().indexOf(name)
                    if index < 0:
                        continue
                    policy = (Qgis.FieldDuplicatePolicy.DefaultValue if name == 'id'
                              else Qgis.FieldDuplicatePolicy.UnsetField)
                    if layer.fields().at(index).duplicatePolicy() != policy:
                        layer.setFieldDuplicatePolicy(index, policy)
                    expression = PASTE_TRACE_CHECKS.get(name)
                    if expression and not layer.constraintExpression(index):
                        layer.setConstraintExpression(index, expression,
                            "Une nouvelle entité reçoit une identité et une traçabilité propres.")
                        layer.setFieldConstraint(index, QgsFieldConstraints.ConstraintExpression,
                                                 QgsFieldConstraints.ConstraintStrengthHard)
            defaults = ('valid', 'actif') if table in ACTIVE_REFERENCES else ('valid',)
            for name in defaults:
                index = layer.fields().indexOf(name)
                if index >= 0:
                    default = layer.defaultValueDefinition(index)
                    if default.expression() != '1' or default.applyOnUpdate():
                        layer.setDefaultValueDefinition(index, QgsDefaultValue('1', False))

    def attach(self, form):
        key = sip.unwrapinstance(form)
        if key not in self.forms:
            self.forms[key] = form
            form.destroyed.connect(lambda *_, k=key: self.forget_form(k))
            form.installEventFilter(self)
            if form.isVisible():
                QTimer.singleShot(0, lambda: self.present(form))

    def forget_form(self, key):
        self.forms.pop(key, None)
        self.pending_refresh.pop(key, None)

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
        from . import lifecycle_dialog
        lifecycle_dialog.install(form, self)
        self.reload_form(form, sip.unwrapinstance(form))
        self.refresh_details(form)
        window = form.window()
        if form.mode() == QgsAttributeEditorContext.FixAttributeMode and window.inherits('QgsFixAttributeDialog'):
            bypass = {QCoreApplication.translate('QgsFixAttributeDialog', label)
                      for label in ('Paste Anyway', 'Paste All (Including Invalid)')}
            bypass.update(('Coller par n’importe quel moyen', "Coller par n'importe quel moyen",
                           'Tout coller (incluant les invalides)'))
            for button in window.findChildren(QPushButton):
                if button.text().replace('&', '') in bypass:
                    button.setEnabled(False)
                    button.hide()
        if window.inherits('QgsAttributeDialog') and table in TITLES:
            window.setWindowTitle(TITLES[table])
            if not form.layer().isEditable() or form.mode() == QgsAttributeEditorContext.IdentifyMode:
                box = form.findChild(QDialogButtonBox)
                if box is not None:
                    close, ok = box.button(QDialogButtonBox.Cancel), box.button(QDialogButtonBox.Ok)
                    if close is not None:
                        close.setText('Fermer')
                        if ok is not None and not ok.isEnabled():
                            ok.hide()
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
    def __init__(self, form):
        super().__init__(form)
        self.form = form
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.fit)

    def schedule(self):
        if self.form.isVisible():
            self.timer.start(0)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Show:
            self.schedule()
        elif event.type() == QEvent.Hide:
            self.timer.stop()
        return False

    def fit(self):
        if self.form.isVisible():
            fit_form(self.form)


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
