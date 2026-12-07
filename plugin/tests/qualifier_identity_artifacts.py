"""Comparer les artefacts 0.9.2 à la livraison 0.9.1 conservée dans Git."""
import argparse,hashlib,json,lzma,subprocess,tarfile
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('distribution',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();root=Path(__file__).resolve().parents[2]
    def historic(name):return subprocess.check_output(['git','show','e613acd:'+name],cwd=root)
    def sha(data):return hashlib.sha256(data).hexdigest()
    result={'baseline':'e613acd','unchanged':{}}
    def identical(name,old,current):
        assert old==current,name
        result['unchanged'][name]={'before':sha(old),'after':sha(current),'bytes':len(current)}
    identical('model/schema.sql',historic('model/schema.sql'),(root/'model/schema.sql').read_bytes())
    names=['montagny.sqlite',*[p.relative_to(args.distribution).as_posix() for p in (args.distribution/'photos').glob('*.jpg')]]
    assert len(names)==6
    for name in names:identical(name,historic('dist/'+name),(args.distribution/name).read_bytes())
    archive=args.distribution/'gemapi-qgis-0.9.2.zip'
    with ZipFile(archive) as z:
        assert all(n.startswith('gemapi_qgis/') for n in z.namelist())
        for name in ('icons/icon.png','icons/icon.svg'):
            identical(name,historic('plugin/gemapi_app/'+name),z.read('gemapi_qgis/'+name))
        identical('schema embarqué',historic('model/schema.sql'),z.read('gemapi_qgis/resources/schema.sql'))
        payload=lzma.decompress(z.read('gemapi_qgis/resources/montagny.tar.xz'))
        with tarfile.open(fileobj=BytesIO(payload)) as tar:
            assert set(tar.getnames())==set(names+['prestations_demo.qgz'])
            for name in tar.getnames():assert tar.extractfile(name).read()==(args.distribution/name).read_bytes(),name
    with ZipFile(BytesIO(historic('dist/prestations_demo.qgz'))) as old,ZipFile(args.distribution/'prestations_demo.qgz') as new:
        assert old.namelist()==new.namelist()
        for name in old.namelist():
            expected=old.read(name)
            if name.endswith('.qgs'):
                expected=expected.replace(b'from gemapi_app.',b'from gemapi_qgis.')
                tree=ET.fromstring(new.read(name))
                assert len(tree.findall('./projectlayers/maplayer'))==67
                assert len(tree.findall('./relations/relation'))==168
            assert expected==new.read(name),name
    result['qgz']={'before':sha(historic('dist/prestations_demo.qgz')),
                   'after':sha((args.distribution/'prestations_demo.qgz').read_bytes()),
                   'layers':67,'relations':168,'change':'Imports des actions Python uniquement'}
    result['demo_tar']={'bytes':len(payload),'sha256':sha(payload)}
    result['zip']={'name':archive.name,'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Base, cinq JPEG, icônes et SQL identiques ; QGZ : seuls les imports changent ; ressources embarquées identiques à la démo autonome : OK')

if __name__=='__main__':main()
