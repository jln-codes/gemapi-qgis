"""Qualifier le ZIP extrait dans un profil vierge et une démonstration temporaire."""
import argparse,os,sys,tempfile,sqlite3,hashlib,shutil,gc
from pathlib import Path
from zipfile import ZipFile
p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip',type=Path);p.add_argument('sortie',type=Path);a=p.parse_args()
a.sortie.mkdir(parents=True,exist_ok=True)
work=Path(tempfile.mkdtemp(prefix='extraction-',dir=a.sortie.resolve()))
with ZipFile(a.zip) as z:
    assert all(n.startswith('gemapi_qgis/') and '..' not in Path(n).parts for n in z.namelist())
    z.extractall(work/'extensions')
sys.path.insert(0,str(work/'extensions'))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsApplication,QgsProject,Qgis
app=QgsApplication([],True,str(work/'profil'));app.initQgis()
from gemapi_qgis import demo_storage
from gemapi_qgis.project_service import create_project,inspect_source
from gemapi_qgis.spatialite import APPLICATION_ID
from gemapi_qgis.project_resources import resource_path
assert Path(demo_storage.__file__).is_relative_to(work)
# Isoler les copies temporaires et leur registre sous audits/.
tempfile.tempdir=str(work)
first,lease1=demo_storage.prepare();second,lease2=demo_storage.prepare()
assert first!=second
assert (first/'montagny.sqlite').read_bytes()==(second/'montagny.sqlite').read_bytes()
assert len(list((first/'photos').glob('*.jpg')))==5
assert inspect_source(first/'montagny.sqlite').kind=='database'
project=QgsProject.instance();assert project.read(str(first/'prestations_demo.qgz'))
assert all(l.isValid() for l in project.mapLayers().values())
assert all(r.isValid() for r in project.relationManager().relations().values())
project.clear();app.processEvents();gc.collect()
blank=create_project('Premier projet',work,3950)
assert project.read(str(blank)) and all(l.isValid() for l in project.mapLayers().values())
project.clear()
for version in (800,900):
    old=work/('historique-'+str(version)+'.sqlite')
    with sqlite3.connect(old) as db:
        db.execute('PRAGMA application_id='+str(APPLICATION_ID));db.execute('PRAGMA user_version='+str(version))
    before=hashlib.sha256(old.read_bytes()).digest()
    result=inspect_source(old);assert result.kind=='incompatible' and 'migration' in result.reason
    assert hashlib.sha256(old.read_bytes()).digest()==before
lease1.unlock();lease2.unlock()
demo_storage.collect(demo_storage.private_root())
assert not first.exists() and not second.exists()
print(Qgis.QGIS_VERSION,'ZIP extrait, profil vierge, référence vérifiée, deux démos indépendantes, collecte, base vierge CC50, rejet 800/900 sans écriture : OK')
