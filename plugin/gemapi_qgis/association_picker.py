"""Sélection des sources de capture dans le brouillon de prestation."""
import json
import sqlite3

from qgis.PyQt.QtCore import Qt, QDate, QSignalBlocker
from qgis.PyQt.QtGui import QColor, QPainter, QPen, QPixmap
from qgis.core import QgsGeometry, QgsWkbTypes
from qgis.PyQt.QtWidgets import (
    QCheckBox, QDateEdit, QHeaderView, QDialog, QDialogButtonBox, QGroupBox, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QMessageBox, QPushButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
)

from .measure_display import format_length
from .associations import candidates, component_choices
from .form_catalog import TITLES
from . import patrimoine
from .record import LINKED_OBJECTS


def grouped(tree, choices, checked=None, *, column=0, eligible=None):
    tree.clear()
    families = {}
    for key, label in sorted(choices.items(), key=lambda pair: (TITLES[pair[0][0]], pair[1].casefold())):
        family, uid = key
        if family not in families:
            group = QTreeWidgetItem(tree, [TITLES[family]])
            font = group.font(0)
            font.setBold(True)
            group.setFont(0, font)
            group.setFlags(Qt.ItemIsEnabled)
            families[family] = group
        item = QTreeWidgetItem(families[family], [label])
        item.setData(0, Qt.UserRole, key)
        item.setToolTip(0, label)
        if checked is not None and (eligible is None or key in eligible):
            item.setCheckState(column, Qt.Checked if key in checked else Qt.Unchecked)
    tree.expandAll()


class ObjectPicker(QDialog):
    """Les filtres contrôlent la visibilité, jamais le contenu du brouillon."""

    def __init__(self, owner, db, parent, existing):
        super().__init__(owner)
        self.setWindowTitle("Objets liés à la prestation")
        self.resize(820, 530)
        self.selected = owner.selected.copy()
        self.contributors = owner.contributors.copy()
        self.choices = component_choices(db, parent, existing)
        self.outside = (set(self.choices) - set(patrimoine.enfants(db, parent)) if parent else set(self.choices))
        self.outside.difference_update(owner.form.draft.initial_contributors)
        self.choices.update({('desordres', uid): name for uid, name in
                             candidates(db, include_archived=True)})
        self.choices.update(self.selected)
        self.local = {entry.objet for entry in patrimoine.descendants(db, parent, inclure_photos=False)
                      if entry.objet[0] == 'desordres'} if parent else set()
        # Dates métier uniquement. Ne relire ni géométrie ni date technique à chaque frappe.
        self.dates = {}
        self.archives = set()
        for family in (*LINKED_OBJECTS, 'desordres'):
            ids = [uid for table, uid in self.choices if table == family]
            if not ids:
                continue
            for uid, start, end in db.execute(
                    f"SELECT id,date_debut,date_fin FROM {family} WHERE id IN (SELECT value FROM json_each(?))",
                    (json.dumps(ids),)):
                self.dates[family, uid] = start
                if family == 'desordres' and end:
                    self.archives.add((family, uid))

        layout = QVBoxLayout(self)
        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.setPlaceholderText("Rechercher par famille ou désignation…")
        self.all_assets = QCheckBox("Désordres de tous les patrimoines")
        self.all_assets.setChecked(parent is None)
        self.all_assets.setEnabled(parent is not None)
        self.archived = QCheckBox("Désordres archivés inclus")
        layout.addWidget(self.search)
        perimeter = QGroupBox("Périmètre patrimonial")
        filters = QHBoxLayout(perimeter)
        for widget in (self.all_assets, self.archived):
            filters.addWidget(widget)
        layout.addWidget(perimeter)
        chronology = QGroupBox("Filtre chronologique")
        period_layout = QVBoxLayout(chronology)
        period = QHBoxLayout()
        self.start, self.end = QDateEdit(), QDateEdit()
        dates = [d.date() for d in (owner.form.debutDate, owner.form.finDate)
                 if d.date() != owner.form._empty_date] or [QDate.currentDate()]
        for edit, value in ((self.start, min(dates).addDays(-7)), (self.end, max(dates).addDays(7))):
            edit.setCalendarPopup(True)
            edit.setDisplayFormat("dd/MM/yyyy")
            edit.setDate(value)
        self.all_dates = QCheckBox("Toutes les dates")
        self.undated = QCheckBox("Inclure les objets sans date")
        self.undated.setChecked(True)
        self.components = QCheckBox("Appliquer aussi la période aux composants")
        for widget in (QLabel("Début de l’objet du"), self.start, QLabel("au"), self.end,
                       self.all_dates):
            period.addWidget(widget)
        period_layout.addLayout(period)
        options = QHBoxLayout()
        options.addWidget(self.undated)
        options.addWidget(self.components)
        period_layout.addLayout(options)
        layout.addWidget(chronology)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Objet lié", "Début", "Utiliser pour l’emprise"])
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tree.setColumnHidden(2, owner.mode != owner.LINKED)
        grouped(self.tree, self.choices, self.selected)
        self.items = {}
        for idx in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(idx)
            for n in range(group.childCount()):
                item = group.child(n)
                key = item.data(0, Qt.UserRole)
                self.items[key] = item
                day = self.dates.get(key)
                item.setText(1, QDate.fromString(day, Qt.ISODate).toString('dd/MM/yyyy') if day else "—")
                if key in self.outside:
                    item.setText(2, "Lien historique hors parent")
                else:
                    item.setCheckState(2, Qt.Checked if key in self.contributors else Qt.Unchecked)
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("Appliquer les choix")
        buttons.button(QDialogButtonBox.Cancel).setText("Annuler")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        for widget in (self.tree, self.summary, buttons):
            layout.addWidget(widget)
        self.search.textChanged.connect(self.filter)
        for widget in (self.all_assets, self.archived, self.all_dates, self.undated, self.components):
            widget.toggled.connect(self.filter)
        for edit in (self.start, self.end):
            edit.dateChanged.connect(self.filter)
        self.tree.itemChanged.connect(self.changed)
        self.filter()

    def changed(self, item, column):
        key = item.data(0, Qt.UserRole)
        if not key:
            return
        with QSignalBlocker(self.tree):
            if column == 2 and item.checkState(2) == Qt.Checked:
                item.setCheckState(0, Qt.Checked)
            if item.checkState(0) == Qt.Checked:
                self.selected[key] = self.choices[key]
            else:
                self.selected.pop(key, None)
                if key not in self.outside:
                    item.setCheckState(2, Qt.Unchecked)
            if item.checkState(2) == Qt.Checked:
                self.contributors.add(key)
            else:
                self.contributors.discard(key)
        self.filter()

    def filter(self):
        query = self.search.text().strip().casefold()
        active = not self.all_dates.isChecked()
        for widget in (self.start, self.end, self.components, self.undated):
            widget.setEnabled(active)
        low, high = (edit.date().toString(Qt.ISODate) for edit in (self.start, self.end))
        groups = set()
        outside = visible = 0
        for key, item in self.items.items():
            disorder = key[0] == 'desordres'
            day = self.dates.get(key)
            matches = not disorder or ((self.all_assets.isChecked() or key in self.local) and
                                       (self.archived.isChecked() or key not in self.archives))
            if active and (disorder or self.components.isChecked()):
                matches &= (low <= day <= high) if day else self.undated.isChecked()
            matches &= query in (item.parent().text(0) + " " + item.toolTip(0)).casefold()
            show = matches or key in self.selected
            item.setHidden(not show)
            if show:
                groups.add(key[0])
                visible += 1
                outside += not matches
        for i in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(i)
            group.setHidden(group.child(0).data(0, Qt.UserRole)[0] not in groups)
        warning = "Bornes inversées. " if active and low > high else ""
        self.summary.setText(f"{warning}{visible} objet(s) affiché(s), dont {outside} lié(s) hors filtre. "
                             f"{len(self.selected)} lien(s) · {len(self.contributors)} source(s) d’emprise.")


class AssociationPanel(QGroupBox):
    PARENT, DRAWING, LINKED = range(3)

    def __init__(self, form):
        super().__init__("Emprise et objets liés", form)
        self.form = form
        self.selected = {}
        self.mode = self.PARENT
        self.contributors = set()
        self.remembered = set()
        self.editable = form.mode != 'view'
        layout = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.combo = QComboBox()
        self.combo.addItems(["Ensemble du patrimoine principal", "Localisation saisie",
                             "Géométrie des objets liés sélectionnés"])
        self.count = QLabel()
        self.choose = QPushButton("Objets liés…")
        self.remove = QPushButton("Retirer le lien")
        for widget in (self.combo, self.count, self.choose, self.remove):
            bar.addWidget(widget)
        layout.addLayout(bar)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.tree = QTreeWidget()
        self.tree.setMaximumHeight(155)
        self.tree.setHeaderLabels(["Objet lié", "Utiliser pour l’emprise"])
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.direct = QPushButton("Rattacher directement à cet unique composant")
        for widget in (self.hint, self.tree, self.direct):
            layout.addWidget(widget)
        preview = QHBoxLayout()
        self.preview = QPushButton("Aperçu de l’emprise")
        self.preview.setToolTip("Vérifier la fiche et simuler la capture sans enregistrer ni importer les photos.")
        self.measures = QLabel()
        self.measures.setWordWrap(True)
        self.image = QLabel()
        preview.addWidget(self.preview)
        preview.addWidget(self.measures, 1)
        preview.addWidget(self.image)
        layout.addLayout(preview)
        self.combo.currentIndexChanged.connect(self.switch)
        self.choose.clicked.connect(self.open_picker)
        self.remove.clicked.connect(self.remove_selected)
        self.direct.clicked.connect(self.make_direct)
        self.tree.itemSelectionChanged.connect(self.update_remove)
        self.tree.itemDoubleClicked.connect(self.open_source)
        self.tree.itemChanged.connect(self.change_contribution)
        self.preview.clicked.connect(form.preview_capture)
        self.refresh()

    def open_source(self, item, column):
        key = item.data(0, Qt.UserRole)
        if key:
            self.form.open_source(*key)

    def update_remove(self):
        self.remove.setEnabled(bool(self.tree.selectedItems()))

    @property
    def components(self):
        return {key: label for key, label in self.selected.items() if key[0] in LINKED_OBJECTS}

    def refresh(self):
        self.combo.setEnabled(self.editable)
        self.choose.setVisible(self.editable)
        self.remove.setVisible(self.editable)
        self.preview.setVisible(self.editable)
        self.count.setText(f"{len(self.selected)} lien(s) · {len(self.contributors)} source(s)")
        self.tree.setVisible(bool(self.selected))
        self.direct.setVisible(self.editable and len(self.components) == 1)
        if not self.editable:
            hint = "Double-cliquez sur un objet lié pour ouvrir sa fiche."
        elif self.mode == self.LINKED:
            hint = "Cochez les composants et désordres qui définissent l’emprise. Les autres liens sont informatifs."
        else:
            hint = ("Numérisez la localisation. " if self.mode == self.DRAWING else "") + (
                "Les liens avec des composants et des désordres ne changent pas cette emprise.")
        self.hint.setText(hint)
        self.hint.setVisible(self.editable or bool(self.selected))
        self.update_remove()

    def ready(self):
        if self.mode == self.LINKED:
            return bool(self.contributors)
        return self.mode == self.PARENT or self.form.geometry is not None

    def load(self, selected, mode=PARENT, contributors=()):
        self.remembered = set(contributors)
        self._display(selected, mode)

    def _display(self, selected, mode):
        self.selected = dict(selected)
        self.mode = mode
        self.remembered.intersection_update(selected)
        self.contributors = self.remembered.copy() if mode != self.PARENT else set()
        with QSignalBlocker(self.combo):
            self.combo.setCurrentIndex(mode)
        show_checks = self.editable and mode == self.LINKED
        eligible = set()
        if show_checks:
            eligible = {key for key in selected if key[0] == 'desordres'}
            parents = self.form._associations()
            if len(parents) == 1 and self.components:
                eligible.update(patrimoine.enfants(self.form._connection(), parents[0]))
            if self.form.draft:
                eligible.update(self.form.draft.initial_contributors)
        current = self.tree.currentItem()
        current_key = current.data(0, Qt.UserRole) if current else None
        scroll = self.tree.verticalScrollBar().value()
        with QSignalBlocker(self.tree):
            self.tree.setHeaderHidden(not show_checks)
            self.tree.setColumnHidden(1, not show_checks)
            grouped(self.tree, self.selected, self.contributors if show_checks else None,
                    column=1, eligible=eligible)
            for group_index in range(self.tree.topLevelItemCount()):
                group = self.tree.topLevelItem(group_index)
                for index in range(group.childCount()):
                    item = group.child(index)
                    key = item.data(0, Qt.UserRole)
                    if show_checks and key not in eligible:
                        item.setText(1, "Lien informatif")
                    if key == current_key:
                        self.tree.setCurrentItem(item)
            self.tree.verticalScrollBar().setValue(scroll)
        self.clear_preview()
        self.refresh()

    def change_contribution(self, item, column):
        key = item.data(0, Qt.UserRole)
        if column != 1 or not key or not self.editable or self.mode != self.LINKED:
            return
        if item.checkState(1) == Qt.Checked:
            self.remembered.add(key)
        else:
            self.remembered.discard(key)
        self.contributors = self.remembered.copy()
        self.clear_preview()
        self.refresh()
        self.form.links_changed(self.mode)

    def clear_preview(self):
        self.measures.clear()
        self.image.clear()

    def apply(self, selected, mode=None):
        previous = self.mode
        self._display(selected, self.mode if mode is None else mode)
        self.form.links_changed(previous)

    def confirm_removal(self, reason):
        names = "\n".join(f"• {label}" for label in self.components.values())
        return not names or QMessageBox.question(
            self, "Retirer les associations ?", reason + "\n" + names +
            "\nSeuls ces liens seront retirés à l’enregistrement. Les objets seront conservés.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes

    def switch(self, mode):
        self.apply(self.selected, mode)

    def open_picker(self):
        try:
            parents = self.form._associations()
            parent = parents[0] if len(parents) == 1 else None
            existing = self.form.draft.initial
            if existing and parent not in self.form._saved_snapshot[1]:
                existing = ()
            picker = ObjectPicker(self, self.form._connection(), parent, existing)
            if picker.exec_():
                self.remembered = picker.contributors
                self.apply(picker.selected)
            picker.deleteLater()
        except (sqlite3.Error, RuntimeError, ValueError) as error:
            self.form.statusLabel.setText(str(error))

    def remove_selected(self):
        item = self.tree.currentItem()
        if item and item.data(0, Qt.UserRole) in self.selected:
            key = item.data(0, Qt.UserRole)
            self.apply({k: v for k, v in self.selected.items() if k != key})

    def remove_components(self, mode=None):
        self.apply({key: value for key, value in self.selected.items() if key[0] == 'desordres'}, mode)

    def make_direct(self):
        key, = self.components
        if self.confirm_removal("Cet objet deviendra le patrimoine principal à la place du principal actuel."):
            try:
                self.form.select_principal(key)
            except ValueError as error:
                self.form.statusLabel.setText(str(error))
                return
            self.remove_components(self.PARENT if self.contributors == {key} else self.mode)

    def show_geometry(self, row):
        wkb, kind, points, length, area = row
        labels = [kind]
        if points is not None:
            labels.append(f"{points} point" + ("s" if points > 1 else ""))
        if length is not None:
            labels.append(format_length(length) + " m")
        if area is not None:
            labels.append(f"{area:,.2f} m²".replace(",", " ").replace(".", ","))
        self.measures.setText("  ·  ".join(labels))
        geometry = QgsGeometry()
        geometry.fromWkb(bytes(wkb))
        box = geometry.boundingBox()
        scale = 116 / max(box.width(), box.height(), 0.001)
        image = QPixmap(136, 136)
        image.fill(QColor("#f4f7f8"))
        painter = QPainter(image)
        try:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.translate(68, 68)
            painter.scale(scale, -scale)
            painter.translate(-box.center().x(), -box.center().y())
            parts = geometry.asGeometryCollection() if geometry.isMultipart() or kind == 'Mixte' else [geometry]
            for part in sorted(parts, key=lambda g: g.type(), reverse=True):
                painter.setPen(QPen(QColor("#166a80"), 2/scale))
                painter.setBrush(QColor("#addbd4"))
                if part.type() == QgsWkbTypes.PointGeometry:
                    painter.setBrush(QColor("#e27932"))
                    for point in part.vertices():
                        painter.drawEllipse(point.toQPointF(), 4/scale, 4/scale)
                else:
                    part.draw(painter)
        finally:
            painter.end()
        self.image.setPixmap(image)
