"""PDF de groupes multiples et charge, sur la base fictive préparée par le test 904."""
import sys
from contextlib import closing
from pathlib import Path
import json,time,statistics
from qgis.core import QgsApplication,QgsProject
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.report_data import *
from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
from gemapi_qgis.report_pdf import export_detailed_report
app=QgsApplication([],False);app.initQgis()
out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
with closing(connect(Path(sys.argv[1]),'Recette fictive')) as db:
 ids=[r[0] for r in db.execute('SELECT id FROM troncons_virtuels ORDER BY debut_m')]
 filters={'troncons_virtuels':ids,'groups':['systemes','digues','troncons_virtuels']}
 records=prepare_rows(db.execute(build_report_query(filters,True)).fetchall())
 assert len(records)==6
 entries=grouped_entries(records,filters['groups']);assert len(entries)==9
 result={'uuid_distincts':6,'contributions_groupes':9,'quantite_par_prestation':'320 m'}
 export_detailed_report(records,str(out/'fiches-plusieurs-troncons.pdf'),map_background='sans')
 export_synthetic_portrait_report(records,filters,str(out/'synthese-plusieurs-troncons.pdf'),map_background='sans')
 # Charge de prestations supplémentaires, sur la seule copie synthétique.
 with transaction(db):
  columns=[r[1] for r in db.execute('PRAGMA table_xinfo(prestations)') if r[6]==0 and r[1] not in ('id','cree_le','modifie_par','date_modification')]
  sql='INSERT INTO prestations('+','.join(columns)+') SELECT '+','.join(columns)+' FROM prestations WHERE id=?'
  for i in range(500):db.execute(sql,(records[i%len(records)]['id'],))
 times=[]
 for i in range(4):
  start=time.perf_counter();count=db.execute(build_report_query(filters,count_only=True)).fetchone()[0];times.append((time.perf_counter()-start)*1000)
 result['charge_500']={'effectif':count,'comptage_mediane_ms':statistics.median(times[1:])}
 (out/'plusieurs-troncons.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
app.exitQgis()
