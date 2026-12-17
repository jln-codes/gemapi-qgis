"""Création depuis les relations : outil existant, formulaire natif, validation explicite."""
import os,sys,json,traceback
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from contextlib import closing
from unittest.mock import patch
from qgis.PyQt.QtWidgets import QInputDialog,QDialogButtonBox
from qgis.core import QgsGeometry,QgsCoordinateTransform,QgsPointXY,QgsWkbTypes
from gemapi_qgis.spatialite import connect
from gemapi_qgis.linked_objects import SUPPORTS
from gemapi_qgis.record import TARGETS

def tick():
    settle()
    from qgis.PyQt.QtTest import QTest
    QTest.qWait(80);settle()

def run():
    try:
        path=out/'Montagny de recette/montagny.sqlite'
        assert project.read(str(path.parent/'prestations_demo.qgz'));tick()
        plugin=utils.plugins['gemapi_qgis']
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        report['cas']=[]
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as reader:
            for child,parent in [(t,'digues') for t in SUPPORTS]+[('digues','systemes'),('ah_sections','ah')]:
                parent_layer=layer_for(parent);parent_feature=next(parent_layer.getFeatures());parent_uid=str(parent_feature['id'])
                d=iface.getFeatureForm(parent_layer,parent_feature);d.show();tick()
                f=plugin._forms_presentation.forms.get(sip.unwrapinstance(d.attributeForm()),d.attributeForm())
                panel=f._gemapi_relations;select(tabs_of(f),'Relations')
                panel.family.setCurrentIndex(panel.family.findData(child));tick()
                variants=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table()==child and l.isSpatial()]
                expected=next(l for l in variants if l.featureCount())
                label={0:'Ponctuel',1:'Linéaire',2:'Surfacique'}[expected.geometryType()]
                sample=next(expected.getFeatures())
                # Un brouillon antérieur doit rester en transaction, sans validation implicite.
                assert parent_layer.startEditing()
                assert parent_layer.changeAttributeValue(parent_feature.id(),parent_layer.fields().indexOf('designation'),'Brouillon conservé')
                before=reader.execute(f'SELECT count(*) FROM {child}').fetchone()[0]
                with patch.object(QInputDialog,'getItem',return_value=(label,True)):panel.create.click()
                tick();capture=panel.capture;assert capture and capture.active,child
                layer=next(l for l in variants if l.geometryType()==expected.geometryType())
                geometry=QgsGeometry(sample.geometry());geometry.convertToSingleType()
                points=([geometry.asPoint()] if geometry.type()==0 else geometry.asPolyline() if geometry.type()==1 else geometry.asPolygon()[0][:-1])
                transform=QgsCoordinateTransform(layer.crs(),capture.source_crs,project)
                capture.tool.vertices=[transform.transform(QgsPointXY(p)) for p in points]
                capture.tool._draw_preview();tick()
                state={}
                def complete_form():
                    try:
                        modal=QApplication.activeModalWidget()
                        assert modal is not None and modal.inherits('QgsAttributeDialog'),str(modal)
                        modal=sip.cast(modal,QgsAttributeDialog);form=modal.attributeForm()
                        assert form.layer() is layer,(child,form.layer().name(),layer.name())
                        assert str(form.feature()[TARGETS[parent].fk if parent in TARGETS else 'systeme_endiguement_id' if parent=='systemes' else 'ah_id'])==parent_uid
                        if child in SUPPORTS:
                            selector=form.findChild(QComboBox,'gemapi_parent_family')
                            state['selecteur']=selector is not None
                        excluded={'id','version','cree_le','modifie_par','date_modification','geometry','geom','geom_reference','geom_points','geom_lignes','geom_polygones','longueur_m','longueur_m_numerique'}
                        excluded.update(t.fk for t in TARGETS.values());excluded.update(('ah_id','systeme_endiguement_id'))
                        for field in layer.fields():
                            name=field.name()
                            if name not in excluded and name in sample.fields().names() and layer.fields().fieldOrigin(layer.fields().indexOf(name))!=4:
                                form.changeAttribute(name,sample[name])
                        form.changeAttribute('designation','Création native depuis parent '+child)
                        tick();grab(modal,'creation-'+child)
                        state['uid']=str(form.feature()['id'])
                        buttons=modal.findChild(QDialogButtonBox)
                        buttons.button(QDialogButtonBox.Ok).click()
                    except Exception:
                        state['error']=traceback.format_exc()
                        modal=QApplication.activeModalWidget()
                        if modal is not None:modal.reject()
                QTimer.singleShot(100,complete_form)
                capture.tool._complete();tick()
                assert 'error' not in state,state
                assert reader.execute(f'SELECT count(*) FROM {child}').fetchone()[0]==before,child
                assert parent_layer.isEditable() and parent_layer.isModified()
                assert parent_layer.getFeature(parent_feature.id())['designation']=='Brouillon conservé'
                assert parent_layer.commitChanges(),parent_layer.commitErrors()
                fk=TARGETS[parent].fk if parent in TARGETS else 'systeme_endiguement_id' if parent=='systemes' else 'ah_id'
                saved=reader.execute(f'SELECT id,{fk} FROM {child} WHERE designation=?',('Création native depuis parent '+child,)).fetchall()
                assert len(saved)==1 and saved[0][1]==parent_uid,(child,state,saved)
                if child in SUPPORTS:
                    for other in SUPPORTS[child]:
                        if other!=parent:assert reader.execute(f'SELECT {TARGETS[other].fk} FROM {child} WHERE id=?',(saved[0][0],)).fetchone()==(None,)
                # L'annulation du dessin ne crée pas d'entité et ne termine pas le brouillon.
                assert parent_layer.startEditing()
                with patch.object(QInputDialog,'getItem',return_value=(label,True)):panel.create.click()
                assert panel.capture;panel.capture.cancel();tick()
                assert parent_layer.isEditable();assert parent_layer.rollBack()
                report['cas'].append({'famille':child,'parent':parent,'parent_prerempli':True,'persistance_independante':True,'brouillon_preserve':True,'annulation_capture':True})
                close(d)
            assert not reader.execute('PRAGMA foreign_key_check').fetchall()
        assert not errors,errors
        assert not report['demandes_python'],report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        for layer in project.mapLayers().values():
            if layer.isEditable():layer.rollBack()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run)
