"""Fiches consultatives, hydrographie et ouvertures répétées au pool QGIS par défaut."""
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
from gemapi_qgis.feature_details import InfoBanner
from gemapi_qgis.linked_objects import SUPPORTS

def tick():settle();QTest.qWait(120);settle()
def run():
    try:
        assert QgsApplication.instance().maxConcurrentConnectionsPerPool()==4
        assert project.read(str(out/'Montagny de recette/prestations_demo.qgz'));tick()
        plugin=utils.plugins['gemapi_qgis'];report.update(version=utils.pluginMetadata('gemapi_qgis','version'),connexions_pool=4,ouvertures=[])
        plugin.show_dialog();tick();grab(plugin.home,'accueil-final');plugin.home.hide()
        for repeat in range(3):
            for table in ('digues','parties_physiques','desordres','observations','photos','cours_eau'):
                layer=layer_for(table);feature=next(layer.getFeatures())
                started=time.perf_counter();dialog=iface.getFeatureForm(layer,feature);dialog.show();tick()
                form=plugin._forms_presentation.forms.get(sip.unwrapinstance(dialog.attributeForm()),dialog.attributeForm())
                dialog.resize(920,720);tick()
                if table in ('desordres','observations','photos'):
                    banner=form.findChild(InfoBanner);assert banner and banner.isVisibleTo(form)
                    assert 'lecture seule' in banner.label.text().casefold()
                    assert 'Suivi du patrimoine' in banner.label.text() and 'href=' not in banner.label.text()
                    assert not layer.startEditing()
                    assert not getattr(form._gemapi_details,'surveillance_buttons',[])
                if table=='cours_eau':
                    for field in ('gemapi_cours_composantes','gemapi_cours_qualifie'):
                        index=layer.fields().indexOf(field);assert index>=0 and layer.editFormConfig().readOnly(index)
                report['ouvertures'].append(dict(famille=table,iteration=repeat+1,ms=round((time.perf_counter()-started)*1000,2)))
                if repeat==0:
                    grab(dialog,table+'-consultation')
                    tabs=tabs_of(form)
                    if table in ('desordres','observations'):
                        select(tabs,'Historique' if table=='desordres' else 'Photographies');tick();grab(dialog,table+'-documentation')
                close(dialog)
        catalogues=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table() in SUPPORTS and not l.isSpatial()]
        assert len(catalogues)==5 and all(not l.readOnly() for l in catalogues)
        dialog=iface.showAttributeTable(catalogues[0]);tick();grab(dialog,'catalogue-patrimonial');close(dialog)
        assert not errors,errors
        assert not report['demandes_python'],report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run)
