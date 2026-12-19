"""Consultation QGIS, couches déplacées et PDF du candidat 914 (sans réseau)."""
from contextlib import closing
import json
import gc
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter
from tempfile import TemporaryDirectory

from qgis.core import QgsApplication, QgsProject, QgsDataSourceUri, QgsFeatureRequest, Qgis
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QCoreApplication,QEvent
from plugin.gemapi_qgis.spatialite import EDITION, connect
from plugin.gemapi_qgis.report_data import build_report_query,prepare_rows,own_totals,distinct_records
from plugin.gemapi_qgis.report_maps import location_layers
from plugin.gemapi_qgis.report_synthetic_portrait import group_layers_and_extent,export_synthetic_portrait_report
from plugin.gemapi_qgis.report_pdf import export_detailed_report


def qualify(folder, output):
    output.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory(dir=output,prefix='profil-') as profile:
        app=QgsApplication([],True,profile);app.initQgis()
        try:
            probe(folder,output,app)
        finally:
            QgsProject.instance().clear()
            app.processEvents()
            QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
            gc.collect()
            app.exitQgis()
            sip.delete(app)


def probe(folder,output,app):
    moved=output/'Montagny deplace'
    shutil.copytree(folder,moved)
    project=QgsProject.instance()
    assert project.read(str(moved/'prestations_demo.qgz'))
    vectors=[l for l in project.mapLayers().values() if l.providerType() in ("spatialite", "virtual")]
    assert len(vectors) == (71 if EDITION == "gemapi" else 68) and all(l.isValid() for l in vectors)
    report={'qgis':Qgis.QGIS_VERSION,'couches':len(vectors),'consultation_ms':{}}
    with closing(connect(moved/'montagny.sqlite',readonly=True)) as db:
        report['moteurs']=db.execute('SELECT sqlite_version(),spatialite_version(),geos_version()').fetchone()
        start=perf_counter()
        records=prepare_rows(db.execute(build_report_query({},True,include_associations=True)).fetchall())
        report['consultation_ms']['rapport_100']=(perf_counter()-start)*1000
        assert len(records)==100
        mixed=[r for r in records if r['own_wkt'].startswith('GEOMETRYCOLLECTION')]
        assert len(mixed)==3
        triple=next(r for r in mixed if all(r[x] is not None for x in ('own_points','own_length','own_area')))
        assert len(triple['composants_associes'])==4
        assert len(distinct_records([triple]*3))==1
        assert own_totals([triple]*3)==(triple['own_length'],triple['own_area'])
        layers=[l for l in vectors if QgsDataSourceUri(l.source()).table().startswith('qgis_prestations_carte_')]
        assert len(layers)==3
        fids=set()
        for layer in layers:
            start=perf_counter()
            feature=next(layer.getFeatures(QgsFeatureRequest().setFilterExpression(f'"id"=\'{triple["id"]}\'')))
            assert feature.geometry().type()==layer.geometryType()
            assert not feature.geometry().isEmpty()
            layer.selectByIds([feature.id()]);assert layer.selectedFeatureCount()==1
            fids.add(feature.id())
            report['consultation_ms'][QgsDataSourceUri(layer.source()).table()]=(perf_counter()-start)*1000
        assert len(fids)==1
        for fn in (location_layers,lambda r:group_layers_and_extent([r])):
            overlays=fn(triple)[0]
            assert {l.geometryType() for l in overlays}=={0,1,2}
            assert all(l.isValid() and l.featureCount()>0 for l in overlays)
        # Opening the actual shared form from the stored UUID.
        from plugin.gemapi_qgis.creation import CreationDialog
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'plugin/tests'))
        from test_photo_ui import Interface
        iface=Interface()
        dialog=CreationDialog(iface,mode='view')
        dialog.load_existing(db,triple['id'])
        assert dialog._geometry_error() is None
        assert 'Mixte' in dialog.geometryStatusLabel.text()
        assert not dialog.pointButton.isEnabled() and not dialog.removeGeometryButton.isEnabled()
        dialog.show();app.processEvents()
        dialog.grab().save(str(output/'fiche-mixte.png'))
        dialog.shutdown()
        # Le banc d’essai possède ces widgets ; close() ne les détruit pas.
        # Libérer le canvas et ses connexions avant exitQgis et le GC Python.
        sip.delete(dialog)
        sip.delete(iface.canvas)
        sip.delete(iface.window)
        # Field names are the canonical transport contract.
        missing_ids={r[0] for r in db.execute("SELECT prestation_id FROM photos WHERE storage_key LIKE 'photos/absente-test-pdf-%'")}
        assert len(missing_ids)==20
        samples=list({r['id']:r for r in [*mixed,*[r for r in records if r['id'] in missing_ids][:1]]}.values())
        report['pdf_detail_pages']=export_detailed_report(samples,str(output/'detail.pdf'),editor_name='Recette fictive 914',map_background='sans')
        report['pdf_synthese']=export_synthetic_portrait_report(mixed,{},str(output/'synthese.pdf'),map_background='sans')
        text=subprocess.check_output(['pdftotext','-enc','UTF-8','-layout',str(output/'detail.pdf'),'-']).decode()
        assert 'Photographie indisponible' in text
        assert 'Nombre de points cartographiés' in text and 'Longueur cartographiée' in text and 'Surface cartographiée' in text
        assert any(row['nb_composants'] for row in samples)
        assert 'Objets associés' in text and 'composants' in text
        (output/'detail.txt').write_text(text,encoding='utf-8')
        summary=subprocess.check_output(['pdftotext','-enc','UTF-8','-layout',str(output/'synthese.pdf'),'-']).decode()
        assert f"Nombre de points cartographiés : {sum(r['own_points'] or 0 for r in mixed)}" in summary
    (output/'qualification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    project.clear()
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__': qualify(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
