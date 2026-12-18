"""Construire l’extension GEMAPI QField et le dossier de recette Montagny."""
import argparse
from contextlib import closing
from configparser import ConfigParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from plugin.gemapi_qgis.spatialite import VERSION as MODEL

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / 'plugin/gemapi_qfield'
FILES = ('__init__.py', 'metadata.txt', 'data.py', 'package.py', 'project.py', 'transfer.py', 'desktop.py', 'permanent.py',
         'heritage.py', 'heritage_store.py', 'heritage_transfer.py', 'scope.py', 'preparation.py',
         'association_store.py', 'association_transfer.py', 'disorder_names.py',
         'prestations_terrain.qml', 'README.md')


def installer_name():
    metadata = ConfigParser()
    metadata.read(PLUGIN / 'metadata.txt', encoding='utf-8')
    return f"gemapi-qfield-{metadata['general']['version']}.zip"


def require_desktop_version(version):
    metadata = ConfigParser()
    metadata.read(PLUGIN / 'metadata.txt', encoding='utf-8')
    expected = metadata['general']['plugin_dependencies']
    if expected != f'gemapi-qgis=={version}':
        raise ValueError(f'La distribution GEMAPI QField requiert {expected}. '
                         f'Desktop {version} doit être construit séparément.')


def mobile_names():
    model = MODEL
    return (f'montagny-terrain-{model}.zip', f'montagny-terrain-{model}-selectif.zip')


def plugin_zip(destination):
    if MODEL != 919:
        raise ValueError('Le format terrain 13 exige le modèle 919.')
    target = destination / installer_name()
    missing = {path.name for path in PLUGIN.glob('*.py')} - set(FILES)
    if missing:
        raise ValueError(f'Modules absents du manifeste gemapi-qfield : {sorted(missing)}')
    files = {name: PLUGIN / name for name in FILES}
    files.update({name: ROOT / name for name in ('LICENSE', 'NOTICE')})
    for name in FILES:
        if name.endswith('.py'):
            compile((PLUGIN / name).read_bytes(), name, 'exec')
    with target.open('xb') as output, ZipFile(output, 'w', compression=ZIP_DEFLATED) as package:
        for name, source in sorted(files.items()):
            info = ZipInfo(f'gemapi_qfield/{name}')
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            package.writestr(info, source.read_bytes())
    return target


def demo_selection(db):
    """Emporter les désordres liés, une fiche mixte complète et une partielle."""
    from gemapi_qfield.scope import Selection

    ouvrage, = db.execute("""
        SELECT d.ah_ouvrage_id FROM prestations_objets a
        JOIN desordres d ON d.id=a.desordre_id WHERE d.ah_ouvrage_id IS NOT NULL
        ORDER BY a.id LIMIT 1
    """).fetchone()
    objects = [('ah_ouvrage', ouvrage)]
    for index, (uid, family, principal) in enumerate(db.execute("""
            SELECT prestation_id, patrimoine_famille, patrimoine_id FROM v_prestations_objets WHERE famille<>'desordres'
            GROUP BY prestation_id, patrimoine_famille, patrimoine_id
            HAVING count(*) > 1 ORDER BY count(*) DESC, prestation_id LIMIT 2
    """)):
        objects.append((family, principal))
        children = db.execute("""SELECT famille, objet_id FROM v_prestations_objets
                                 WHERE prestation_id=? AND famille<>'desordres' ORDER BY famille, objet_id""", (uid,)).fetchall()
        objects.extend(children if index == 0 else children[:1])
    return Selection(objects=tuple(objects), descendants=False)


def demo_zips(destination, desktop, work):
    from .build_plugin import extract_demo

    with ZipFile(desktop) as package:
        metadata = ConfigParser(interpolation=None)
        metadata.read_string(package.read('gemapi_qgis/metadata.txt').decode('utf-8'))
    require_desktop_version(metadata['general']['version'])

    sys.path.insert(0, str(ROOT / 'plugin'))
    from qgis.core import QgsApplication
    from gemapi_qfield.package import archive, prepare
    from gemapi_qgis.spatialite import connect

    app = QgsApplication([], False)
    app.initQgis()
    with TemporaryDirectory(dir=work) as temporary:
        temp = Path(temporary)
        demo = temp / 'bureau'
        extract_demo(desktop, demo)
        source = demo / 'montagny.sqlite'
        with closing(connect(source, readonly=True)) as db:
            actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom, prenom, id').fetchone()
            selective = demo_selection(db)
        paths = []
        selections = (('', None), ('-selectif', selective))
        for (suffix, selection), name in zip(selections, mobile_names()):
            terrain, _ = prepare(source, demo, temp / f'terrain{suffix}', actor, selection=selection)
            for resource in (ROOT / 'LICENSE', ROOT / 'NOTICE', ROOT / 'demo/data/SOURCES.md'):
                (terrain / resource.name).write_bytes(resource.read_bytes())
            target = destination / name
            archive(terrain, target)
            paths.append(target)
    return paths


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sortie', type=Path)
    cli.add_argument('--montagny', type=Path, help=f'ZIP canonique gemapi-qgis modèle {MODEL}')
    cli.add_argument('--travail', type=Path, default=ROOT / 'audits')
    args = cli.parse_args()
    args.sortie.mkdir(parents=True, exist_ok=True)
    print(plugin_zip(args.sortie), flush=True)
    if args.montagny:
        args.travail.mkdir(parents=True, exist_ok=True)
        for product in demo_zips(args.sortie, args.montagny, args.travail):
            print(product, flush=True)
