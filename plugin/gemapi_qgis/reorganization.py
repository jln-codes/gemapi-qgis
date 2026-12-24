"""Point d’entrée commun aux transferts et corrections de classification."""
import sqlite3

from qgis.PyQt.QtCore import QDate
from qgis.PyQt.QtWidgets import (QDateEdit, QCheckBox, QComboBox, QDialogButtonBox, QGridLayout, QGroupBox, QLabel,
                                 QLineEdit, QMessageBox, QScrollArea, QSizePolicy, QVBoxLayout, QWidget)

from .feature_details import designation
from .linked_objects import SUPPORTS
from .native_edit import check_linked_write
from .patrimoine import ancetres
from .patrimony_picker import PatrimonyResults, catalog_label, catalog_rows
from .record import TARGETS
from .reclassification import DISORDER, preview, reclassify
from .reparent_dialog import FAMILIES, PatrimonyOperation, readonly_label


def populate(combo, items, selected=None):
    combo.blockSignals(True)
    combo.clear()
    for key, text in items:
        combo.addItem(text, key)
    if selected is not None:
        combo.setCurrentIndex(combo.findData(selected))
    combo.blockSignals(False)


class Reorganization(PatrimonyOperation):
    def __init__(self, plugin, family=None, uid=None):
        super().__init__(plugin.iface.mainWindow())
        self.plugin = plugin
        self.db = plugin.session.connection()
        check_linked_write(plugin.session, self.db)
        self.fixed_origin = bool(family and uid)
        self.setWindowTitle('Reclasser' if self.fixed_origin else 'Réorganiser depuis le catalogue')
        self.resize(800, 552)
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        form = QVBoxLayout(body)
        form.setContentsMargins(6, 4, 6, 4)
        scroll.setWidget(body)
        layout.addWidget(scroll)

        def section(title):
            box = QGroupBox(title)
            grid = QGridLayout(box)
            grid.setVerticalSpacing(4)
            grid.setColumnStretch(1, 1)
            grid.setColumnStretch(3, 1)
            form.addWidget(box)
            return box, grid

        _, origin = section('Objet d’origine')
        self.family, self.operation = QComboBox(), QComboBox()
        search = QLineEdit()
        self.object = PatrimonyResults(search, self.options, self.object_label, self)
        self.context = readonly_label('')
        self.field(origin, 0, 0, 'Famille', self.family)
        self.field(origin, 0, 2, 'Objet', self.object)
        for label, widget in (('Opération', self.operation), ('Recherche', search)):
            row = self.field(origin, 1, 0 if widget is self.operation else 2, label, widget)
            row.setVisible(not self.fixed_origin)
            widget.setVisible(not self.fixed_origin)
        self.field(origin, 2, 0, 'Rattachement', self.context)

        self.details, details = section('Destination')
        self.target, self.support = QComboBox(), QComboBox()
        search_parent = QLineEdit()
        self.parent_object = PatrimonyResults(search_parent, self.options, self.object_label, self)
        self.name = QLineEdit()
        self.field(details, 0, 0, 'Famille', self.target)
        self.field(details, 0, 2, 'Parent', self.support)
        self.field(details, 1, 0, 'Patrimoine', self.parent_object)
        self.name_label = self.field(details, 1, 2, 'Désignation', self.name)
        self.field(details, 2, 0, 'Recherche', search_parent)
        self.lineage = readonly_label('')
        details.addWidget(self.lineage, 3, 0, 1, 4)
        self.attributes = QGridLayout()
        self.attributes.setColumnStretch(1, 1)
        self.attributes.setColumnStretch(3, 1)
        details.addLayout(self.attributes, 4, 0, 1, 4)

        self.effects, consequences = section('Conséquences du reclassement')
        self.summary, self.note = readonly_label(''), readonly_label('')
        self.append = QCheckBox('Ajouter les informations ci-dessus au commentaire.')
        self.message = readonly_label('')
        for row, widget in enumerate((self.summary, self.note, self.append, self.message)):
            consequences.addWidget(widget, row, 0, 1, 4)
        form.addStretch()
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.ok = buttons.button(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.submit)
        buttons.rejected.connect(self.reject)
        self.confirmation, self.feedback = self.ok, self.message
        layout.addWidget(buttons)
        populate(self.family, [(None, 'Choisir une famille…'), (DISORDER, 'Désordre'), *FAMILIES.items()], family)
        self.family.setEnabled(not self.fixed_origin)
        self.family.currentIndexChanged.connect(lambda: self.load_objects())
        self.object.chosen.connect(self.choose_object)
        self.operation.currentIndexChanged.connect(self.choose_operation)
        self.target.currentIndexChanged.connect(self.choose_target)
        self.support.currentIndexChanged.connect(self.choose_support)
        self.parent_object.chosen.connect(self.review)
        self.append.toggled.connect(self.update_confirmation)
        self.name.textChanged.connect(self.update_confirmation)
        self.load_objects(uid)

    @staticmethod
    def field(layout, row, column, title, widget):
        label = QLabel(title)
        label.setBuddy(widget)
        if isinstance(widget, QComboBox):
            widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            widget.setMinimumWidth(140)
        layout.addWidget(label, row, column)
        layout.addWidget(widget, row, column + 1)
        return label

    def options(self, family, text, limit):
        return catalog_rows(self.db, family, text, limit)

    def object_label(self, family, uid):
        return catalog_label(self.db, family, uid)

    def load_objects(self, uid=None):
        family = self.family.currentData()
        self.object.set_family(family, uid)
        self.object.setEnabled(bool(family) and not self.fixed_origin)
        operations = [] if self.fixed_origin else [(None, 'Choisir une opération…')]
        if family:
            operations.append(('class', 'Reclasser'))
        if family in SUPPORTS and not self.fixed_origin:
            operations.append(('move', 'Changer le rattachement'))
        populate(self.operation, operations)
        populate(self.target, [(None, 'Choisir une famille…'),
                               *((f, text) for f, text in FAMILIES.items() if f != family)])
        self.choose_object()

    def choose_object(self, *_):
        family, uid = self.family.currentData(), self.object.selected
        self.trail = [r[:2] for r in ancetres(self.db, (family, uid))] if uid else []
        self.context.setText('  ›  '.join(designation(self.db, x) for x in reversed(self.trail)) or '—')
        self.choose_operation()

    def choose_operation(self):
        operation = self.operation.currentData()
        self.ok.setText('Changer le rattachement…' if operation == 'move' else 'Reclasser…')
        self.details.setVisible(operation == 'class')
        self.target.blockSignals(True)
        self.target.setCurrentIndex(0)
        self.target.blockSignals(False)
        self.choose_target()

    def choose_target(self):
        families = SUPPORTS.get(self.target.currentData(), ())
        populate(self.support, [(None, 'Choisir une famille…'),
                                *((f, TARGETS[f].label) for f in families)])
        self.support.setEnabled(bool(families))
        self.choose_support()

    def choose_support(self):
        family = self.support.currentData()
        self.parent_object.set_family(family)
        self.review()

    def update_confirmation(self):
        if self.operation.currentData() == 'move':
            self.ok.setEnabled(bool(self.object.selected))
            return
        self.ok.setEnabled(bool(self.plan and not self.plan.blockers and self.name.text().strip()
                                and (not self.plan.note or self.append.isChecked())
                                and all(combo.currentData() is not None for combo in self.inputs.values())))

    def review(self, *_):
        self.plan = None
        self.effects.hide()
        self.message.clear()
        self.lineage.clear()
        self.name.clear()
        for widget in (self.name, self.name_label, self.summary, self.note, self.append):
            widget.hide()
        self.append.setChecked(False)
        while self.attributes.count():
            widget = self.attributes.takeAt(0).widget()
            widget.hide()
            widget.deleteLater()
        self.inputs = {}
        self.tracking_start = None
        self.update_confirmation()
        if not self.object.selected or not self.parent_object.selected:
            return
        self.effects.show()
        try:
            parent = self.support.currentData(), self.parent_object.selected
            trail = [row[:2] for row in reversed(ancetres(self.db, parent))] + [parent]
            self.lineage.setText('  ›  '.join(designation(self.db, identity) for identity in trail))
            self.plan = preview(self.db, self.family.currentData(), self.object.selected,
                                self.target.currentData(), parent)
            if self.plan.blockers:
                self.message.setText('\n'.join(self.plan.blockers))
                return
            self.name.setText(self.plan.original['designation'] or '')
            self.name_label.show()
            self.name.show()
            self.summary.setText(self.plan.summary() + '\nLa fiche sera à valider de nouveau.')
            self.summary.show()
            self.note.setText(self.plan.note)
            self.note.setVisible(bool(self.plan.note))
            self.append.setVisible(bool(self.plan.note))
            if self.plan.source == DISORDER:
                self.tracking_start = QDateEdit(QDate.currentDate())
                self.tracking_start.setCalendarPopup(True)
                self.tracking_start.setDisplayFormat('dd/MM/yyyy')
                self.field(self.attributes, 0, 0, 'Début du suivi *', self.tracking_start)
            for i, (key, (title, ref)) in enumerate(self.plan.missing.items(), int(self.tracking_start is not None)):
                combo = QComboBox()
                items = [(0, 'Non'), (1, 'Oui')]
                if ref:
                    items = list(self.db.execute(f"SELECT id,libelle FROM {ref} "
                                                 "ORDER BY libelle LIKE 'Indéfini%' DESC,libelle"))
                    if items and not items[0][1].startswith('Indéfini'):
                        items.insert(0, (None, 'Choisir…'))
                populate(combo, items)
                self.inputs[key] = combo
                self.field(self.attributes, i // 2, 2 * (i % 2), title, combo)
                combo.currentIndexChanged.connect(self.update_confirmation)
            self.update_confirmation()
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.plan = None
            self.ok.setEnabled(False)
            self.message.setText(str(exc))

    def submit(self):
        if self.retired:
            return
        if not self.ok.isEnabled():
            return
        try:
            check_linked_write(self.plugin.session, self.db)
            if self.operation.currentData() == 'move':
                self.accept()
                self.plugin.open_reparent(None, self.family.currentData(), self.object.selected)
                return
            values = {key: combo.currentData() for key, combo in self.inputs.items()}
            if None in values.values() or not self.name.text().strip():
                raise ValueError('Complétez la désignation et les caractéristiques.')
            if self.plan.note and not self.append.isChecked():
                raise ValueError('Confirmez la conservation des données spécifiques.')
            if QMessageBox.question(self, self.windowTitle(),
                                    f'{self.object.currentText()} → {self.target.currentText()}\n'
                                    f'{self.parent_object.currentText()}\n{self.summary.text()}\nDes collectes encore utilisées peuvent entrer en conflit.\nConfirmer ?',
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                return
            check_linked_write(self.plugin.session, self.db)
            reclassify(self.db, self.plan, self.name.text(), values, append_note=self.append.isChecked(),
                       tracking_start=self.tracking_start.date().toString('yyyy-MM-dd') if self.tracking_start else None)
            self.accept()
            self.plugin._patrimony_saved(self.plan.target, self.db, previous=self.plan.source)
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.message.setText(str(exc))

    def has_draft(self):
        return self.target.currentData() is not None
