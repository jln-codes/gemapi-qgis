"""Édition atomique du tracé d'une digue et de ses intervalles métriques."""
from datetime import date
from math import isfinite
from sqlite3 import Error as SqlError
from uuid import UUID, uuid4

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QHBoxLayout,
                                QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                                QVBoxLayout)
from qgis.core import QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsGeometry, QgsProject

from .digitize import GeometryCapture
from .native_edit import ensure_saved
from .linked_objects import checked_geometry
from .session_data import business_table, connection_for_layer, installed_srid, source_path
from .spatialite import transaction
from .spatialite_operations import Conflit


_dialogs = set()


def read_sectors(db, digue):
    record = db.execute("SELECT designation,date_modification,AsBinary(geom) FROM digues WHERE id=?",
                        (digue,)).fetchone()
    if record is None:
        raise ValueError("La digue a été supprimée.")
    sectors = tuple(db.execute("SELECT id,debut_m,fin_m,designation,date_debut,date_fin,version FROM troncons_virtuels "
                               "WHERE digue_id=? ORDER BY debut_m", (digue,)))
    return record, sectors


def save_sectors(db, digue, original, sectors, wkb):
    new_trace = wkb != original[0][2]
    sectors = sorted(sectors, key=lambda row: row[1])
    if len({uid for uid, *_ in sectors}) != len(sectors):
        raise ValueError("Les identifiants de tronçon virtuel doivent être distincts.")
    with transaction(db):
        if read_sectors(db, digue) != original:
            raise Conflit("La digue ou le découpage a changé. Rouvrez l’éditeur.")
        previous = {row[0]: row[1:-1] for row in original[1]}
        current = {row[0]: row[1:] for row in sectors}
        if new_trace:
            # La revalidation d’un nouveau tracé exige le retrait préalable du découpage.
            db.execute("DELETE FROM troncons_virtuels WHERE digue_id=?", (digue,))
            geom = checked_geometry(db, wkb, installed_srid(db), table="digues")
            db.execute("UPDATE digues SET geom=? WHERE id=?", (geom, digue))
            previous.clear()
        else:
            db.executemany("DELETE FROM troncons_virtuels WHERE id=?",
                           [(uid,) for uid in previous.keys() - current.keys()])
        # Conserver la création et la révision des intervalles maintenus. Les
        # déplacements vers la droite passent d'abord, en partant de la fin.
        changed = [uid for uid in previous.keys() & current.keys() if previous[uid] != current[uid]]
        for uid in sorted(changed, key=lambda uid: -previous[uid][0] if current[uid][0] > previous[uid][0]
                          else previous[uid][0]):
            db.execute("UPDATE troncons_virtuels SET debut_m=?,fin_m=?,designation=?,date_debut=?,date_fin=? "
                       "WHERE id=?", (*current[uid], uid))
        db.executemany("INSERT INTO troncons_virtuels(id,digue_id,debut_m,fin_m,designation,date_debut,date_fin) "
                       "VALUES(?,?,?,?,?,?,?)", [(uid, digue, *values) for uid, values in current.items()
                                                  if uid not in previous])


class SectorDialog(QDialog):
    def __init__(self, iface, anchor, digue):
        super().__init__(iface.mainWindow())
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.iface, self.anchor, self.source, self.digue = iface, anchor, anchor.source(), digue
        self.db = connection_for_layer(anchor, ("digues", "troncons_virtuels",
                                                "troncons_virtuels_carte"))
        self.capture = None
        try:
            self.original = read_sectors(self.db, digue)
        except Exception:
            self.db.close()
            raise
        record, sectors = self.original
        self.setWindowTitle("Tracé et tronçons virtuels · " + record[0])
        self.wkb = record[2]
        layout = QVBoxLayout(self)
        self.length = QLabel()
        layout.addWidget(self.length)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(("Début (m)", "Fin (m)", "Désignation",
                                              "Début du suivi", "Fin du suivi"))
        self.table.horizontalHeader().setStretchLastSection(True)
        for uid, a, b, label, start, end, _ in sectors:
            self.add_row(uid, a, b, label, start, end)
        layout.addWidget(self.table)
        self.confirm = QCheckBox("J’ai revérifié les bornes sur le nouveau tracé orienté.")
        layout.addWidget(self.confirm)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        if not self.db.readonly:
            controls = QHBoxLayout()
            for label, slot in (("Dessiner le tracé", self.draw),
                                ("Ajouter un tronçon virtuel", lambda: self.add_row(str(uuid4()))),
                                ("Retirer le tronçon virtuel", lambda: self.table.removeRow(self.table.currentRow()))):
                button = QPushButton(label)
                button.clicked.connect(slot)
                controls.addWidget(button)
            layout.addLayout(controls)
            buttons.addButton(QDialogButtonBox.Save)
            buttons.accepted.connect(self.save)
        else:
            self.table.setEditTriggers(self.table.NoEditTriggers)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.update_trace()
        self.finished.connect(self.closed)
        _dialogs.add(self)

    def add_row(self, uid, a=None, b=None, label=None, start=None, end=None):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for i, value in enumerate((a, b, label, start, end)):
            cell = QTableWidgetItem("" if value is None else str(value))
            if i >= 3:
                cell.setToolTip("Date facultative au format AAAA-MM-JJ")
            cell.setData(Qt.UserRole, uid)
            self.table.setItem(row, i, cell)

    def update_trace(self):
        if self.wkb:
            shape = QgsGeometry()
            shape.fromWkb(self.wkb)
            self.length.setText(f"Longueur du tracé orienté : {shape.length():.3f} m")
        else:
            self.length.setText("Digue sans tracé propre")
        self.confirm.setVisible(self.wkb != self.original[0][2] and bool(self.original[1]))

    def change_trace(self, wkb):
        self.wkb = wkb
        self.confirm.setChecked(False)
        self.update_trace()

    def draw(self):
        def finished(geom, message):
            self.capture = None
            if geom is not None:
                self.change_trace(bytes(geom.asWkb()))
            self.status.setText(message)
            self.show()
        try:
            ensure_saved(self.anchor, self.source)
            crs = QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db))
            self.capture = GeometryCapture(self.iface.mapCanvas(), "line", finished, crs)
            self.capture.start()
            self.hide()
        except (ValueError, SqlError, RuntimeError) as error:
            if self.capture:
                self.capture.cancel(notify=False)
                self.capture = None
            self.status.setText(str(error))

    def save(self):
        try:
            ensure_saved(self.anchor, self.source)
            if self.confirm.isVisible() and not self.confirm.isChecked():
                raise ValueError("Confirmez la revalidation du découpage.")
            sectors = []
            for row in range(self.table.rowCount()):
                a, b = [float(self.table.item(row, i).text().strip().replace(",", ".")) for i in (0, 1)]
                if not isfinite(a) or not isfinite(b):
                    raise ValueError("Bornes métriques finies attendues.")
                label, start, end = [self.table.item(row, i).text().strip() or None for i in (2, 3, 4)]
                try:
                    for value in (start, end):
                        if value and date.fromisoformat(value).isoformat() != value:
                            raise ValueError
                except ValueError:
                    raise ValueError("Dates du suivi attendues au format AAAA-MM-JJ.") from None
                if start and end and end < start:
                    raise ValueError("La fin du suivi précède son début.")
                sectors.append((self.table.item(row, 0).data(Qt.UserRole), a, b, label, start, end))
            save_sectors(self.db, self.digue, self.original, sectors, self.wkb)
        except (ValueError, SqlError, RuntimeError) as error:
            self.status.setText(str(error))
            return
        for layer in QgsProject.instance().mapLayers().values():
            if layer.providerType() != "spatialite":
                continue
            uri = QgsDataSourceUri(layer.source())
            if business_table(uri) in ("digues", "troncons_virtuels", "troncons_virtuels_carte") and source_path(uri) == self.db.path:
                layer.reload()
                layer.updateExtents(True)
                layer.triggerRepaint()
        from .plugin import _active_plugin
        if _active_plugin is not None:
            _active_plugin._refresh_saved_forms(self.db.path)
        self.accept()

    def closed(self, *_):
        if self.capture:
            self.capture.cancel(notify=False)
        self.db.close()
        _dialogs.discard(self)


def ouvrir(iface, layer_id, digue_id):
    try:
        from .project_context import current
        project = QgsProject.instance()
        if current(project).path is None:
            return None
        layer = project.mapLayer(layer_id)
        if layer is None:
            raise ValueError("La couche a été retirée.")
        ensure_saved(layer, layer.source())
        dlg = SectorDialog(iface, layer, str(UUID(digue_id)))
        dlg.show()
        return dlg
    except (ValueError, SqlError, RuntimeError) as error:
        iface.messageBar().pushWarning("Tronçons virtuels", str(error))


def close_dialogs():
    for dlg in tuple(_dialogs):
        dlg.reject()
