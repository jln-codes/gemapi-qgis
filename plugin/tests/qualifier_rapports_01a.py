"""Mesures et PDF fictifs des deux rapports de prestations 0.9.10."""
from contextlib import closing
from pathlib import Path
import json,sys,time,subprocess,shutil,statistics
from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsApplication,QgsProject,Qgis
from gemapi_qgis.spatialite import connect
from gemapi_qgis.report_data import *
from gemapi_qgis.report_scope import STRUCTURAL
from gemapi_qgis.report_pdf import export_detailed_report
from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report

out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=False)
app=QgsApplication([],False);app.initQgis()
QgsProject.instance().setFileName(str(demo_directory()/'prestations_demo.qgz'))
report={'qgis':Qgis.QGIS_VERSION,'mesures_ms':{},'pdf':{}}
with closing(connect(demo_directory()/'montagny.sqlite','Recette',readonly=True)) as db:
    def measured(name,fn):
        values=[]
        for i in range(4):
            start=time.perf_counter();result=fn();values.append((time.perf_counter()-start)*1000)
        report['mesures_ms'][name]={'premier':values[0],'mediane_3':statistics.median(values[1:])}
        return result
    options=measured('selecteurs',lambda:{key:db.execute(sql).fetchall() for key,sql in filter_option_queries(True,True).items() if key in REPORT_FILTERS})
    allrows=measured('sans_filtre',lambda:prepare_rows(db.execute(build_report_query({},True)).fetchall()))
    sectors=options['troncons_virtuels']
    sector=next(uid for uid,_ in sectors if db.execute(build_report_query({'troncons_virtuels':[uid]},count_only=True)).fetchone()[0])
    se=next(uid for uid,_ in options['systemes'] if db.execute(build_report_query({'systemes':[uid]},count_only=True)).fetchone()[0])
    sets={}
    for label,filters in [('se',{'systemes':[se]}),('troncon',{'troncons_virtuels':[sector]})]:
        measured('effectif_'+label,lambda:db.execute(build_report_query(filters,count_only=True)).fetchone())
        sets[label]=measured('preselection_'+label,lambda:prepare_rows(db.execute(build_report_query(filters,True)).fetchall()))
    for groups in [('digues',),('systemes','digues','troncons_virtuels')]:
        filters={'systemes':[se],'groups':groups} if groups==('digues',) else {'troncons_virtuels':[sector],'groups':groups}
        rows=prepare_rows(db.execute(build_report_query(filters,True)).fetchall())
        measured('groupes_'+groups[-1],lambda:grouped_entries(rows,groups))
        sets[groups[-1]]=rows
    for label in ('se','troncon'):
        path=out/('fiches-'+label+'.pdf')
        pages=export_detailed_report(sets[label],str(path),editor_name='Recette GEMAPI',map_background='sans')
        report['pdf'][path.name]={'pages':pages,'uuid':[r['id'] for r in sets[label]]}
    for label,filters in [('digues',{'systemes':[se],'groups':['digues']}),('troncons_virtuels',{'troncons_virtuels':[sector],'groups':['systemes','digues','troncons_virtuels']})]:
        path=out/('synthese-'+label+'.pdf')
        pages,maps=export_synthetic_portrait_report(sets[label],filters,str(path),map_background='sans')
        report['pdf'][path.name]={'pages':pages,'cartes':maps,'uuid':[r['id'] for r in sets[label]]}
extractor=shutil.which('pdftotext') or Path.home()/'AppData/Local/Programs/Git/mingw64/bin/pdftotext.exe'
for path in out.glob('*.pdf'):
    result=subprocess.run([str(extractor),'-enc','UTF-8','-layout',str(path),'-'],capture_output=True,check=True)
    (out/(path.stem+'.txt')).write_bytes(result.stdout)
    (out/(path.stem+'-extracteur.txt')).write_bytes(result.stderr)
    report['pdf'][path.name]['avertissements']=len(result.stderr.splitlines())
    assert result.stdout
(out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
app.exitQgis()
