"""Recette FORMULAIRES-03, avec le lanceur et les parcours natifs de FORMULAIRES-02."""
import os
import sys
from pathlib import Path

if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable, str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:], '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
import qualifier_formulaires_02 as base
from qualifier_formulaires_02 import *

FAMILIES = ('digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage', 'milieux_naturels',
            'ouvrages_hydrauliques', 'equipements_mesure', 'desordres', 'observations',
            'qgis_prestations_fiches')


def controller_of(form):
    tracked=utils.plugins['gemapi_qgis']._forms_presentation.forms[sip.unwrapinstance(form)]
    return tracked._gemapi_details


def prepare():
    from gemapi_qgis.spatialite import connect, transaction
    with closing(connect(Path(project.fileName()).parent/'montagny.sqlite', 'Recette fictive')) as db:
        uid, = db.execute('SELECT id FROM observations ORDER BY id LIMIT 1').fetchone()
        with transaction(db):
            db.execute('UPDATE photos SET observation_id=?', (uid,))
        return uid


def measurements(label):
    results = report.setdefault('mesures', {})[label] = {}
    for table in FAMILIES:
        step(label+' '+table)
        layer = layer_for(table)
        items = sorted(layer.getFeatures(), key=lambda f: str(f['id']))
        identifiers=report.setdefault('objets_mesures',{})
        if table in identifiers:
            items.sort(key=lambda f: f['id']!=identifiers[table])
        else:
            identifiers[table]=str(items[0]['id'])
        start = time.perf_counter()
        dialog = iface.getFeatureForm(layer, items[0])
        construction = time.perf_counter()-start
        start = time.perf_counter()
        dialog.show(); settle()
        rendering = time.perf_counter()-start
        dialog.resize(900, 680); settle()
        form = dialog.attributeForm()
        results[table] = {'construction_s': construction, 'affichage_s': rendering}
        if report['extension']=='0.9.11':
            from gemapi_qgis import feature_details as detail
            from gemapi_qgis.spatialite import connect
            family='prestations' if table=='qgis_prestations_fiches' else table
            with closing(connect(Path(project.fileName()).parent/'montagny.sqlite','Mesure',readonly=True)) as db:
                db.execute('BEGIN')
                start=time.perf_counter()
                context=detail.context(db,(family,items[0]['id']))
                metrics=detail.geometry_details(db,(family,items[0]['id']))
                if family in detail.STRUCTURES: detail.snapshot(db,(family,items[0]['id']))
                results[table]['lecture_sql_s']=time.perf_counter()-start
            controller=controller_of(form)
            if family in detail.STRUCTURES:
                start=time.perf_counter()
                controller.browser.setHtml(controller.browser.toHtml());settle()
                results[table]['rendu_html_s']=time.perf_counter()-start
            if family=='observations':
                start=time.perf_counter()
                assert select(tabs_of(form),'Photographies')
                results[table]['chargement_galerie_s']=time.perf_counter()-start
                if label=='montagny':
                    assert len(controller.page.rows)==5
                    assert controller.page.browser.toHtml().count('gemapi-thumbnail:')==5
                    grab(dialog,'observation-galerie')
                    controller.page.view_image(controller.page.rows[0]);settle()
                    viewer=next(w for w in QApplication.topLevelWidgets() if w.objectName()=='gemapi_photo_viewer' and w.isVisible())
                    grab(viewer,'visionneuse');close(viewer)
                select(tabs_of(form),'Fiche')
            if family=='qgis_prestations_fiches':
                assert layer.readOnly() and not layer.startEditing()
                assert len([w for w in form.findChildren(QLabel) if 'Vue en lecture seule.' in w.text() and w.isVisibleTo(form)])==1
        if label == 'montagny':
            grab(dialog, table)
        if len(items)>1:
            start = time.perf_counter()
            form.setFeature(items[1]); settle()
            results[table]['navigation_s'] = time.perf_counter()-start
        close(dialog)
        (out/'mesures.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')


def open_from_context():
    from qgis.PyQt.QtCore import QPoint
    from qgis.PyQt.QtTest import QTest
    layer=layer_for('ouvrages_hydrauliques')
    feature=next(layer.getFeatures())
    dialog=iface.getFeatureForm(layer,feature);dialog.show();settle()
    browser=controller_of(dialog.attributeForm()).browser
    view=browser.viewport()
    hit=next((QPoint(x,y) for y in range(0,view.height(),3) for x in range(0,view.width(),4)
              if browser.anchorAt(QPoint(x,y)).startswith('systemes/')),None)
    assert hit is not None, browser.toPlainText()
    start=time.perf_counter()
    QTest.mouseClick(view,Qt.LeftButton,pos=hit);settle()
    child=next(w for w in QApplication.topLevelWidgets() if w.objectName()=='gemapi_context_dialog' and w.isVisible())
    report['navigation_vers_unite_s']=time.perf_counter()-start
    assert QgsDataSourceUri(child.attributeForm().layer().source()).table()=='systemes'
    grab(child,'navigation-unite');close(child);close(dialog)


def history_and_refresh():
    from gemapi_qgis.spatialite import connect
    database=Path(project.fileName()).parent/'montagny.sqlite'
    with closing(connect(database,'Recette',readonly=True)) as db:
        uid,=db.execute('SELECT desordre_id FROM observations WHERE desordre_id IS NOT NULL GROUP BY desordre_id ORDER BY count(*) DESC LIMIT 1').fetchone()
    layer=layer_for('desordres')
    from gemapi_qgis.form_relations import request_equal
    feature=next(layer.getFeatures(request_equal('id',uid)))
    dialog=iface.getFeatureForm(layer,feature);dialog.show();settle()
    assert select(tabs_of(dialog.attributeForm()),'Historique')
    page=controller_of(dialog.attributeForm()).history_page
    assert 'Dernière observation' in page.toPlainText()
    grab(dialog,'desordre-historique')
    close(dialog)


def native_edits():
    from gemapi_qgis.linked_objects import SUPPORTS
    from gemapi_qgis.form_catalog import FORM_TARGETS
    from gemapi_qgis.form_relations import request_equal
    from gemapi_qgis.spatialite import connect
    from qgis.core import QgsFeature, QgsWkbTypes
    database=Path(project.fileName()).parent/'montagny.sqlite'
    report['ecritures_natives']={}
    for table in SUPPORTS:
        layer=layer_for(table);feature=next(layer.getFeatures())
        original_geometry=feature.geometry().asWkb()
        assert layer.startEditing()
        dialog=iface.getFeatureForm(layer,feature);dialog.show();settle()
        form=dialog.attributeForm()
        family=form.findChild(QComboBox,'gemapi_parent_family')
        parent=form.findChild(QComboBox,'gemapi_parent_object')
        old=family.currentData()
        target=next(f for f in SUPPORTS[table] if f!=old)
        family.setCurrentIndex(family.findData(target));assert parent.currentData() is None
        parent.setCurrentIndex(1);owner=parent.currentData();assert owner
        assert form.save()
        close(dialog)
        assert layer.commitChanges(), layer.commitErrors()
        with closing(connect(database,'Relecture indépendante',readonly=True)) as db:
            fks=[FORM_TARGETS[f].fk for f in SUPPORTS[table]]
            row=db.execute(f'SELECT {",".join(fks)} FROM {table} WHERE id=?',(feature['id'],)).fetchone()
            assert row[fks.index(FORM_TARGETS[target].fk)]==owner and sum(v is not None for v in row)==1
        current=next(layer.getFeatures(request_equal('id',feature['id'])))
        assert current.geometry().asWkb()==original_geometry
        dialog=iface.getFeatureForm(layer,current);dialog.show();settle()
        context=controller_of(dialog.attributeForm()).browser.toHtml()
        assert owner in context
        close(dialog)
        assert layer.startEditing()
        dialog=iface.getFeatureForm(layer,current);dialog.show();settle()
        form=dialog.attributeForm();form.changeAttribute('designation','Modification annulée de recette')
        close(dialog);assert layer.rollBack()
        reread=next(layer.getFeatures(request_equal('id',feature['id'])))
        assert reread['designation']==current['designation']
        assert layer.startEditing()
        fields=layer.fields()
        attributes={i:current[i] for i in range(len(fields)) if fields[i].name() not in
                    ('id','version','cree_le','modifie_par','date_modification','geometry','geom_points','geom_lignes','geom_polygones')
                    and layer.editFormConfig().readOnly(i) is False and layer.expressionField(i)==''}
        new=QgsVectorLayerUtils.createFeature(layer,current.geometry(),attributes)
        dialog=iface.getFeatureForm(layer,new)
        form=dialog.attributeForm();form.setMode(QgsAttributeEditorContext.AddFeatureMode)
        dialog.show();settle()
        form.changeAttribute('designation','Objet fictif FORMULAIRES-03')
        assert form.save(),table
        close(dialog);assert layer.commitChanges(),layer.commitErrors()
        with closing(connect(database,'Relecture création',readonly=True)) as db:
            count,=db.execute(f'SELECT count(*) FROM {table} WHERE designation=?',('Objet fictif FORMULAIRES-03',)).fetchone()
            assert count==1,table
        report['ecritures_natives'][table]={'creation':True,'rattachement':True,'annulation':True,'geometrie_conservee':True,'reouverture':True}


def charge():
    from gemapi_qgis.spatialite import connect, transaction
    from gemapi_qgis.demo_storage import extract_reference
    folder=out/'Charge synthétique'
    folder.mkdir()
    extract_reference(folder)
    filename=str(folder/'prestations_demo.qgz')
    iface.mapCanvas().stopRendering()
    project.clear();settle()
    with closing(connect(folder/'montagny.sqlite', 'Charge fictive')) as db:
        with transaction(db):
            db.execute('UPDATE photos SET observation_id=?',(report['objets_mesures']['observations'],))
            for family, fk in [('digues','digue_id'),('ah_sections','ah_section_id'),
                               ('ah_ouvrage','ah_ouvrage_id'),('ah_stockage','ah_stockage_id'),
                               ('milieux_naturels','milieu_naturel_id'),('ouvrages_hydrauliques','ouvrage_hydraulique_id'),
                               ('equipements_mesure','equipement_mesure_id'),('desordres','desordre_id')]:
                uid, = db.execute(f'SELECT id FROM {family} ORDER BY id LIMIT 1').fetchone()
                db.executemany(f'INSERT INTO observations({fk}, date_observation) VALUES (?,?)',
                               [(uid, '2026-01-01')]*250)
    assert project.read(filename)
    settle()


def lifecycle():
    layer=layer_for('digues');feature=next(layer.getFeatures())
    dialog=iface.getFeatureForm(layer,feature);dialog.show();settle()
    controller=controller_of(dialog.attributeForm())
    assert utils.unloadPlugin('gemapi_qgis')
    settle()
    assert controller.closed and not controller.browser.isEnabled()
    close(dialog)
    assert utils.loadPlugin('gemapi_qgis') and utils.startPlugin('gemapi_qgis')
    dialog=iface.getFeatureForm(layer,feature);dialog.show();settle()
    assert not controller_of(dialog.attributeForm()).closed
    close(dialog)
    report['desactivation_reactivation']=True


def prestation_parent():
    from gemapi_qgis.patrimoine import parent
    from gemapi_qgis.record import TARGETS
    from gemapi_qgis.spatialite import connect
    from qgis.PyQt.QtCore import QUrl
    layer=layer_for('qgis_prestations_fiches')
    course=None
    with closing(connect(Path(project.fileName()).parent/'montagny.sqlite','Rattachements',readonly=True)) as db:
        for feature in layer.getFeatures():
            family,uid=parent(db,('prestations',str(feature['id'])))
            assert feature['gemapi_parent_family']==TARGETS[family].label
            assert feature['gemapi_parent_name'] and feature['gemapi_parent_name']!=uid
            if family=='cours_eau': course=(feature,uid)
    assert course is not None
    dialog=iface.getFeatureForm(layer,course[0]);dialog.show();settle()
    controller_of(dialog.attributeForm()).navigate(QUrl('cours_eau/'+course[1]));settle()
    child=next(w for w in QApplication.topLevelWidgets() if w.objectName()=='gemapi_context_dialog' and w.isVisible())
    assert child.attributeForm().feature()['id']==course[1]
    close(child);close(dialog)
    report['prestations_parents_100_et_navigation_cours_eau']=True


def run03():
    try:
        assert 'gemapi_qgis' in utils.plugins
        report['extension'] = utils.pluginMetadata('gemapi_qgis','version')
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        assert project.read(str(out/'Montagny de recette/prestations_demo.qgz'))
        prepare()
        measurements('montagny')
        if report['extension']=='0.9.11':
            open_from_context()
            history_and_refresh()
            base.navigation()
            base.exercise_route()
            base.summary_transaction()
            base.reassign_monitoring()
            native_edits()
        charge()
        measurements('charge_2000')
        if report['extension']=='0.9.11':
            prestation_parent()
            lifecycle()
        import sqlite3, platform
        from gemapi_qgis.spatialite import connect
        with closing(connect(Path(project.fileName()).parent/'montagny.sqlite','Environnement',readonly=True)) as db:
            spatialite,=db.execute('SELECT spatialite_version()').fetchone()
        report['environnement']={'python':sys.version,'sqlite':sqlite3.sqlite_version,'spatialite':spatialite,'systeme':platform.platform()}
        assert not errors, errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        project.setDirty(False)
        iface.actionExit().trigger()
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
        project.setDirty(False)
        iface.actionExit().trigger()


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run03)
