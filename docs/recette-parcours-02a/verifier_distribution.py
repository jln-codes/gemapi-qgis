from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,lzma,tarfile,hashlib,subprocess,sys
from xml.etree import ElementTree as ET
root=Path.cwd();out=root/'audits/PARCOURS-02'
sys.path.insert(0,str(root))
def contents(zip_path):
    with ZipFile(zip_path) as z:
        package={n:z.read(n) for n in z.namelist()}
    with tarfile.open(fileobj=BytesIO(lzma.decompress(package['gemapi_qgis/resources/montagny.tar.xz']))) as tar:
        demo={m.name:tar.extractfile(m).read() for m in tar if m.isfile()}
    with ZipFile(BytesIO(demo['prestations_demo.qgz'])) as z:
        project=ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.qgs'))))
    return package,demo,project
old,reference,a=contents(out/'reference-0.9.12/gemapi-qgis-0.9.12.zip')
new,demo,b=contents(out/'gemapi-qgis-0.9.13.zip')
assert old.keys()==new.keys();assert reference.keys()==demo.keys()
assert all(reference[n]==demo[n] for n in reference if n!='prestations_demo.qgz')
sha=lambda v:hashlib.sha256(v).hexdigest()
catalog=lambda r:{l.findtext('id'):l for l in r.findall('projectlayers/maplayer')}
first,second=catalog(a),catalog(b);assert first.keys()==second.keys()
from qgis.core import QgsDataSourceUri,QgsApplication,QgsProject
app=QgsApplication([],False);app.initQgis()
from plugin.tools.projet_qgis import canonical
changed=[]
for key,l in first.items():
    other=second[key]
    if canonical(l)!=canonical(other):
        table=QgsDataSourceUri(l.findtext('datasource')).table();changed.append(table)
        assert table in ('desordres','observations'),table
        oldform=l.find('attributeEditorForm');newform=other.find('attributeEditorForm')
        assert [x.get('name') for x in newform if x.tag=='attributeEditorContainer']==['Fiche','Traçabilité']
        for node in list(oldform):
            if node.get('name')=='Relations':oldform.remove(node)
        assert canonical(l)==canonical(other)
assert canonical(a.find('relations'))==canonical(b.find('relations'))
for p in ('model/schema.sql','model/dictionnaire.md','plugin/gemapi_qgis/patrimoine.py','plugin/gemapi_qgis/secteurs.py','plugin/gemapi_qgis/linked_objects.py','plugin/gemapi_qgis/record.py','plugin/gemapi_qgis/surveillance_data.py','plugin/gemapi_qgis/surveillance_media.py'):
    assert (root/p).read_bytes().replace(b'\r\n',b'\n')==subprocess.check_output(['git','show','HEAD:'+p]).replace(b'\r\n',b'\n'),p
oldagents=subprocess.check_output(['git','show','HEAD:AGENTS.md']).decode().replace('\r\n','\n')
agents=(root/'AGENTS.md').read_text(encoding='utf-8')
without_context=lambda value:'\n\n'.join(p for p in value.split('\n\n') if not p.startswith('Sur development,'))
assert without_context(oldagents)==without_context(agents)
report={'zip_reference_sha256':sha((out/'reference-0.9.12/gemapi-qgis-0.9.12.zip').read_bytes()),
 'zip_recette_sha256':sha((out/'gemapi-qgis-0.9.13.zip').read_bytes()),'base_et_cinq_jpeg_octets_identiques':True,
 'qgz_changements_configurations':sorted(set(changed)), 'relations_qgis_preservees':len(b.findall('relations/relation')),
 'sources_metier_protegees_identiques':True,'agents_seul_contexte_modifie':True,
 'membres_zip_modifies':[n for n in new if new[n]!=old[n]],'model_user_version':905}
(out/'verification-distribution.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(report,indent=2,ensure_ascii=False))
