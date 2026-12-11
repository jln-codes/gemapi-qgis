"""Audit en lecture/annulation dans QGIS réel. Aucun fichier fonctionnel modifié.

Réutilise le lanceur isolé FORMULAIRES-02. Les signaux de navigation sont
déclenchés sur les widgets réels ; les temps incluent le traitement Qt local,
mais pas une garantie de fin de rendu du gestionnaire de fenêtres.
"""
import os,sys,json,time,traceback
from pathlib import Path
ROOT=Path(os.environ.get('GEMAPI_TEST_SCRIPT',__file__ if '__file__' in globals() else '')).resolve().parents[2]
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(ROOT/'plugin/tests/qualifier_formulaires_02.py'),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
audit_output=Path(os.environ['GEMAPI_FORM02'])
(audit_output/'demarrage.txt').write_text(str(ROOT),encoding='utf-8')
def early_error(kind,error,tb):
    (audit_output/'echec-demarrage.txt').write_text(''.join(traceback.format_exception(kind,error,tb)),encoding='utf-8')
sys.excepthook=early_error
sys.path.insert(0,str(ROOT/'plugin/tests'))
from qualifier_formulaires_02 import *
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QDialog,QPushButton,QAction
from qgis.gui import QgsGui
from gemapi_qgis.form_relations import request_equal
from gemapi_qgis.spatialite import connect
from hashlib import sha256
from unittest.mock import patch


def checkpoint(name):
    report['etape']=name
    (out/'progression.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')


def measure(name,operation):
    checkpoint(name);start=time.perf_counter();value=operation();settle()
    report.setdefault('mesures',[]).append({'operation':name,'ms':(time.perf_counter()-start)*1000,
                                          'fenetres':windows()})
    return value


def windows():
    return [{'classe':w.metaObject().className(),'titre':w.windowTitle(),'modal':w.isModal()}
            for w in QApplication.topLevelWidgets() if isinstance(w,QDialog) and w.isVisible()]


def database_snapshot(path):
    result={}
    with closing(connect(path,'Audit conservation',readonly=True)) as db:
        for name,sql in db.execute("SELECT name,sql FROM sqlite_schema WHERE type='table'").fetchall():
            if sql and 'VIRTUAL TABLE' in sql.upper():continue
            rows=db.execute('SELECT * FROM "'+name.replace('"','""')+'"').fetchall()
            result[name]={'lignes':len(rows),'sha256':sha256(repr(sorted(rows,key=repr)).encode()).hexdigest()}
        result['__schema__']=sha256(repr(db.execute('SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY type,name').fetchall()).encode()).hexdigest()
    return result


def canonical(dialog):
    form=dialog.attributeForm()
    return utils.plugins['gemapi_qgis']._forms_presentation.forms.get(sip.unwrapinstance(form),form)


def native(layer,feature):
    dialog=iface.getFeatureForm(layer,feature);dialog.resize(1040,740);dialog.show();settle()
    QTest.qWait(20);settle()
    return dialog


def relation(dialog,family,uid=None):
    form=canonical(dialog);panel=form._gemapi_relations
    panel.tabs.setCurrentWidget(panel);panel.family.setCurrentIndex(panel.family.findData(family));panel.refresh()
    if uid:
        for i in range(panel.listing.rowCount()):
            if panel.listing.item(i,0).data(Qt.UserRole)==uid:panel.listing.selectRow(i);break
    existing=set(panel.dialogs);panel.open.click();settle()
    child=next(iter(panel.dialogs-existing));QTest.qWait(20);settle();return child


def audit():
    opened=[]
    try:
        checkpoint('lecture_projet')
        database=out/'Montagny de recette/montagny.sqlite'
        before=sha256(database.read_bytes()).hexdigest()
        contents_before=database_snapshot(database)
        assert project.read(str(database.parent/'prestations_demo.qgz'));settle()
        plugin=utils.plugins['gemapi_qgis']
        report['extension']=utils.pluginMetadata('gemapi_qgis','version')
        report['plateforme']='Windows';report['profil']='vierge, réseau bloqué, politique Python Ask'
        report['pool_connexions']=QgsSettings().value('core/connection-pool-maximum-concurrent-connections','défaut QGIS')
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        report['couches']=len(project.mapLayers());report['relations']=len(project.relationManager().relations())
        with closing(connect(database,'Audit',readonly=True)) as db:
            report['objets']=db.execute('SELECT count(*) FROM v_objets_patrimoine').fetchone()[0]
            report['liens']=db.execute('SELECT count(*) FROM v_liens_patrimoine').fetchone()[0]
            report['sqlite']=db.execute('SELECT sqlite_version()').fetchone()[0]
            report['spatialite']=db.execute('SELECT spatialite_version()').fetchone()[0]
            se,digue,part,disorder,obs=db.execute('''SELECT d.systeme_endiguement_id,d.id,p.id,x.id,o.id
                FROM digues d JOIN parties_physiques p ON p.digue_id=d.id
                JOIN desordres x ON x.partie_physique_id=p.id JOIN observations o ON o.desordre_id=x.id LIMIT 1''').fetchone() or (None,)*5
            if se is None:
                se,digue=db.execute('SELECT systeme_endiguement_id,id FROM digues ORDER BY id LIMIT 1').fetchone()
            report['chaine_complete_presente']=bool(part)
            photo_obs=db.execute('SELECT observation_id FROM photos LIMIT 1').fetchone()[0]
        report['actions']={}
        for table in ('digues','parties_physiques','desordres','observations','photos'):
            layer=layer_for(table)
            report['actions'][table]={'projet':[a.name() for a in layer.actions().actions()],
                'extension':[a.text() for a in plugin.surveillance_actions if a.canRunUsingLayer(layer)],
                'lecture_seule':layer.readOnly()}
        systems=layer_for('systemes');digues=layer_for('digues')
        owner=next(systems.getFeatures(request_equal('id',se)));item=next(digues.getFeatures(request_equal('id',digue)))
        for i in range(3):
            d=measure('digue_native_'+str(i+1),lambda:native(digues,item));close(d)
        parent=measure('se_natif',lambda:native(systems,owner));opened.append(parent);grab(parent,'se-synthese')
        summary=canonical(parent)._gemapi_summary
        start=time.perf_counter()
        modal=[]
        def capture_modal():
            dlg=QApplication.activeModalWidget()
            if dlg and dlg.inherits('QgsAttributeDialog'):
                modal.append({'ms_ouverture':(time.perf_counter()-start)*1000,'fenetres':windows()})
                grab(dlg,'digue-depuis-synthese');dlg.reject()
        timer=QTimer();timer.timeout.connect(capture_modal);timer.start(20)
        checkpoint('lien_synthese_modal')
        summary.browser.anchorClicked.emit(QUrl('digues/'+digue));timer.stop();settle()
        report['lien_synthese']=modal
        child=measure('se_relations_digue',lambda:relation(parent,'digues',digue));opened.append(child)
        grab(parent,'se-relations');grab(child,'digue-relations')
        if part:
            p=measure('digue_partie_physique',lambda:relation(child,'parties_physiques',part));opened.append(p)
            x=measure('partie_desordre',lambda:relation(p,'desordres',disorder));opened.append(x)
            o=measure('desordre_observation',lambda:relation(x,'observations',obs));opened.append(o)
            report['profondeur_fenetres']=windows();grab(o,'chaine-observation')
            form=canonical(x);tabs=tabs_of(form);select(tabs,'Historique');grab(x,'historique')
            context_form=canonical(p)
            existing=set(context_form._gemapi_details.dialogs)
            context_form._gemapi_details.browser.anchorClicked.emit(QUrl('systemes/'+se));settle()
            duplicate=next(iter(context_form._gemapi_details.dialogs-existing))
            report['retour_ancetre_nouvelle_fenetre']=windows();close(duplicate)
        for d in reversed(opened):close(d)
        opened.clear()
        # La galerie utilise une observation réellement photographiée, sans modifier Montagny.
        ol=layer_for('observations');of=next(ol.getFeatures(request_equal('id',photo_obs)))
        od=measure('observation_photographiee',lambda:native(ol,of));opened.append(od)
        select(tabs_of(canonical(od)),'Photographies');grab(od,'galerie')
        photo=measure('observation_photo_relation',lambda:relation(od,'photos'));opened.append(photo);grab(photo,'fiche-photo')
        for d in reversed(opened):close(d)
        opened.clear()
        # Table native filtrée, navigation dans une même fenêtre et tampon non validé.
        filter_expr=QgsExpression.createFieldEqualityExpression('systeme_endiguement_id',se)
        table=measure('table_digues_filtree',lambda:iface.showAttributeTable(digues,filter_expr));opened.append(table)
        table.resize(1100,760);settle()
        dual=next(sip.cast(w,QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
        dual.setView(QgsDualView.AttributeEditor);settle()
        samples=list(digues.getFeatures(QgsFeatureRequest().setFilterExpression(filter_expr)))
        for f in samples[:3]:measure('navigation_entite_native',lambda f=f:dual.setCurrentEditSelection([f.id()]))
        report['filtre_natif_effectif']=dual.filteredFeatureCount();grab(table,'liste-native')
        if len(samples)>1:
            assert digues.startEditing();dual.setCurrentEditSelection([samples[0].id()]);settle()
            form=next(sip.cast(w,QgsAttributeForm) for w in dual.findChildren(QWidget) if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
            original=samples[0]['designation'];form.changeAttribute('designation',original+' — brouillon audit')
            dual.setCurrentEditSelection([samples[1].id()]);settle()
            report['brouillon_change_entite']=digues.getFeature(samples[0].id())['designation']==original+' — brouillon audit'
            assert digues.rollBack();report['annulation_native']=digues.getFeature(samples[0].id())['designation']==original
        close(table);opened.clear()
        # Raccourci parent direct : inspecter le préremplissage, sans créer de ligne.
        parent_digue=native(digues,item);panel=canonical(parent_digue)._gemapi_relations
        panel.tabs.setCurrentWidget(panel);panel.family.setCurrentIndex(panel.family.findData('ouvrages_particuliers'))
        panel.create.click();settle();linked=plugin.linked_dialog
        report['creation_enfant_parent_pre_rempli']=linked.parent_object.currentData()==digue
        grab(linked,'creation-enfant-direct');close(linked);close(parent_digue)
        # Ouvertures des outils métier sans enregistrement.
        module=measure('module_surveillance',plugin.show_surveillance)
        module.scope.set_parent(('digues',digue));signal=measure('signalement_depuis_module',lambda:module.create('desordres'))
        grab(signal,'surveillance-signalement');close(signal)
        visit=measure('visite_depuis_module',lambda:module.create('observations'));close(visit);close(module)
        plugin.show_creation();settle()
        with closing(connect(database,'Audit',readonly=True)) as db:
            course,name=db.execute('SELECT id,designation FROM cours_eau LIMIT 1').fetchone()
        plugin.creation._add_selection('cours_eau',(course,),name);settle()
        grab(plugin.creation,'prestation-entree-directe')
        with patch.object(plugin.creation,'_confirm_abandon',return_value=True):close(plugin.creation)
        eq=layer_for('equipements_mesure');ef=next(eq.getFeatures());ed=native(eq,ef)
        measure('equipement_specialise',lambda:plugin.open_linked('equipements_mesure',ef['id'],eq))
        grab(plugin.linked_dialog,'equipement-specialise');close(plugin.linked_dialog)
        transfer=measure('transfert_confirme',lambda:plugin.open_reparent(eq,'equipements_mesure',ef['id']))
        grab(transfer,'transfert');close(transfer);close(ed)
        # SQL seul (sans rendu), mêmes composants que l’interface.
        from gemapi_qgis.admin_dashboard import render as dashboard
        from gemapi_qgis.feature_details import render as details
        with closing(connect(database,'Audit mesures',readonly=True)) as db:
            for label,operation in [('sql_html_se',lambda:dashboard(db,'systemes',owner)),('sql_html_digue',lambda:details(db,('digues',digue)))]:
                for i in range(3):measure(label,operation)
        # Comparaison de coût sans extension, sur la même définition native.
        assert utils.unloadPlugin('gemapi_qgis');settle()
        for i in range(3):
            d=measure('digue_extension_desactivee_'+str(i+1),lambda:native(digues,item));close(d)
        report['avertissements_python']=list(report['demandes_python'])
        report['erreurs_qt']=errors
        report['base_identique']=sha256(database.read_bytes()).hexdigest()==before
        contents_after=database_snapshot(database)
        changes={name:{'avant':contents_before.get(name),'apres':contents_after.get(name)}
                 for name in sorted(contents_before.keys()|contents_after.keys()) if contents_before.get(name)!=contents_after.get(name)}
        report['differences_base']=changes
        report['tables_comparees']=len(contents_before)-1
        metadata={'geometry_columns_field_infos','geometry_columns_statistics','views_geometry_columns_auth',
                  'views_geometry_columns_field_infos','views_geometry_columns_statistics'}
        report['contenu_metier_et_schema_identiques']=not(set(changes)-metadata)
        report['messages_finaux']=[w.text() for w in iface.messageBar().findChildren(QLabel)]
        assert report['contenu_metier_et_schema_identiques'],changes
        assert not errors,errors
        assert not report['demandes_python'],report['demandes_python']
        checkpoint('termine')
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
    finally:
        for layer in project.mapLayers().values():
            if layer.isEditable():layer.rollBack()
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget,QDialog) and widget.isVisible():widget.reject()
        project.setDirty(False);QTimer.singleShot(500,iface.actionExit().trigger)

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,audit)
