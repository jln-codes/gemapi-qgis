"""Contrôles ciblés 0.9.8 : ressources, dix SCR, reproductibilité et PDF fictifs."""
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from qgis.core import QgsApplication, QgsProject, QgsDataSourceUri, QgsVectorLayer, QgsCoordinateReferenceSystem
from gemapi_qgis.project_service import create_project
from gemapi_qgis.project_template import project_bytes
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.feature_details import geometry_details
from gemapi_qgis.demo_storage import verified_tar
from plugin.tools.build_plugin import validate_archive, write_archive

app=QgsApplication([],False);app.initQgis()
reuse='--reuse' in sys.argv
output=Path(sys.argv[1]).resolve();output.mkdir(parents=True,exist_ok=reuse)
report={'srid':[],'empreintes':{}}
for path in [ROOT/'model/schema.sql',ROOT/'dist/montagny.sqlite',*sorted((ROOT/'dist/photos').glob('*.jpg'))]:
    original=subprocess.check_output(['git','show','0cda2ee:'+path.relative_to(ROOT).as_posix()],cwd=ROOT)
    assert original==path.read_bytes(),path
    report['empreintes'][path.relative_to(ROOT).as_posix()]=sha256(original).hexdigest()
archive=ROOT/'dist/gemapi-qgis-0.9.8.zip'
validate_archive(archive)
assert project_bytes(ROOT/'dist/prestations_demo.qgz')==(ROOT/'dist/prestations_demo.qgz').read_bytes()
repeat=write_archive('0.9.8',output/'reproduction.zip',demo=ROOT/'dist')
assert repeat.read_bytes()==archive.read_bytes()
with ZipFile(archive) as z, tarfile.open(fileobj=BytesIO(verified_tar(z.read('gemapi_qgis/resources/montagny.tar.xz')))) as tar:
    for member in tar.getmembers():
        assert tar.extractfile(member).read()==(ROOT/'dist'/member.name).read_bytes()
    assert z.read('gemapi_qgis/resources/project.qgs.in')==(ROOT/'demo/projet/montagny.qgs.in').read_bytes()
report['zip_reproductible']=True
project=QgsProject.instance()
for srid in (2154,*range(3942,3951)):
    path=output/('Recette '+str(srid))/('Recette '+str(srid)+'.qgz')
    if not reuse or not path.exists(): path=create_project('Recette '+str(srid),output,srid)
    assert project.read(str(path))
    assert all(l.isValid() for l in project.mapLayers().values())
    assert len(project.relationManager().relations())==184
    layer=next(l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table()=='qgis_prestations_fiches')
    assert layer.readOnly() and not layer.editFormConfig().initFunction()
    assert layer.fields().indexOf('gemapi_parent_family')>=0
    project.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
    with closing(connect(path.with_suffix('.sqlite'),'Qualification métrique')) as db:
        with transaction(db):
            uid,=db.execute("INSERT INTO sites_terrestres(nom,geom) VALUES ('Site fictif',GeomFromText('MULTIPOLYGON(((0 0,10 0,10 10,0 0)))',?)) RETURNING id",(srid,)).fetchone()
        assert geometry_details(db,('sites_terrestres',uid))==[('Surface géométrique','0,01 ha · 50,00 m²')]
    project.clear()
    report['srid'].append(srid)
from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.report_pdf import export_detailed_report
from gemapi_qgis.photo_paths import resolve_photo
project.setFileName(str(ROOT/'dist/prestations_demo.qgz'))
with closing(connect(ROOT/'dist/montagny.sqlite','Recette PDF',readonly=True)) as db:
    records=prepare_rows(db.execute(build_report_query({},include_geometry=True)).fetchall())
    absent={uid for uid, in db.execute("SELECT id FROM prestations WHERE photo_1 LIKE '%absente-test-pdf-%' OR photo_2 LIKE '%absente-test-pdf-%'")}
    rows=[r for r in records if r['id'] in absent]
    assert len(rows)==20
    references=db.execute('SELECT DISTINCT chemin FROM v_references_photographiques').fetchall()
    assert sum(resolve_photo(path) is None for path, in references)==20
    assert sum(resolve_photo(path) is not None for path, in references)==5
pdf=output/'photographies-indisponibles.pdf'
basemap=QgsVectorLayer('Polygon?crs=EPSG:2154','Fond fictif','memory')
if not reuse or not pdf.exists(): export_detailed_report(rows,str(pdf),export_dpi=90,_shared_basemap=basemap)
extractor=shutil.which('pdftotext') or str(Path.home()/'AppData/Local/Programs/Git/mingw64/bin/pdftotext.exe')
extraction=subprocess.run([extractor,'-enc','UTF-8','-layout',str(pdf),'-'],check=True,capture_output=True)
contents=extraction.stdout.decode('utf-8')
report['avertissements_extracteur_pdf']=len(extraction.stderr.splitlines())
(output/'extraction-pdf.log').write_bytes(extraction.stderr)
assert contents.count('Photographie indisponible')==20
report['pdf_references_absentes']=20
report['zip_sha256']=sha256(archive.read_bytes()).hexdigest()
(output/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
project.clear();app.exitQgis()
