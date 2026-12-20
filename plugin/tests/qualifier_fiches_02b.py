"""Comparaison Desktop des quatre vues de prestations, quatre onglets, trois hauteurs."""
import os,sys,json,time,traceback
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QScrollArea,QTextEdit,QPlainTextEdit
from gemapi_qgis.form_catalog import PRESTATION_VIEWS
from gemapi_qgis.spatialite import connect
from contextlib import closing

def tick():settle();QTest.qWait(160);settle()
def run():
    try:
        step('Début du parcours')
        path=out/'Montagny de recette/montagny.sqlite'
        assert project.read(str(path.parent/'prestations_demo.qgz'));tick()
        step('Projet chargé')
        plugin=utils.plugins['gemapi_qgis'];version=utils.pluginMetadata('gemapi_qgis','version')
        new=tuple(map(int,version.split('.'))) >= (0,9,14)
        report.update(version=version,mesures=[])
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as db:
            before=db.execute('SELECT * FROM prestations ORDER BY id').fetchall()
            photos={r[0] for r in db.execute('SELECT storage_key FROM photos')}
            for table in PRESTATION_VIEWS:
                step(table)
                layer=layer_for(table);assert layer.readOnly() and not layer.startEditing()
                features=sorted(layer.getFeatures(),key=lambda f:-sum(f[k] in photos for k in ('photo_1','photo_2')))
                started=time.perf_counter();d=iface.getFeatureForm(layer,features[0]);d.show();tick()
                opening=(time.perf_counter()-started)*1000
                form=plugin._forms_presentation.forms[sip.unwrapinstance(d.attributeForm())]
                details=form._gemapi_details;tabs=tabs_of(form)
                names=[tabs.tabText(i) for i in range(tabs.count())]
                assert names==['Fiche','Photographies','Géométrie et mesures','Traçabilité'],names
                measurements=[]
                for height in (600,740,900):
                    d.resize(1080,height);tick()
                    for tab in names:
                        select(tabs,tab);tick()
                        step(f'{table} {height} {tab}')
                        if new:
                            assert tabs.height()>form.height()*.80,(table,tab,tabs.height(),form.height())
                            assert details.banner.isVisibleTo(form)
                            assert 'href=' not in details.banner.label.text()
                            assert 'lecture seule' in details.banner.label.text().casefold()
                        measurements.append({'hauteur_fenetre':d.height(),'onglet':tab,'hauteur_onglets':tabs.height(),
                                             'hauteur_formulaire':form.height(),'scrolls_visibles':sum(w.isVisibleTo(form) for w in form.findChildren(QScrollArea))})
                        if table=='qgis_prestations_fiches' and height in (600,900):grab(d,f'prestations-{height}-{names.index(tab)}')
                    if height==740:
                        select(tabs,'Fiche');grab(d,table)
                report['mesures'].append({'couche':table,'ouverture_ms':opening,'dimensions':measurements})
                close(d)
            # La section montre sa désignation physique et sa mesure distincte.
            layer=layer_for('ah_sections');d=iface.getFeatureForm(layer,next(layer.getFeatures()));d.show();tick()
            select(tabs_of(d.attributeForm()),'Fiche');d.resize(940,720);tick();grab(d,'section-ah')
            if new:
                assert 'gemapi_section' not in layer.fields().names()
                idx=layer.fields().indexOf('longueur_m_numerique');assert idx>=0 and layer.editFormConfig().readOnly(idx)
            close(d)
            assert before==db.execute('SELECT * FROM prestations ORDER BY id').fetchall()
        assert not errors,errors
        assert not report['demandes_python'],report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run)
