"""Inventaire documentaire, sans import ni modification du code métier."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile,lzma
from io import BytesIO
from zipfile import ZipFile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
symbols={}
for path in sorted((ROOT/'plugin/gemapi_qgis').glob('*.py')):
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    entries=[]
    def scan(nodes,prefix=''):
        for node in nodes:
            if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                name=prefix+node.name
                entries.append({'symbole':name,'ligne':node.lineno,'fin':node.end_lineno})
                if isinstance(node,ast.ClassDef):scan(node.body,name+'.')
    scan(tree.body)
    symbols[path.relative_to(ROOT).as_posix()]=entries
with ZipFile(ROOT/'dist/gemapi-qgis-0.9.12.zip') as package:
    with tarfile.open(fileobj=BytesIO(lzma.decompress(package.read('gemapi_qgis/resources/montagny.tar.xz')))) as demo:
        qgz=demo.extractfile(next(m for m in demo.getmembers() if m.name.endswith('.qgz'))).read()
with ZipFile(BytesIO(qgz)) as archive:
    project=ET.fromstring(archive.read(next(n for n in archive.namelist() if n.endswith('.qgs'))))
layers=[]
for layer in project.findall('./projectlayers/maplayer'):
    source=layer.findtext('datasource','');table=re.search(r'table="([^"]+)"',source)
    layers.append({'nom':layer.findtext('layername'),'table':table.group(1) if table else None,
                   'id':layer.findtext('id'),'lecture_seule':layer.findtext('readOnly'),
                   'onglets':[e.get('name') for e in layer.findall('attributeEditorForm/attributeEditorContainer')],
                   'init_python':layer.findtext('editforminit'),
                   'actions':[dict(a.attrib) for a in layer.findall('attributeactions/actionsetting')]})
files=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
protected={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in files if p and not p.startswith('docs/')}
data={'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
      'symboles':symbols,'couches':layers,'relations':len(project.findall('./relations/relation')),
      'empreintes_hors_documents':protected}
(out/'inventaire-source.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Inventaire :',len(layers),'couches,',data['relations'],'relations,',len(symbols),'modules.')
