"""Comparaison 0.9.12/0.9.13 sur deux profils et deux extractions indépendantes."""
import os,sys,json,time,traceback
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import *
from qgis.PyQt.QtWidgets import QDialog,QTextBrowser,QInputDialog
from qgis.PyQt.QtTest import QTest
from unittest.mock import patch
from gemapi_qgis.spatialite import connect
from gemapi_qgis.form_relations import request_equal,related

def tick():settle();QTest.qWait(60);settle()
def form(d):return utils.plugins['gemapi_qgis']._forms_presentation.forms.get(sip.unwrapinstance(d.attributeForm()),d.attributeForm())
def windows():return [w for w in QApplication.topLevelWidgets() if isinstance(w,QDialog) and w.isVisible()]
def native(family,key=None):
    layer=layer_for(family);feature=next(layer.getFeatures(request_equal('id',key))) if key else next(layer.getFeatures())
    start=time.perf_counter();d=iface.getFeatureForm(layer,feature);d.show();tick()
    report.setdefault('mesures',[]).append({'operation':family,'ms':(time.perf_counter()-start)*1000,'fenetres':len(windows())})
    return d
def dual(d):return next(sip.cast(w,QgsDualView) for w in d.findChildren(QWidget) if w.inherits('QgsDualView'))
def embedded(d):return next(sip.cast(w,QgsAttributeForm) for w in d.findChildren(QWidget) if w.inherits('QgsAttributeForm') and w.isVisibleTo(d))
def open_relation(d,family):
    panel=form(d)._gemapi_relations;select(panel.tabs,'Relations');panel.family.setCurrentIndex(panel.family.findData(family));tick()
    assert panel.listing.rowCount(),family
    panel.listing.selectRow(panel.listing.rowCount()-1)
    chosen=panel.listing.item(panel.listing.currentRow(),0).data(Qt.UserRole)
    existing=set(windows());start=time.perf_counter();panel.open.click();tick()
    opened=next(w for w in windows() if w not in existing)
    if tuple(map(int,report['version'].split('.'))) >= (0,9,13) and opened.screen().availableGeometry().width()>=1140:
        assert opened.width()>=900,opened.size()
    report.setdefault('mesures',[]).append({'operation':'relation_'+family,'ms':(time.perf_counter()-start)*1000,'fenetres':len(windows())})
    return opened,chosen

def run():
    try:
        path=out/'Montagny de recette/montagny.sqlite'
        assert project.read(str(path.parent/'prestations_demo.qgz'));tick()
        plugin=utils.plugins['gemapi_qgis'];version=utils.pluginMetadata('gemapi_qgis','version');new=tuple(map(int,version.split('.'))) >= (0,9,13)
        import platform
        report.update(version=version,plateforme=platform.system(),python=sys.version,profil='neuf ; Ask ; extraction indépendante')
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        with closing(connect(path,'Comparaison',readonly=True)) as db:
            se,digue=db.execute('SELECT systeme_endiguement_id,digue_id FROM parties_physiques p JOIN digues d ON d.id=p.digue_id LIMIT 1').fetchone()
            photo_obs=db.execute('SELECT observation_id FROM photos LIMIT 1').fetchone()[0]
            prest_digue=db.execute('SELECT digue_id FROM prestations WHERE digue_id IS NOT NULL LIMIT 1').fetchone()[0]
            before={table:db.execute(f'SELECT * FROM {table} ORDER BY id').fetchall() for table in ('digues','parties_physiques','prestations','desordres','observations','photos')}
        for family,key in [('systemes',se),('ah',None),('digues',digue),('parties_physiques',None),('desordres',None),('observations',photo_obs)]:
            d=native(family,key);f=form(d);tabs=tabs_of(f);names=[tabs.tabText(i) for i in range(tabs.count())]
            report.setdefault('onglets',{})[family]=names
            if new and family=='desordres':assert names==['Fiche','Historique','Traçabilité'],names
            if new and family=='observations':assert names==['Fiche','Photographies','Traçabilité'],names
            if family in ('systemes','ah'):
                anchors=f._gemapi_summary.browser.toHtml().count('href=');assert bool(anchors)!=new
            if new and family in ('digues','parties_physiques'):assert not f._gemapi_details.surveillance_buttons
            if new and hasattr(f,'_gemapi_details'):assert 'href=' not in f._gemapi_details.browser.toHtml()
            if family=='desordres':select(tabs,'Historique')
            if family=='observations':select(tabs,'Photographies')
            grab(d,family);close(d)
        report['actions_surveillance']=len(plugin.surveillance_actions)
        if new:assert not plugin.surveillance_actions
        parent=native('systemes',se);panel=form(parent)._gemapi_relations
        assert (panel.family.findData('troncons_virtuels')<0)==new
        child,key=open_relation(parent,'digues');grab(child,'digues-filtrees')
        if not new:
            # Second enfant, sans fermer le premier : comportement de référence.
            panel=form(parent)._gemapi_relations;panel.listing.selectRow(0)
            existing=set(windows());start=time.perf_counter();panel.open.click();tick()
            extra=next(w for w in windows() if w not in existing)
            report['mesures'].append({'operation':'seconde_fiche_digue','ms':(time.perf_counter()-start)*1000,'fenetres':len(windows())})
            close(extra)
        if new:
            view=dual(child);assert view.filteredFeatureCount()==2
            assert str(embedded(child).feature()['id'])==str(key)
            # La sélection cartographique et un filtre utilisateur restent indépendants.
            layer=layer_for('digues');subset=layer.subsetString();selection=layer.selectedFeatureIds()
            assert layer.setSubsetString('"id" IS NOT NULL')
            layer.selectByIds([next(layer.getFeatures()).id()])
            user_subset=layer.subsetString();user_selection=layer.selectedFeatureIds()
            existing_filter=view.filteredFeatureCount()
            samples=list(layer.getFeatures(request_equal('systeme_endiguement_id',se)))
            assert layer.startEditing()
            original=samples[0]['designation'];assert layer.changeAttributeValue(samples[0].id(),layer.fields().indexOf('designation'),original+' — brouillon')
            another,key=open_relation(parent,'digues')
            assert view.filteredFeatureCount()==existing_filter
            assert layer.subsetString()==user_subset and layer.selectedFeatureIds()==user_selection
            assert layer.isEditable() and layer.isModified()
            assert layer.getFeature(samples[0].id())['designation']==original+' — brouillon'
            close(another)
            for f in samples:
                start=time.perf_counter();view.setCurrentEditSelection([f.id()]);tick()
                report['mesures'].append({'operation':'changement_digue','ms':(time.perf_counter()-start)*1000,'fenetres':len(windows())})
            assert layer.rollBack();report['brouillon_et_filtres_preserves']=True
            layer.setSubsetString(subset);layer.selectByIds(selection)
        close(child);close(parent)
        # Tous les types de secondaires sont accessibles par leur catalogue complet.
        for family in ('parties_physiques','structures_constitutives','ouvrages_hydrauliques','ouvrages_particuliers','equipements_mesure','cheminements','vegetation'):
            l=layer_for(family);f=next(l.getFeatures())
            with closing(connect(path,'Parents',readonly=True)) as db:
                row=db.execute('SELECT parent_famille,parent_id FROM v_liens_patrimoine WHERE famille=? AND objet_id=?',(family,str(f['id']))).fetchone()
            # Les noms du contrat global sont vérifiés séparément ; utiliser les FK réelles.
            if row:
                p=native(row[0],row[1]);c,key=open_relation(p,family)
                if new:
                    native_layer=embedded(c).layer()
                    assert not native_layer.isSpatial() or family in ('equipements_mesure','cheminements'),family
                    report.setdefault('familles_completes',[]).append(family)
                if family=='parties_physiques':grab(c,'parties-filtrees')
                close(c);close(p)
        p=native('digues',prest_digue);c,key=open_relation(p,'prestations');grab(c,'prestation-depuis-relations')
        if new:
            assert c.inherits('QDialog') and embedded(c).layer().readOnly()
            assert plugin.creation is None
            report['prestation_consultative']=True
        if plugin.creation is not None:
            with patch.object(plugin.creation,'_confirm_abandon',return_value=True):close(plugin.creation)
        else:close(c)
        close(p)
        # Les modules restent des points d'entrée directs et gardent leurs outils carte.
        home=plugin.show_surveillance();home.scope.set_parent(('digues',digue));tick()
        d=home.launch('desordres',parent=home.scope.value());assert d.parent_selector.value()==('digues',digue);close(d)
        layer=layer_for('digues');saved=layer.selectedFeatureIds();layer.selectByIds([next(layer.getFeatures(request_equal('id',digue))).id()]);iface.setActiveLayer(layer)
        with patch.object(QInputDialog,'getItem',return_value=('Signaler un désordre',True)):home.from_map()
        tick()
        from gemapi_qgis.surveillance import _dialogs,SurveillanceDialog
        d=next(w for w in _dialogs if isinstance(w,SurveillanceDialog) and w.isVisible());assert d.parent_selector.value()==('digues',digue)
        close(d);close(home);layer.selectByIds(saved)
        plugin.show_creation();tick();creation=plugin.creation
        with closing(connect(path,'Parents',readonly=True)) as db:course,label=db.execute('SELECT id,designation FROM cours_eau LIMIT 1').fetchone()
        creation._add_selection('cours_eau',(course,),label);creation._toggle_map_selection(True);tick()
        assert creation._map_tool is not None
        creation._stop_map_selection()
        with patch.object(creation,'_confirm_abandon',return_value=True):close(creation)
        report['modules_et_selection_carte']=True
        with closing(connect(path,'Contrôle indépendant',readonly=True)) as db:
            assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
            assert before=={table:db.execute(f'SELECT * FROM {table} ORDER BY id').fetchall() for table in before}
        report['donnees_controlees_conservees']=True
        assert not errors,errors;assert not report['demandes_python']
        report['erreurs_qt']=errors
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        for l in project.mapLayers().values():
            if l.isEditable():l.rollBack()
        for d in windows():
            if hasattr(d,'retire'):d.retire()
            if hasattr(d,'_confirm_abandon'):
                with patch.object(d,'_confirm_abandon',return_value=True):d.reject()
            else:d.reject()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run)
