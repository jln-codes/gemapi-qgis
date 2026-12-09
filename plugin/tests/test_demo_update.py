"""Mise à jour des ZIP dans une seule session QGIS, avec le chargeur réel."""
import argparse,hashlib,importlib,lzma,os,re,sqlite3,subprocess,sys,tarfile,tempfile,time
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--old-zip',type=Path,help='Version antérieure de gemapi_qgis ; sinon une version précédente est simulée')
    p.add_argument('--new-zip',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix='update-',dir=args.output.resolve()))
    if args.old_zip is None:
        args.old_zip=work/'gemapi-qgis-previous-simulated.zip'
        with ZipFile(args.new_zip) as z:entries={n:z.read(n) for n in z.namelist()}
        member='gemapi_qgis/resources/montagny.tar.xz'
        raw=BytesIO(lzma.decompress(entries[member]));previous=BytesIO()
        with tarfile.open(fileobj=raw) as src,tarfile.open(fileobj=previous,mode='w',format=tarfile.USTAR_FORMAT) as dst:
            for info in src:
                data=src.extractfile(info).read()
                if info.name=='prestations_demo.qgz':
                    qgz=BytesIO()
                    with ZipFile(BytesIO(data)) as project_zip,ZipFile(qgz,'w') as result:
                        for entry in project_zip.infolist():
                            payload=project_zip.read(entry)
                            if entry.filename.endswith('.qgs'):payload+=b'\n<!-- previous simulated package -->\n'
                            result.writestr(entry,payload)
                    data=qgz.getvalue()
                info.size=len(data);dst.addfile(info,BytesIO(data))
        previous=previous.getvalue();entries[member]=lzma.compress(previous)
        storage=entries['gemapi_qgis/demo_storage.py'].decode()
        storage=re.sub(r'TAR_SIZE = [0-9]+','TAR_SIZE = '+str(len(previous)),storage)
        storage=re.sub(r'TAR_SHA256 = "[0-9a-f]+"','TAR_SHA256 = "'+hashlib.sha256(previous).hexdigest()+'"',storage)
        entries['gemapi_qgis/demo_storage.py']=storage.encode()
        # Reproduire le cycle de vie ancien dans le NOUVEAU namespace, sans migrer gemapi_app.
        legacy=subprocess.check_output(['git','show','e613acd:plugin/gemapi_app/demo_lifetime.py'],cwd=Path(__file__).resolve().parents[2]).decode()
        legacy=legacy.replace('_gemapi_demo_lifetime','_gemapi_qgis_demo_lifetime').replace('GEMAPI-App','gemapi-qgis')
        entries['gemapi_qgis/demo_lifetime.py']=legacy.encode()
        metadata = 'gemapi_qgis/metadata.txt'
        entries[metadata] = re.sub(rb'^version=[^\r\n]+', b'version=0.9.1',
                                   entries[metadata], flags=re.MULTILINE)
        with ZipFile(args.old_zip,'w') as z:
            for name,data in entries.items():z.writestr(name,data)
    # Registre propre au test, également hérité par les collecteurs indépendants.
    for key in ('TMPDIR','TMP','TEMP'):os.environ[key]=str(work)
    tempfile.tempdir=str(work)
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    sys.dont_write_bytecode=True
    extensions=work/'extensions';extensions.mkdir()
    def install(archive):
        with ZipFile(archive) as z:
            assert all(n.startswith('gemapi_qgis/') and '..' not in Path(n).parts for n in z.namelist())
            z.extractall(extensions)
        importlib.invalidate_caches()
    install(args.old_zip)
    sys.path.insert(0,str(extensions))
    from qgis.core import QgsApplication,QgsProject,QgsVectorLayer,QgsDataSourceUri
    from qgis.PyQt.QtCore import QCoreApplication,QEvent,QObject,QTimer
    from qgis.PyQt.QtWidgets import QMainWindow
    from qgis.PyQt import sip
    from qgis.gui import QgsMapCanvas,QgsMessageBar
    from qgis import utils
    app=QgsApplication([],True,str(work/'profile'));app.initQgis()
    project=QgsProject.instance()
    class Interface:
        def __init__(self):
            self.window=QMainWindow();self.canvas=QgsMapCanvas(self.window)
            self.window.setCentralWidget(self.canvas);self.bar=QgsMessageBar()
        def mainWindow(self):return self.window
        def mapCanvas(self):return self.canvas
        def messageBar(self):return self.bar
        def addPluginToMenu(self,*args):pass
        def removePluginMenu(self,*args):pass
        def addToolBarIcon(self,*args):pass
        def removeToolBarIcon(self,*args):pass
    iface=Interface();utils.iface=iface;utils.plugin_paths=[str(extensions)]
    utils.updateAvailablePlugins();assert 'gemapi_qgis' in utils.available_plugins
    def settle():
        app.processEvents();QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete);app.processEvents()
    def start():
        assert utils.loadPlugin('gemapi_qgis') and utils.startPlugin('gemapi_qgis')
        settle()
        return utils.plugins['gemapi_qgis'].demo
    def unload():
        assert utils.unloadPlugin('gemapi_qgis')
        assert 'gemapi_qgis.demo_lifetime' not in sys.modules
        assert 'gemapi_qgis.demo_storage' not in sys.modules
        settle()
    def version(path):
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
            return db.execute('PRAGMA user_version').fetchone()[0]
    def signals():
        return [project.receivers(s) for s in (project.cleared,project.readProject,project.layersAdded,
                 project.layersRemoved,project.fileNameChanged)]+[app.receivers(app.aboutToQuit)]
    def unique(manager):
        settle()
        managers=[o for o in app.findChildren(QObject) if type(o).__name__=='DemoLifetime']
        assert managers==[manager],managers
        assert len(manager.findChildren(QTimer))==2
        assert manager.timer.isActive()
        assert manager.timer.receivers(manager.timer.timeout)==1
        assert manager.update_timer.receivers(manager.update_timer.timeout)==1
    old=start();old_store=sys.modules['gemapi_qgis.demo_storage']
    original=old.prepare();assert project.read(str(original));old.finish(original)
    pending=old.prepare() # Une ouverture préparée mais pas encore terminée doit survivre aussi.
    original_lease=old.leases[original.parent];pending_lease=old.leases[pending.parent]
    old.start_worker(exiting=True);worker=old.worker
    assert worker.poll() is None
    old_version=version(original.parent/'montagny.sqlite')
    unload()
    assert utils._gemapi_qgis_demo_lifetime is old and original_lease.isLocked()
    install(args.new_zip)
    # Reproduction du défaut : ancien vérificateur face à la ressource remplacée.
    payload=(extensions/'gemapi_qgis/resources/montagny.tar.xz').read_bytes()
    with ZipFile(args.old_zip) as z:old_payload=z.read('gemapi_qgis/resources/montagny.tar.xz')
    if old_payload!=payload:
        try:old_store.verified_tar(payload)
        except ValueError:pass
        else:raise AssertionError('Le témoin doit reproduire le désaccord des empreintes')
    current=start();new_store=sys.modules['gemapi_qgis.demo_storage']
    assert current is not old and sip.isdeleted(old)
    assert current.leases[original.parent] is original_lease and original_lease.isLocked()
    assert current.leases[pending.parent] is pending_lease and pending_lease.isLocked()
    assert pending.parent in current.prepared and current.worker is worker
    current.start_worker();current.start_worker(exiting=True)
    assert current.worker is worker # Aucun second collecteur, y compris à la fermeture.
    assert not old.leases and not old.prepared and old.worker is None
    assert current.prepare.__func__.__globals__['store'] is new_store
    assert new_store is not old_store
    unique(current);reference_signals=signals()
    timer_count=len(app.findChildren(QTimer))+len(iface.window.findChildren(QTimer))
    new_store.collect(new_store.private_root())
    assert original.exists() and pending.exists()
    from gemapi_qgis.spatialite import VERSION
    fresh=current.prepare();assert version(fresh.parent/'montagny.sqlite')==VERSION
    assert (fresh.parent/'montagny.sqlite').read_bytes()!=b''
    # Corruption XZ valide : ce sont bien la taille et SHA-256 qui protègent le TAR.
    raw=bytearray(new_store.verified_tar(payload));raw[-1]^=1
    for damaged in (lzma.compress(bytes(raw)),payload[:-10]):
        try:new_store.verified_tar(damaged)
        except ValueError:pass
        else:raise AssertionError('Archive altérée acceptée')
    # Plusieurs rechargements réels, même version, aucun abonnement supplémentaire.
    for _ in range(3):
        previous=current;leases=dict(previous.leases)
        assert utils.reloadPlugin('gemapi_qgis');settle()
        current=utils.plugins['gemapi_qgis'].demo
        new_store=sys.modules['gemapi_qgis.demo_storage']
        assert current is not previous and sip.isdeleted(previous)
        assert all(current.leases[k] is v and v.isLocked() for k,v in leases.items())
        unique(current);assert signals()==reference_signals,(signals(),reference_signals)
        assert len(app.findChildren(QTimer))+len(iface.window.findChildren(QTimer))==timer_count
        from gemapi_qgis.demo_lifetime import lifetime
        assert lifetime() is current and lifetime() is current
        assert signals()==reference_signals
    # La protection reste effective même quand seul un fournisseur garde un fichier ouvert.
    uri=QgsDataSourceUri();uri.setDatabase(str(original.parent/'montagny.sqlite'))
    uri.setDataSource('','communes','geom','','ROWID')
    held=QgsVectorLayer(uri.uri(False),'Référence gardée','spatialite');assert held.isValid()
    project.clear();current.prepared.clear();current.refresh();settle()
    assert not current.leases
    assert original.exists() # Le fournisseur indépendant interdit la collecte.
    held=None
    import gc;gc.collect()
    current.start_worker(exiting=True)
    current.worker.wait(timeout=45)
    worker.wait(timeout=45)
    assert not original.parent.exists() and not pending.parent.exists() and not fresh.parent.exists()
    # Une copie laissée par un processus interrompu est reprise grâce au ticket et au bail périmé.
    storage_path=extensions/'gemapi_qgis/demo_storage.py'
    crashed=work/'interrupted.txt'
    code="import sys,os;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from gemapi_qgis import demo_storage as s;f,l=s.prepare();Path(sys.argv[2]).write_text(str(f));os._exit(0)"
    subprocess.run([sys.executable,'-c',code,str(extensions),str(crashed)],check=True)
    abandoned=Path(crashed.read_text());assert abandoned.exists()
    current.start_worker(exiting=True);current.worker.wait(timeout=45)
    assert not abandoned.exists()
    # Un déchargement simple garde le gestionnaire connecté ; son quit lance encore la collecte.
    retained=current.prepare();unload();assert utils._gemapi_qgis_demo_lifetime is current
    current.prepared.clear();current.refresh();normal_worker=current.worker;current.quit()
    assert not current.timer.isActive() and not current.update_timer.isActive()
    current.worker.wait(timeout=45);normal_worker.wait(timeout=45);assert not retained.parent.exists()
    # Fermeture normale d'un autre processus QGIS, démo encore sous bail au signal aboutToQuit.
    closed=work/'closed.txt'
    code="import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from qgis.core import QgsApplication;from qgis.PyQt.QtCore import QTimer;app=QgsApplication([],False);app.initQgis();from gemapi_qgis.demo_lifetime import lifetime;m=lifetime();f=m.prepare();Path(sys.argv[2]).write_text(str(f.parent));QTimer.singleShot(0,app.quit);app.exec();assert not m.timer.isActive();app.exitQgis()"
    subprocess.run([sys.executable,'-c',code,str(extensions),str(closed)],check=True)
    closed_folder=Path(closed.read_text());deadline=time.monotonic()+45
    while closed_folder.exists() and time.monotonic()<deadline:time.sleep(.1)
    assert not closed_folder.exists(),closed_folder
    print(f'Mise à jour {old_version} -> {VERSION}, 3 rechargements QGIS, baux, intégrité, fournisseurs ouverts, reprise après interruption et fermeture : OK',flush=True)
    app.exitQgis()

if __name__=='__main__':main()
