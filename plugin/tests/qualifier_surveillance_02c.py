"""Parcours Surveillance complets dans QGIS Desktop installé, pool par défaut."""
import os,sys,json,traceback,shutil
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    if '--avant-verrouillage' in sys.argv:
        sys.argv.remove('--avant-verrouillage');os.environ['GEMAPI_02C_AVANT_LOCK']='1'
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from unittest.mock import patch
from contextlib import closing
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtCore import QPoint
from qgis.core import QgsApplication
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance import SurveillanceDialog,PhotoDialog,_dialogs

def tick():settle();QTest.qWait(80);settle()
def editor():return next(d for d in _dialogs if isinstance(d,SurveillanceDialog) and not d.committed and not d.retired)
def choose(home,table,uid):
    home.family.setCurrentIndex(home.family.findData(table));home.search.clear();home.reset()
    for i in range(home.list.count()):
        if home.list.item(i).data(Qt.UserRole)==uid:home.list.setCurrentRow(i);return
    raise AssertionError(('Fiche absente de la liste',table,uid))
def remove(home,table,uid):
    choose(home,table,uid)
    with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):home.delete.click()
    tick()

def run():
    try:
        path=out/'Montagny de recette/montagny.sqlite'
        report['connexions_par_pool']=QgsApplication.instance().maxConcurrentConnectionsPerPool()
        assert report['connexions_par_pool']==4
        from gemapi_qgis.session_data import set_local_author
        with closing(connect(path, readonly=True)) as reader:
            author, = reader.execute(
                'SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        set_local_author(path, author)
        assert project.read(str(path.parent/'prestations_demo.qgz'));tick()
        plugin=utils.plugins['gemapi_qgis'];plugin.show_dialog();tick()
        assert plugin.home.prestationsGroup.isVisible() and plugin.home.surveillanceGroup.isVisible()
        grab(plugin.home,'accueil-metier')
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as db:
            parent=('digues',db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0])
            before={table:db.execute(f'SELECT count(*) FROM {table}').fetchone()[0] for table in ('desordres','observations','photos')}
            plugin.home.signalButton.click();tick();form=editor();assert form.table=='desordres'
            form.parent_selector.set_parent(parent);form.attributes.fields['designation'].setText('Désordre fictif PARCOURS-02C')
            form.tabs.setCurrentIndex(1);form.draw.click();tick();canvas=iface.mapCanvas()
            QTest.mouseClick(canvas.viewport(),Qt.LeftButton,pos=QPoint(canvas.viewport().width()//2,canvas.viewport().height()//2));tick()
            assert form.geometry is not None,form.message.text()
            form.initial.setChecked(True);form.observation.fields['designation'].setText('Premier passage 02C')
            external=out/'originaux';external.mkdir();files=[]
            for source in sorted((path.parent/'photos').glob('*.jpg'))[:2]:
                target=external/source.name;shutil.copyfile(source,target);files.append(str(target))
            original_hashes={p:sha256(Path(p).read_bytes()).hexdigest() for p in files}
            form.photos.add_files(files);form.tabs.setCurrentIndex(form.photos_index);grab(form,'signalement-et-photos')
            form.save();assert form.committed,form.message.text();disorder=form.uid
            observation=db.execute('SELECT id FROM observations WHERE desordre_id=?',(disorder,)).fetchone()[0]
            references=dict(db.execute('SELECT id,storage_key FROM photos WHERE observation_id=?',(observation,)))
            assert len(references)==2
            physical={key:(path.parent/ref).read_bytes() for key,ref in references.items()}
            close(form);tick()
            home=plugin.show_surveillance();tick();remove(home,'desordres',disorder)
            assert db.execute('SELECT id FROM desordres WHERE id=?',(disorder,)).fetchone()
            assert 'Suppression refusée' in home.message.text();grab(home,'suppression-refusee')
            choose(home,'desordres',disorder);home.observe.click();tick();form=editor()
            form.attributes.fields['designation'].setText('Deuxième passage 02C');form.save();assert form.committed
            successive=form.uid;close(form)
            assert db.execute('SELECT count(*) FROM observations WHERE desordre_id=?',(disorder,)).fetchone()==(2,)
            choose(home,'desordres',disorder);home.edit.click();tick();form=editor()
            geometry=db.execute('SELECT geometry FROM desordres WHERE id=?',(disorder,)).fetchone()[0]
            form.attributes.fields['commentaire'].setPlainText('Correction attributaire 02C');form.save();assert form.committed
            assert db.execute('SELECT geometry FROM desordres WHERE id=?',(disorder,)).fetchone()==(geometry,)
            close(form)
            choose(home,'observations',observation);home.edit.click();tick();form=editor()
            form.attributes.fields['designation'].setText('Premier passage corrigé 02C');form.save();assert form.committed
            close(form)
            choose(home,'observations',observation);home.edit.click();tick();form=editor()
            form.tabs.setCurrentIndex(form.gallery_index);tick();grab(form,'galerie-et-operations')
            key=next(iter(references));form.registered_photo.setCurrentIndex(form.registered_photo.findData(key))
            form.edit_photo.click();tick();photo=next(d for d in _dialogs if isinstance(d,PhotoDialog))
            photo.attributes.fields['designation'].setText('Photo corrigée 02C')
            photo.attributes.fields['commentaire'].setPlainText('Commentaire de la photographie corrigé sans changer son fichier.')
            grab(photo,'metadonnees-photo');photo.save();tick()
            assert db.execute('SELECT designation,storage_key,observation_id FROM photos WHERE id=?',(key,)).fetchone()==('Photo corrigée 02C',references[key],observation)
            assert (path.parent/references[key]).read_bytes()==physical[key]
            form.edit_photo.click();tick();photo=next(d for d in _dialogs if isinstance(d,PhotoDialog))
            photo.attributes.fields['designation'].setText('Correction annulée')
            with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):photo.reject()
            tick();assert db.execute('SELECT designation FROM photos WHERE id=?',(key,)).fetchone()==('Photo corrigée 02C',)
            for key,ref in references.items():
                form.registered_photo.setCurrentIndex(form.registered_photo.findData(key))
                with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):form.delete_photo.click()
                tick();assert db.execute('SELECT id FROM photos WHERE id=?',(key,)).fetchone() is None
                assert (path.parent/ref).read_bytes()==physical[key]
            grab(form,'galerie-apres-retrait');close(form)
            remove(home,'observations',observation);remove(home,'observations',successive);remove(home,'desordres',disorder)
            assert db.execute('SELECT id FROM desordres WHERE id=?',(disorder,)).fetchone() is None
            close(home);plugin.show_dialog();plugin.home.visitButton.click();tick();form=editor()
            form.parent_selector.set_parent(parent);form.attributes.fields['designation'].setText('Visite directe 02C')
            grab(form,'visite-directe');form.save();assert form.committed;visit=form.uid;close(form)
            assert db.execute('SELECT digue_id,desordre_id FROM observations WHERE id=?',(visit,)).fetchone()==(parent[1],None)
            home=plugin.show_surveillance();remove(home,'observations',visit);close(home)
            # Annulation de création, sans copie ni ligne résiduelle.
            form=plugin.start_surveillance('desordres');form.attributes.fields['designation'].setText('À annuler')
            with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):close(form)
            assert before=={table:db.execute(f'SELECT count(*) FROM {table}').fetchone()[0] for table in before}
            assert original_hashes=={p:sha256(Path(p).read_bytes()).hexdigest() for p in files}
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        operational=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table() in
                     ('desordres','observations','photos','qgis_prestations_fiches','qgis_prestations_carte_points','qgis_prestations_carte_lignes','qgis_prestations_carte_polygones')]
        report['couches_operationnelles']=[{'nom':l.name(),'lecture_seule':l.readOnly()} for l in operational]
        if not os.environ.get('GEMAPI_02C_AVANT_LOCK'):
            assert all(l.readOnly() and not l.startEditing() for l in operational)
        report.update(ecritures_independantes=True,suppressions_sans_cascade=True,fichiers_conserves=True,correction_et_annulation_photos=True)
        assert not errors,errors;assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:(out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        for dialog in tuple(_dialogs):
            if hasattr(dialog,'retire'):dialog.retire()
            dialog.reject()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run)
