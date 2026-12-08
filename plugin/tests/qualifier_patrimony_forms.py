"""Recette automatisée des véritables formulaires dans QGIS Desktop."""
import os
from pathlib import Path
import traceback


def launch():
    import argparse
    import subprocess
    import tarfile
    import lzma
    from io import BytesIO
    from zipfile import ZipFile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip', type=Path)
    parser.add_argument('sortie', type=Path)
    parser.add_argument('--qgis', default='qgis')
    parser.add_argument('--parcours-seulement', action='store_true', help='Rejouer les parcours complémentaires sans répéter la matrice des sept familles')
    parser.add_argument('--projet-094', type=Path, help='Ouvrir le QGZ extrait du ZIP 0.9.4 avec le plugin actuel')
    args = parser.parse_args()
    output = args.sortie.resolve(); output.mkdir(parents=True, exist_ok=False)
    import hashlib
    (output/'archive-testee.sha256').write_text(hashlib.sha256(args.zip.read_bytes()).hexdigest()+'\n')
    profiles = output / 'profiles'
    profile = profiles / 'profiles/default'
    with ZipFile(args.zip) as package:
        package.extractall(profile / 'python/plugins')
        payload = package.read('gemapi_qgis/resources/montagny.tar.xz')
    demo = output / 'Montagny de recette'; demo.mkdir()
    with tarfile.open(fileobj=BytesIO(lzma.decompress(payload))) as archive:
        archive.extractall(demo, filter='data')
    if args.projet_094:
        with ZipFile(args.projet_094) as old:
            old_payload=old.read('gemapi_qgis/resources/montagny.tar.xz')
        with tarfile.open(fileobj=BytesIO(lzma.decompress(old_payload))) as archive:
            (demo/'prestations_demo.qgz').write_bytes(archive.extractfile('prestations_demo.qgz').read())
    (profile / 'QGIS').mkdir()
    (profile / 'QGIS/QGIS3.ini').write_text(
        '[PythonPlugins]\ngemapi_qgis=true\n[locale]\noverrideFlag=true\nuserLocale=fr_FR\n'
        '[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n')
    env = os.environ.copy(); env['GEMAPI_FORMS_TEST'] = str(output)
    if args.parcours_seulement: env['GEMAPI_FORMS_ROUTES_ONLY']='1'
    subprocess.run([args.qgis, '--nologo', '--noversioncheck', '--profiles-path', str(profiles),
                    '--project', str(demo / 'prestations_demo.qgz'), '--code', str(Path(__file__).resolve())],
                   cwd=output, env=env, check=True, timeout=600)
    if (output/'echec.txt').exists(): raise RuntimeError((output/'echec.txt').read_text(encoding='utf-8'))
    if (output/'erreurs-asynchrones.txt').exists(): raise RuntimeError((output/'erreurs-asynchrones.txt').read_text(encoding='utf-8'))
    assert (output/'resultat.txt').read_text() == 'OK\n'


if __name__ == '__main__' and 'GEMAPI_FORMS_TEST' not in os.environ:
    launch(); raise SystemExit(0)

from qgis.PyQt.QtCore import QMetaObject, Qt, QTimer, QCoreApplication, QEvent, QObject
from qgis.PyQt.QtWidgets import QApplication, QMessageBox
from qgis.core import QgsApplication, QgsProject, QgsDataSourceUri, QgsSettings, Qgis
from qgis.utils import iface

output = Path(os.environ['GEMAPI_FORMS_TEST'])
import faulthandler
fault_log=(output/'trace-native.log').open('w',encoding='utf-8')
faulthandler.enable(file=fault_log)
project = QgsProject.instance()
dialogs = []
results = []
authorization_requests = []
opened_forms = []
python_settings_before = {key:QgsSettings().value(key) for key in ('qgis/enablePythonEmbedded','qgis/enableMacros')}
import sys
def record_async_error(kind,error,tb):
    with (output/'erreurs-asynchrones.txt').open('a',encoding='utf-8') as stream:
        stream.write(''.join(traceback.format_exception(kind,error,tb)))
sys.excepthook = record_async_error


class AuthorizationMonitor(QObject):
    def eventFilter(self, watched, event):
        if event.type() == QEvent.Show and watched.inherits('QgsAttributeForm'):
            from qgis.PyQt import sip
            from qgis.gui import QgsAttributeForm
            form=sip.cast(watched,QgsAttributeForm)
            opened_forms.append({'table':QgsDataSourceUri(form.layer().source()).table(),'mode':int(form.mode())})
        if event.type() == QEvent.Show and isinstance(watched, QMessageBox):
            text = watched.windowTitle() + ' ' + watched.text()
            if 'python' in text.lower():
                authorization_requests.append(text)
                (output/'autorisations-python.txt').write_text('\n'.join(authorization_requests),encoding='utf-8')
                # Refuse, never approve. Any such dialog makes the test fail.
                QTimer.singleShot(0, watched.reject)
        return False


def finish(error=None):
    import json
    mode = QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)
    settings_unchanged = all(QgsSettings().value(key)==val for key,val in python_settings_before.items())
    (output/'securite-python.json').write_text(json.dumps({
        'politique':str(mode),'demandes':len(authorization_requests),
        'nom_politique':'Demander','preautorisation':False,'parametres_inchanges':settings_unchanged,'details':authorization_requests,
        'formulaires_affiches':opened_forms},ensure_ascii=False,indent=2),encoding='utf-8')
    if authorization_requests or mode != Qgis.PythonEmbeddedMode.Ask or not settings_unchanged:
        error = (error or '') + '\nPolitique Python modifiée ou demande d’autorisation détectée.'
    (output / ('echec.txt' if error else 'resultat.txt')).write_text(error or 'OK\n', encoding='utf-8')
    for dialog in dialogs:
        dialog.reject(); dialog.deleteLater()
    dialogs.clear()
    QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
    for layer in project.mapLayers().values():
        if hasattr(layer, 'isEditable') and layer.isEditable(): layer.rollBack()
    iface.mapCanvas().stopRendering(); iface.actionPan().trigger()
    project.setDirty(False)
    QgsApplication.taskManager().cancelAll()
    wait_close()


def wait_close(attempt=0):
    if QgsApplication.taskManager().countActiveTasks():
        tasks=QgsApplication.taskManager()
        (output/'taches-fermeture.txt').write_text('\n'.join(t.description() for t in tasks.activeTasks()),encoding='utf-8')
        tasks.cancelAll()  # Includes jobs queued by closing our last relation/table.
        if attempt == 120:
            (output/'echec.txt').write_text('Tâches actives après 60 s', encoding='utf-8'); return
        QTimer.singleShot(500, lambda: wait_close(attempt+1)); return
    QMetaObject.invokeMethod(iface.mainWindow(), 'close', Qt.QueuedConnection)


def run():
    try:
        from gemapi_qgis.patrimony_forms import ParentSelector, ParentInterface, value, parent_rows
        from gemapi_qgis.linked_objects import SUPPORTS, AUTONOMOUS, CLASSIFICATION
        from gemapi_qgis.record import TARGETS
        from gemapi_qgis.spatialite import connect
        from qgis.core import QgsVectorLayerUtils, QgsFeatureRequest, NULL
        from qgis.gui import QgsAttributeEditorContext
        from qgis.PyQt.QtWidgets import QWidget
        from contextlib import closing
        import json
        original_accept = ParentInterface.acceptChanges
        def traced_accept(controller,feature):
            result = original_accept(controller,feature)
            with (output/'validation.log').open('a',encoding='utf-8') as stream:
                stream.write(str((controller.selector.table,result,controller.selector.family.currentData(),
                                  controller.selector.parent_object.currentData(),
                                  dict(zip(feature.fields().names(),map(str,feature.attributes())))))+'\n')
            return result
        ParentInterface.acceptChanges = traced_accept
        import gemapi_qgis
        assert 'profiles' in Path(gemapi_qgis.__file__).parts
        # Scoped to this new --profiles-path tree. Never touch the user's profile.
        assert Path(QgsApplication.qgisSettingsDirPath()).resolve().is_relative_to((output/'profiles').resolve())
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        assert all(not l.editFormConfig().initFunction() for l in project.mapLayers().values() if hasattr(l,'editFormConfig'))
        database = Path(project.fileName()).parent/'montagny.sqlite'

        def layer_for(table):
            return next(l for l in project.mapLayers().values()
                        if QgsDataSourceUri(l.source()).table() == table
                        and any(f.hasGeometry() for f in l.getFeatures()))

        def open_form(layer, feature, create=False):
            (output/'etape.txt').write_text('Ouverture '+layer.name()+(' création' if create else ' modification'),encoding='utf-8')
            dialog = iface.getFeatureForm(layer, feature); dialogs.append(dialog)
            selector = dialog.findChild(ParentSelector)
            assert selector is not None, 'Composant absent du formulaire natif'
            if create: selector.form.setMode(QgsAttributeEditorContext.AddFeatureMode)
            dialog.show(); QApplication.processEvents()
            return dialog, selector, selector.form

        def close_form(dialog):
            (output/'etape.txt').write_text('Fermeture '+dialog.windowTitle(),encoding='utf-8')
            dialog.reject(); dialog.deleteLater(); dialogs.remove(dialog)
            # run() is synchronous: processEvents alone does not drain DeferredDelete.
            QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
            QApplication.processEvents()

        def saved(table, uid):
            with closing(connect(database, 'Contrôle indépendant', readonly=True)) as db:
                names = [TARGETS[t].fk for t in SUPPORTS[table]]
                row = db.execute(f'SELECT {",".join(names)},hex(geometry),id FROM {table} WHERE id=?',(uid,)).fetchone()
                assert row
                assert not db.execute('PRAGMA foreign_key_check').fetchall()
                assert not db.execute('SELECT 1 FROM _ecriture').fetchone()
                return row

        def reread(layer, uid):
            return next(layer.getFeatures(QgsFeatureRequest().setFilterExpression(f'"id"=\'{uid}\'')))

        def create_observation(layer, uid, table):
            from qgis.PyQt import sip
            from qgis.PyQt.QtWidgets import QWidget,QDialogButtonBox,QTabWidget
            from qgis.PyQt.QtTest import QTest
            from qgis.gui import QgsRelationEditorWidget,QgsAttributeForm
            if not layer.isEditable(): assert layer.startEditing()
            dialog,selector,form=open_form(layer,reread(layer,uid))
            tab=dialog.findChild(QTabWidget);tab.setCurrentIndex(1)
            editors=[sip.cast(w,QgsRelationEditorWidget) for w in dialog.findChildren(QWidget)
                     if w.inherits('QgsRelationEditorWidget')]
            editor=next(w for w in editors if QgsDataSourceUri(w.relation().referencingLayer().source()).table()=='observations')
            status=[]
            def fill_child():
                try:
                    child=next(w for w in QApplication.topLevelWidgets() if w.isVisible()
                               and w is not dialog and 'Observations' in w.windowTitle())
                    childform=next(sip.cast(w,QgsAttributeForm) for w in child.findChildren(QWidget)
                                   if w.inherits('QgsAttributeForm'))
                    childform.changeAttribute('designation','Recette enfant '+table)
                    buttons=child.findChild(QDialogButtonBox)
                    assert buttons.button(QDialogButtonBox.Ok).isEnabled()
                    child.grab().save(str(output/f'{table}-relation-observation.png'))
                    buttons.button(QDialogButtonBox.Ok).click();status.append(True)
                except Exception:
                    status.append(traceback.format_exc())
                    for w in QApplication.topLevelWidgets():
                        if w.isVisible() and w is not dialog and 'Observations' in w.windowTitle(): w.reject()
            QTimer.singleShot(400,fill_child)
            editor.addFeature()
            QTest.qWait(600)
            assert status==[True],status
            close_form(dialog)
            assert layer.commitChanges(),layer.commitErrors()
            with closing(connect(database,'Contrôle enfant',readonly=True)) as db:
                assert db.execute(f'SELECT count(*) FROM observations WHERE {TARGETS[table].fk}=? AND designation=?',
                                  (uid,'Recette enfant '+table)).fetchone()==(1,)

        for table, supports in (() if os.environ.get('GEMAPI_FORMS_ROUTES_ONLY') else SUPPORTS.items()):
            (output/'progress.txt').write_text(table,encoding='utf-8')
            layer = layer_for(table)
            assert layer.startEditing()
            sample = next(f for f in layer.getFeatures() if f.hasGeometry())
            dialog, selector, form = open_form(layer, sample)
            present = {t: value(sample, TARGETS[t].fk) for t in supports if value(sample,TARGETS[t].fk)}
            if present:
                family, uid = next(iter(present.items()))
                assert selector.family.currentData() == family
                assert selector.parent_object.currentData() == uid
            assert [value(form.currentFormFeature(),TARGETS[t].fk) for t in supports] == [value(sample,TARGETS[t].fk) for t in supports], 'Valeurs restaurées dans les widgets différentes de la fiche'
            form.changeAttribute('commentaire','Modification attributaire sans changer le parent')
            assert form.save()
            dialog.grab().save(str(output/f'{table}-modification.png'))
            close_form(dialog)
            assert layer.commitChanges(),layer.commitErrors()
            assert list(saved(table,sample['id'])[:len(supports)]) == [value(sample,TARGETS[t].fk) for t in supports]
            assert layer.startEditing()

            attr = {layer.fields().indexOf(CLASSIFICATION[table][0]): sample[CLASSIFICATION[table][0]],
                    layer.fields().indexOf('designation'): 'Recette formulaire '+table}
            feature = QgsVectorLayerUtils.createFeature(layer, sample.geometry(), attr)
            uid = feature['id']
            dialog, selector, form = open_form(layer, feature, True)
            assert selector.family.currentData() is None
            dialog.grab().save(str(output/f'{table}-creation-avant.png'))
            assert not selector.validate(form.currentFormFeature())
            before_count=layer.featureCount();form.save()
            assert layer.featureCount()==before_count, 'Création sans parent enregistrée'
            selector.family.setCurrentIndex(selector.family.findData(supports[0]))
            assert selector.parent_object.currentData() is None
            assert all(value(form.currentFormFeature(), TARGETS[t].fk) is None for t in supports), [(TARGETS[t].fk, repr(form.currentFormFeature()[TARGETS[t].fk]), str(type(form.currentFormFeature()[TARGETS[t].fk]))) for t in supports]
            dialog.grab().save(str(output/f'{table}-famille-seule.png'))
            selector.parent_object.setCurrentIndex(1)
            selected = selector.parent_object.currentData(); assert selected
            QApplication.processEvents()
            from qgis.PyQt.QtWidgets import QDialogButtonBox
            assert dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).isEnabled(), selector.message.text()
            dialog.grab().save(str(output/f'{table}-creation-apres.png'))
            assert selector.validate(form.currentFormFeature()), 'État courant invalide après sélection'
            before_count=layer.featureCount()
            assert form.save(), 'Création refusée'
            assert layer.featureCount()==before_count+1, (form.mode(),form.editable(),selector.message.text(), layer.dataProvider().lastError(),feature.geometry().asWkt()[:300],layer.commitErrors())
            close_form(dialog)
            assert layer.commitChanges(), layer.commitErrors()
            initial = saved(table,uid)
            assert initial[0] == selected and all(v is None for v in initial[1:len(supports)])
            geometry = initial[-2]

            assert layer.startEditing()
            dialog, selector, form = open_form(layer, reread(layer, uid))
            assert selector.family.currentData() == supports[0] and selector.parent_object.currentData() == selected
            if selector.parent_object.count() > 2:
                selector.parent_object.setCurrentIndex(2)
                assert form.save()
                assert sum(value(form.currentFormFeature(),TARGETS[t].fk) is not None for t in supports)==1
            selector.family.setCurrentIndex(selector.family.findData(supports[1]))
            assert selector.parent_object.currentData() is None
            assert all(value(form.currentFormFeature(),TARGETS[t].fk) is None for t in supports)
            assert not selector.validate(form.currentFormFeature())
            form.save()
            assert value(reread(layer,uid),TARGETS[supports[0]].fk) is not None
            selector.parent_object.setCurrentIndex(1)
            changed = selector.parent_object.currentData(); assert changed
            assert form.save()
            close_form(dialog)
            assert layer.commitChanges(), layer.commitErrors()
            after = saved(table,uid)
            assert after[1] == changed and all(v is None for i,v in enumerate(after[:len(supports)]) if i!=1)
            assert after[-2] == geometry

            assert layer.startEditing()
            dialog, selector, form = open_form(layer, reread(layer, uid))
            selector.parent_object.addItem('Parent inexistant de recette', '00000000-0000-0000-0000-000000000000')
            selector.parent_object.setCurrentIndex(selector.parent_object.count()-1)
            assert not selector.validate(form.currentFormFeature()), 'Parent inexistant accepté'
            form.save()
            assert value(reread(layer,uid),TARGETS[supports[1]].fk)==changed
            close_form(dialog)
            dialog, selector, form = open_form(layer, reread(layer, uid))
            selector.family.setCurrentIndex(selector.family.findData(supports[0]))
            selector.parent_object.setCurrentIndex(1)
            close_form(dialog)  # Cancel must leave both data and geometry intact.
            assert layer.commitChanges(), layer.commitErrors()
            assert saved(table,uid) == after
            if table in AUTONOMOUS:
                assert layer.startEditing()
                dialog, selector, form = open_form(layer, reread(layer,uid))
                selector.family.setCurrentIndex(selector.family.findData('autonomous'))
                assert form.save();close_form(dialog)
                assert layer.commitChanges(), layer.commitErrors()
                row = saved(table,uid)
                assert all(v is None for v in row[:len(supports)]) and row[-2]==geometry
                assert layer.startEditing()
                dialog, selector, form = open_form(layer,reread(layer,uid))
                assert selector.family.currentData()=='autonomous';close_form(dialog);layer.rollBack()
            create_observation(layer,uid,table)
            results.append({'famille':table,'creation':True,'relecture_independante':True,
                            'reouverture':True,'changement_famille':True,'annulation':True,
                            'parent_absent_invalide_refuse':True,'geometrie_conservee':True,
                            'autonome':table in AUTONOMOUS,'creation_enfant_relation':True})
            (output/'resultats.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
        # A parent added in the same native group must be usable before COMMIT.
        parent_layer=layer_for('ah_ouvrage');assert parent_layer.startEditing()
        parent_sample=next(f for f in parent_layer.getFeatures() if f.hasGeometry())
        parent_feature=QgsVectorLayerUtils.createFeature(parent_layer,parent_sample.geometry(),{
            parent_layer.fields().indexOf('ah_id'):parent_sample['ah_id'],
            parent_layer.fields().indexOf('nom'):'Ouvrage parent en session'})
        assert parent_layer.addFeature(parent_feature)
        parent_uid=parent_feature['id']
        with closing(connect(database,'Parent non validé',readonly=True)) as db:
            assert db.execute('SELECT id FROM ah_ouvrage WHERE id=?',(parent_uid,)).fetchone() is None
        layer=layer_for('parties_physiques')
        sample=next(f for f in layer.getFeatures() if f.hasGeometry())
        feature=QgsVectorLayerUtils.createFeature(layer,sample.geometry(),{
            layer.fields().indexOf('type_partie_id'):sample['type_partie_id'],
            layer.fields().indexOf('designation'):'Enfant du parent en session'})
        dialog,selector,form=open_form(layer,feature,True)
        selector.family.setCurrentIndex(selector.family.findData('ah_ouvrage'))
        index=selector.parent_object.findData(parent_uid);assert index>0
        selector.parent_object.setCurrentIndex(index)
        assert form.save();close_form(dialog)
        assert parent_layer.commitChanges(),parent_layer.commitErrors()
        assert saved('parties_physiques',feature['id'])[1]==parent_uid
        (output/'parent-en-session.txt').write_text('Parent non visible par connexion indépendante avant COMMIT ; enfant et parent enregistrés ensemble.\n',encoding='utf-8')
        from gemapi_qgis.form_layout import STRUCTURAL
        for table in sorted(STRUCTURAL):
            candidates=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table()==table and l.featureCount()]
            layer=next((l for l in candidates if l.isSpatial()),candidates[0])
            for attempt in range(2):
                sample=next(layer.getFeatures())
                feature=sample if attempt==0 else QgsVectorLayerUtils.createFeature(layer,sample.geometry())
                dialog=iface.getFeatureForm(layer,feature);dialogs.append(dialog)
                if attempt:
                    from qgis.gui import QgsAttributeForm
                    from qgis.PyQt import sip
                    childform=next(sip.cast(w,QgsAttributeForm) for w in dialog.findChildren(QWidget) if w.inherits('QgsAttributeForm'))
                    childform.setMode(QgsAttributeEditorContext.AddFeatureMode)
                dialog.show();QApplication.processEvents();dialog.grab().save(str(output/f'{table}-structurant-{attempt}.png'))
                close_form(dialog)

        # Native attribute table in form mode, including persistence.
        from qgis.PyQt import sip
        from qgis.PyQt.QtWidgets import QWidget,QLabel
        from qgis.gui import QgsDualView
        layer=layer_for('parties_physiques');assert layer.startEditing()
        feature=next(f for f in layer.getFeatures() if f.hasGeometry())
        table_dialog=iface.showAttributeTable(layer);dialogs.append(table_dialog)
        screen=table_dialog.screen().availableGeometry()
        table_dialog.resize(min(1080,screen.width()-60),min(760,screen.height()-80))
        dual=next(sip.cast(w,QgsDualView) for w in table_dialog.findChildren(QWidget) if w.inherits('QgsDualView'))
        dual.setView(QgsDualView.AttributeEditor);dual.setCurrentEditSelection([feature.id()])
        QApplication.processEvents()
        selector=dual.findChild(ParentSelector);assert selector is not None
        (output/'dimensions-table.txt').write_text(str((table_dialog.metaObject().className(),
            selector.form.window().metaObject().className(),table_dialog.width(),table_dialog.height())),encoding='utf-8')
        selector.family.setCurrentIndex(selector.family.findData('ah_ouvrage'))
        selector.parent_object.setCurrentIndex(1)
        chosen=selector.parent_object.currentData();assert chosen
        assert dual.saveEditChanges()
        table_dialog.resize(min(1080,screen.width()-60),min(760,screen.height()-80))
        QApplication.processEvents()
        table_dialog.grab().save(str(output/'table-attributaire.png'))
        close_form(table_dialog)
        assert layer.commitChanges(),layer.commitErrors()
        assert saved('parties_physiques',feature['id'])[1]==chosen

        # Edit a patrimonial child inside its real parent relation's native form view.
        from qgis.gui import QgsRelationEditorWidget
        from qgis.PyQt.QtWidgets import QTabWidget
        child=layer_for('parties_physiques');assert child.startEditing()
        child_feature=next(f for f in child.getFeatures() if value(f,'digue_id'))
        digue=layer_for('digues');parent_feature=reread(digue,child_feature['digue_id'])
        parent_dialog=iface.getFeatureForm(digue,parent_feature);dialogs.append(parent_dialog)
        parent_dialog.show();parent_dialog.findChild(QTabWidget).setCurrentIndex(1)
        QApplication.processEvents()
        editors=[sip.cast(w,QgsRelationEditorWidget) for w in parent_dialog.findChildren(QWidget) if w.inherits('QgsRelationEditorWidget')]
        editor=next(e for e in editors if QgsDataSourceUri(e.relation().referencingLayer().source()).table()=='parties_physiques')
        # Relations use the all-geometries auxiliary layer, not a map variant.
        child_uid=child_feature['id']
        child=editor.relation().referencingLayer();child_feature=reread(child,child_uid)
        editor.setViewMode(QgsDualView.AttributeEditor)
        child_dual=next(sip.cast(w,QgsDualView) for w in editor.findChildren(QWidget) if w.inherits('QgsDualView'))
        child_dual.setCurrentEditSelection([child_feature.id()]);QApplication.processEvents()
        child_selector=child_dual.findChild(ParentSelector);assert child_selector is not None
        assert child_selector.family.currentData()=='digues'
        assert child_selector.parent_object.currentData()==child_feature['digue_id']
        child_selector.family.setCurrentIndex(child_selector.family.findData('ah_ouvrage'))
        child_selector.parent_object.setCurrentIndex(1)
        child_chosen=child_selector.parent_object.currentData();assert child_chosen
        assert child_dual.saveEditChanges()
        close_form(parent_dialog)
        assert child.commitChanges(),child.commitErrors()
        assert saved('parties_physiques',child_feature['id'])[1]==child_chosen
        (output/'relation-patrimoniale.txt').write_text('Digue → partie physique : modification du rattachement depuis le formulaire de relation, relue indépendamment.\n',encoding='utf-8')

        # Reopen the project and exercise QGIS identify mode on the saved object.
        path=project.fileName();assert project.write();assert project.read(path)
        layer=layer_for('parties_physiques');assert layer.startEditing()
        dialog,selector,form=open_form(layer,reread(layer,feature['id']))
        form.setMode(QgsAttributeEditorContext.IdentifyMode)
        assert selector.isEnabled()
        assert selector.family.currentData()=='ah_ouvrage'
        dialog.grab().save(str(output/'identification-apres-reouverture.png'))
        from qgis.utils import unloadPlugin,loadPlugin,startPlugin
        from qgis.gui import QgsGui
        from gemapi_qgis.form_layout import PARENT_WIDGET
        factory=QgsGui.editorWidgetRegistry().factories()[PARENT_WIDGET]
        registry_count=len(QgsGui.editorWidgetRegistry().factories())
        assert unloadPlugin('gemapi_qgis')
        assert not selector.isEnabled() and not selector.validate(form.currentFormFeature())
        dialog.grab().save(str(output/'extension-desactivee-fiche-ouverte.png'))
        old_dialog,old_selector,old_form=dialog,selector,form
        dialog=iface.getFeatureForm(layer,next(layer.getFeatures()));dialogs.append(dialog)
        dialog.show();QApplication.processEvents()
        assert dialog.findChild(ParentSelector) is None
        assert any('Le rattachement nécessite' in w.text() and w.isVisible() for w in dialog.findChildren(QLabel))
        dialog.grab().save(str(output/'extension-desactivee-notice.png'))
        close_form(dialog)
        assert loadPlugin('gemapi_qgis') and startPlugin('gemapi_qgis')
        assert not old_selector.isEnabled() and not old_selector.validate(old_form.currentFormFeature())
        close_form(old_dialog);layer.rollBack()
        for attempt in range(3):
            from gemapi_qgis.patrimony_forms import ParentSelector as CurrentSelector,ParentWrapper
            assert QgsGui.editorWidgetRegistry().factories()[PARENT_WIDGET] is factory
            assert factory.builder is ParentWrapper
            assert len(QgsGui.editorWidgetRegistry().factories())==registry_count
            assert layer.startEditing()
            dialog=iface.getFeatureForm(layer,reread(layer,feature['id']));dialogs.append(dialog)
            dialog.show();QApplication.processEvents()
            current=dialog.findChild(CurrentSelector);assert current is not None
            assert current.family.currentData()=='ah_ouvrage' and current.parent_object.currentData()==chosen
            current.form.changeAttribute('commentaire','Après rechargement '+str(attempt))
            assert current.form.save();close_form(dialog)
            assert layer.commitChanges(),layer.commitErrors()
            assert saved('parties_physiques',feature['id'])[1]==chosen
            if attempt<2:
                assert unloadPlugin('gemapi_qgis') and loadPlugin('gemapi_qgis') and startPlugin('gemapi_qgis')
        (output/'parcours-complementaires.txt').write_text('7 structurants ; table attributaire avec persistance ; mode identification ; réouverture ; désactivation et rechargement.\n',encoding='utf-8')
        finish()
    except Exception:
        finish(traceback.format_exc())


authorization_monitor = AuthorizationMonitor()
QApplication.instance().installEventFilter(authorization_monitor)
QTimer.singleShot(1800, run)
