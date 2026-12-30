"""Une confirmation détaillable pour les opérations collectives du bureau."""
from collections import defaultdict
from sqlite3 import Error as SqlError

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit, QMenu,
                                QToolButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout)
from qgis.core import QgsDataSourceUri
from qgis.gui import QgsAttributeEditorContext, QgsAttributeFormInterface

from .form_catalog import PRESTATION_VIEWS, TITLES
from .lifecycle import FAMILIES, OPERATIONS, execute, prepare
from .measure_display import format_length
from .session_data import business_table


def form_family(layer):
    uri = QgsDataSourceUri(layer.source())
    if uri.table() in PRESTATION_VIEWS:
        return 'prestations'
    family = business_table(uri)
    return 'ah_sections' if family == 'ah_sections_carte' else family


def menu_button(parent, invoke):
    button = QToolButton(parent)
    button.setText('Cycle de vie')
    button.setObjectName('gemapi_lifecycle')
    menu = QMenu(button)
    for operation, title in OPERATIONS.items():
        menu.addAction(title + '…', lambda checked=False, operation=operation: invoke(operation))
    button.setMenu(menu)
    button.setPopupMode(QToolButton.InstantPopup)
    return button


def install(form, owner):
    family = form_family(form.layer())
    if family not in FAMILIES:
        return
    interface = getattr(form, '_gemapi_lifecycle', None)
    if interface is None:
        interface = form._gemapi_lifecycle = NativeActions(form, owner, family)
        form.addInterface(interface)
    interface.owner = owner
    interface.featureChanged()


class NativeActions(QgsAttributeFormInterface):
    def __init__(self, form, owner, family):
        super().__init__(form)
        self.form, self.owner, self.family = form, owner, family
        self.button = None
        form.modeChanged.connect(self.featureChanged)

    def button_available(self):
        return self.button is not None and not sip.isdeleted(self.button)

    def hide(self):
        if self.button_available():
            self.button.hide()

    def featureChanged(self, *_):
        from .plugin import _active_plugin
        if sip.isdeleted(self.form) or sip.isdeleted(self.owner):
            return
        layer = self.form.layer()
        visible = layer is not None and _active_plugin is not None and self.form.feature().isValid() and (
            self.form.mode() in (QgsAttributeEditorContext.SingleEditMode, QgsAttributeEditorContext.IdentifyMode))
        if not self.button_available():
            layout = self.form.layout()
            if not visible or layout is None:
                return
            # QGIS peut remplacer les widgets sans remplacer l'interface du formulaire.
            self.button = menu_button(self.form, self.invoke)
            bar = self.form.findChild(QHBoxLayout, 'gemapi_native_commands')
            if bar is None:
                bar = QHBoxLayout()
                bar.setObjectName('gemapi_native_commands')
                bar.setContentsMargins(10, 8, 10, 8)
                bar.setSpacing(8)
                bar.addStretch()
                layout.addLayout(bar)
            bar.addWidget(self.button, alignment=Qt.AlignVCenter)
        self.button.setVisible(visible)
        self.button.setEnabled(visible and self.owner.owns(layer) and not layer.isEditable())

    def invoke(self, operation):
        from .plugin import _active_plugin
        if _active_plugin is not None:
            _active_plugin.lifecycle_command(self.form, operation, ((self.family, str(self.form.feature()['id'])),),
                                              layer=self.form.layer())


class Confirmation(QDialog):
    def __init__(self, parent, db, operation, roots, guard):
        super().__init__(parent)
        self.setWindowTitle(OPERATIONS[operation])
        self.resize(690, 480)
        self.db, self.operation, self.roots, self.guard = db, operation, roots, guard
        self.plan = None
        self.applied = None
        layout = QVBoxLayout(self)
        self.date = QLineEdit()
        if operation == 'archive':
            self.date.setPlaceholderText('AAAA-MM-JJ')
            layout.addWidget(QLabel('Date de fin à appliquer aux fiches actives'))
            layout.addWidget(self.date)
            self.date.textChanged.connect(self.review)
        note = {
            'delete': 'La suppression est définitive. Les fichiers photographiques sont conservés.',
            'unarchive': 'Toutes les dates de fin des descendants éligibles seront effacées, quelle que soit leur valeur.',
        }.get(operation, 'La commande suit la filiation principale.')
        explanation = QLabel(note)
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        self.details = QTreeWidget()
        self.details.setHeaderLabels(['Fiches et relations', 'Conséquences'])
        self.details.setColumnWidth(0, 360)
        layout.addWidget(self.details)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.confirm = buttons.button(QDialogButtonBox.Ok)
        self.confirm.setText(OPERATIONS[operation])
        buttons.accepted.connect(self.apply)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.review()

    def review(self, *_):
        self.plan = None
        self.confirm.setEnabled(False)
        self.details.clear()
        if self.operation == 'archive' and len(self.date.text().strip()) < 10:
            self.status.setText('Choisissez la date commune à appliquer.')
            return
        try:
            self.guard()
            self.db.execute('BEGIN')
            try:
                self.plan = prepare(self.db, self.operation, self.roots, self.date.text().strip() or None)
            finally:
                self.db.rollback()
        except (ValueError, SqlError, OSError) as error:
            self.status.setText(str(error))
            return
        records = {record.identity: record for record in self.plan.records}

        def description(key):
            record = records[key]
            if record.name:
                return record.name
            fields = dict(record.values)
            if key[0] == 'troncons_virtuels':
                return f"Tronçon à {format_length(fields['debut_m'])} m"
            day = fields.get('date_debut') or fields.get('date_observation') or fields.get('date_photo')
            return f'Sans désignation · {day}' if day else 'Sans désignation'

        groups = defaultdict(list)
        for key, field, target in self.plan.changes:
            groups[key[0]].append((key, 'Supprimée' if not field else
                                  'Date de fin effacée' if field == 'date_fin' and target is None else
                                  f'Date de fin · {target}' if field == 'date_fin' else
                                  'Validée' if target else 'À vérifier'))
        for family, rows in groups.items():
            group = QTreeWidgetItem(self.details, [f'{TITLES[family]} ({len(rows)})'])
            for key, change in rows:
                QTreeWidgetItem(group, [description(key), change])
        if self.operation == 'archive':
            archived = defaultdict(list)
            for record in self.plan.records:
                if record.identity[0] != 'prestations' and dict(record.values).get('date_fin') is not None:
                    archived[record.identity[0]].append(record.identity)
            if archived:
                group = QTreeWidgetItem(self.details, ['Déjà archivés, inchangés'])
                for family, keys in archived.items():
                    section = QTreeWidgetItem(group, [f'{TITLES[family]} ({len(keys)})'])
                    for key in keys:
                        QTreeWidgetItem(section, [description(key)])
                group.setExpanded(True)
        if self.operation in ('validate', 'review'):
            unchanged = defaultdict(list)
            for record in self.plan.records:
                fields = dict(record.values)
                if 'valid' not in fields:
                    unchanged[record.identity[0]].append((record.identity, 'Sans champ de validation'))
                elif fields['valid'] == int(self.operation == 'validate'):
                    unchanged[record.identity[0]].append(
                        (record.identity, 'Déjà validée' if self.operation == 'validate' else 'Déjà à vérifier'))
            if unchanged:
                group = QTreeWidgetItem(self.details, ['Fiches parcourues, inchangées'])
                for family, rows in unchanged.items():
                    section = QTreeWidgetItem(group, [f'{TITLES[family]} ({len(rows)})'])
                    for key, reason in rows:
                        QTreeWidgetItem(section, [description(key), reason])
        if self.plan.affected:
            impacts = defaultdict(list)
            for key, impact in self.plan.affected:
                impacts[key].append(impact)
            group = QTreeWidgetItem(self.details, [f'Fiches conservées affectées ({len(impacts)})'])
            for key, effects in impacts.items():
                QTreeWidgetItem(group, [f'{TITLES[key[0]]} · {description(key)}', ' · '.join(effects)])
        if self.plan.links or self.plan.references:
            group = QTreeWidgetItem(self.details, [f'Associations et références retirées '
                                                   f'({len(self.plan.links) + len(self.plan.references)})'])
            for _, prestation, family, uid, contributes in self.plan.links:
                QTreeWidgetItem(group, [f"{description(('prestations', prestation))} ↔ {description((family, uid))}",
                                       'Contribution à l’emprise' if contributes else 'Association informative'])
            for key, water in self.plan.references:
                QTreeWidgetItem(group, [f"{description(key)} → {description(('cours_eau', water))}",
                                       'Référence au cours d’eau'])
        if self.plan.blockers:
            group = QTreeWidgetItem(self.details, ['Blocages'])
            for key, reason in self.plan.blockers:
                QTreeWidgetItem(group, [description(key), reason])
            group.setExpanded(True)
            self.status.setText('Le plan contient des blocages.')
        elif self.plan.changes:
            self.status.setText(f'{len(self.plan.changes)} fiche(s) à traiter.')
            self.confirm.setEnabled(True)
        else:
            self.status.setText('Aucune fiche à modifier pour cette opération.')

    def apply(self):
        if not self.confirm.isEnabled():
            return
        try:
            self.guard()
            self.applied = execute(self.db, self.plan)
        except (ValueError, SqlError, OSError) as error:
            self.status.setText(str(error))
            self.confirm.setEnabled(False)
            return
        self.accept()
