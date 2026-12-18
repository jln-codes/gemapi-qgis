"""Édition atomique du tracé d'une digue et de ses intervalles métriques."""
from datetime import date
from math import isfinite, isclose
from sqlite3 import Error as SqlError
from uuid import UUID, uuid4

from qgis.PyQt.QtCore import Qt, QSignalBlocker
from qgis.PyQt.QtGui import QColor
from qgis.gui import QgsRubberBand
from qgis.PyQt.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QHBoxLayout,
                                QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                                QVBoxLayout)
from qgis.core import QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsGeometry, QgsProject, QgsWkbTypes

from .cartography import FAMILIES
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
    sectors = tuple(db.execute("SELECT id,debut_m,fin_m,designation,date_debut,date_fin,version FROM v_bornes_troncons "
                               "WHERE digue_id=? ORDER BY debut_m", (digue,)))
    return record, sectors


def save_sectors(db, digue, original, sectors, wkb, *, verified=False):
    new_trace = wkb != original[0][2]
    if new_trace and original[1] and not verified:
        raise ValueError("Confirmez la revalidation du découpage.")
    length, = db.execute("SELECT ST_Length(GeomFromWKB(?,?))", (wkb, installed_srid(db))).fetchone()
    current = {}
    for i, (uid, start, end, *values) in enumerate(sectors):
        expected = sectors[i+1][1] if i+1 < len(sectors) else length
        if uid in current or not length or not 0 <= start < end or (i == 0 and start != 0) or not isclose(
                end, expected, rel_tol=1e-12):
            raise ValueError("Les tronçons doivent se suivre de 0 m à la fin de la digue, sans lacune.")
        current[uid] = (start, *values)
    with transaction(db, verified_dike=digue if new_trace and verified else None):
        if read_sectors(db, digue) != original:
            raise Conflit("La digue ou le découpage a changé. Rouvrez l’éditeur.")
        if new_trace:
            geom = checked_geometry(db, wkb, installed_srid(db), table="digues")
            db.execute("UPDATE digues SET geom=? WHERE id=?", (geom, digue))
        db.executemany("DELETE FROM troncons_virtuels WHERE id=?",
                       [(row[0],) for row in original[1] if row[0] not in current])
        # La suppression SQL peut avoir déjà déplacé le voisin de droite.
        previous = {uid: (start, label, first, last) for uid, start, _, label, first, last, _
                    in read_sectors(db, digue)[1]}
        changed = [uid for uid in previous if previous[uid] != current[uid]]
        for uid in sorted(changed, key=lambda uid: -previous[uid][0] if current[uid][0] > previous[uid][0]
                          else previous[uid][0]):
            db.execute("UPDATE troncons_virtuels SET debut_m=?,designation=?,date_debut=?,date_fin=? "
                       "WHERE id=?", (*current[uid], uid))
        db.executemany("INSERT INTO troncons_virtuels(id,digue_id,debut_m,designation,date_debut,date_fin) "
                       "VALUES(?,?,?,?,?,?)", [(uid, digue, *values) for uid, values in current.items()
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
                                ("Ajouter une séparation", self.split),
                                ("Retirer le tronçon virtuel", self.remove_sector)):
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
        self.preview = QgsRubberBand(iface.mapCanvas(), QgsWkbTypes.LineGeometry)
        color = QColor(FAMILIES["troncons_virtuels"][2])
        color.setAlpha(190)
        self.preview.setColor(color)
        self.preview.setWidth(6)
        self.table.currentCellChanged.connect(self.refresh_bounds)
        self.table.itemChanged.connect(self.refresh_bounds)
        self.update_trace()
        self.table.resizeColumnsToContents()
        self.resize(max(740, self.table.horizontalHeader().length() + 80), 385)
        self.finished.connect(self.closed)
        _dialogs.add(self)

    def add_row(self, uid, a=None, b=None, label=None, start=None, end=None, row=None):
        blocker = QSignalBlocker(self.table)
        if row is None:
            row = self.table.rowCount()
        self.table.insertRow(row)
        for i, value in enumerate((a, b, label, start, end)):
            cell = QTableWidgetItem("" if value is None else str(value))
            if i == 1 or (i == 0 and row == 0):
                cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
            if i >= 3:
                cell.setToolTip("Date facultative au format AAAA-MM-JJ")
            cell.setData(Qt.UserRole, uid)
            self.table.setItem(row, i, cell)

    def start_at(self, row):
        if row == self.table.rowCount():
            return self.shape.length()
        return float(self.table.item(row, 0).text().strip().replace(",", "."))

    def refresh_bounds(self, *_):
        blocker = QSignalBlocker(self.table)
        self.preview.reset(QgsWkbTypes.LineGeometry)
        self.status.clear()
        for row in range(self.table.rowCount()):
            try:
                a, b = self.start_at(row), self.start_at(row + 1)
            except ValueError:
                self.table.item(row, 1).setText("")
                self.status.setText("Saisissez des distances en mètres.")
                continue
            self.table.item(row, 1).setText(str(b))
            if not 0 <= a < b <= self.shape.length():
                self.status.setText("Les débuts doivent être croissants et rester sur le tracé.")
            elif row == self.table.currentRow():
                segment = QgsGeometry(self.shape.constGet().curveSubstring(a, b))
                crs = QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db))
                self.preview.setToGeometry(segment, crs)

    def split(self):
        row = max(0, self.table.currentRow())
        if self.table.rowCount():
            try:
                a, b = self.start_at(row), self.start_at(row + 1)
            except ValueError:
                return
            if not 0 <= a < b <= self.shape.length():
                return
            row += 1
            start = a + (b - a) / 2
        else:
            start = 0
        self.add_row(str(uuid4()), start, row=row)
        self.table.setCurrentCell(row, 0)
        self.refresh_bounds()

    def remove_sector(self):
        row = self.table.currentRow()
        if row < 0:
            return
        with QSignalBlocker(self.table):
            if row + 1 < self.table.rowCount():
                try:
                    start = (self.start_at(row) + self.start_at(row + 1)) / 2 if row else 0
                except ValueError:
                    return
                cell = self.table.item(row + 1, 0)
                cell.setText(str(start))
                if not row:
                    cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
            self.table.removeRow(row)
        self.refresh_bounds()

    def update_trace(self):
        self.shape = QgsGeometry()
        if self.wkb:
            self.shape.fromWkb(self.wkb)
            self.length.setText(f"Longueur du tracé orienté : {self.shape.length():.3f} m")
        else:
            self.length.setText("Digue sans tracé propre")
        self.refresh_bounds()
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
            save_sectors(self.db, self.digue, self.original, sectors, self.wkb, verified=self.confirm.isChecked())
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
        self.iface.mapCanvas().scene().removeItem(self.preview)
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
