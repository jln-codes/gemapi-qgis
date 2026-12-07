import sqlite3,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def connect(name):
 db=sqlite3.connect(Path(name).resolve().as_uri()+'?mode=ro',uri=True); db.enable_load_extension(True); db.load_extension('mod_spatialite');return db
a,b=connect(sys.argv[1]),connect(sys.argv[2])
errors=[];compared={}
for table, in a.execute("SELECT name FROM sqlite_schema WHERE type='table' AND sql LIKE '%STRICT%'"):
 if table in ('digues_reperes','_ecriture','_qgis_types'):continue
 oldcols=[r[1] for r in a.execute('pragma table_info('+table+')')];newcols=[r[1] for r in b.execute('pragma table_xinfo('+table+')')]
 cols=[c for c in oldcols if c in newcols and c not in ('geometry_reperage',)]
 if table in ('cheminements','desordres'):cols.remove('geometry')
 if table in ('types_cheminement','types_ouvrage_particulier'):where=" WHERE id<>'CAL'"
 else:where=''
 rowsa=a.execute('SELECT '+','.join(cols)+' FROM '+table+where+' ORDER BY id').fetchall()
 rowsb=b.execute('SELECT '+','.join(cols)+' FROM '+table+where+' ORDER BY id').fetchall()
 compared[table]=len(rowsa)
 if rowsa!=rowsb:
  if len(rowsa)!=len(rowsb):errors.append([table,'count',len(rowsa),len(rowsb)])
  else:
   for ra,rb in zip(rowsa,rowsb):
    if ra!=rb:errors.append([table,ra[0],[c for c,x,y in zip(cols,ra,rb) if x!=y]])
assert b.execute('select count(*) from prestations').fetchone()==(100,)
assert b.execute('select count(*) from photos').fetchone()==(5,)
print(json.dumps({'compared':compared,'errors':errors},ensure_ascii=True,indent=2))

assert not errors

assert a.execute('SELECT id,geometry FROM desordres WHERE geometry IS NOT NULL ORDER BY id').fetchall()==b.execute('SELECT id,geometry FROM desordres WHERE id NOT IN (?,?) ORDER BY id',('81ad283b-11cd-5436-9668-bfcda8a84de5','c3dcff2d-fd33-5cac-9f92-07656d9e9b7e')).fetchall()
assert a.execute('SELECT id,revision_validation FROM ah_sections ORDER BY id').fetchall()==b.execute('SELECT id,version FROM ah_sections ORDER BY id').fetchall()
assert b.execute('SELECT count(*) FROM digues WHERE cours_eau_id IS NOT NULL').fetchone()==(5,)
assert b.execute('SELECT count(*) FROM ah WHERE cours_eau_id IS NOT NULL').fetchone()==(5,)
print('Identités, attributs, dates, révisions et captures historiques conservés.')
