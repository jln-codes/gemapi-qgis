"""Équivalence d'écriture par le fournisseur QGIS natif, sur une copie de Montagny."""
from pathlib import Path
from contextlib import closing
import argparse,json,os,shutil,sqlite3,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'plugin')]
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri,QgsGeometry,QgsVectorLayerUtils,QgsFeatureRequest,QgsExpression
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.record import TARGETS
from gemapi_qgis.linked_objects import SUPPORTS

SHAPES={
 'geom_points':('MULTIPOINT((850000 6500000))','MULTIPOINT((850000 6500000),(850010 6500020))'),
 'geom_lignes':('MULTILINESTRING((850000 6500000,850030 6500040))','MULTILINESTRING((850000 6500000,850030 6500040),(850050 6500060,850080 6500090))'),
 'geom_polygones':('MULTIPOLYGON(((850000 6500000,850030 6500000,850030 6500040,850000 6500000)))','MULTIPOLYGON(((850000 6500000,850030 6500000,850030 6500040,850000 6500000)),((850100 6500100,850130 6500100,850130 6500140,850100 6500100)))'),
 'geom':('LINESTRING(850000 6500000,850030 6500040)',),
 'geom_reference':('LINESTRING(850000 6500000,850030 6500040)',)}

def qualify(project_path,database,report,families=None):
    project=QgsProject.instance();assert project.read(str(project_path))
    assert all(l.isValid() for l in project.mapLayers().values())
    messages=[];guard=NativeEditing(messages.append,lambda:None,project)
    layer_map={}
    for l in project.mapLayers().values():
        if l.providerType()=='spatialite':
            u=QgsDataSourceUri(l.source());layer_map[u.table(),u.geometryColumn()]=l
    anchor=layer_map['digues','geom']
    def commit():assert anchor.commitChanges(),anchor.commitErrors()
    try:
        with closing(connect(database,'Contrôle indépendant 906',readonly=True)) as reader:
            for table in (*SUPPORTS,'digues','ah_sections'):
                if families and table not in families:continue
                names=[r[1] for r in reader.execute(f'PRAGMA table_xinfo({table})') if r[6]==0]
                sample=dict(zip(names,reader.execute(f'SELECT {",".join(names)} FROM {table} LIMIT 1').fetchone()))
                geom_fields={r[0] for r in reader.execute('SELECT f_geometry_column FROM geometry_columns WHERE f_table_name=?',(table,))}
                for (family,column),layer in layer_map.items():
                    if family!=table or column not in SHAPES:continue
                    for index,wkt in enumerate(SHAPES[column]):
                        assert anchor.startEditing()
                        shape=QgsGeometry.fromWkt(wkt)
                        feature=QgsVectorLayerUtils.createFeature(layer,shape)
                        for name,value in sample.items():
                            if name not in {'id','version','cree_le','modifie_par','date_modification',*geom_fields} and name in layer.fields().names():feature[name]=value
                        feature['designation']='Recette native 906 '+table
                        if 'multi_explicite' in layer.fields().names():feature['multi_explicite']=index
                        assert layer.addFeature(feature),(table,column,layer.dataProvider().errors())
                        uid=feature['id'];fid=feature.id()
                        assert uid and reader.execute(f'SELECT 1 FROM {table} WHERE id=?',(uid,)).fetchone() is None
                        commit()
                        row=reader.execute(f'SELECT designation,AsBinary({column}),modifie_par FROM {table} WHERE id=?',(uid,)).fetchone()
                        assert row and row[0]=='Recette native 906 '+table and row[1]==bytes(shape.asWkb()) and row[2]
                        original_geom=row[1]
                        assert anchor.startEditing()
                        assert layer.changeAttributeValue(fid,layer.fields().indexOf('designation'),'Attribut modifié')
                        commit()
                        assert reader.execute(f'SELECT designation,AsBinary({column}) FROM {table} WHERE id=?',(uid,)).fetchone()==('Attribut modifié',original_geom)
                        assert anchor.startEditing()
                        shifted=QgsGeometry(shape);shifted.translate(3,4)
                        if table=='ah_sections':
                            shifted=QgsGeometry.fromWkt('LINESTRING(850000 6500000,850060 6500080)')
                        assert layer.changeGeometry(fid,shifted)
                        commit()
                        assert reader.execute(f'SELECT AsBinary({column}) FROM {table} WHERE id=?',(uid,)).fetchone()==(bytes(shifted.asWkb()),)
                        if table=='ah_sections':
                            assert reader.execute('SELECT longueur_m FROM ah_sections WHERE id=?',(uid,)).fetchone()==(100.0,)
                            assert layer.getFeature(fid)['longueur_m_numerique']==100.0
                        if table in SUPPORTS:
                            logical=reader.execute(f'SELECT GeometryType(geometry) FROM {table} WHERE id=?',(uid,)).fetchone()[0]
                            assert logical.startswith('MULTI')==(index==1),logical
                        snapshot=reader.execute(f'SELECT * FROM {table} WHERE id=?',(uid,)).fetchone()
                        assert anchor.startEditing()
                        assert layer.changeAttributeValue(fid,layer.fields().indexOf('designation'),'À annuler')
                        assert layer.changeGeometry(fid,shape)
                        assert anchor.rollBack()
                        assert reader.execute(f'SELECT * FROM {table} WHERE id=?',(uid,)).fetchone()==snapshot
                        assert anchor.startEditing()
                        with closing(connect(database,'Écrivain concurrent',timeout=0)) as writer:
                            try:
                                with transaction(writer):writer.execute(f"UPDATE {table} SET commentaire='Concurrent' WHERE id=?",(uid,))
                            except sqlite3.OperationalError as e:assert 'locked' in str(e),e
                            else:raise AssertionError('Écrivain concurrent accepté')
                        assert anchor.rollBack()
                        # Une observation directe rend la suppression du parent interdite.
                        from gemapi_qgis.surveillance_data import save,delete_record,read_record
                        with closing(connect(database,'Descendant de qualification')) as writer:
                            visit_uid,_=save(writer,'observations',{'date_observation':'2026-12-11','urgence_id':'RefUrgence:99'},(table,uid))
                        assert anchor.startEditing();assert not layer.deleteFeature(fid),(table,'suppression avec descendant')
                        assert anchor.rollBack()
                        with closing(connect(database,'Descendant de qualification')) as writer:
                            delete_record(writer,'observations',visit_uid,read_record(writer,'observations',visit_uid)['version'])
                        assert anchor.startEditing();assert layer.deleteFeature(fid);commit()
                        assert reader.execute(f'SELECT 1 FROM {table} WHERE id=?',(uid,)).fetchone() is None
                        report.append({'famille':table,'colonne':column,'multipartie':index==1,'creation':True,'attributs':True,'geometrie':True,
                                       'annulation':True,'concurrence_verrou':True,'suppression_restreinte':True,'suppression_autorisee':True})
                        print(table,column,'multiple' if index else 'simple','CRUD natif et relecture indépendante OK',flush=True)
            assert not reader.execute('PRAGMA foreign_key_check').fetchall()
            assert reader.execute('PRAGMA integrity_check').fetchone()==('ok',)
        assert not messages,messages
    finally:
        for l in project.mapLayers().values():
            if l.isEditable():l.rollBack()
        guard.close();project.clear()

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('demo',type=Path);cli.add_argument('sortie',type=Path)
    cli.add_argument('--familles',nargs='+');args=cli.parse_args()
    args.sortie.mkdir(parents=True,exist_ok=False)
    for name in ('montagny.sqlite','prestations_demo.qgz'):shutil.copyfile(args.demo/name,args.sortie/name)
    app=QgsApplication([],False,str(args.sortie/'profil'));app.initQgis()
    result=[]
    qualify(args.sortie/'prestations_demo.qgz',args.sortie/'montagny.sqlite',result,args.familles)
    (args.sortie/'resultat.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    app.exitQgis()
