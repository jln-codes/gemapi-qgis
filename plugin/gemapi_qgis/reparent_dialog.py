"""Consultation des caractéristiques puis confirmation d'un rattachement."""
from sqlite3 import Error as SqlError

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QGroupBox,
                                 QLabel, QScrollArea, QVBoxLayout, QWidget)
from qgis.core import QgsGeometry, QgsWkbTypes

from .date_display import display_date, display_timestamp
from .feature_details import designation, geometry_details
from .form_catalog import TITLES
from .native_edit import check_linked_write
from .linked_objects import (CLASSIFICATION, REFERENCE_FIELDS, SUPPORTS,
                             change_parent, characteristic_fields, linked_record, parent_values)
from .form_layout import field_label
from .patrimoine import ancetres
from .record import TARGETS
from .window_geometry import initialize_window

FAMILIES = {family:TARGETS[family].label for family in SUPPORTS}


def readonly_label(value):
    label = QLabel('—' if value is None or value == '' else str(value))
    label.setTextFormat(Qt.PlainText)
    label.setTextInteractionFlags(Qt.TextSelectableByMouse)
    label.setWordWrap(True)
    return label


class ReparentDialog(QDialog):
    saved = pyqtSignal(str)

    def __init__(self, iface, session, table, uid):
        super().__init__(iface.mainWindow())
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setObjectName('gemapi_reparent')
        self.session, self.table, self.uid = session, table, uid
        self.db = session.connection()
        check_linked_write(session, self.db)
        record = linked_record(self.db, table, uid)
        self.revision = record['revision']
        self.current = parent_values(table, record)
        if self.current is None:
            raise ValueError('Le transfert exige un parent enregistré.')
        self.setWindowTitle('Transférer vers un autre patrimoine')

        body = QWidget(self)
        content = QVBoxLayout(body)
        bindings = QGroupBox('Rattachement')
        form = QFormLayout(bindings)
        form.addRow('Rattachement actuel', readonly_label(self.caption(self.current)))
        self.preview = readonly_label(None)
        self.preview.setObjectName('gemapi_proposed_parent')
        self.family, self.target = QComboBox(), QComboBox()
        self.family.setObjectName('gemapi_transfer_family')
        self.target.setObjectName('gemapi_transfer_target')
        self.family.addItem('Choisir une famille…', None)
        for family in SUPPORTS[table]:
            self.family.addItem(TARGETS[family].label, family)
        self.family.currentIndexChanged.connect(self.load_targets)
        self.target.currentIndexChanged.connect(self.show_proposal)
        form.addRow('Famille proposée', self.family)
        form.addRow('Patrimoine proposé', self.target)
        form.addRow('Nouveau rattachement', self.preview)
        self.explanation = readonly_label(None)
        form.addRow(self.explanation)

        characteristics = QGroupBox('Caractéristiques en lecture seule')
        fields = QFormLayout(characteristics)
        fields.addRow('Famille', readonly_label(FAMILIES[table]))
        fields.addRow('Désignation', readonly_label(record['designation']))
        type_field, reference = CLASSIFICATION[table]
        fields.addRow('Type', readonly_label(self.reference(reference, record[type_field])))
        for field in characteristic_fields(table):
            if field in REFERENCE_FIELDS:
                label, reference = REFERENCE_FIELDS[field]
                value = self.reference(reference, record[field])
            elif field == 'invasive':
                label, value = field_label(field), 'Oui' if record[field] else 'Non'
            else:
                label, value = field_label(field), record[field]
            fields.addRow(label, readonly_label(value))
        for field in ('date_debut', 'date_fin', 'commentaire'):
            fields.addRow(field_label(field, table), readonly_label(display_date(record[field]) if field != "commentaire" else record[field]))
        fields.addRow('Validé', readonly_label({None:'—', 0:'Non', 1:'Oui'}[record['valid']]))
        geometry = QgsGeometry()
        geometry.fromWkb(record['wkb'])
        fields.addRow('Géométrie', readonly_label(QgsWkbTypes.displayString(geometry.wkbType())))
        for label, amount in geometry_details(self.db, (table, uid)):
            fields.addRow(label, readonly_label(amount))
        content.addWidget(characteristics)

        trace = QGroupBox('Traçabilité')
        trace_form = QFormLayout(trace)
        trace_form.addRow('UUID', readonly_label(uid))
        created, = self.db.execute(f'SELECT cree_le FROM {table} WHERE id=?', (uid,)).fetchone()
        trace_form.addRow('Création', readonly_label(display_timestamp(created)))
        from .spatialite import technician_name
        for field in ('version', 'cree_par', 'date_modification', 'modifie_par'):
            if field in record:
                value = technician_name(self.db, record[field]) if field in ('cree_par', 'modifie_par') else record[field]
                trace_form.addRow(field_label(field), readonly_label(display_timestamp(value) if field == "date_modification" else value))
        content.addWidget(trace)
        content.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        self.status = readonly_label('')
        self.status.clear()
        self.buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        label = 'Confirmer le changement de rattachement'
        self.confirm = self.buttons.addButton(label, QDialogButtonBox.AcceptRole)
        self.confirm.setObjectName('gemapi_confirm_parent')
        self.confirm.clicked.connect(self.apply)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(bindings)
        layout.addWidget(scroll, 1)
        layout.addWidget(self.status)
        layout.addWidget(self.buttons)
        self.show_proposal()
        initialize_window(self, "transfer", iface.mainWindow())

    def reference(self, table, identifier):
        if identifier is None:
            return None
        row = self.db.execute(f'SELECT libelle FROM {table} WHERE id=?', (identifier,)).fetchone()
        return row[0] if row else identifier

    def caption(self, identity):
        trail = [row[:2] for row in reversed(ancetres(self.db, identity))] + [identity]
        return '  ›  '.join(f'{TARGETS[f].label if f in TARGETS else TITLES[f]} · {designation(self.db, (f, u))}'
                            for f, u in trail)

    def load_targets(self):
        self.target.blockSignals(True)
        self.target.clear()
        self.target.addItem('Choisir un patrimoine…', None)
        family = self.family.currentData()
        if family:
            for uid, name in self.db.execute(
                    'SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille=? ORDER BY designation,objet_id',
                    (family,)):
                self.target.addItem(name, uid)
        self.target.blockSignals(False)
        self.show_proposal()

    def proposed(self):
        return (self.family.currentData(), self.target.currentData())

    def show_proposal(self):
        proposed = self.proposed()
        complete = bool(proposed[1])
        self.preview.setText(self.caption(proposed) if complete else 'Choisissez le patrimoine de destination.')
        unchanged = self.current == proposed
        self.confirm.setEnabled(complete and not unchanged)
        message = ''
        if unchanged:
            message = 'Cet objet est déjà rattaché à ce patrimoine. Aucune modification nécessaire.'
        elif complete:
            message = 'La confirmation remplacera le rattachement actuel.'
        self.explanation.setText(message)

    def apply(self):
        try:
            check_linked_write(self.session, self.db)
            changed = change_parent(self.db, self.table, self.uid, self.revision, self.current, self.proposed())
        except (SqlError, ValueError, OSError) as error:
            self.status.setText(str(error))
            return
        if changed:
            self.saved.emit(self.table)
        self.accept()
