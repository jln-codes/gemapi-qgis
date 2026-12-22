"""Recette Linux complémentaire de SQLITE-04, sur une copie de Montagny."""

import argparse
import hashlib
import platform
import re
import shutil
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from osgeo import gdal
from plugin.tools.demo_reference import demo_directory
from qgis.core import Qgis, QgsApplication, QgsProject
from qgis.PyQt.QtCore import qVersion

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "plugin")]

from gemapi_qgis.management import list_prestations
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.patrimony_spatial import candidate_query
from gemapi_qgis.report_data import build_report_query
from gemapi_qgis.session_data import local_author
from gemapi_qgis.spatialite import EDITION, connect, transaction
from gemapi_qgis.sqlite_uri import sqlite_uri
from model.generer import build



def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(action):
    action()
    samples = []
    for _ in range(25):
        start = time.perf_counter()
        action()
        samples.append(1000 * (time.perf_counter() - start))
    return round(median(samples), 3)


def compare_fixture(path, distributed):
    """Comparer le catalogue et les valeurs de toutes les tables du modèle, y compris les BLOB géométriques."""
    schema = (ROOT / 'model/schema.sql').read_text(encoding='utf-8')
    tables = re.findall(r'^CREATE TABLE (\w+) ', schema, re.M)
    assert len(tables) == (51 if EDITION == "gemapi" else 49) and {'_ecriture', '_qgis_types', 'prestations_objets'} <= set(tables)
    with closing(sqlite3.connect(':memory:', uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        for alias, file in [('generated', path), ('distributed', distributed)]:
            db.execute(f'ATTACH ? AS {alias}', (sqlite_uri(file.resolve()),))
        for table in [*tables, 'sqlite_schema']:
            fields = 'type,name,tbl_name,sql' if table == 'sqlite_schema' else '*'
            queries = [f'SELECT {fields} FROM {alias}.{table}' for alias in ('generated', 'distributed')]
            for first, second in (queries, queries[::-1]):
                assert db.execute(first + ' EXCEPT ' + second + ' LIMIT 1').fetchone() is None, table


def benchmark(db):
    operations = (lambda: list_prestations(db),
                  lambda: db.execute(build_report_query({}, include_geometry=True)).fetchall(),
                  lambda: db.execute(candidate_query('POINT(833455 6508420)', 300)).fetchall())
    print('Médianes chaudes ms', [measure(operation) for operation in operations], flush=True)


def qualify(folder):
    demo = folder / 'Montagny déplacé'
    demo.mkdir()
    path = demo / 'montagny.sqlite'
    build(path, demo=True)
    other = build(folder / 'deux.sqlite', demo=True)
    fingerprints = [digest(file) for file in (path, other)]
    print('SHA256', *fingerprints, 'distribué', digest(demo_directory() / 'montagny.sqlite'), flush=True)
    assert fingerprints[0] == fingerprints[1]
    compare_fixture(path, demo_directory() / 'montagny.sqlite')
    shutil.copytree(demo_directory() / 'photos', demo / 'photos')
    project_file = demo / 'prestations_demo.qgz'
    shutil.copyfile(demo_directory() / project_file.name, project_file)
    with closing(connect(path, 'lecteur', timeout=0.1)) as db:
        print(Qgis.QGIS_VERSION, platform.python_version(), qVersion(), sqlite3.sqlite_version,
              gdal.VersionInfo('RELEASE_NAME'), db.execute(
                  'SELECT spatialite_version(), geos_version(), proj4_version()').fetchone(), flush=True)
        benchmark(db)
        project = QgsProject.instance()
        signals = []
        hook = NativeEditing(signals.append, lambda: None, project)
        try:
            for n in range(3):
                start = time.perf_counter()
                assert project.read(str(project_file))
                print('Ouverture s', round(time.perf_counter() - start, 3), flush=True)
                layer, = project.mapLayersByName('Systèmes d’endiguement')
                row = next(layer.getFeatures())
                assert layer.startEditing()
                field = layer.fields().indexOf('commentaire')
                for i in range(60):
                    assert layer.changeAttributeValue(row.id(), field, f'{n}/{i}')
                    QgsApplication.processEvents()
                    if n == 0:
                        time.sleep(1)
                try:
                    with transaction(db):
                        raise AssertionError('Écrivain concurrent accepté')
                except sqlite3.OperationalError as exc:
                    assert 'locked' in str(exc)
                assert layer.commitChanges()
                value, author = db.execute('SELECT commentaire,modifie_par FROM systemes WHERE id=?',
                                           (row['id'],)).fetchone()
                assert (value, author) == (f'{n}/59', local_author())
                project.clear()
                with transaction(db):
                    assert db.execute('SELECT COUNT(*) FROM _ecriture').fetchone() == (1,)
                assert db.execute('SELECT COUNT(*) FROM _ecriture').fetchone() == (0,)
            assert not signals, signals
        finally:
            hook.close()
            project.clear()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--performances', action='store_true', help="mesurer uniquement les trois requêtes")
    args = parser.parse_args()
    app = QgsApplication([], True)
    app.initQgis()
    with TemporaryDirectory(dir=ROOT / 'audits') as tmp:
        if args.performances:
            path = Path(tmp) / 'montagny.sqlite'
            shutil.copyfile(demo_directory() / 'montagny.sqlite', path)
            with closing(connect(path, 'mesure', readonly=True)) as db:
                benchmark(db)
        else:
            qualify(Path(tmp))
    app.exitQgis()
