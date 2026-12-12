"""Construire l’extension GEMAPI Terrain et le dossier de recette Montagny."""
import argparse
from contextlib import closing
from configparser import ConfigParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .build_plugin import ROOT, extract_demo

PLUGIN = ROOT / 'plugin/gemapi_terrain'
FILES = ('__init__.py', 'metadata.txt', 'data.py', 'package.py', 'project.py', 'transfer.py', 'desktop.py', 'permanent.py',
         'prestations_terrain.qml', 'README.md')


def plugin_zip(destination):
    metadata = ConfigParser()
    metadata.read(PLUGIN / 'metadata.txt', encoding='utf-8')
    version = metadata['general']['version']
    target = destination / f'gemapi-terrain-{version}.zip'
    files = {name: PLUGIN / name for name in FILES}
    files.update({name: ROOT / name for name in ('LICENSE', 'NOTICE')})
    for name in FILES:
        if name.endswith('.py'):
            compile((PLUGIN / name).read_bytes(), name, 'exec')
    with target.open('xb') as output, ZipFile(output, 'w', compression=ZIP_DEFLATED) as package:
        for name, source in sorted(files.items()):
            info = ZipInfo(f'gemapi_terrain/{name}')
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            package.writestr(info, source.read_bytes())
    return target


def demo_zip(destination, desktop, work):
    sys.path.insert(0, str(ROOT / 'plugin'))
    from qgis.core import QgsApplication
    from gemapi_terrain.package import archive, prepare
    from gemapi_qgis.spatialite import VERSION, connect

    app = QgsApplication([], False)
    app.initQgis()
    with TemporaryDirectory(dir=work) as temporary:
        temp = Path(temporary)
        demo = temp / 'bureau'
        extract_demo(desktop, demo)
        source = demo / 'montagny.sqlite'
        with closing(connect(source, readonly=True)) as db:
            actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom, prenom, id').fetchone()
        terrain, _ = prepare(source, demo, temp / 'terrain', actor)
        for src, name in ((ROOT / 'LICENSE', 'LICENSE'), (ROOT / 'NOTICE', 'NOTICE'),
                          (ROOT / 'demo/data/SOURCES.md', 'SOURCES.md')):
            (terrain / name).write_bytes(src.read_bytes())
        target = destination / f'montagny-terrain-{VERSION}.zip'
        archive(terrain, target)
    return target


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sortie', type=Path)
    cli.add_argument('--montagny', type=Path, help='ZIP canonique gemapi-qgis 0.9.20')
    cli.add_argument('--travail', type=Path, default=ROOT / 'audits')
    args = cli.parse_args()
    args.sortie.mkdir(parents=True, exist_ok=True)
    print(plugin_zip(args.sortie), flush=True)
    if args.montagny:
        args.travail.mkdir(parents=True, exist_ok=True)
        print(demo_zip(args.sortie, args.montagny, args.travail), flush=True)
