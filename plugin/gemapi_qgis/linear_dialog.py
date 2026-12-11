"""Création et modification des tracés propres des digues et sections AH."""
from uuid import UUID, uuid4
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QMessageBox, QPushButton
from qgis.core import Qgis, QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsGeometry, QgsProject
from .digitize import GeometryCapture
from .session_data import connection_for_layer, installed_srid, source_path, _connection_info
from .spatialite import transaction
from .spatialite_operations import Conflit, insert

_dialogs = set()


def ensure_saved(anchor, source=None):
    project = QgsProject.instance()
    if project.mapLayer(anchor.id()) is not anchor or (source and anchor.source() != source):
        raise ValueError("La couche ou sa source a changé. Rouvrez la fiche.")
    path = source_path(QgsDataSourceUri(anchor.source()))
    if path != _connection_info(project):
        raise ValueError("La base active a changé. Rouvrez la fiche.")
    if any(layer.providerType() == 'spatialite' and layer.isEditable() and
           source_path(QgsDataSourceUri(layer.source())) == path for layer in project.mapLayers().values()):
        raise ValueError("Terminez ou annulez les éditions QGIS avant cette opération.")


def refresh(anchor):
    path = source_path(QgsDataSourceUri(anchor.source()))
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite' and source_path(QgsDataSourceUri(layer.source())) == path:
            layer.reload()
            layer.triggerRepaint()


class LinearDialog(QDialog):
    def __init__(self, iface, anchor, table, uid=None, parent=None):
        super().__init__(iface.mainWindow())
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.iface, self.anchor, self.source, self.table = iface, anchor, anchor.source(), table
        self.uid = str(UUID(uid)) if uid else None
        self.db = connection_for_layer(anchor, ("digues", "ah", "ah_sections"))
        self.srid = installed_srid(self.db)
        self.geom_column = 'geom' if table == 'digues' else 'geom_reference'
        self.revision_column = 'date_modification' if table == 'digues' else 'version'
        self.parent_column = 'systeme_endiguement_id' if table == 'digues' else 'ah_id'
        self.geometry, self.capture, self.revision = None, None, None
        self.geometry_changed = False
        self.setWindowTitle(('Modifier' if uid else 'Créer') + (' une digue' if table == 'digues' else ' une section AH'))
        form = QFormLayout(self)
        self.name, self.external, self.comment = QLineEdit(), QLineEdit(), QLineEdit()
        form.addRow('Désignation', self.name)
        if table == 'digues':
            form.addRow('Identifiant externe', self.external)
        self.parent = QComboBox()
        self.parent.addItem('Choisir un parent…', None)
        lookup, label = ('systemes', 'designation') if table == 'digues' else ('ah', 'designation')
        for key, name in self.db.execute(f'SELECT id,{label} FROM {lookup} ORDER BY {label},id'):
            self.parent.addItem(name, key)
        form.addRow('Système' if table == 'digues' else 'AH', self.parent)
        self.course = QComboBox()
        self.course.addItem('Non renseigné', None)
        if table == 'digues':
            for key, name in self.db.execute('SELECT id,designation FROM cours_eau ORDER BY designation,id'):
                self.course.addItem(name, key)
            form.addRow('Cours d’eau principal (descriptif)', self.course)
        form.addRow('Commentaire', self.comment)
        self.draw = QPushButton('Dessiner le tracé')
        self.draw.clicked.connect(self.draw_geometry)
        form.addRow(self.draw)
        self.status = QLabel('Une ligne propre, valide et non vide est obligatoire.')
        self.status.setWordWrap(True)
        form.addRow(self.status)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.save)
        self.buttons.rejected.connect(self.reject)
        form.addRow(self.buttons)
        if uid:
            columns = [self.parent_column, 'commentaire', self.revision_column, f'AsBinary({self.geom_column})','designation']
            if table == 'digues':
                columns += ['identifiant_externe', 'cours_eau_id']
            row = self.db.execute(f"SELECT {','.join(columns)} FROM {table} WHERE id=?", (self.uid,)).fetchone()
            if row is None:
                self.db.close()
                raise ValueError('Objet supprimé. Actualisez le projet.')
            parent, comment, self.revision, wkb = row[:4]
            self.comment.setText(comment or '')
            self.geometry = QgsGeometry()
            self.geometry.fromWkb(wkb)
            self.name.setText(row[4] or '')
            if table == 'digues':
                self.external.setText(row[5] or '')
                self.course.setCurrentIndex(max(0, self.course.findData(row[6])))
            self.status.setText(f'Tracé conservé : {self.geometry.length():.2f} m')
        if parent:
            self.parent.setCurrentIndex(self.parent.findData(parent))
        if self.db.readonly:
            for widget in (self.name, self.external, self.comment, self.parent, self.course, self.draw):
                widget.setEnabled(False)
            self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
        self.finished.connect(self.closed)
        _dialogs.add(self)

    def draw_geometry(self):
        ensure_saved(self.anchor, self.source)
        self.hide()
        def finished(geometry, message):
            self.capture = None
            if geometry is not None:
                self.geometry, self.geometry_changed = geometry, True
                self.status.setText(f'Tracé dessiné : {geometry.length():.2f} m')
            elif message:
                self.status.setText(message)
            self.show()
        self.capture = GeometryCapture(self.iface.mapCanvas(), 'line', finished, QgsCoordinateReferenceSystem.fromEpsgId(self.srid))
        self.capture.start()

    def save(self):
        try:
            ensure_saved(self.anchor, self.source)
            if self.geometry is None or self.geometry.isEmpty() or not self.geometry.isGeosValid() or self.geometry.length() <= 0:
                raise ValueError('Dessinez une ligne valide de longueur positive.')
            if not self.parent.currentData():
                raise ValueError('Choisissez le parent.')
            values = {'designation': self.name.text().strip() or None, self.parent_column: self.parent.currentData(), 'commentaire': self.comment.text() or None}
            if self.table == 'digues':
                if not self.name.text().strip():
                    raise ValueError('Renseignez la désignation.')
                values.update(identifiant_externe=self.external.text() or None,
                              cours_eau_id=self.course.currentData())
            with transaction(self.db):
                if self.uid is None or self.geometry_changed:
                    values[self.geom_column] = self.db.execute('SELECT GeomFromWKB(?,?)',
                        (bytes(self.geometry.asWkb()), self.srid)).fetchone()[0]
                if self.uid is None:
                    if self.table == 'ah_sections':
                        values['valide_par'], values['date_validation'] = self.db.execute('SELECT auteur,instant FROM _ecriture').fetchone()
                    insert(self.db, self.table, dict(id=str(uuid4()), **values))
                else:
                    assignments = ','.join(key+'=?' for key in values)
                    cursor = self.db.execute(f'UPDATE {self.table} SET {assignments} WHERE id=? AND {self.revision_column}=?',
                                             (*values.values(), self.uid, self.revision))
                    if cursor.rowcount != 1:
                        raise Conflit('Objet modifié depuis son ouverture. Rouvrez la fiche.')
            refresh(self.anchor)
            self.accept()
        except Exception as error:
            self.status.setText(str(error))

    def closed(self, _result):
        if self.capture:
            self.capture.cancel(notify=False)
        self.db.close()
        _dialogs.discard(self)


def dispatch(iface, operation, layer_id, uid, table):
    try:
        anchor = QgsProject.instance().mapLayer(layer_id)
        if anchor is None:
            raise ValueError('Couche absente du projet.')
        ensure_saved(anchor)
        if operation == 'delete':
            db = connection_for_layer(anchor, ("digues", "ah", "ah_sections"))
            try:
                revision = 'date_modification' if table == 'digues' else 'version'
                row = db.execute(f'SELECT {revision} FROM {table} WHERE id=?', (uid,)).fetchone()
                if row is None:
                    raise ValueError('Objet supprimé.')
                if QMessageBox.question(iface.mainWindow(), 'Supprimer', 'Supprimer cet objet ?',
                                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                    return
                ensure_saved(anchor)
                with transaction(db):
                    if db.execute(f'DELETE FROM {table} WHERE id=? AND {revision}=?', (uid, row[0])).rowcount != 1:
                        raise Conflit('Objet modifié depuis sa lecture.')
                refresh(anchor)
            finally:
                db.close()
            return
        if operation not in ('create', 'edit'):
            raise ValueError('Action inconnue pour cette fiche.')
        dialog = LinearDialog(iface, anchor, table, uid if operation == 'edit' else None,
                              uid if table == 'ah_sections' and operation == 'create' else None)
        dialog.show()
        return dialog
    except Exception as error:
        iface.messageBar().pushMessage('Patrimoine', str(error), level=Qgis.Warning, duration=15)


def close_dialogs():
    for dialog in list(_dialogs):
        dialog.reject()
