"""Explicit QGIS layer actions for AH hydrographic references.

Native forms and Relation Editor remain responsible for consultation. These
operations record the validated reference in a local transaction.
"""
from math import isfinite
from sqlite3 import IntegrityError
from uuid import UUID

from qgis.PyQt.QtCore import Qt, QVariant
from qgis.PyQt.QtWidgets import (QDialog, QDialogButtonBox, QDoubleSpinBox, QComboBox,
                                QFormLayout, QLabel, QMessageBox, QPushButton)
from qgis.core import (Qgis, QgsAction, QgsDataSourceUri, QgsFeature,
                       QgsField, QgsGeometry, QgsProject,
                       QgsSingleSymbolRenderer, QgsAttributeTableConfig,
                       QgsLineSymbol, QgsVectorLayer)


from .session_data import _connection_info, connection_for_layer, installed_srid, source_path, business_table
from .spatialite_operations import (preview_reference, section_enregistrer,
                                     section_supprimer, sections_candidates)
from .watercourse_labels import label_sql, labels_query_sql


TEMPORARY = 'gemapi_app/ah_proposal'
ANCHOR = 'gemapi_app/ah_anchor'
_dialogs = set()


def uid(value):
    return str(UUID(str(value)))


def fractions(start, end):
    start, end = float(start), float(end)
    if not (isfinite(start) and isfinite(end) and 0 <= start < end <= 1):
        raise ValueError('Fractions attendues : 0 ≤ début < fin ≤ 1.')
    return start, end


class SectionStore:
    def __init__(self, connection):
        self.connection = connection

    def rows(self, query, parameters=()):
        return self.connection.executeSql(query, parameters)

    def permissions(self):
        return (not self.connection.readonly,) * 4

    def courses(self):
        return self.rows(labels_query_sql(qualifications=True))

    def candidates(self, parent):
        labels = {identifier: label for identifier, label, _ in self.courses()}
        return [(course, labels[course], start, end, length, signature, wkt)
                for course, start, end, length, signature, wkt in
                sections_candidates(self.connection, uid(parent), display=True)]

    def parent_name(self,parent):
        rows=self.rows(f"SELECT nom FROM ah WHERE id='{uid(parent)}'")
        if not rows:
            raise ValueError('Le parent AH n’existe plus.')
        return str(rows[0][0])

    def reference(self, reference):
        rows = self.rows(f"SELECT s.ah_id,s.cours_eau_id,{label_sql('r')},"
                         "s.debut_fraction,s.fin_fraction,s.revision_validation,v.etat_reference "
                         "FROM ah_sections s JOIN ah_sections_carte v ON v.id=s.id "
                         "JOIN cours_eau r ON r.id=s.cours_eau_id "
                         f"WHERE s.id='{uid(reference)}'")
        if not rows:
            raise ValueError('Cette section n’existe plus. Actualisez la fiche AH.')
        return rows[0]

    def preview(self, parent, course, start, end):
        start, end = fractions(start, end)
        rows = preview_reference(self.connection, uid(course), start, end)
        if not rows:
            raise ValueError('Cours d’eau non qualifié ou inexploitable. Aucune validation possible.')
        return rows

    def accept(self, parent, course, start, end, signature):
        start, end = fractions(start, end)
        return section_enregistrer(self.connection, uid(parent), uid(course), start, end, signature)

    def revalidate(self, reference, course, revision, start, end, signature):
        start, end = fractions(start, end)
        record = self.reference(reference)
        return section_enregistrer(self.connection, record[0], uid(course), start, end, signature,
                                   identifiant=uid(reference), revision=int(revision))

    def delete(self, reference, revision):
        try:
            section_supprimer(self.connection, uid(reference), int(revision))
        except IntegrityError as error:
            if "FOREIGN KEY" in str(error):
                raise ValueError('Cette section est encore rattachée à des prestations. '
                                 'Réaffectez-les explicitement avant de supprimer la section.') from error
            raise


def store_for(layer):
    return SectionStore(connection_for_layer(layer, ("ah", "ah_sections", "ah_sections_carte")))


def ensure_saved(anchor):
    """Do not bypass a QGIS edit buffer or validate somebody else's edits."""
    if anchor is None:
        raise ValueError('La couche AH n’est plus chargée.')
    connection = source_path(QgsDataSourceUri(anchor.source()))
    if connection != _connection_info(QgsProject.instance()):
        raise ValueError("La base GEMAPI active a changé. Rouvrez la fiche.")
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite' and layer.isEditable():
            uri = QgsDataSourceUri(layer.source())
            if source_path(uri) == connection:
                raise ValueError('Terminez ou annulez la session d’édition SpatiaLite avant cette opération. '
                                 'Cette action enregistre une référence séparément du formulaire AH.')


def refresh(anchor):
    connection = source_path(QgsDataSourceUri(anchor.source()))
    for layer in QgsProject.instance().mapLayers().values():
        if layer.providerType() == 'spatialite':
            uri = QgsDataSourceUri(layer.source())
            if source_path(uri) == connection and business_table(uri) in ('ah_sections','ah_sections_carte'):
                layer.reload()
                layer.triggerRepaint()


def action(name, function, field='id'):
    expression=field if field=='$id' else '"'+field+'"'
    command = (f'from gemapi_app.ah_sections import dispatch\n'
               'from qgis.utils import iface\n'
               f'dispatch(iface, "{function}", "[% @layer_id %]", "[% {expression} %]")')
    return QgsAction(Qgis.AttributeActionType.GenericPython, name, command, '', False, name,
                     {'Feature','AttributeTableRow','AttributeForm'})


def zoom(iface, layer, fid):
    iface.mapCanvas().zoomToFeatureIds(layer, [int(fid)])
    iface.mapCanvas().refresh()


def temporary_layer(anchor, name, features, preview=False):
    layer = QgsVectorLayer(f"LineString?crs=EPSG:{installed_srid(store_for(anchor).connection)}",name,'memory')
    fields = [QgsField('ah_id',QVariant.String),QgsField('cours_eau_id',QVariant.String),
              QgsField('cours_eau',QVariant.String),QgsField('debut_fraction',QVariant.Double),
              QgsField('fin_fraction',QVariant.Double),QgsField('longueur_m',QVariant.Double),
              QgsField('qualification',QVariant.String),QgsField('signature',QVariant.String)]
    provider = layer.dataProvider()
    provider.addAttributes(fields)
    layer.updateFields()
    for parent,course,name,start,end,length,signature,wkt in features:
        feature = QgsFeature(layer.fields())
        feature.setAttributes([parent,course,name,start,end,length,'Qualifié',signature])
        feature.setGeometry(QgsGeometry.fromWkt(wkt))
        if not provider.addFeatures([feature])[0]:
            raise ValueError('Impossible de préparer la prévisualisation cartographique.')
    layer.setReadOnly(True)
    layer.setCustomProperty(TEMPORARY,True)
    layer.setCustomProperty(ANCHOR,anchor.id())
    layer.setCustomProperty('skipMemoryLayersCheck',1)
    layer.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple(
        {'line_color':'0,155,190,255','line_width':'1.1','line_style':'dash','offset':'0'})))
    for field in ('ah_id','cours_eau_id','signature'):
        from qgis.core import QgsEditorWidgetSetup
        layer.setEditorWidgetSetup(layer.fields().indexFromName(field),QgsEditorWidgetSetup('Hidden',{}))
    layer.setDisplayExpression('"cours_eau"')
    layer.actions().addAction(action('Localiser la proposition','zoom','$id'))
    if not preview:
        layer.actions().addAction(action('Accepter cette proposition…','accept','$id'))
        layer.actions().addAction(action('Refuser cette proposition','refuse','$id'))
    config=layer.attributeTableConfig()
    config.update(layer.fields())
    columns=config.columns()
    for column in columns:
        column.hidden=column.type!=QgsAttributeTableConfig.Action and column.name in ('ah_id','cours_eau_id','signature')
        column.width=170 if column.type==QgsAttributeTableConfig.Action else (235 if column.name=='cours_eau' else 115)
    config.setColumns(columns)
    config.setActionWidgetStyle(QgsAttributeTableConfig.DropDown)
    config.setActionWidgetVisible(True)
    layer.setAttributeTableConfig(config)
    QgsProject.instance().addMapLayer(layer)
    return layer


def open_candidates(iface, anchor, parent):
    parent = uid(parent)
    store = store_for(anchor)
    rows = store.candidates(parent)
    # Reopening the search replaces only the previous proposals of this AH.
    for layer in list(QgsProject.instance().mapLayers().values()):
        if layer.customProperty(TEMPORARY,False) and layer.customProperty(ANCHOR)==anchor.id() and layer.customProperty('ah_id')==parent:
            QgsProject.instance().removeMapLayer(layer.id())
    if not rows:
        iface.messageBar().pushMessage('Sections AH',
            'Aucune section candidate sur un cours d’eau qualifié. Le stockage peut ne pas intersecter '
            'de support admissible ; aucune orientation n’a été modifiée.',level=Qgis.Info,duration=12)
        return None
    features = [(parent,*row[:5],row[5],row[6]) for row in rows]
    layer = temporary_layer(anchor,'Propositions '+store.parent_name(parent)+' — à examiner',features)
    layer.setCustomProperty('ah_id',parent)
    iface.showAttributeTable(layer)
    canvas = iface.mapCanvas()
    canvas.setExtent(canvas.mapSettings().layerToMapCoordinates(layer, layer.extent().buffered(30)))
    iface.mapCanvas().refresh()
    return layer


class ReferenceDialog(QDialog):
    """Confirm a single section. Closing/cancelling never writes anything."""
    def __init__(self, iface, anchor, parent, course, name, start, end,
                 signature=None, reference=None, revision=None, candidate=None, state='Proposition'):
        super().__init__(iface.mainWindow())
        self.setObjectName('ahSectionReferenceDialog')
        self.setWindowTitle('Revalider une section AH' if reference else 'Accepter une section AH')
        self.iface,self.anchor,self.parent_id,self.course=iface,anchor,uid(parent),uid(course) if course else None
        self.anchor_id=anchor.id()
        self.store=store_for(anchor)
        self.reference,self.revision,self.candidate=reference,revision,candidate
        self.signature=signature
        self.preview_layer=None
        self.original=(float(start),float(end))
        self.dirty=[False,False]
        self.setAttribute(Qt.WA_DeleteOnClose)
        layout=QFormLayout(self)
        layout.addRow('AH parent',QLabel(self.store.parent_name(parent)))
        self.courseCombo=QComboBox(self)
        self.courseCombo.addItem('Choisir le cours d’eau support…',None)
        for course_id,course_name,qualified in self.store.courses():
            self.courseCombo.addItem(str(course_name)+('' if qualified else ' — non qualifié'),course_id)
        self.courseCombo.setCurrentIndex(max(0,self.courseCombo.findData(self.course)))
        self.courseCombo.currentIndexChanged.connect(self.course_changed)
        layout.addRow('Cours d’eau',self.courseCombo)
        layout.addRow('État',QLabel(state))
        self.start,self.end=QDoubleSpinBox(self),QDoubleSpinBox(self)
        for index,(widget,value) in enumerate(zip((self.start,self.end),self.original)):
            widget.setRange(0,1)
            widget.setDecimals(15)
            widget.setValue(value)
            widget.setObjectName('debutFraction' if index==0 else 'finFraction')
            widget.valueChanged.connect(lambda _value,i=index:self.changed(i))
        layout.addRow('Fraction début',self.start)
        layout.addRow('Fraction fin',self.end)
        self.status=QLabel('Examinez la section sur la carte avant de confirmer.')
        self.status.setWordWrap(True)
        layout.addRow(self.status)
        self.preview_button=QPushButton('Prévisualiser la section sur la carte')
        self.preview_button.setObjectName('previewSectionButton')
        self.preview_button.clicked.connect(self.preview)
        layout.addRow(self.preview_button)
        notice=QLabel('Enregistrer constitue une décision explicite et définitive dans la base locale. '
                     'Annuler ferme cette fenêtre sans enregistrer. Cette opération est indépendante '
                     'de la fermeture de la fiche AH.')
        notice.setWordWrap(True)
        layout.addRow(notice)
        self.buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        self.buttons.button(QDialogButtonBox.Save).setText('Enregistrer la référence dans la base locale')
        self.buttons.button(QDialogButtonBox.Save).setObjectName('saveSectionButton')
        self.buttons.accepted.connect(self.save)
        self.buttons.rejected.connect(self.reject)
        layout.addRow(self.buttons)
        permission=self.store.permissions()
        self.write_allowed=bool(permission[1 if reference else 0] and permission[3])
        if not self.write_allowed:
            self.status.setText('Consultation autorisée ; droits de validation insuffisants.')
        self.buttons.button(QDialogButtonBox.Save).setEnabled(self.write_allowed and signature is not None)
        self.resize(590,360)
        _dialogs.add(self)
        self.finished.connect(self.closed)

    def course_changed(self,index):
        self.course=self.courseCombo.itemData(index)
        self.signature=None
        self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
        self.status.setText('Support modifié : prévisualisez avant de valider.')

    def changed(self,index):
        self.dirty[index]=True
        self.signature=None
        self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
        self.status.setText('Fractions modifiées : prévisualisez avant de valider.')

    def values(self):
        return tuple(widget.value() if self.dirty[i] else self.original[i]
                     for i,widget in enumerate((self.start,self.end)))

    def preview(self):
        try:
            if not self.course:
                raise ValueError('Choisissez un cours d’eau support.')
            start,end=self.values()
            wkt,signature=self.store.preview(self.parent_id,self.course,start,end)
            if self.preview_layer:
                QgsProject.instance().removeMapLayer(self.preview_layer.id())
            geom=QgsGeometry.fromWkt(wkt)
            self.preview_layer=temporary_layer(self.anchor,'Prévisualisation AH — non enregistrée',
                [(self.parent_id,self.course,'Prévisualisation',start,end,geom.length(),signature,wkt)],True)
            zoom(self.iface,self.preview_layer,next(self.preview_layer.getFeatures()).id())
            self.signature=signature
            self.status.setText(f'Cours d’eau qualifié · longueur proposée : {geom.length():.2f} m.')
            self.buttons.button(QDialogButtonBox.Save).setEnabled(self.write_allowed)
        except Exception as exc:
            self.signature=None
            self.buttons.button(QDialogButtonBox.Save).setEnabled(False)
            self.status.setText(str(exc))

    def save(self):
        try:
            if QgsProject.instance().mapLayer(self.anchor_id) is not self.anchor:
                raise ValueError('Le projet ou la couche AH a été fermé.')
            ensure_saved(self.anchor)
            if not self.write_allowed or self.signature is None:
                raise ValueError('Prévisualisation qualifiée et droits d’écriture requis.')
            start,end=self.values()
            if self.reference:
                self.store.revalidate(self.reference,self.course,self.revision,start,end,self.signature)
            else:
                self.store.accept(self.parent_id,self.course,start,end,self.signature)
            refresh(self.anchor)
            if self.candidate:
                layer,fid=self.candidate
                layer.dataProvider().deleteFeatures([fid])
                layer.updateExtents()
                layer.reload()
                layer.triggerRepaint()
            self.iface.messageBar().pushMessage('Sections AH','Référence enregistrée dans la base locale.',level=Qgis.Success,duration=8)
            self.accept()
        except Exception as exc:
            self.status.setText(f'Référence non enregistrée : {exc}')

    def closed(self,_result):
        if self.preview_layer:
            from qgis.PyQt import sip
            if not sip.isdeleted(self.preview_layer):
                QgsProject.instance().removeMapLayer(self.preview_layer.id())
        self.store.connection.close()
        _dialogs.discard(self)


def dispatch(iface, operation, layer_id, value):
    """Entry point invoked only by explicit native QGIS layer actions."""
    try:
        layer=QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            raise ValueError('La couche n’est plus chargée.')
        if operation=='candidates':
            return open_candidates(iface,layer,value)
        if operation in ('accept','refuse','zoom'):
            if not layer.customProperty(TEMPORARY,False):
                raise ValueError('Cette action nécessite une proposition temporaire.')
            fid=int(value)
            feature=layer.getFeature(fid)
            if not feature.isValid():
                raise ValueError('La proposition n’existe plus.')
            if operation=='zoom':
                return zoom(iface,layer,fid)
            if operation=='refuse':
                layer.dataProvider().deleteFeatures([fid])
                layer.updateExtents()
                layer.reload()
                layer.triggerRepaint()
                return
            anchor=QgsProject.instance().mapLayer(layer.customProperty(ANCHOR))
            if uid(feature['ah_id'])!=uid(layer.customProperty('ah_id')):
                raise ValueError('La proposition ne correspond pas au parent AH sélectionné.')
            ensure_saved(anchor)
            dialog=ReferenceDialog(iface,anchor,feature['ah_id'],feature['cours_eau_id'],feature['cours_eau'],
                feature['debut_fraction'],feature['fin_fraction'],feature['signature'],candidate=(layer,fid))
        elif operation=='edit':
            ensure_saved(layer)
            parent,course,name,start,end,revision,state=store_for(layer).reference(value)
            dialog=ReferenceDialog(iface,layer,parent,course,name,start,end,reference=uid(value),revision=revision,state=state)
        elif operation=='create':
            ensure_saved(layer)
            dialog=ReferenceDialog(iface,layer,value,None,'',0,1,state='Nouvelle section manuelle')
        elif operation=='delete':
            ensure_saved(layer)
            store=store_for(layer)
            parent,course,name,start,end,revision,state=store.reference(value)
            if QMessageBox.question(iface.mainWindow(),'Supprimer un référencement AH',
                f'Supprimer la section {name} ({start:.6f}–{end:.6f}) ?\n'
                'Le parent AH et le cours d’eau seront conservés. Cette suppression est définitive.',
                QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes:
                ensure_saved(layer)
                store.delete(value,revision)
                refresh(layer)
            return
        else:
            raise ValueError('Action de référencement inconnue.')
        dialog.show()
        return dialog
    except Exception as exc:
        iface.messageBar().pushMessage('Sections AH',str(exc),level=Qgis.Warning,duration=15)
        return None


def close_dialogs():
    """Plugin unload: cancel open confirmations, never commit any layer."""
    for dialog in list(_dialogs):
        dialog.reject()
    for layer in list(QgsProject.instance().mapLayers().values()):
        if layer.customProperty(TEMPORARY,False):
            QgsProject.instance().removeMapLayer(layer.id())
