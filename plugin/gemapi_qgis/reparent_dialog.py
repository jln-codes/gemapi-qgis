"""Consultation des caractéristiques puis confirmation d'un rattachement."""
from sqlite3 import Error as SqlError

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QGroupBox,
                                 QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget)
from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsCsException, QgsGeometry, QgsWkbTypes

from .feature_details import designation, geometry_details
from .form_catalog import TITLES
from .linked_dialog import FAMILIES, check_linked_write
from .linked_objects import (AUTONOMOUS, CLASSIFICATION, EXTRA_FIELDS, REFERENCE_FIELDS, SUPPORTS,
                             change_parent, linked_record, parent_values)
from .form_layout import field_label
from .patrimoine import ancetres
from .record import TARGETS
from .session_data import installed_srid


def readonly_label(value):
    label = QLabel('—' if value is None or value == '' else str(value))
    label.setTextFormat(Qt.PlainText)
    label.setTextInteractionFlags(Qt.TextSelectableByMouse)
    label.setWordWrap(True)
    return label


class ReparentDialog(QDialog):
    saved = pyqtSignal(str)

    def __init__(self, iface, session, table, uid, proposed=None):
        super().__init__(iface.mainWindow())
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setObjectName('gemapi_reparent')
        self.iface, self.session, self.table, self.uid = iface, session, table, uid
        self.db = session.connection()
        check_linked_write(session, self.db)
        record = linked_record(self.db, table, uid)
        self.revision = record['revision']
        self.current = parent_values(table, record)
        if proposed is not None and (table not in AUTONOMOUS or self.current is not None):
            raise ValueError('Seuls les objets libres de cette famille peuvent être rattachés depuis le parent.')
        if proposed is None and self.current is None:
            raise ValueError('Sélectionnez un objet déjà rattaché pour effectuer un transfert.')
        if proposed is not None and proposed[0] not in SUPPORTS[table]:
            raise ValueError('Ce patrimoine est incompatible avec cette famille d’objet.')
        self.fixed = proposed
        self.setWindowTitle('Transférer vers un autre patrimoine' if self.current else 'Rattacher un objet libre')

        body = QWidget(self)
        content = QVBoxLayout(body)
        bindings = QGroupBox('Rattachement')
        form = QFormLayout(bindings)
        form.addRow('Rattachement actuel', readonly_label(self.caption(self.current)))
        self.preview = readonly_label(None)
        self.preview.setObjectName('gemapi_proposed_parent')
        if self.fixed is None:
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
        content.addWidget(bindings)

        characteristics = QGroupBox('Caractéristiques en lecture seule')
        fields = QFormLayout(characteristics)
        fields.addRow('Famille', readonly_label(FAMILIES[table]))
        fields.addRow('Désignation', readonly_label(record['designation']))
        type_field, reference = CLASSIFICATION[table]
        fields.addRow('Type', readonly_label(self.reference(reference, record[type_field])))
        for field in EXTRA_FIELDS.get(table, ()):
            if field in REFERENCE_FIELDS:
                label, reference = REFERENCE_FIELDS[field]
                value = self.reference(reference, record[field])
            else:
                label, value = field_label(field), record[field]
            fields.addRow(label, readonly_label(value))
        for field in ('date_debut', 'date_fin', 'commentaire'):
            fields.addRow(field_label(field), readonly_label(record[field]))
        fields.addRow('Validé', readonly_label({None:'—', 0:'Non', 1:'Oui'}[record['valid']]))
        self.geometry = QgsGeometry()
        self.geometry.fromWkb(record['wkb'])
        fields.addRow('Géométrie', readonly_label(QgsWkbTypes.displayString(self.geometry.wkbType())))
        for label, amount in geometry_details(self.db, (table, uid)):
            fields.addRow(label, readonly_label(amount))
        locate = QPushButton('Localiser sur la carte')
        locate.clicked.connect(self.locate)
        fields.addRow(locate)
        content.addWidget(characteristics)

        trace = QGroupBox('Traçabilité')
        trace_form = QFormLayout(trace)
        trace_form.addRow('UUID', readonly_label(uid))
        created, = self.db.execute(f'SELECT cree_le FROM {table} WHERE id=?', (uid,)).fetchone()
        trace_form.addRow('Création', readonly_label(created))
        for field in ('version', 'modifie_par', 'date_modification'):
            if field in record:
                trace_form.addRow(field_label(field), readonly_label(record[field]))
        content.addWidget(trace)
        content.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        self.status = readonly_label('')
        self.status.clear()
        self.buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        label = 'Confirmer le changement de rattachement' if self.current else 'Confirmer le rattachement'
        self.confirm = self.buttons.addButton(label, QDialogButtonBox.AcceptRole)
        self.confirm.setObjectName('gemapi_confirm_parent')
        self.confirm.clicked.connect(self.apply)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(scroll)
        layout.addWidget(self.status)
        layout.addWidget(self.buttons)
        self.show_proposal()
        self.resize(650, min(750, iface.mainWindow().screen().availableGeometry().height() - 70))

    def reference(self, table, identifier):
        if identifier is None:
            return None
        row = self.db.execute(f'SELECT libelle FROM {table} WHERE id=?', (identifier,)).fetchone()
        return row[0] if row else identifier

    def caption(self, identity):
        if identity is None:
            return 'Objet autonome'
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
        return self.fixed or (self.family.currentData(), self.target.currentData())

    def show_proposal(self):
        proposed = self.proposed()
        complete = bool(proposed[1])
        self.preview.setText(self.caption(proposed) if complete else 'Choisissez le patrimoine de destination.')
        unchanged = self.current == proposed
        self.confirm.setEnabled(complete and not unchanged)
        message = ''
        if unchanged:
            message = 'Cet objet est déjà rattaché à ce patrimoine. Aucune modification nécessaire.'
        elif complete and self.current:
            message = 'La confirmation remplacera le rattachement actuel.'
        elif complete:
            message = 'La confirmation rattachera cet objet actuellement autonome.'
        self.explanation.setText(message)

    def locate(self):
        canvas = self.iface.mapCanvas()
        source = QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db))
        try:
            transform = QgsCoordinateTransform(source, canvas.mapSettings().destinationCrs(), self.session.project)
            canvas.setCenter(transform.transform(self.geometry.boundingBox().center()))
            canvas.refresh()
        except (QgsCsException, SqlError, ValueError) as error:
            self.status.setText(str(error))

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
