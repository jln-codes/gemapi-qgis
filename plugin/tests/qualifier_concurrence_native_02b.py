"""Limite d'une fiche native ancienne et comparaison des éditeurs optimistes conservés."""
import os,sys,json,traceback
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.linear_dialog import LinearDialog
def run():
    try:
        path=out/'Montagny de recette/montagny.sqlite'
        assert project.read(str(path.parent/'prestations_demo.qgz'));settle()
        plugin=utils.plugins['gemapi_qgis'];layer=layer_for('parties_physiques');feature=next(layer.getFeatures());uid=feature['id']
        d=iface.getFeatureForm(layer,feature);d.show();settle();form=d.attributeForm()
        db=connect(path,'Concurrent de qualification')
        with transaction(db):db.execute("UPDATE parties_physiques SET designation='Modification concurrente' WHERE id=?",(uid,))
        assert layer.startEditing();settle();form.setMode(QgsAttributeEditorContext.SingleEditMode)
        form.changeAttribute('designation','Fiche native ancienne');assert form.save();assert layer.commitChanges()
        row=db.execute('SELECT designation,version FROM parties_physiques WHERE id=?',(uid,)).fetchone()
        report['limite_native_reproduite']=row[0]=='Fiche native ancienne'
        assert report['limite_native_reproduite'],('Réévaluer le retrait des éditeurs : la limite native a changé',row)
        close(d)
        # Le même scénario doit être refusé par les deux éditeurs conservés.
        linked=plugin.open_linked('parties_physiques',uid,layer);settle()
        with transaction(db):db.execute("UPDATE parties_physiques SET designation='Nouvelle révision protégée' WHERE id=?",(uid,))
        linked.name.setText('Saisie périmée');linked.save();settle()
        assert db.execute('SELECT designation FROM parties_physiques WHERE id=?',(uid,)).fetchone()==('Nouvelle révision protégée',)
        assert linked.isVisible() and any(word in linked.status.text().casefold() for word in ('modifi','changé')),linked.status.text()
        report['linked_refuse_revision_perimee']=True;grab(linked,'conflit-linked');close(linked)
        for table in ('digues','ah_sections'):
            anchor=layer_for(table);f=next(anchor.getFeatures());key=str(f['id'])
            editor=LinearDialog(iface,anchor,table,key);editor.show();settle()
            with transaction(db):db.execute(f"UPDATE {table} SET designation='Révision linéaire protégée' WHERE id=?",(key,))
            editor.name.setText('Saisie linéaire périmée');editor.save();settle()
            assert db.execute(f'SELECT designation FROM {table} WHERE id=?',(key,)).fetchone()==('Révision linéaire protégée',)
            assert editor.isVisible() and 'modifi' in editor.status.text().casefold(),editor.status.text()
            report[table+'_refuse_revision_perimee']=True;close(editor)
        db.close();assert not errors,errors
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:(out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        for layer in project.mapLayers().values():
            if layer.isEditable():layer.rollBack()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)
QTimer.singleShot(1000,run)
