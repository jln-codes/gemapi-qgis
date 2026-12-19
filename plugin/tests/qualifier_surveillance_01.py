"""Recette QGIS Desktop installée depuis le ZIP, profil vierge sans préautorisation."""
import os,sys
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    if '--volume' in sys.argv:
        sys.argv.remove('--volume');os.environ['GEMAPI_SURVEILLANCE_VOLUME']='1'
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtCore import QPoint
from qgis.PyQt.QtWidgets import QDialogButtonBox
from unittest.mock import patch
import faulthandler
crash_log=(out/'crash.txt').open('w')
faulthandler.enable(crash_log)


def measured(name,operation):
    before=time.perf_counter();value=operation();report['secondes'][name]=time.perf_counter()-before;return value


def run_surveillance():
    try:
        if os.environ.get('GEMAPI_SURVEILLANCE_VOLUME')=='1':
            from gemapi_qgis.spatialite import connect,transaction
            from gemapi_qgis.spatialite_operations import insert
            from uuid import uuid4
            with closing(connect(out/'Montagny de recette/montagny.sqlite','Charge fictive')) as db:
                parent=db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0]
                geometry=db.execute('SELECT MakePoint(850000,6500000,2154)').fetchone()[0]
                with transaction(db):
                    for index in range(3000):
                        disorder=str(uuid4());insert(db,'desordres',{'date_debut':'2025-01-01','id':disorder,'digue_id':parent,'designation':f'ZZZ Désordre fictif {index:05}','geometry':geometry})
                    for index in range(5000):
                        insert(db,'observations',{'desordre_id':disorder,'date_observation':'2026-12-10','designation':f'Passage fictif {index:05}'})
                from gemapi_qgis.feature_details import history
                measured('historique_5000_observations',lambda:history(db,disorder))
            report['charge']={'desordres_ajoutes':3000,'observations_ajoutees':5000}
        assert project.read(str(out/'Montagny de recette/prestations_demo.qgz'));settle()
        plugin=utils.plugins['gemapi_qgis'];plugin.show_dialog();settle();grab(plugin.home,'accueil')
        home=measured('ouverture_module',plugin.show_surveillance);settle();assert home is not None,errors
        grab(home,'surveillance')
        parent=('digues',home.db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0])
        measured('chargement_patrimoines',lambda:home.scope.set_parent(parent))
        home.refresh();grab(home,'selection-patrimoine')
        form=measured('ouverture_formulaire',lambda:home.launch('desordres',parent=home.scope.value()));settle();assert form is not None,home.message.text()
        assert not home.isVisible(),'La liste doit s’effacer pendant la saisie et la capture.'
        assert form.parent_selector.value()==parent
        form.attributes.fields['designation'].setText('Érosion fictive — recette Surveillance')
        grab(form,'signalement')
        canvas=iface.mapCanvas();canvas.setDestinationCrs(__import__('qgis.core',fromlist=['QgsCoordinateReferenceSystem']).QgsCoordinateReferenceSystem('EPSG:3857'))
        form.tabs.setCurrentIndex(1);form.draw.click();settle();assert form.capture is not None
        grab(iface.mainWindow(),'capture-geometrique')
        pos=QPoint(canvas.viewport().width()//2,canvas.viewport().height()//2)
        QTest.mouseClick(canvas.viewport(),Qt.LeftButton,pos=pos);settle();assert form.geometry is not None,form.message.text()
        assert form.capture is None
        form.initial.setChecked(True);form.tabs.setCurrentIndex(2)
        form.observation.fields['designation'].setText('Première inspection fictive')
        form.observation.fields['observateur'].setText('Gestionnaire de recette')
        assert form.observation.values()['urgence_id']=='RefUrgence:99';grab(form,'observation-initiale')
        # Le dossier externe reste intact, l’import est réellement effectué lors du Save.
        import shutil
        external=out/'originaux';external.mkdir()
        images=[]
        for source in sorted((out/'Montagny de recette/photos').glob('*.jpg'))[:3]:
            target=external/source.name;shutil.copyfile(source,target);images.append(str(target))
        hashes={name:sha256(Path(name).read_bytes()).hexdigest() for name in images}
        measured('preparation_photographies',lambda:form.photos.add_files(images))
        form.photos.editor.fields['commentaire'].setPlainText('Vue de contrôle fictive')
        form.tabs.setCurrentIndex(form.photos_index);grab(form,'photographies-multiples')
        measured('enregistrement_combine',form.save);settle();assert form.committed,form.message.text()
        uid=form.uid;path=form.db.path
        from gemapi_qgis.spatialite import connect
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as check:
            obs=check.execute('SELECT id FROM observations WHERE desordre_id=?',(uid,)).fetchone()[0]
            assert check.execute('SELECT count(*) FROM photos WHERE observation_id=?',(obs,)).fetchone()[0]==3
            assert check.execute('SELECT digue_id,ST_SRID(geometry) FROM desordres WHERE id=?',(uid,)).fetchone()==(parent[1],2154)
            before=check.execute('SELECT geometry FROM desordres WHERE id=?',(uid,)).fetchone()[0]
        form.tabs.setCurrentIndex(form.history_index);measured('actualisation_historique',form.refresh);grab(form,'historique-initial')
        form.tabs.setCurrentIndex(form.gallery_index);grab(form,'galerie-initiale');close(form)
        assert home.isVisible()
        measured('selection_desordre',home.refresh)
        home.search.setText('Érosion fictive — recette Surveillance');home.reset()
        for i in range(home.list.count()):
            if home.list.item(i).data(Qt.UserRole)==uid:home.list.setCurrentRow(i);break
        observed=home.add_observation();settle();assert observed.parent_selector.value()==('desordres',uid)
        observed.attributes.fields['designation'].setText('Deuxième inspection fictive')
        observed.tabs.setCurrentIndex(observed.history_index);grab(observed,'observer-desordre-existant')
        observed.tabs.setCurrentIndex(0);observed.save();assert observed.committed,observed.message.text();second=observed.uid;close(observed)
        edit=home.launch('desordres',uid=uid);edit.attributes.fields['commentaire'].setPlainText('Précision attributaire')
        edit.save();assert edit.committed,edit.message.text();edit.tabs.setCurrentIndex(edit.history_index);grab(edit,'historique-actualise');close(edit)
        correction=home.launch('observations',uid=obs);correction.attributes.fields['designation'].setText('Premier passage corrigé')
        correction.photos.add_files(images[:1]);correction.save();assert correction.committed,correction.message.text()
        correction.tabs.setCurrentIndex(correction.gallery_index);grab(correction,'galerie-actualisee');close(correction)
        visit=home.launch('observations',parent=home.scope.value());visit.attributes.fields['designation'].setText('Visite sans désordre fictif');grab(visit,'visite-directe')
        visit.save();assert visit.committed,visit.message.text();visit_id=visit.uid;close(visit)
        # Annulation, parent absent, verrou natif et révision concurrente.
        draft=home.launch('desordres',parent=home.scope.value());draft.attributes.fields['designation'].setText('À annuler')
        with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):close(draft)
        invalid=home.launch('observations');invalid.save();assert not invalid.committed;assert 'rattachement' in invalid.message.text()
        close(invalid)
        locked=home.launch('observations',parent=home.scope.value());layer=home.anchor;assert layer.startEditing()
        locked.save();assert not locked.committed;assert 'éditions QGIS' in locked.message.text();layer.rollBack();close(locked)
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as check:
            assert check.execute('SELECT geometry FROM desordres WHERE id=?',(uid,)).fetchone()[0]==before
            assert check.execute('SELECT count(*) FROM observations WHERE desordre_id=?',(uid,)).fetchone()[0]==2
            assert check.execute('SELECT digue_id,desordre_id FROM observations WHERE id=?',(visit_id,)).fetchone()==(parent[1],None)
            assert check.execute('SELECT count(*) FROM photos WHERE observation_id=?',(obs,)).fetchone()[0]==4
            assert check.execute('SELECT count(*) FROM desordres WHERE designation=?',('À annuler',)).fetchone()[0]==0
            assert not check.execute('PRAGMA foreign_key_check').fetchall()
        assert hashes=={name:sha256(Path(name).read_bytes()).hexdigest() for name in images}
        # Lignes et surfaces capturées sur le vrai canevas, ajout d’une partie et Échap.
        for kind in ('line','polygon'):
            shape=home.launch('desordres',parent=home.scope.value());shape.kind.setCurrentIndex(shape.kind.findData(kind))
            shape.tabs.setCurrentIndex(1);shape.draw.click();settle()
            points=[QPoint(pos.x()-120,pos.y()-80),QPoint(pos.x()-50,pos.y()-80)]
            if kind=='polygon':points.append(QPoint(pos.x()-50,pos.y()-20))
            for point in points:QTest.mouseClick(canvas.viewport(),Qt.LeftButton,pos=point)
            if kind=='line':grab(iface.mainWindow(),'capture-geometrique')
            QTest.mouseClick(canvas.viewport(),Qt.RightButton,pos=points[-1]);settle()
            assert shape.geometry is not None,shape.message.text()
            original=shape.geometry.asWkt();shape.draw.click();settle();QTest.keyClick(canvas.viewport(),Qt.Key_Escape);settle()
            assert shape.geometry.asWkt()==original
            if kind=='line':
                shape.append.click();settle()
                for point in (QPoint(pos.x()+50,pos.y()+20),QPoint(pos.x()+120,pos.y()+20)):
                    QTest.mouseClick(canvas.viewport(),Qt.LeftButton,pos=point)
                QTest.mouseClick(canvas.viewport(),Qt.RightButton,pos=point);settle()
                assert shape.geometry.isMultipart(),shape.message.text()
            shape.save();assert shape.committed,shape.message.text();close(shape)
        # Entrées fiches/relations et actions enregistrées, avec la politique Python habituelle.
        from gemapi_qgis.suivi import ouvrir
        from gemapi_qgis.session_data import business_table
        parent_layer=next(layer for layer in project.mapLayers().values() if layer.providerType()=='spatialite' and business_table(QgsDataSourceUri(layer.source()))=='digues')
        direct=ouvrir(iface,parent_layer.id(),parent[1],'visiter');assert direct.parent_selector.value()==parent;close(direct)
        from gemapi_qgis.form_relations import request_equal
        native=iface.getFeatureForm(parent_layer,next(parent_layer.getFeatures(request_equal('id',parent[1]))));native.show();settle()
        QTest.qWait(150);settle();grab(native,'fiche-patrimoine-entrees')
        native_form=plugin._forms_presentation.forms.get(sip.unwrapinstance(native.attributeForm()),native.attributeForm())
        panel=native_form._gemapi_relations
        select(panel.tabs,'Relations');panel.family.setCurrentIndex(panel.family.findData('observations'))
        from gemapi_qgis.surveillance import _dialogs,SurveillanceDialog
        rationalized=tuple(map(int,utils.pluginMetadata('gemapi_qgis','version').split('.'))) >= (0,9,13)
        if rationalized:
            assert not panel.create.isVisible()
            assert not native_form._gemapi_details.surveillance_buttons
        else:
            existing=set(_dialogs);panel.create.click();settle()
            child=next(d for d in _dialogs-existing if isinstance(d,SurveillanceDialog))
            assert not native.isVisible()
            assert child.parent_selector.value()==parent;close(child)
            existing=set(_dialogs);native_form._gemapi_details.surveillance_buttons[0].click();settle()
            child=next(d for d in _dialogs-existing if isinstance(d,SurveillanceDialog));assert child.table=='desordres';close(child)
        close(native)
        # Métadonnées d’une photographie existante : référence et fichier préservés.
        photo_layer=next(layer for layer in project.mapLayers().values() if layer.providerType()=='spatialite' and business_table(QgsDataSourceUri(layer.source()))=='photos')
        key,reference,revision=home.db.execute('SELECT id,storage_key,version FROM photos WHERE observation_id=? LIMIT 1',(obs,)).fetchone()
        photo=ouvrir(iface,photo_layer.id(),key,'éditer');photo.fields['designation'].setText('Photographie corrigée');photo.save();settle()
        with closing(connect(path,'Contrôle',readonly=True)) as check:
            record=check.execute('SELECT storage_key,version FROM photos WHERE id=?',(key,)).fetchone()
            assert record[0]==reference and record[1]>revision
        assert (path.parent/reference).is_file()
        report['ecritures_independantes']=True;report['uuid_desordre']=uid
        report['observations_successives']=2;report['photographies']=4
        retired=home.launch('desordres',parent=home.scope.value());retired.attributes.fields['designation'].setText('Brouillon à préserver')
        close(home)
        # Le gestionnaire QGIS recrée une instance lors d’une réactivation.
        assert utils.unloadPlugin('gemapi_qgis');settle()
        assert retired.retired and retired.attributes.fields['designation'].text()=='Brouillon à préserver'
        assert not retired.buttons.button(QDialogButtonBox.Save).isEnabled()
        close(retired)
        assert utils.loadPlugin('gemapi_qgis');assert utils.startPlugin('gemapi_qgis');settle()
        assert len(utils.plugins['gemapi_qgis'].surveillance_actions)==(0 if rationalized else 3)
        assert not errors,errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        # Fermer par l’action QGIS normale ; ne pas forcer l’arrêt du processus.
        from gemapi_qgis.surveillance import _dialogs
        for dialog in tuple(_dialogs):
            if hasattr(dialog,'retire'):dialog.retire()
            dialog.reject()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)


timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run_surveillance)
