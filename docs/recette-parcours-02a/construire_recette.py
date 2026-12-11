"""Distribution Windows de recette : base et photos Linux originales inchangées."""
import sys,hashlib,lzma,tarfile,json,re
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
root=Path.cwd();sys.path.insert(0,str(root))
from qgis.core import QgsApplication
app=QgsApplication([],False);app.initQgis()
from plugin.tools import build_plugin as build
from plugin.gemapi_qgis.project_template import project_bytes
out=root/'audits/PARCOURS-02';demo=out/'construction-recette'
demo.mkdir(exist_ok=True)
original=out/'reference-0.9.12/gemapi-qgis-0.9.12.zip'
with ZipFile(original) as z:
    with tarfile.open(fileobj=BytesIO(lzma.decompress(z.read('gemapi_qgis/resources/montagny.tar.xz')))) as tar:
        reference={m.name:tar.extractfile(m).read() for m in tar if m.isfile()}
for name,data in reference.items():
    p=demo/name;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(data)
qgz=project_bytes(demo/'prestations_demo.qgz')
(demo/'prestations_demo.qgz').write_bytes(qgz)
for name,data in reference.items():
    if name!='prestations_demo.qgz':assert (demo/name).read_bytes()==data
tar=build.canonical_demo_tar(demo)
build.verify_demo(lzma.compress(tar,format=lzma.FORMAT_XZ,preset=6))
version=build.validate_plugin()
archive=build.write_archive(version,out/f'gemapi-qgis-{version}.zip',demo=demo)
build.validate_archive(archive)
assert archive.read_bytes()==build.write_archive(version,out/'reproductibilite.zip',demo=demo).read_bytes()
manifest={'version':version,'modele':905,'environnement':'Windows, distribution de recette ; construction canonique Linux restante',
 'zip_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'tar_sha256':hashlib.sha256(tar).hexdigest(),
 'montagny_sqlite_sha256':hashlib.sha256(reference['montagny.sqlite']).hexdigest(),
 'fichiers_canoniques_conserves':{n:hashlib.sha256(v).hexdigest() for n,v in reference.items() if n!='prestations_demo.qgz'},
 'qgz_sha256':hashlib.sha256(qgz).hexdigest(),'reproductibilite_locale_zip':True}
(out/'construction.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(archive)
