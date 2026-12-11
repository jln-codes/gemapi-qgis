"""Formulaires de suivi, ancrés à la couche et à la version de la fiche consultée."""
from datetime import date
from pathlib import Path
from sqlite3 import Error as SqlError
from uuid import UUID, uuid4

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout)
from qgis.core import QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsGeometry, QgsProject
from .digitize import GeometryCapture, KINDS, append_geometry_part
from .session_data import installed_srid

from .digues import ensure_saved
from .record import TARGETS
from .session_data import business_table, connection_for_layer, source_path
from .spatialite import transaction
from .spatialite_operations import Conflit, insert, physical_values

FIELDS = {
    'desordres': ('designation', 'type_desordre_id', 'categorie_desordre_id', 'lieu_dit', 'cote_id',
                  'position_id', 'source_id', 'date_debut', 'date_fin', 'commentaire', 'valid'),
    'observations': ('designation', 'date_observation', 'observateur', 'urgence_id', 'evolution',
                     'suite', 'suite_apporter_id', 'nombre_desordres', 'valid'),
    'photos': ('designation', 'date_photo', 'photographe', 'storage_key', 'commentaire', 'valid'),
}
REFS = dict(type_desordre_id='types_desordre', categorie_desordre_id='categories_desordre',
            cote_id='cotes', position_id='positions', source_id='sources_information',
            urgence_id='urgences', suite_apporter_id='suites_apporter')
TITLES = {'desordres': 'Désordre', 'observations': 'Visite', 'photos': 'Photographie'}
LABELS = {'storage_key': 'Fichier du projet', 'valid': 'Validé', 'designation': 'Désignation',
          'date_observation': 'Date de visite', 'evolution': 'Évolution', 'type_desordre_id': 'Type de désordre',
          'categorie_desordre_id': 'Catégorie', 'suite_apporter_id': 'Suite à apporter'}
_dialogs = set()


def destination(family, operation):
    if operation == 'éditer' and family in FIELDS:
        return family, None
    if operation == 'photographier' and family == 'observations':
        return 'photos', 'observation_id'
    if operation == 'visiter' and family == 'desordres':
        return 'observations', 'desordre_id'
    if family in TARGETS and family != 'cours_eau' and operation in ('visiter', 'signaler'):
        return ('observations' if operation == 'visiter' else 'desordres'), TARGETS[family].fk
    raise ValueError('Cette action de suivi ne correspond pas à la couche.')


class Fiche(QDialog):
    def __init__(self, iface, layer, source, uid, operation):
        super().__init__(iface.mainWindow())
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.table, self.fk = destination(source, operation)
        self.layer, self.uri, self.uid = layer, layer.source(), uid
        self.db = connection_for_layer(layer, (source,))
        self.iface = iface
        self.geometry, self.capture = None, None
        self.geometry_changed = False
        self.fields = {}
        try:
            self.prepare()
        except Exception:
            self.db.close()
            raise
        self.finished.connect(self.closed)
        _dialogs.add(self)

    def prepare(self):
        names = FIELDS[self.table]
        if self.fk:
            if self.db.readonly:
                raise ValueError('La base est ouverte en lecture seule.')
            values = {'date_observation': date.today().isoformat(), 'date_photo': date.today().isoformat(),
                      'valid': None if self.table == 'desordres' else 0}
            self.revision = None
        else:
            row = self.db.execute(f"SELECT version,{','.join(names)} FROM {self.table} WHERE id=?", (self.uid,)).fetchone()
            if row is None:
                raise Conflit('La fiche a été supprimée.')
            self.revision = row[0]
            values = dict(zip(names, row[1:]))
        self.setWindowTitle(TITLES[self.table])
        layout = QVBoxLayout(self)
        grid = QFormLayout()
        layout.addLayout(grid)
        for field in names:
            value = values.get(field)
            if field in REFS or field == 'valid':
                widget = QComboBox()
                if field in ('urgence_id','cote_id','position_id'):
                    value = value or {'urgence_id':'RefUrgence:99','cote_id':'RefCote:99','position_id':'RefPosition:99'}[field]
                elif field != 'valid' or self.table == 'desordres':
                    widget.addItem('—', None)
                options = ((0, 'Non'), (1, 'Oui')) if field == 'valid' else self.db.execute(
                    f'SELECT id,libelle FROM {REFS[field]} ORDER BY libelle,id')
                for code, label in options:
                    widget.addItem(label or str(code), code)
                if value is not None:
                    widget.setCurrentIndex(widget.findData(value))
            else:
                widget = QLineEdit('' if value is None else str(value))
                if field.startswith('date_'):
                    widget.setPlaceholderText('AAAA-MM-JJ')
            self.fields[field] = widget
            label = LABELS.get(field, field.removesuffix('_id').replace('_', ' ').capitalize())
            if field == 'storage_key' and not self.db.readonly:
                row = QHBoxLayout()
                row.addWidget(widget)
                browse = QPushButton('Parcourir…')
                browse.clicked.connect(self.browse)
                row.addWidget(browse)
                grid.addRow(label, row)
            else:
                grid.addRow(label, widget)
            widget.setEnabled(not self.db.readonly)
        if self.table == 'desordres':
            if not self.fk:
                wkb, = self.db.execute('SELECT AsBinary(geometry) FROM desordres WHERE id=?', (self.uid,)).fetchone()
                self.geometry = QgsGeometry()
                self.geometry.fromWkb(wkb)
            self.kind = QComboBox()
            for key, label in KINDS.items():
                self.kind.addItem(label, key)
            grid.addRow('Géométrie obligatoire', self.kind)
            draw, append = QPushButton('Dessiner'), QPushButton('Ajouter une partie')
            draw.clicked.connect(lambda: self.draw_geometry(False))
            append.clicked.connect(lambda: self.draw_geometry(True))
            draw.setEnabled(not self.db.readonly); append.setEnabled(not self.db.readonly)
            grid.addRow(draw, append)
        self.message = QLabel()
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        if not self.db.readonly:
            buttons.addButton(QDialogButtonBox.Save)
            buttons.accepted.connect(self.save)
            if self.revision is not None:
                remove = buttons.addButton('Supprimer', QDialogButtonBox.DestructiveRole)
                remove.clicked.connect(self.remove)
        layout.addWidget(buttons)

    def draw_geometry(self, append):
        ensure_saved(self.layer, self.uri)
        if append and self.geometry is None:
            self.message.setText('Dessinez une première partie.')
            return
        kind = ("point", "line", "polygon")[self.geometry.type()] if append else self.kind.currentData()
        def completed(geom, message):
            self.capture = None
            try:
                if geom is not None:
                    self.geometry = append_geometry_part(self.geometry, geom) if append else geom
                    self.geometry_changed = True
            except ValueError as error:
                message = str(error)
            self.message.setText(message)
            self.show()
        self.capture = GeometryCapture(self.iface.mapCanvas(), kind, completed,
                                       QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db)))
        self.hide()
        self.capture.start()

    def browse(self):
        folder = self.db.path.parent
        name, _ = QFileDialog.getOpenFileName(self, 'Choisir une photographie du projet', str(folder / 'photos'),
                                              'Images (*.jpg *.jpeg *.png *.webp);;Tous les fichiers (*)')
        if name:
            path = Path(name).resolve()
            if path.is_relative_to((folder / 'photos').resolve()):
                self.fields['storage_key'].setText(path.relative_to(folder).as_posix())
            else:
                self.message.setText('Copiez d’abord l’image dans le dossier photos du projet.')

    def save(self):
        values = {key: (w.currentData() if isinstance(w, QComboBox) else w.text().strip() or None)
                  for key, w in self.fields.items()}
        reference = values.get('storage_key')
        if reference and not (self.db.path.parent / reference).resolve().is_relative_to((self.db.path.parent / 'photos').resolve()):
            self.message.setText('Choisissez une référence relative dans photos/.')
            return
        if reference and Path(reference).is_absolute():
            self.message.setText('Une référence relative est nécessaire.')
            return
        self.write(values)

    def remove(self):
        if QMessageBox.question(self, 'Supprimer la fiche', 'Supprimer définitivement cette fiche ?',
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            self.write(None)

    def write(self, values):
        try:
            ensure_saved(self.layer, self.uri)
            if values is not None and self.table == 'desordres':
                if self.geometry is None or self.geometry.isEmpty() or not self.geometry.isGeosValid():
                    raise ValueError('Dessinez une géométrie valide et non vide pour le désordre.')
                if self.fk or self.geometry_changed:
                    values['geometry'] = self.db.execute('SELECT GeomFromWKB(?,?)',
                        (bytes(self.geometry.asWkb()), installed_srid(self.db))).fetchone()[0]
            with transaction(self.db):
                if self.fk:
                    insert(self.db, self.table, {**values, self.fk: self.uid, 'id': str(uuid4())})
                else:
                    where = ' WHERE id=? AND version=?'
                    args = (self.uid, self.revision)
                    if values is None:
                        cursor = self.db.execute(f'DELETE FROM {self.table}' + where, args)
                    else:
                        values = physical_values(self.db, self.table, values)
                        fields = ','.join(f'{key}=?' for key in values)
                        cursor = self.db.execute(f'UPDATE {self.table} SET {fields}' + where, (*values.values(), *args))
                    if cursor.rowcount != 1:
                        raise Conflit('La fiche a changé depuis son ouverture. Rouvrez-la.')
        except (ValueError, SqlError, RuntimeError) as error:
            self.message.setText(str(error))
            return
        from .surveillance import refresh
        refresh(self.db, {self.table})
        self.accept()

    def closed(self, *_):
        if self.capture:
            self.capture.cancel(notify=False)
        self.db.close()
        _dialogs.discard(self)


def ouvrir(iface, layer_id, object_id, operation):
    try:
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            raise ValueError('La couche a été retirée.')
        ensure_saved(layer, layer.source())
        source = business_table(QgsDataSourceUri(layer.source()))
        if source != 'photos':
            from .surveillance import dispatch
            return dispatch(iface, layer_id, object_id, operation)
        dlg = Fiche(iface, layer, business_table(QgsDataSourceUri(layer.source())), str(UUID(object_id)), operation)
        dlg.show()
        return dlg
    except (ValueError, SqlError, RuntimeError) as error:
        iface.messageBar().pushWarning('Suivi du patrimoine', str(error))


def close_dialogs():
    for dlg in tuple(_dialogs):
        dlg.reject()
