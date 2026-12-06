"""Confirmed maintenance of digues and locally calculated references."""
from contextlib import closing
from uuid import UUID

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox,
                                QDoubleSpinBox, QFormLayout, QInputDialog,
                                QLabel, QLineEdit, QMessageBox, QPushButton)
from qgis.core import (Qgis, QgsAction, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsDataSourceUri, QgsGeometry,
                       QgsProject, QgsWkbTypes)
from qgis.gui import QgsRubberBand

from .session_data import _connection_info, connection_for_layer, installed_srid, source_path, business_table
from .spatialite_operations import digue_enregistrer, digue_supprimer, preview_reference
from .watercourse_labels import labels_query_sql


_dialogs = set()
def uid(value):
    return str(UUID(str(value)))


def fractions(start, end):
    start, end = float(start), float(end)
    if not 0 <= start < end <= 1:
        raise ValueError('Fractions attendues : 0 ≤ début < fin ≤ 1.')
    return start, end


class DigueStore:
    def __init__(self, connection):
        self.connection = connection

    def rows(self, query, parameters=()):
        return self.connection.executeSql(query, parameters)

    def permissions(self):
        writable = not self.connection.readonly
        return writable, writable

    def systems(self):
        return self.rows('SELECT id,libelle FROM systemes ORDER BY libelle,id')

    def courses(self):
        return self.rows(labels_query_sql(qualifications=True))

    def reference(self, reference, *, by_digue=False):
        rows = self.rows(
            'SELECT d.id,d.nom,d.identifiant_externe,d.commentaire,'
            'd.date_modification,s.riviere_id,s.rive,'
            's.debut_fraction,s.fin_fraction,s.revision_validation,v.etat_referentiel,d.systeme_endiguement_id,s.id '
            'FROM digues d LEFT JOIN digues_reperes s ON d.id=s.digue_id '
            'JOIN digues_carte v ON v.id=d.id '
            f"WHERE {'d' if by_digue else 's'}.id='{uid(reference)}'")
        if not rows:
            raise ValueError('Cette digue ou son repère n’existe plus. Actualisez la table.')
        return rows[0]

    def preview(self, course, start, end):
        start, end = fractions(start, end)
        rows = preview_reference(self.connection, uid(course), start, end)
        if not rows:
            raise ValueError('Cours d’eau non qualifié ou inexploitable. Choisissez un support qualifié.')
        return rows

    def save(self, reference, original, name, external, comment, course, bank, start, end, signature, system):
        if not name.strip():
            raise ValueError('Renseignez le nom de la digue.')
        start, end = fractions(start, end)
        if course and bank not in ('G', 'D'):
            raise ValueError('Choisissez la rive gauche ou droite.')
        return digue_enregistrer(
            self.connection, systeme=uid(system), nom=name, identifiant_externe=external,
            commentaire=comment, riviere=uid(course) if course else None, rive=bank, debut=start, fin=end,
            signature=signature, digue=uid(original[0]) if reference else None,
            repere=original[12] if original else None, revision=int(original[9] or 0) if original else 0,
            modification=original[4] if reference else None)

    def dependencies(self, parent):
        return int(self.rows(f"SELECT count(*) FROM prestations WHERE digue_id='{uid(parent)}'")[0][0])

    def delete(self, reference, original):
        digue_supprimer(self.connection, uid(original[0]), original[12],
                        int(original[9] or 0), original[4])


def store_for(layer):
    return DigueStore(connection_for_layer(layer, ("digues", "digues_carte", "digues_reperes")))


def ensure_saved(anchor, source):
    if QgsProject.instance().mapLayer(anchor.id()) is not anchor or anchor.source() != source:
        raise ValueError('Le projet, la couche ou sa connexion a changé. Rouvrez le dialogue.')
    connection = source_path(QgsDataSourceUri(source))
    if connection != _connection_info(QgsProject.instance()):
        raise ValueError("La base GEMAPI active a changé. Rouvrez la fiche.")
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite' and layer.isEditable() and \
                source_path(QgsDataSourceUri(layer.source())) == connection:
            raise ValueError('Terminez ou annulez la session d’édition SpatiaLite avant cette opération.')


def refresh(anchor):
    connection = source_path(QgsDataSourceUri(anchor.source()))
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite':
            uri = QgsDataSourceUri(layer.source())
            if source_path(uri) == connection and business_table(uri) in ('digues', 'digues_carte', 'digues_reperes',
                                                                          'troncons_virtuels_carte'):
                layer.reload()
                layer.triggerRepaint()


def action(name, operation):
    command = ('from gemapi_app.digues import dispatch\n'
               'from qgis.utils import iface\n'
               f'dispatch(iface, "{operation}", "[% @layer_id %]", "[% "id" %]")')
    return QgsAction(Qgis.AttributeActionType.GenericPython, name, command, '', False, name,
                     {'Feature', 'AttributeTableRow', 'AttributeForm'})


class DigueDialog(QDialog):
    def __init__(self, iface, anchor, reference=None, revalidate=False):
        super().__init__(iface.mainWindow())
        self.setObjectName('digueReferenceDialog')
        self.setWindowTitle('Revalider le repère' if revalidate else
                            ('Modifier le repère' if reference else 'Créer une digue'))
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.iface, self.anchor, self.source = iface, anchor, anchor.source()
        self.store = store_for(anchor)
        self.reference = uid(reference) if reference else None
        try:
            self.original = self.store.reference(reference, by_digue=business_table(
                QgsDataSourceUri(anchor.source())) != "digues_reperes") if reference else None
            if revalidate and self.original and not self.original[12]:
                raise ValueError('Cette digue est sans repère. Utilisez Modifier pour lui en attribuer un.')
        except Exception:
            self.store.connection.close()
            raise
        self.signature = None
        self.band = None
        layout = QFormLayout(self)
        self.name, self.external, self.comment = QLineEdit(self), QLineEdit(self), QLineEdit(self)
        for label, widget, index in (('Nom', self.name, 1), ('Identifiant externe', self.external, 2),
                                      ('Commentaire', self.comment, 3)):
            if self.original:
                value = self.original[index]
                widget.setText(value if isinstance(value, str) else '')
            widget.setReadOnly(revalidate)
            layout.addRow(label, widget)
        self.system = QComboBox(self)
        self.system.addItem('Choisir le système d’endiguement…', None)
        for identifier, label in self.store.systems():
            self.system.addItem(str(label), str(identifier))
        if self.original:
            self.system.setCurrentIndex(self.system.findData(str(self.original[11])))
        self.system.setEnabled(not revalidate)
        layout.addRow('Système d’endiguement', self.system)
        self.course = QComboBox(self)
        self.course.addItem('Sans repère hydrographique', None)
        for identifier, label, qualified in self.store.courses():
            self.course.addItem(str(label)+('' if qualified else ' — non qualifié'), str(identifier))
        if self.original:
            self.course.setCurrentIndex(max(0, self.course.findData(str(self.original[5]))))
        self.bank = QComboBox(self)
        self.bank.addItem('Gauche', 'G')
        self.bank.addItem('Droite', 'D')
        if self.original:
            self.bank.setCurrentIndex(max(0, self.bank.findData(self.original[6])))
        self.start, self.end = QDoubleSpinBox(self), QDoubleSpinBox(self)
        self.initial_fractions = tuple(map(float, self.original[7:9])) if self.original and self.original[12] else (0.0, 1.0)
        self.dirty = [False, False]
        for index, (widget, value) in enumerate(zip((self.start, self.end), self.initial_fractions)):
            widget.setRange(0, 1)
            widget.setDecimals(15)
            widget.setValue(value)
            widget.valueChanged.connect(lambda _value, i=index: self.fraction_changed(i))
            widget.setEnabled(not revalidate)
        for label, widget in (('Cours d’eau', self.course), ('Rive', self.bank),
                              ('Fraction début', self.start), ('Fraction fin', self.end)):
            layout.addRow(label, widget)
        self.course.setEnabled(not revalidate)
        self.bank.setEnabled(not revalidate)
        self.system.currentIndexChanged.connect(self.invalidate)
        self.course.currentIndexChanged.connect(self.invalidate)
        self.bank.currentIndexChanged.connect(self.invalidate)
        if self.original and self.original[12]:
            layout.addRow('Référence actuelle', QLabel(f'Révision {self.original[9]} · {self.original[10]}'))
        self.status = QLabel('Examinez la géométrie calculée sur la carte, puis confirmez son enregistrement.')
        self.status.setWordWrap(True)
        layout.addRow(self.status)
        self.preview_button = QPushButton('Prévisualiser sur la carte')
        self.preview_button.clicked.connect(self.preview)
        layout.addRow(self.preview_button)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.buttons.button(QDialogButtonBox.Save).setText('Confirmer et enregistrer')
        self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
        self.buttons.accepted.connect(self.save)
        self.buttons.rejected.connect(self.reject)
        layout.addRow(self.buttons)
        self.write_allowed = bool(self.store.permissions()[0])
        if not self.write_allowed:
            self.status.setText('Consultation uniquement : votre compte ne peut pas modifier les digues.')
        self.resize(570, 390)
        _dialogs.add(self)
        self.finished.connect(self.closed)

    def values(self):
        return tuple(widget.value() if self.dirty[i] else self.initial_fractions[i]
                     for i, widget in enumerate((self.start, self.end)))

    def fraction_changed(self, index):
        self.dirty[index] = True
        self.invalidate()

    def clear_preview(self):
        if self.band is not None:
            self.band.reset(QgsWkbTypes.LineGeometry)
            self.iface.mapCanvas().scene().removeItem(self.band)
            self.band = None

    def invalidate(self, *_):
        self.signature = None
        self.clear_preview()
        self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
        self.status.setText('Prévisualisez à nouveau avant de confirmer.')

    def preview(self):
        self.invalidate()
        try:
            ensure_saved(self.anchor, self.source)
            if not self.system.currentData():
                raise ValueError("Choisissez un système d’endiguement.")
            if not self.course.currentData():
                if self.original and self.original[12]:
                    raise ValueError("Choisissez un cours d’eau pour le repère existant.")
                self.signature = ""
                self.status.setText("Digue sans repère hydrographique.")
                self.buttons.button(QDialogButtonBox.Save).setEnabled(self.write_allowed)
                return
            wkt, signature = self.store.preview(self.course.currentData(), *self.values())
            geometry = QgsGeometry.fromWkt(wkt)
            length = geometry.length()
            crs = QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.store.connection))
            canvas = self.iface.mapCanvas()
            transform = QgsCoordinateTransform(crs, canvas.mapSettings().destinationCrs(), QgsProject.instance())
            extent = transform.transformBoundingBox(geometry.boundingBox().buffered(max(length * .1, 1)))
            if geometry.transform(transform) != Qgis.GeometryOperationResult.Success:
                raise ValueError("Impossible de projeter l’aperçu dans le SCR du canevas.")
            self.band = QgsRubberBand(canvas, QgsWkbTypes.LineGeometry)
            self.band.setColor(QColor(0, 155, 190, 220))
            self.band.setWidth(4)
            self.band.setToGeometry(geometry, None)
            canvas.setExtent(extent)
            canvas.refresh()
            self.signature = signature
            self.status.setText(f'Support qualifié · longueur proposée : {length:.2f} m. '
                                'Confirmer valide explicitement ce tracé.' if self.write_allowed else
                                f'Longueur proposée : {length:.2f} m · consultation uniquement.')
            self.buttons.button(QDialogButtonBox.Save).setEnabled(self.write_allowed)
        except Exception as exc:
            self.status.setText(str(exc))

    def save(self):
        try:
            ensure_saved(self.anchor, self.source)
            if not self.write_allowed or self.signature is None:
                raise ValueError('Une prévisualisation qualifiée et un fichier accessible en écriture sont requis.')
            attributes = [self.name.text(), self.external.text(), self.comment.text()]
            if self.original:
                for index, previous in enumerate(self.original[1:4]):
                    previous = previous if isinstance(previous, str) else None
                    if attributes[index] == (previous if previous is not None else ''):
                        attributes[index] = previous
            self.store.save(self.reference, self.original, *attributes,
                            self.course.currentData(), self.bank.currentData(),
                            *self.values(), self.signature, self.system.currentData())
            refresh(self.anchor)
            self.iface.messageBar().pushMessage('Digues', 'Digue et repère enregistrés.', level=Qgis.Success, duration=8)
            self.accept()
        except Exception as exc:
            self.invalidate()
            self.status.setText(f'Aucune modification enregistrée : {exc}')

    def closed(self, _result):
        self.clear_preview()
        self.store.connection.close()
        _dialogs.discard(self)


def create(iface):
    try:
        active = iface.activeLayer()
        layers = [layer for layer in QgsProject.instance().mapLayers().values()
                  if layer.providerType() == 'spatialite' and
                  business_table(QgsDataSourceUri(layer.source())) == 'digues_carte']
        if active in layers:
            anchor = active
        elif len(layers) == 1:
            anchor = layers[0]
        elif layers:
            labels = [f'{layer.name()} — {layer.id()}' for layer in layers]
            chosen, ok = QInputDialog.getItem(iface.mainWindow(), 'Créer une digue', 'Couche et connexion', labels, 0, False)
            if not ok:
                return None
            anchor = layers[labels.index(chosen)]
        else:
            raise ValueError('Chargez le projet GEMAPI-App avec sa couche digues_carte.')
        return dispatch(iface, 'create', anchor.id(), None)
    except Exception as exc:
        iface.messageBar().pushMessage('Digues', str(exc), level=Qgis.Warning, duration=15)


def dispatch(iface, operation, layer_id, reference):
    try:
        anchor = QgsProject.instance().mapLayer(layer_id)
        if anchor is None:
            raise ValueError('La couche des digues n’est plus chargée.')
        ensure_saved(anchor, anchor.source())
        if operation == 'delete':
            with closing(store_for(anchor).connection) as db:
                store = DigueStore(db)
                original = store.reference(reference, by_digue=business_table(QgsDataSourceUri(anchor.source())) != "digues_reperes")
                if not store.permissions()[1]:
                    raise ValueError('Le fichier de la base locale est en lecture seule.')
                count = store.dependencies(original[0])
                if count:
                    raise ValueError(f'Suppression impossible : {count} prestation(s) rattachée(s) à cette digue.')
                source = anchor.source()
                if QMessageBox.question(iface.mainWindow(), 'Supprimer la digue',
                    f'Supprimer définitivement « {original[1]} » et son repère ?',
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
                    ensure_saved(anchor, source)
                    store.delete(reference, original)
                    refresh(anchor)
                    iface.messageBar().pushMessage('Digues', 'Digue et repère supprimés.', level=Qgis.Success, duration=8)
            return None
        if operation not in ('create', 'edit', 'revalidate'):
            raise ValueError('Action digue inconnue.')
        dialog = DigueDialog(iface, anchor, None if operation == 'create' else reference, operation == 'revalidate')
        dialog.show()
        return dialog
    except Exception as exc:
        iface.messageBar().pushMessage('Digues', str(exc), level=Qgis.Warning, duration=15)
        return None


def close_dialogs():
    for dialog in list(_dialogs):
        dialog.reject()
