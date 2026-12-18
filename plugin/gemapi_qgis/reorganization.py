"""Point d’entrée commun aux transferts et corrections de classification."""
import sqlite3

from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
                                 QLineEdit, QMessageBox, QScrollArea, QVBoxLayout, QWidget)

from .feature_details import designation
from .linked_objects import SUPPORTS
from .native_edit import check_linked_write
from .patrimoine import ancetres
from .record import TARGETS
from .reclassification import DISORDER, preview, reclassify
from .reparent_dialog import FAMILIES, readonly_label


def populate(combo, items, selected=None):
    combo.blockSignals(True)
    combo.clear()
    for key, text in items:
        combo.addItem(text, key)
    if selected is not None:
        combo.setCurrentIndex(combo.findData(selected))
    combo.blockSignals(False)


class Reorganization(QDialog):
    def __init__(self, plugin, family=None, uid=None):
        super().__init__(plugin.iface.mainWindow())
        self.plugin = plugin
        self.db = plugin.session.connection()
        check_linked_write(plugin.session, self.db)
        self.setWindowTitle('Réorganiser le patrimoine')
        self.resize(620, 560)
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        form = QFormLayout(body)
        scroll.setWidget(body)
        layout.addWidget(scroll)
        self.family, self.object, self.operation = QComboBox(), QComboBox(), QComboBox()
        self.context = readonly_label('')
        form.addRow('Famille', self.family)
        form.addRow('Objet', self.object)
        form.addRow('Rattachement', self.context)
        form.addRow('Opération', self.operation)
        self.details = QWidget()
        details = QFormLayout(self.details)
        details.setContentsMargins(0, 0, 0, 0)
        form.addRow(self.details)
        self.target, self.support, self.parent_object = QComboBox(), QComboBox(), QComboBox()
        self.name = QLineEdit()
        details.addRow('Nouvelle famille', self.target)
        details.addRow('Parent', self.support)
        details.addRow('Patrimoine', self.parent_object)
        details.addRow('Désignation', self.name)
        self.attributes = QFormLayout()
        details.addRow(self.attributes)
        self.summary, self.note = readonly_label(''), readonly_label('')
        details.addRow('Conséquences', self.summary)
        details.addRow('Données spécifiques', self.note)
        self.append = QCheckBox('Conserver ces informations dans le commentaire')
        details.addRow(self.append)
        self.message = readonly_label('')
        form.addRow(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.ok = buttons.button(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.submit)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        populate(self.family, {DISORDER: 'Désordre', **FAMILIES}.items(), family)
        self.family.currentIndexChanged.connect(lambda: self.load_objects())
        self.object.currentIndexChanged.connect(self.choose_object)
        self.operation.currentIndexChanged.connect(self.choose_operation)
        self.target.currentIndexChanged.connect(self.choose_target)
        self.support.currentIndexChanged.connect(self.choose_support)
        self.parent_object.currentIndexChanged.connect(self.review)
        self.load_objects(uid)

    def options(self, family):
        return self.db.execute('SELECT objet_id,designation FROM v_objets_patrimoine '
                               'WHERE famille=? ORDER BY designation,objet_id', (family,))

    def load_objects(self, uid=None):
        family = self.family.currentData()
        populate(self.object, self.options(family), uid)
        populate(self.operation, [('class', 'Reclasser')] +
                 ([('move', 'Transférer')] if family in SUPPORTS else []))
        populate(self.target, [(f, text) for f, text in FAMILIES.items() if f != family])
        self.choose_object()

    def choose_object(self):
        family, uid = self.family.currentData(), self.object.currentData()
        self.trail = [r[:2] for r in ancetres(self.db, (family, uid))] if uid else []
        self.context.setText('  ›  '.join(designation(self.db, x) for x in reversed(self.trail)) or '—')
        row = self.db.execute(f'SELECT designation FROM {family} WHERE id=?', (uid,)).fetchone()
        self.name.setText(row[0] if row else '')
        self.choose_operation()

    def choose_operation(self):
        move = self.operation.currentData() == 'move'
        self.ok.setText('Transférer…' if move else 'Reclasser…')
        self.ok.setEnabled(bool(self.object.currentData()))
        self.details.setVisible(not move)
        self.message.clear()
        if not move:
            self.choose_target()

    def choose_target(self):
        families = SUPPORTS[self.target.currentData()]
        current = next((f for f, _ in self.trail if f in families), None)
        populate(self.support, [(f, TARGETS[f].label) for f in families], current)
        self.choose_support()

    def choose_support(self):
        family = self.support.currentData()
        populate(self.parent_object, [(None, 'Choisir un patrimoine…'), *self.options(family)],
                 dict(self.trail).get(family))
        self.review()

    def review(self):
        self.ok.setEnabled(False)
        self.message.clear()
        self.summary.clear()
        self.note.clear()
        self.append.setChecked(False)
        self.append.hide()
        while self.attributes.rowCount():
            self.attributes.removeRow(0)
        self.inputs = {}
        if not self.object.currentData() or not self.parent_object.currentData():
            self.message.setText('Sélectionnez un objet et son parent.')
            return
        try:
            self.plan = preview(self.db, self.family.currentData(), self.object.currentData(),
                                self.target.currentData(), (self.support.currentData(), self.parent_object.currentData()))
            self.summary.setText(self.plan.summary() + '\nLa fiche sera à valider de nouveau.')
            self.note.setText(self.plan.note or 'Aucune')
            self.append.setVisible(bool(self.plan.note))
            for key, (title, ref) in self.plan.missing.items():
                combo = QComboBox()
                items = [(0, 'Non'), (1, 'Oui')]
                if ref:
                    items = list(self.db.execute(f"SELECT id,libelle FROM {ref} "
                                                 "ORDER BY libelle LIKE 'Indéfini%' DESC,libelle"))
                    if items and not items[0][1].startswith('Indéfini'):
                        items.insert(0, (None, 'Choisir…'))
                populate(combo, items)
                self.inputs[key] = combo
                self.attributes.addRow(title, combo)
            self.message.setText('\n'.join(self.plan.blockers))
            self.ok.setEnabled(not self.plan.blockers)
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.message.setText(str(exc))

    def submit(self):
        try:
            check_linked_write(self.plugin.session, self.db)
            if self.operation.currentData() == 'move':
                self.accept()
                self.plugin.open_reparent(None, self.family.currentData(), self.object.currentData())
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
            reclassify(self.db, self.plan, self.name.text(), values, append_note=self.append.isChecked())
            self.accept()
            self.plugin._patrimony_saved(self.plan.target, self.db, previous=self.plan.source)
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.message.setText(str(exc))
