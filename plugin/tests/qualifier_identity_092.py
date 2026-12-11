"""Recette ciblée du ZIP installé : identité, actions QGZ et données inchangées."""
import argparse,ast,faulthandler,gc,hashlib,importlib,json,os,sqlite3,subprocess,sys,tempfile,time,types
from pathlib import Path
from zipfile import ZipFile


def main():
    faulthandler.dump_traceback_later(960,exit=True)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('zip',type=Path);p.add_argument('sortie',type=Path)
    p.add_argument('--child',action='store_true')
    args=p.parse_args();args.sortie.mkdir(parents=True,exist_ok=True)
    if not args.child:
        subprocess.run([sys.executable,__file__,str(args.zip),str(args.sortie),'--child'],check=True,timeout=900)
        result=json.loads((args.sortie/'identity-results.json').read_text(encoding='utf-8'))
        demo=args.sortie.resolve()/result.pop('temporary_demo')
        assert demo.is_relative_to(args.sortie.resolve())
        deadline=time.monotonic()+45
        while demo.exists() and time.monotonic()<deadline:time.sleep(.1)
        assert not demo.exists(),demo
        result['checks'].append('collecte après fermeture du processus QGIS')
        (args.sortie/'identity-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Fermeture du processus QGIS et collecte différée : OK',flush=True)
        faulthandler.cancel_dump_traceback_later()
        return
    work=Path(tempfile.mkdtemp(prefix='identity-',dir=args.sortie.resolve()))
    for key in ('TMPDIR','TMP','TEMP'):os.environ[key]=str(work)
    tempfile.tempdir=str(work);os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    extensions=work/'extensions'
    with ZipFile(args.zip) as z:
        assert all(n.startswith('gemapi_qgis/') and '..' not in Path(n).parts for n in z.namelist())
        for name in z.namelist():
            if name.endswith(('.py','.ui','.txt','.in')):
                assert b'gemapi_app' not in z.read(name),name
        z.extractall(extensions)
    sys.path.insert(0,str(extensions))
    # Sentinelles d'isolation, pas une extension PostgreSQL prétendument qualifiée.
    legacy=types.ModuleType('gemapi_app');sys.modules['gemapi_app']=legacy
    from qgis import utils
    marker=object();utils._gemapi_demo_lifetime=marker
    from qgis.core import (QgsApplication,QgsProject,QgsSettings,QgsExpression,QgsDataSourceUri,
                           QgsExpressionContext,QgsExpressionContextUtils,Qgis)
    from qgis.PyQt.QtWidgets import QMainWindow,QToolBar
    from qgis.PyQt.QtCore import QCoreApplication,QEvent
    from qgis.PyQt import sip
    from qgis.gui import QgsMapCanvas,QgsMessageBar
    app=QgsApplication([],True,str(work/'profile'))
    app.setOrganizationName('GEMAPI-QGIS-test');app.setApplicationName(work.name);app.initQgis()
    settings=QgsSettings()
    old_settings={f'gemapi_app/{k}':'untouched' for k in ('local_author','mistral_key_path','spoken_responses')}
    for key,value in old_settings.items():settings.setValue(key,value)
    project=QgsProject.instance()
    class Interface:
        def __init__(self):
            self.window=QMainWindow();self.canvas=QgsMapCanvas(self.window)
            self.window.setCentralWidget(self.canvas);self.bar=QgsMessageBar()
        def mainWindow(self):return self.window
        def mapCanvas(self):return self.canvas
        def messageBar(self):return self.bar
        def activeLayer(self):return None
        def newProject(self,*_):project.clear();return True
        def addProject(self,path):return project.read(path)
        def addPluginToMenu(self,*_):pass
        def removePluginMenu(self,*_):pass
        def addToolBarIcon(self,*_):pass
        def removeToolBarIcon(self,*_):pass
    iface=Interface();iface.window.show();utils.iface=iface;utils.plugin_paths=[str(extensions)]
    legacy_toolbar=QToolBar(iface.window);legacy_toolbar.setObjectName('gemapi_app_toolbar')
    utils.updateAvailablePlugins()
    assert utils.loadPlugin('gemapi_qgis') and utils.startPlugin('gemapi_qgis')
    sys.excepthook=sys.__excepthook__
    plugin=utils.plugins['gemapi_qgis'];plugin.show_dialog();app.processEvents()
    assert plugin.home.isVisible() and plugin.home.demoButton.isVisible()
    assert plugin.toolbar is not legacy_toolbar and plugin.toolbar.objectName()=='gemapi_qgis_toolbar'
    plugin.home.demoButton.click();app.processEvents()
    assert project.fileName() and plugin.context.path
    demo=Path(project.fileName()).parent
    def business_snapshot():
        with sqlite3.connect((demo/'montagny.sqlite').as_uri()+'?mode=ro',uri=True) as db:
            db.enable_load_extension(True);db.load_extension('mod_spatialite');db.enable_load_extension(False)
            tables=[n for n, in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND sql NOT LIKE 'CREATE VIRTUAL%'")
                    if 'id' in [c[1] for c in db.execute('PRAGMA table_info("'+n+'")')]]
            return {n:db.execute('SELECT * FROM "'+n+'" ORDER BY id').fetchall() for n in tables}
    before=business_snapshot();print('Démo chargée',flush=True)
    from gemapi_qgis.spatialite import VERSION

    def valid():
        assert len(project.mapLayers())==66
        assert len(project.relationManager().relations())==(182 if VERSION >= 907 else 181)
        assert all(l.isValid() for l in project.mapLayers().values())
        assert all(r.isValid() for r in project.relationManager().relations().values())
    valid()
    with sqlite3.connect((demo/'montagny.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('PRAGMA user_version').fetchone()[0]==VERSION
        assert db.execute('SELECT count(*) FROM prestations').fetchone()[0]==100
    # Tous les imports des actions réelles, puis un parcours non destructif par entrée métier.
    executed=[];imports=set();done=set();actions=0
    for layer in project.mapLayers().values():
        if not hasattr(layer,'actions'):continue
        feature=next(layer.getFeatures(),None)
        for action in layer.actions().actions():
            code=action.command()
            if 'gemapi_qgis.' not in code:continue
            actions+=1
            context=QgsExpressionContext();context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))
            if feature is not None:context.setFeature(feature)
            expanded=QgsExpression.replaceExpressionText(code,context)
            tree=ast.parse(expanded if feature is not None else '\n'.join(code.splitlines()[:-1]))
            for node in tree.body:
                if isinstance(node,ast.ImportFrom) and node.module.startswith('gemapi_qgis.'):
                    module=importlib.import_module(node.module);imports.add(node.module)
                    for alias in node.names:assert callable(getattr(module,alias.name))
            if feature is None or 'delete' in code:continue
            module=next(n.module for n in tree.body if isinstance(n,ast.ImportFrom) and n.module.startswith('gemapi_qgis.'))
            key=module
            if module.endswith('.suivi'):key+=':visiter' if 'visiter' in code else ':signaler'
            if key in done:continue
            # Exécuter le texte de l'action après substitution QGIS ; récupérer son dialogue.
            assert isinstance(tree.body[-1],ast.Expr)
            tree.body[-1]=ast.Assign(targets=[ast.Name(id='result',ctx=ast.Store())],value=tree.body[-1].value)
            ast.fix_missing_locations(tree);namespace={}
            print('Ouverture',layer.name(),action.name(),flush=True)
            exec(compile(tree,'QGZ:'+action.name(),'exec'),namespace)
            print('Action',action.name(),flush=True)
            dialog=namespace['result'];assert dialog is not None,(module,action.name())
            app.processEvents();assert dialog.isVisible()
            executed.append(action.name());done.add(key)
            dialog.reject();app.processEvents()
    required_actions = {'gemapi_qgis.plugin', 'gemapi_qgis.secteurs'}
    if hasattr(plugin, 'open_linked'):
        required_actions.update(('gemapi_qgis.ah_sections', 'gemapi_qgis.digues'))
    assert required_actions <= done, done
    # Depuis 0.9.10, le suivi est fourni par des actions enregistrées, sans Python embarqué.
    from gemapi_qgis.surveillance import dispatch
    from gemapi_qgis.session_data import business_table
    anchor=next(l for l in project.mapLayers().values() if l.providerType()=='spatialite' and business_table(QgsDataSourceUri(l.source()))=='digues')
    uid=str(next(anchor.getFeatures())['id'])
    for operation in ('visiter','signaler'):
        dialog=dispatch(iface,anchor.id(),uid,operation);assert dialog.isVisible()
        dialog.reject();app.processEvents()
    print('Formulaires liés, rapport et assistant',flush=True)
    if hasattr(plugin, 'open_linked'):
        linked=plugin.open_linked('cheminements');assert linked is not None and linked.isVisible()
        linked.reject();app.processEvents()
    plugin.show_report();assert plugin.report is not None and plugin.report.isVisible()
    plugin.report.reject();app.processEvents()
    plugin.show_assistant();assert plugin.assistant is not None and plugin.assistant.isVisible()
    plugin.assistant.reject();app.processEvents()
    # QGIS peut actualiser ses statistiques SpatiaLite sur cette copie de travail.
    assert business_snapshot()==before
    # Même services que le constructeur livré : base vierge et base seule existante.
    from gemapi_qgis.project_service import create_project,create_associated_project,inspect_source
    from gemapi_qgis.project_open import open_in_qgis
    print('Construction base vierge',flush=True)
    blank=create_project(f'Territoire {VERSION}',work,2154)
    print('Ouverture base vierge',flush=True)
    assert inspect_source(blank).kind=='qgz' and open_in_qgis(iface,blank)
    app.processEvents();valid()
    database=next(blank.parent.glob('*.sqlite'))
    assert inspect_source(database).kind=='database'
    project.clear();app.processEvents()
    # Conserver les octets de la base pendant la reconstruction du projet associé.
    snapshot=database.read_bytes();blank.unlink()
    print('Projet associé',flush=True)
    associated=create_associated_project(database)
    assert database.read_bytes()==snapshot and open_in_qgis(iface,associated)
    app.processEvents();valid()
    print('Déchargement et collecte',flush=True)
    assert utils.unloadPlugin('gemapi_qgis');print('Extension déchargée',flush=True)
    assert sys.modules['gemapi_app'] is legacy and utils._gemapi_demo_lifetime is marker
    assert all(settings.value(k)==v for k,v in old_settings.items())
    assert legacy_toolbar.objectName()=='gemapi_app_toolbar'
    layer=feature=dialog=namespace=context=action=linked=None
    project.clear();app.processEvents();gc.collect();print('Projet libéré',flush=True)
    manager=utils._gemapi_qgis_demo_lifetime;manager.refresh();manager.quit();print('Collecteur lancé',flush=True)
    QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete);app.processEvents()
    # Détruire le canevas et les formulaires avant les fournisseurs QGIS.
    iface.window.close();sip.delete(iface.window)
    plugin=None;utils.iface=None;iface=None;gc.collect()
    app.exitQgis()
    sip.delete(app)

    result={'temporary_demo':str(demo.relative_to(args.sortie.resolve())),'qgis':Qgis.QGIS_VERSION,'python':sys.version.split()[0], 'layers':66,'relations':182 if VERSION >= 907 else 181,
            'actions_imported':actions,'action_modules':sorted(imports),'actions_executed':executed,
            'business_tables_unchanged':len(before),
            'checks':['profil vierge','activation/accueil/démo','formulaires','rapports/assistant',
                      f'base vierge {VERSION} et ouverture base seule','désactivation','isolation sentinelles',
                      'données métier démo inchangées']}
    (args.sortie/'identity-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    faulthandler.cancel_dump_traceback_later()

if __name__=='__main__':main()
