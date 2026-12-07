"""Recette 901 des projets vierges et premiers tracés ; lancer avec Python QGIS."""
import os,sys,json,tempfile,shutil,gc
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'plugin'),str(ROOT/'plugin/tests')]
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri,QgsGeometry,QgsCoordinateReferenceSystem
from qgis.gui import QgsMessageBar
from gemapi_qgis.project_service import create_project,inspect_source
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.spatialite_operations import insert
from gemapi_qgis.linear_dialog import LinearDialog
from gemapi_qgis.creation import CreationDialog
from gemapi_qgis.session_data import SessionData
from test_photo_ui import Interface
from uuid import uuid4
app=QgsApplication([],True);app.initQgis()
output=ROOT/'audits/GEMAPI-SIMPLIFICATION-01';output.mkdir(parents=True,exist_ok=True)
work=Path(tempfile.mkdtemp(prefix='projects-',dir=output))
p=QgsProject.instance();iface=Interface();iface.messageBar=lambda:QgsMessageBar()
results=[]
for srid in (2154,*range(3942,3951)):
    project=create_project('Territoire-'+str(srid),work,srid)
    base=project.with_suffix('.sqlite')
    assert inspect_source(base).kind=='database'
    assert p.read(str(project))
    p.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'));iface.canvas.setDestinationCrs(p.crs())
    assert len(p.mapLayers())==67
    assert all(l.isValid() for l in p.mapLayers().values())
    assert len(p.relationManager().relations())==168
    assert all(r.isValid() for r in p.relationManager().relations().values())
    if srid in (2154,3946,3950):
        db=connect(base,'Recette vierge')
        system,ah=str(uuid4()),str(uuid4())
        with transaction(db):
            insert(db,'systemes',dict(id=system,libelle='Système fictif'))
            insert(db,'ah',dict(id=ah,nom='AH fictif'))
        layers={QgsDataSourceUri(l.source()).table():l for l in p.mapLayers().values() if l.providerType()=='spatialite'}
        for table,source,parent in [('digues','qgis_digues_carte',system),('ah_sections','qgis_ah_sections_carte',ah)]:
            dialog=LinearDialog(iface,layers[source],table,parent=parent)
            dialog.name.setText('Premier tracé fictif')
            dialog.save();assert dialog.result()!=1
            dialog.geometry=QgsGeometry.fromWkt('LINESTRING(850000 6500000,850100 6500000)')
            dialog.geometry_changed=True
            dialog.save();assert dialog.result()==1,dialog.status.text()
            assert db.execute('SELECT count(*) FROM '+table).fetchone()==(1,)
        session=SessionData(p,fixed=True)
        form=CreationDialog(iface,session=session)
        assert not form._object_load_failures,form._object_load_failures
        form.shutdown();session.close();db.close()
    results.append(dict(srid=srid,layers=67,relations=168,display=4326,first_objects=srid in (2154,3946,3950)))
    p.clear();app.processEvents();gc.collect()
# Déplacement de dossier autonome avec espaces ; le projet retrouve la base.
source=work/'Territoire-2154';target=work/'Dossier déplacé avec espaces'
shutil.copytree(source,target)
assert p.read(str(target/'Territoire-2154.qgz'))
assert all(l.isValid() for l in p.mapLayers().values())
p.clear()
(output/'projects.json').write_text(json.dumps(results,indent=2),encoding='utf8')
print('10 projets vierges ; 3 SCR métier avec affichage 4326 ; premiers objets ; déplacement : OK')
