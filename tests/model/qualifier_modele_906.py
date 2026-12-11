"""Différences métier 905/906 et longueur des sections dans les dix SCR métriques."""
from pathlib import Path
from contextlib import closing
import argparse,hashlib,json,math,re,sqlite3,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'plugin')]
from model.generer import build,SCHEMA
from plugin.gemapi_qgis.spatialite import connect,transaction
from plugin.gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
from plugin.tools.projet_qgis import generate
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri

def raw(path):
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    db.enable_load_extension(True);db.load_extension('mod_spatialite');db.enable_load_extension(False)
    return db

def compare(before,after):
    changes=[]
    tables=re.findall(r'^CREATE TABLE (\w+) ',SCHEMA.read_text(encoding='utf-8'),re.M)
    with closing(raw(before)) as old,closing(raw(after)) as new:
        assert old.execute('PRAGMA user_version').fetchone()==(905,)
        assert new.execute('PRAGMA user_version').fetchone()==(906,)
        for table in tables:
            fields=[r[1] for r in old.execute(f'PRAGMA table_xinfo({table})')]
            key='id' if 'id' in fields else fields[0]
            sql=f'SELECT {",".join(fields)} FROM {table} ORDER BY {key}'
            previous=old.execute(sql).fetchall();current=new.execute(sql).fetchall()
            assert len(previous)==len(current),(table,len(previous),len(current))
            for a,b in zip(previous,current):
                identifier=a[fields.index(key)]
                assert identifier==b[fields.index(key)],(table,identifier)
                for field,x,y in zip(fields,a,b):
                    if x!=y:
                        assert table=='ah_sections' and field in ('designation','commentaire'),(table,identifier,field)
                        changes.append({'uuid':identifier,'champ':field,'avant':x,'apres':y})
        assert len(changes)==8,changes
        assert len({c['uuid'] for c in changes})==5
        assert new.execute('SELECT count(*) FROM ah_sections WHERE longueur_m IS NOT ST_Length(geom_reference)').fetchone()==(0,)
        assert not new.execute('PRAGMA foreign_key_check').fetchall()
        assert new.execute('PRAGMA integrity_check').fetchone()==('ok',)
        old_objects={(r[0],r[1]):r[2] for r in old.execute("SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'")}
        new_objects={(r[0],r[1]):r[2] for r in new.execute("SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'")}
        assert old_objects.keys()==new_objects.keys()
        modified=[f'{kind}:{name}' for (kind,name),ddl in old_objects.items() if new_objects[kind,name]!=ddl]
        assert set(modified)=={'table:ah_sections','view:v_objets_patrimoine'},modified
        return {'tables_comparees':len(tables),'differences':changes,'objets_catalogue_modifies':modified,
                'geometries_et_autres_attributs_identiques':True}

def metrics(directory):
    result=[]
    for srid in QUALIFIED_BUSINESS_CRS:
        folder=directory/str(srid);folder.mkdir(parents=True,exist_ok=False)
        database=build(folder/'controle.sqlite',srid=srid)
        with closing(connect(database,'Qualification 906')) as db:
            with transaction(db):
                parent=db.execute("INSERT INTO ah(designation) VALUES('AH fictif de qualification') RETURNING id").fetchone()[0]
                uid=db.execute("INSERT INTO ah_sections(ah_id,geom_reference,valide_par) VALUES(?,GeomFromText(?,?),'Qualification 906') RETURNING id",
                               (parent,'LINESTRING(850000 6500000,850030.12345 6500040.6789)',srid)).fetchone()[0]
            first=db.execute('SELECT longueur_m FROM ah_sections WHERE id=?',(uid,)).fetchone()[0]
            assert math.isclose(first,math.hypot(30.12345,40.6789),abs_tol=1e-8)
            assert first!=round(first,2)
            try:
                with transaction(db):db.execute('UPDATE ah_sections SET longueur_m=0 WHERE id=?',(uid,))
            except sqlite3.DatabaseError:pass
            else:raise AssertionError('Mesure générée modifiable')
            with transaction(db):
                db.execute('UPDATE ah_sections SET geom_reference=GeomFromText(?,?) WHERE id=?',('LINESTRING(850000 6500000,850060 6500080)',srid,uid))
            assert db.execute('SELECT longueur_m FROM ah_sections WHERE id=?',(uid,)).fetchone()==(100.0,)
        qgz=folder/'controle.qgz';generate(qgz,database)
        project=QgsProject.instance();assert project.read(str(qgz.resolve()))
        layers=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table()=='ah_sections']
        assert layers and all(l.isValid() for l in layers)
        for layer in layers:
            assert 'gemapi_section' not in layer.fields().names()
            idx=layer.fields().indexOf('longueur_m_numerique');assert idx>=0
            assert layer.editFormConfig().readOnly(idx)
            feature=next(layer.getFeatures());assert feature['longueur_m_numerique']==100.0
            assert 'Section ' in layer.displayExpression()
        project.clear()
        result.append({'epsg':srid,'longueur_non_arrondie':first,'apres_modification_m':100,'sql_non_modifiable':True,'champ_qgis_visible_non_modifiable':True})
        print('EPSG',srid,'longueur SQL et présentation native OK',flush=True)
    return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('avant',type=Path);cli.add_argument('apres',type=Path);cli.add_argument('sortie',type=Path);args=cli.parse_args()
    args.sortie.mkdir(parents=True,exist_ok=False)
    app=QgsApplication([],False);app.initQgis()
    result=compare(args.avant,args.apres);result['scr']=metrics(args.sortie/'scr')
    (args.sortie/'resultat.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    app.exitQgis()
