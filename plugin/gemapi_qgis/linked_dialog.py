"""Fiche métier des objets liés, ouverte depuis le menu ou une entité QGIS."""
from math import isfinite
from sqlite3 import Error as SqlError
from uuid import UUID

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout, QScrollArea, QWidget,
)
from qgis.core import QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsGeometry, QgsWkbTypes
from qgis.gui import QgsMapLayerAction

from .digitize import GeometryCapture, KINDS, append_geometry_part, geometry_part_count
from .linked_objects import (ALLOWED_KINDS, CLASSIFICATION, EXTRA_FIELDS, REFERENCE_FIELDS,
                             REQUIRED_GEOMETRY, SUPPORTS, delete_linked, linked_record, save_linked)
from .record import TARGETS
from .watercourse_labels import section_label_sql
from .session_data import installed_srid, source_path

FAMILIES = {
    "parties_physiques": "Partie physique", "structures_constitutives": "Structure constitutive",
    "ouvrages_hydrauliques": "Ouvrage hydraulique", "ouvrages_particuliers": "Ouvrage particulier",
    "equipements_mesure": "Équipement de mesure", "cheminements": "Cheminement", "vegetation": "Végétation",
}
NUMERIC_FIELDS = {
    "dimension_horizontale": "Dimension horizontale", "dimension_verticale": "Dimension verticale",
    "longueur": "Longueur", "largeur_max": "Largeur maximale", "hauteur": "Hauteur",
    "annee_construction": "Année de construction",
}


def layer_family(layer):
    if layer is not None and layer.isValid() and layer.providerType() == "spatialite":
        table = QgsDataSourceUri(layer.source()).table()
        return table if table in FAMILIES else None
    return None


def check_linked_write(session, db):
    if session.connection() is not db:
        raise ValueError("La base ou l’auteur a changé. Rouvrez la fiche.")
    if db.readonly:
        raise ValueError("Base en lecture seule.")
    for layer in session.project.mapLayers().values():
        if layer.providerType() == "spatialite" and layer.isEditable():
            if source_path(QgsDataSourceUri(layer.source()), session.project) == db.path:
                raise ValueError("Terminez ou annulez l’édition native en cours dans cette base.")


class LinkedFeatureAction(QgsMapLayerAction):
    def canRunUsingLayer(self, layer, context=None):
        return layer_family(layer) is not None


class LinkedDialog(QDialog):
    saved = pyqtSignal(str)

    def __init__(self, iface, session, table, uid=None):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.session = session
        self.db = session.connection()
        self.srid = installed_srid(self.db)
        self.uid = str(UUID(str(uid))) if uid is not None else None
        self.revision = None
        self.capture = None
        self.geometry = None
        self.geometry_changed = False
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle("Fiche d’objet lié" if uid else "Créer un objet lié")
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        body = QWidget()
        form = QFormLayout(body)
        scroll.setWidget(body)
        layout.addWidget(scroll)
        self.family = QComboBox()
        for key, label in FAMILIES.items():
            self.family.addItem(label, key)
        self.family.setCurrentIndex(self.family.findData(table))
        self.family.setEnabled(uid is None)
        form.addRow("Famille", self.family)
        self.name = QLineEdit()
        form.addRow("Désignation", self.name)
        self.classification = QComboBox()
        form.addRow("Type", self.classification)
        self.parent_kind = QComboBox()
        form.addRow("Famille du parent", self.parent_kind)
        self.parent_object = QComboBox()
        form.addRow("Parent", self.parent_object)
        self.start, self.end = QLineEdit(), QLineEdit()
        dates = QHBoxLayout()
        for widget in (self.start, self.end):
            widget.setPlaceholderText("AAAA-MM-JJ")
        dates.addWidget(self.start)
        dates.addWidget(QLabel("au"))
        dates.addWidget(self.end)
        form.addRow("Dates", dates)
        self.comment = QPlainTextEdit()
        self.comment.setMaximumHeight(65)
        form.addRow("Commentaire", self.comment)
        self.extra_box = QWidget()
        self.extra_layout = QFormLayout(self.extra_box)
        self.extra_layout.setContentsMargins(0, 0, 0, 0)
        self.extra_widgets = {}
        form.addRow(self.extra_box)
        self.valid = QCheckBox("Objet validé")
        form.addRow("", self.valid)
        self.geometry_label = QLabel()
        form.addRow("Géométrie", self.geometry_label)
        controls = QHBoxLayout()
        self.kind = QComboBox()
        for key, label in KINDS.items():
            self.kind.addItem(label, key)
        self.draw = QPushButton("Dessiner")
        self.append = QPushButton("Ajouter une partie")
        controls.addWidget(self.kind)
        controls.addWidget(self.draw)
        controls.addWidget(self.append)
        self.clear = QPushButton("Retirer")
        controls.addWidget(self.clear)
        form.addRow("", controls)
        self.details = QLabel()
        self.details.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.details.setVisible(bool(uid))
        layout.addWidget(self.details)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.PlainText)
        layout.addWidget(self.status)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        self.remove = None
        if not self.db.readonly:
            self.buttons.addButton(QDialogButtonBox.Save).setText("Enregistrer")
            if uid is not None:
                self.remove = self.buttons.addButton("Supprimer…", QDialogButtonBox.DestructiveRole)
                self.remove.clicked.connect(self.delete)
        layout.addWidget(self.buttons)
        self.buttons.rejected.connect(self.reject)
        self.buttons.accepted.connect(self.save)
        self.family.currentIndexChanged.connect(self.load_types)
        self.parent_kind.currentIndexChanged.connect(self.load_parents)
        self.draw.clicked.connect(lambda: self.start_capture(False))
        self.append.clicked.connect(lambda: self.start_capture(True))
        self.clear.clicked.connect(self.remove_geometry)
        self.load_types()
        if uid:
            self.load_record()
        self.update_geometry()
        if uid:
            self.parent_kind.setEnabled(False)
            self.parent_object.setEnabled(False)
            if self.parent_kind.currentData() and not self.db.readonly:
                transfer = QPushButton("Transférer vers un autre patrimoine…")
                transfer.clicked.connect(self.open_transfer)
                form.addRow(transfer)
        if self.db.readonly:
            for widget in (self.name, self.classification, self.parent_kind, self.parent_object, self.start,
                           self.end, self.comment, self.valid, self.kind, self.draw, self.append, self.clear, self.extra_box):
                widget.setEnabled(False)
            self.buttons.button(QDialogButtonBox.Cancel).setText("Fermer")
            self.status.setText("Consultation · base en lecture seule")
        self.finished.connect(self.stop_capture)
        self.resize(530, min(740, iface.mainWindow().screen().availableGeometry().height() - 70))

    @property
    def table(self):
        return self.family.currentData()

    def load_types(self):
        if not self.check_session():
            return
        previous = self.kind.currentData()
        self.kind.clear()
        for key in ALLOWED_KINDS.get(self.table, KINDS):
            self.kind.addItem(KINDS[key], key)
        self.kind.setCurrentIndex(max(0, self.kind.findData(previous)))
        self.parent_kind.blockSignals(True)
        self.parent_kind.clear()
        for key in SUPPORTS[self.table]:
            self.parent_kind.addItem(TARGETS[key].label, key)
        self.parent_kind.blockSignals(False)
        self.load_parents()
        while self.extra_layout.rowCount():
            self.extra_layout.removeRow(0)
        self.extra_widgets.clear()
        for field in EXTRA_FIELDS.get(self.table, ()):
            if field in REFERENCE_FIELDS:
                label, table = REFERENCE_FIELDS[field]
                widget = QComboBox()
                if field not in ("position_id", "cote_id"):
                    widget.addItem("Non renseigné", None)
                for key, name in self.db.execute(f"SELECT id,libelle FROM {table} ORDER BY libelle,id"):
                    widget.addItem(name or key, key)
                    if field in ("position_id", "cote_id") and key.endswith(":99"):
                        widget.setCurrentIndex(widget.count() - 1)
            else:
                label = NUMERIC_FIELDS[field]
                widget = QLineEdit()
            self.extra_layout.addRow(label, widget)
            self.extra_widgets[field] = widget
        self.extra_box.setVisible(bool(self.extra_widgets))

        self.valid.setTristate(self.table in ("equipements_mesure", "ouvrages_hydrauliques"))
        self.clear.setVisible(self.table not in REQUIRED_GEOMETRY)
        _, lookup = CLASSIFICATION[self.table]
        self.classification.clear()
        self.classification.addItem("Choisir un type…", None)
        for key, label in self.db.execute(f"SELECT id,libelle FROM {lookup} ORDER BY libelle,id"):
            self.classification.addItem(label, key)

    def load_parents(self):
        if not self.check_session():
            return
        kind = self.parent_kind.currentData()
        self.parent_object.clear()
        self.parent_object.setEnabled(bool(kind) and not self.db.readonly)
        if not kind:
            return
        if kind == "ah_sections":
            query = (f"SELECT s.id,{section_label_sql('s','r','a')} FROM ah_sections s "
                     "JOIN ah a ON a.id=s.ah_id LEFT JOIN cours_eau r ON r.id=a.cours_eau_id ORDER BY 2,1")
        else:
            query = f"SELECT id,coalesce(designation,id) FROM {kind} ORDER BY 2,1"
        rows = self.db.execute(query).fetchall()
        self.parent_object.addItem("Choisir un parent…" if rows else "Aucun parent de cette famille", None)
        for uid, label in rows:
            self.parent_object.addItem(label, uid)
            self.parent_object.setItemData(self.parent_object.count()-1, uid, Qt.ToolTipRole)

    def load_record(self):
        row = linked_record(self.db, self.table, self.uid)
        self.revision = row["revision"]
        self.name.setText(row["designation"])
        field, _ = CLASSIFICATION[self.table]
        self.classification.setCurrentIndex(self.classification.findData(row[field]))
        kind = next((k for k in SUPPORTS[self.table] if row[TARGETS[k].fk]), None)
        self.parent_kind.setCurrentIndex(self.parent_kind.findData(kind))
        if kind:
            self.parent_object.setCurrentIndex(self.parent_object.findData(row[TARGETS[kind].fk]))
        for field, widget in self.extra_widgets.items():
            value = row[field]
            if isinstance(widget, QComboBox):
                widget.setCurrentIndex(widget.findData(value))
            else:
                widget.setText(str(value) if value is not None else "")
        self.comment.setPlainText(row["commentaire"] or "")
        self.start.setText(row["date_debut"] or "")
        self.end.setText(row["date_fin"] or "")
        self.valid.setCheckState(Qt.PartiallyChecked if row["valid"] is None else
                                 Qt.Checked if row["valid"] else Qt.Unchecked)
        if row["wkb"] is not None:
            self.geometry = QgsGeometry()
            self.geometry.fromWkb(row["wkb"])
            self.kind.setCurrentIndex(self.kind.findData(("point", "line", "polygon")[self.geometry.type()]))
        self.set_trace(row)

    def set_trace(self, row):
        self.details.setTextFormat(Qt.PlainText)
        revision = f"Révision {row['version']} · " if "version" in row else ""
        self.details.setText(f"UUID  {self.uid}\n{revision}{row['modifie_par'] or ''} · {row['date_modification'] or ''}")

    def remove_geometry(self, checked=False):
        self.geometry, self.geometry_changed = None, True
        self.update_geometry()

    def update_geometry(self):
        self.clear.setEnabled(self.geometry is not None)
        has_geom = self.geometry is not None
        self.append.setEnabled(has_geom and self.geometry.type() in (0, 1, 2))
        self.draw.setText("Redessiner" if has_geom else "Dessiner")
        if has_geom:
            parts = geometry_part_count(self.geometry)
            self.geometry_label.setText(f"{QgsWkbTypes.displayString(self.geometry.wkbType())} · "
                                        f"{parts} partie{'s' if parts > 1 else ''}")
        else:
            self.geometry_label.setText("À dessiner" if self.table in REQUIRED_GEOMETRY else "Aucune")

    def start_capture(self, append):
        if not self.check_session():
            return
        kind = self.kind.currentData()
        if append:
            kind = ("point", "line", "polygon")[self.geometry.type()]
        def completed(geom, message):
            self.capture = None
            if geom is not None:
                try:
                    self.geometry = append_geometry_part(self.geometry, geom) if append else geom
                    self.geometry_changed = True
                    self.kind.setCurrentIndex(self.kind.findData(("point", "line", "polygon")[self.geometry.type()]))
                except ValueError as error:
                    message = str(error)
            self.update_geometry()
            self.status.setText(message)
            self.show()
            self.raise_()
        try:
            self.capture = GeometryCapture(self.iface.mapCanvas(), kind, completed,
                                          QgsCoordinateReferenceSystem.fromEpsgId(self.srid))
            self.hide()
            self.iface.messageBar().pushInfo("Objet lié", "Cliquer pour dessiner. Clic droit pour terminer "
                                             "une ligne ou un polygone. Échap pour annuler.")
            self.capture.start()
        except (RuntimeError, ValueError) as error:
            self.stop_capture()
            self.status.setText(str(error))
            self.show()

    def stop_capture(self, *_):
        if self.capture:
            self.capture.cancel(notify=False)
            self.capture = None

    def check_session(self):
        try:
            if self.session.connection() is self.db:
                return True
        except (SqlError, ValueError, OSError):
            pass
        self.status.setText("La base ou l’auteur a changé. Rouvrez la fiche.")
        return False

    def check_write(self):
        check_linked_write(self.session, self.db)

    def open_transfer(self):
        from .plugin import _active_plugin
        from qgis.core import QgsVectorLayer
        if linked_record(self.db, self.table, self.uid)['revision'] != self.revision:
            self.status.setText("Cet objet a changé. Rouvrez sa fiche avant le transfert.")
            return
        anchor = next((layer for layer in self.session.project.mapLayers().values()
                       if isinstance(layer, QgsVectorLayer) and layer_family(layer) == self.table
                       and source_path(QgsDataSourceUri(layer.source()), self.session.project) == self.db.path), None)
        if anchor is None:
            self.status.setText("Ouvrez une couche de cet objet pour démarrer le transfert.")
            return
        dialog = _active_plugin.open_reparent(anchor, self.table, self.uid)
        if dialog is not None:
            dialog.saved.connect(self.load_after_transfer)

    def load_after_transfer(self, _):
        record = linked_record(self.db, self.table, self.uid)
        self.revision = record['revision']
        kind = next(k for k in SUPPORTS[self.table] if record[TARGETS[k].fk])
        self.parent_kind.setCurrentIndex(self.parent_kind.findData(kind))
        self.parent_object.setCurrentIndex(self.parent_object.findData(record[TARGETS[kind].fk]))
        self.parent_object.setEnabled(False)
        self.set_trace(record)

    def save(self):
        try:
            self.check_write()
            wkb = bytes(self.geometry.asWkb()) if self.geometry_changed and self.geometry else None
            fields = {}
            for field, widget in self.extra_widgets.items():
                if isinstance(widget, QComboBox):
                    fields[field] = widget.currentData()
                else:
                    value = widget.text().strip().replace(",", ".")
                    parse = int if field == "annee_construction" else float
                    fields[field] = parse(value) if value else None
                    if value and not isfinite(fields[field]):
                        raise ValueError(f"{NUMERIC_FIELDS[field]} doit être un nombre fini.")
            validation = self.valid.checkState()
            self.uid = save_linked(self.db, self.table, self.uid, self.revision, designation=self.name.text(),
                                   type_id=self.classification.currentData(), commentaire=self.comment.toPlainText() or None,
                                   date_debut=self.start.text().strip() or None, date_fin=self.end.text().strip() or None,
                                   valid=None if validation == Qt.PartiallyChecked else int(self.valid.isChecked()),
                                   parent=self.parent_kind.currentData(),
                                   parent_id=self.parent_object.currentData(), geometry_wkb=wkb, srid=self.srid,
                                   fields=fields, clear_geometry=self.geometry_changed and self.geometry is None)
        except (SqlError, ValueError, OSError) as error:
            self.status.setText(str(error))
            return
        self.saved.emit(self.table)
        self.accept()

    def delete(self):
        if self.uid is None or self.db.readonly:
            return
        if QMessageBox.question(self, "Supprimer l’objet", f"Supprimer « {self.name.text()} » ?",
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            self.check_write()
            delete_linked(self.db, self.table, self.uid, self.revision)
        except (SqlError, ValueError, OSError) as error:
            self.status.setText(str(error))
            return
        self.saved.emit(self.table)
        self.accept()
