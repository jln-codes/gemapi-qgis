"""Segmentation métrique et correction explicite du tracé d’une digue."""
from math import isfinite, isclose
from sqlite3 import Error as SqlError
from uuid import UUID, uuid4

from qgis.PyQt.QtCore import Qt, QSignalBlocker
from qgis.PyQt.QtGui import QColor, QCursor
from qgis.gui import QgsMapTool, QgsRubberBand, QgsVertexMarker
from qgis.PyQt.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QHBoxLayout,
                                QLabel, QPushButton, QStyledItemDelegate, QTableWidget, QTableWidgetItem,
                                QVBoxLayout)
from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsDataSourceUri, QgsGeometry, QgsProject, QgsWkbTypes

from .cartography import FAMILIES
from .project_context import layer_path
from .digitize import GeometryCapture, map_reference, restore_map_tool
from .native_edit import ensure_saved
from .linked_objects import checked_geometry
from .measure_display import format_length
from .session_data import business_table, connection_for_layer, installed_srid
from .spatialite import transaction
from .spatialite_operations import Conflit


_dialogs = set()


def parse_distance(text):
    value = float(''.join(text.split()).replace(',', '.'))
    if not isfinite(value):
        raise ValueError('Distance non finie.')
    return value


class DistanceDelegate(QStyledItemDelegate):
    """Montrer la borne exacte dans l'éditeur et conserver sa valeur au retour."""
    def __init__(self, dialog):
        super().__init__(dialog.table)
        self.dialog = dialog

    def setEditorData(self, editor, index):
        value = index.data(Qt.UserRole + 1)
        editor.setText(str(value).replace('.', ',') if value is not None else index.data(Qt.EditRole))
        editor.selectAll()

    def setModelData(self, editor, model, index):
        cell = self.dialog.table.item(index.row(), index.column())
        with QSignalBlocker(self.dialog.table):
            try:
                value = parse_distance(editor.text())
            except ValueError:
                cell.setText(editor.text())
            else:
                self.dialog.set_distance(cell, value)
        self.dialog.refresh_bounds()


def read_sectors(db, digue):
    record = db.execute("SELECT designation,date_modification,AsBinary(geom) FROM digues WHERE id=?",
                        (digue,)).fetchone()
    if record is None:
        raise ValueError("La digue a été supprimée.")
    sectors = tuple(db.execute("SELECT id,debut_m,fin_m,designation,version FROM v_bornes_troncons "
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
        previous = {uid: (start, label) for uid, start, _, label, _
                    in read_sectors(db, digue)[1]}
        changed = [uid for uid in previous if previous[uid] != current[uid]]
        for uid in sorted(changed, key=lambda uid: -previous[uid][0] if current[uid][0] > previous[uid][0]
                          else previous[uid][0]):
            db.execute("UPDATE troncons_virtuels SET debut_m=?,designation=? "
                       "WHERE id=?", (*current[uid], uid))
        db.executemany("INSERT INTO troncons_virtuels(id,digue_id,debut_m,designation) "
                       "VALUES(?,?,?,?)", [(uid, digue, *values) for uid, values in current.items()
                                                if uid not in previous])


class BoundaryTool(QgsMapTool):
    """Projeter exclusivement sur la digue de la fiche, dans son SCR métrique."""
    def __init__(self, dialog, row):
        canvas = dialog.iface.mapCanvas()
        super().__init__(canvas)
        self.dialog, self.row = dialog, row
        self.previous = canvas.mapTool()
        self.marker = QgsVertexMarker(canvas)
        self.marker.setIconType(QgsVertexMarker.ICON_CROSS)
        self.marker.setIconSize(14)
        self.marker.setPenWidth(3)
        self.marker.hide()
        self.setCursor(QCursor(Qt.CrossCursor))

    def locate(self, point):
        canvas = self.canvas()
        crs = self.dialog.crs
        shape = self.dialog.shape
        click = map_reference(canvas, point, crs.postgisSrid())
        distance = shape.lineLocatePoint(click)
        if distance >= 0:
            snapped = shape.interpolate(distance).asPoint()
            projected = QgsCoordinateTransform(crs, canvas.mapSettings().destinationCrs(),
                                               QgsProject.instance()).transform(snapped)
            if projected.distance(point) <= 12 * canvas.mapUnitsPerPixel():
                self.marker.setCenter(projected)
                self.marker.show()
                return distance
        self.marker.hide()
        return None

    def canvasMoveEvent(self, event):
        self.locate(event.mapPoint())

    def canvasReleaseEvent(self, event):
        if event.button() == Qt.RightButton:
            self.cancel()
        elif event.button() == Qt.LeftButton:
            distance = self.locate(event.mapPoint())
            if distance is not None:
                self.cancel()
                self.dialog.place_boundary(distance, self.row)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.cancel()
        else:
            super().keyPressEvent(event)

    def cancel(self, notify=True):
        if not notify:
            self.dialog.capture = None
        restore_map_tool(self.canvas(), self, self.previous)

    def deactivate(self):
        self.canvas().scene().removeItem(self.marker)
        if self.dialog.capture is self:
            self.dialog.capture = None
            self.dialog.refresh_bounds()
            self.dialog.show()
            self.dialog.raise_()
        super().deactivate()


class SectorDialog(QDialog):
    def __init__(self, iface, anchor, digue, *, edit_trace=False):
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
        self.edit_trace = edit_trace
        self.crs = QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db))
        title = "Modifier le tracé" if edit_trace else "Gestion des tronçons"
        self.setWindowTitle(title + " · " + record[0])
        self.wkb = record[2]
        layout = QVBoxLayout(self)
        self.length = QLabel()
        layout.addWidget(self.length)
        self.table = QTableWidget(0, 3)
        self.table.setItemDelegateForColumn(0, DistanceDelegate(self))
        self.table.setHorizontalHeaderLabels(("Début (m)", "Fin (m)", "Désignation"))
        self.table.horizontalHeader().setStretchLastSection(True)
        for uid, a, b, label, _ in sectors:
            self.add_row(uid, a, b, label)
        layout.addWidget(self.table)
        self.confirm = QCheckBox("J’ai revérifié les bornes sur le nouveau tracé orienté.")
        layout.addWidget(self.confirm)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        if not self.db.readonly:
            controls = QHBoxLayout()
            actions = (("Redessiner le tracé…", self.draw),) if edit_trace else (
                ("Ajouter une séparation", self.split),
                ("Déplacer la séparation", self.move_boundary),
                ("Retirer le tronçon", self.remove_sector))
            for label, slot in actions:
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
        self.limits = QgsRubberBand(iface.mapCanvas(), QgsWkbTypes.PointGeometry)
        self.limits.setIcon(QgsRubberBand.ICON_CROSS)
        self.limits.setIconSize(12)
        self.limits.setWidth(2)
        self.limits.setColor(color)
        self.table.currentCellChanged.connect(self.refresh_bounds)
        self.table.itemChanged.connect(self.refresh_bounds)
        self.update_trace()
        self.table.resizeColumnsToContents()
        self.resize(max(740, self.table.horizontalHeader().length() + 80), 385)
        self.finished.connect(self.closed)
        _dialogs.add(self)

    def add_row(self, uid, a=None, b=None, label=None, row=None):
        blocker = QSignalBlocker(self.table)
        if row is None:
            row = self.table.rowCount()
        self.table.insertRow(row)
        for i, value in enumerate((a, b, label)):
            cell = QTableWidgetItem("" if value is None else str(value))
            if i <= 1 and value is not None:
                self.set_distance(cell, value)
            if i == 1 or (i == 0 and row == 0):
                cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
            cell.setData(Qt.UserRole, uid)
            self.table.setItem(row, i, cell)

    @staticmethod
    def set_distance(cell, value):
        # La valeur binaire ne doit jamais être relue depuis son arrondi.
        cell.setData(Qt.UserRole + 1, value)
        cell.setText(format_length(value))
        cell.setToolTip(f"Valeur exacte : {value} m")

    def start_at(self, row):
        if row == self.table.rowCount():
            return self.shape.length()
        cell = self.table.item(row, 0)
        value = cell.data(Qt.UserRole + 1)
        if value is not None and cell.text() == format_length(value):
            return value
        return parse_distance(cell.text())

    def refresh_bounds(self, *_):
        blocker = QSignalBlocker(self.table)
        self.preview.reset(QgsWkbTypes.LineGeometry)
        self.limits.reset(QgsWkbTypes.PointGeometry)
        self.status.clear()
        points = []
        for row in range(self.table.rowCount()):
            try:
                a, b = self.start_at(row), self.start_at(row + 1)
            except ValueError:
                self.table.item(row, 1).setText("")
                self.status.setText("Saisissez des distances en mètres.")
                continue
            self.set_distance(self.table.item(row, 0), a)
            self.set_distance(self.table.item(row, 1), b)
            if not 0 <= a < b <= self.shape.length():
                self.status.setText("Les débuts doivent être croissants et rester sur le tracé.")
            else:
                points.append(self.shape.interpolate(a).asPoint())
                if row == self.table.currentRow():
                    segment = QgsGeometry(self.shape.constGet().curveSubstring(a, b))
                    self.preview.setToGeometry(segment, self.crs)
        if points:
            points.append(self.shape.interpolate(self.shape.length()).asPoint())
            self.limits.setToGeometry(QgsGeometry.fromMultiPointXY(points), self.crs)
        if self.edit_trace:
            self.preview.setToGeometry(self.shape, self.crs)

    def split(self):
        self.pick_boundary(None)

    def move_boundary(self):
        row = self.table.currentRow()
        if row <= 0:
            self.status.setText("Sélectionnez le tronçon dont le début doit être déplacé, après le premier.")
            return
        self.pick_boundary(row)

    def pick_boundary(self, row):
        self.refresh_bounds()
        if self.status.text() or self.capture or not self.shape.length() or self.edit_trace:
            return
        self.preview.setToGeometry(self.shape, self.crs)
        self.capture = BoundaryTool(self, row)
        self.hide()
        self.iface.mapCanvas().setMapTool(self.capture)

    def place_boundary(self, distance, row=None):
        starts = [self.start_at(i) for i in range(self.table.rowCount() + 1)]
        if (not 0 < distance < self.shape.length()
                or any(isclose(distance, d, abs_tol=1e-8, rel_tol=0) for d in [0, *starts])
                or (row is not None and not starts[row-1] < distance < starts[row+1])):
            self.status.setText("Séparation hors intervalle ou confondue avec une limite existante.")
            return
        if row is None:
            if not self.table.rowCount():
                self.add_row(str(uuid4()), 0.)
            row = next(i for i in range(1, self.table.rowCount()+1) if self.start_at(i) > distance)
            self.add_row(str(uuid4()), distance, row=row)
        else:
            with QSignalBlocker(self.table):
                self.set_distance(self.table.item(row, 0), distance)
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
                self.set_distance(cell, start)
                if not row:
                    cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
            self.table.removeRow(row)
        self.refresh_bounds()

    def update_trace(self):
        self.shape = QgsGeometry()
        if self.wkb:
            self.shape.fromWkb(self.wkb)
            self.length.setText(f"Longueur du tracé orienté : {format_length(self.shape.length())} m")
        else:
            self.length.setText("Digue sans tracé propre")
        self.refresh_bounds()
        self.confirm.setVisible(self.wkb != self.original[0][2] and bool(self.original[1]))

    def change_trace(self, wkb):
        self.wkb = wkb
        self.confirm.setChecked(False)
        self.update_trace()

    def draw(self):
        if not self.edit_trace or self.capture:
            return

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
            self.hide()
            self.capture.start()
        except (ValueError, SqlError, RuntimeError) as error:
            if self.capture:
                self.capture.cancel(notify=False)
                self.capture = None
            self.show()
            self.status.setText(str(error))

    def save(self):
        try:
            ensure_saved(self.anchor, self.source)
            if self.edit_trace and self.wkb == self.original[0][2]:
                raise ValueError("Dessinez d’abord le nouveau tracé.")
            if self.confirm.isVisible() and not self.confirm.isChecked():
                raise ValueError("Confirmez la revalidation du découpage.")
            sectors = []
            for row in range(self.table.rowCount()):
                a, b = self.start_at(row), self.start_at(row + 1)
                if not isfinite(a) or not isfinite(b):
                    raise ValueError("Bornes métriques finies attendues.")
                label = self.table.item(row, 2).text().strip() or None
                sectors.append((self.table.item(row, 0).data(Qt.UserRole), a, b, label))
            trace = self.wkb if self.edit_trace else self.original[0][2]
            save_sectors(self.db, self.digue, self.original, sectors, trace,
                         verified=self.edit_trace and self.confirm.isChecked())
        except (ValueError, SqlError, RuntimeError) as error:
            self.status.setText(str(error))
            return
        project = QgsProject.instance()
        for layer in project.mapLayers().values():
            if layer.providerType() == "spatialite":
                if business_table(QgsDataSourceUri(layer.source())) not in (
                        "digues", "troncons_virtuels", "troncons_virtuels_carte"):
                    continue
            elif layer.providerType() != "virtual":
                continue
            if layer_path(layer, project) == self.db.path:
                from .native_edit import reload_saved_layer
                reload_saved_layer(layer, update_extents=True)
        from .plugin import _active_plugin
        if _active_plugin is not None:
            _active_plugin._refresh_saved_forms(self.db.path)
            if self.edit_trace:
                _active_plugin._layouts_saved({"digues"}, self.db.path)
        self.accept()

    def closed(self, *_):
        self.iface.mapCanvas().scene().removeItem(self.preview)
        self.iface.mapCanvas().scene().removeItem(self.limits)
        if self.capture:
            self.capture.cancel(notify=False)
        self.db.close()
        _dialogs.discard(self)


def ouvrir(iface, layer_id, digue_id, *, edit_trace=False):
    try:
        from .project_context import current
        project = QgsProject.instance()
        if current(project).path is None:
            return None
        layer = project.mapLayer(layer_id)
        if layer is None:
            raise ValueError("La couche a été retirée.")
        if layer.providerType() == "virtual":
            relation = project.relationManager().relation("troncons_virtuels__digue_id")
            if (not relation.isValid() or relation.referencingLayer() != layer
                    or layer_path(layer, project) != layer_path(relation.referencedLayer(), project)):
                raise ValueError("La relation entre les tronçons et les digues est indisponible.")
            layer = relation.referencedLayer()
        ensure_saved(layer, layer.source())
        dlg = SectorDialog(iface, layer, str(UUID(digue_id)), edit_trace=edit_trace)
        dlg.show()
        return dlg
    except (ValueError, SqlError, RuntimeError) as error:
        iface.messageBar().pushWarning("Tronçons", str(error))


def close_dialogs():
    for dlg in tuple(_dialogs):
        dlg.reject()


def has_open_editor():
    return bool(_dialogs)
