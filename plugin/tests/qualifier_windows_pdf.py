"""Representative network PDF through the installed edition's worker."""
from contextlib import closing
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
from qgis.core import QgsApplication

plugins, package, root, output = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
sys.path.insert(0,str(plugins))
module = lambda name: importlib.import_module(package+'.'+name)
app = QgsApplication([], False)
app.initQgis()
with closing(module('spatialite').connect(root/'montagny.sqlite',readonly=True)) as db:
    data=module('report_data')
    all_records=data.prepare_rows(db.execute(data.build_report_query({},include_geometry=True)).fetchall())
    absent=next(r for r in all_records if any('absente-test-pdf-' in (r.get(k) or '') for k in ('photo_1','photo_2')))
    records=[all_records[0],absent] if all_records[0]['id'] != absent['id'] else [absent]
    missing=[key for key, in db.execute('SELECT storage_key FROM photos')
             if key and not module('photo_paths').resolve_reference(root,key)]
    assert len(missing)==20 and all('absente-test-pdf-' in key for key in missing)
output.mkdir(parents=True,exist_ok=True)
request=output/'request.json'
request.write_text(json.dumps(dict(records=records,report_kind='detailed',map_background='sans')),encoding='utf-8')
pdf=output/'representative.pdf'
result=subprocess.run([sys.executable,str(Path(module('report_worker').__file__)),str(request),str(pdf)],
                      capture_output=True,text=True,timeout=120,
                      env=dict(os.environ,GEMAPI_QGIS_PROJECT_FILE=str(root/'prestations_demo.qgz')))
(output/'worker.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
assert result.returncode==0 and pdf.stat().st_size>1000
print(package,'PDF bytes',pdf.stat().st_size,flush=True)
app.exitQgis()
