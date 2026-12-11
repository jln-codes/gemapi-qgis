"""Vérifier la conservation et les copies indépendantes sur les références Montagny."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4

from model.convertir_908 import convert
from plugin.gemapi_qgis.database_builder import SCHEMA
from plugin.gemapi_qgis.spatialite import connect


def historical_paths(reference, scratch):
    source = scratch / 'historiques.sqlite'
    shutil.copyfile(reference / 'montagny.sqlite', source)
    original = reference / 'photos/photo_4x3.jpg'
    cases = (
        ('Commentaire seul', '', False),
        ('Chemin relatif ancien', original.name, True),
        ('Chemin absolu ancien', str(original), True),
        ('Chemin indisponible A', 'photos/partage-absent.jpg', False),
        ('Chemin indisponible B', 'photos/partage-absent.jpg', False),
        ('Référence hors dossier', 'photos/../montagny.sqlite', False),
    )
    with closing(sqlite3.connect(source)) as db, db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA recursive_triggers=ON')
        db.execute('INSERT INTO _ecriture(id,auteur,instant) VALUES (1,?,?)',
                   ('Témoin historique', '2026-01-01T10:00:00.000000+00:00'))
        parent, = db.execute('SELECT id FROM observations LIMIT 1').fetchone()
        db.executemany('INSERT INTO photos(id,observation_id,commentaire,storage_key) VALUES (?,?,?,?)',
                       ((str(uuid4()), parent, label, old_path) for label, old_path, _ in cases))
        db.execute('DELETE FROM _ecriture')
    output = convert(source, scratch / 'historiques', media_root=reference)
    manifest = json.loads((output.parent / 'conversion-photographies.json').read_text())
    report = {row['id']: row for row in manifest}
    with closing(connect(output, 'Chemins historiques', readonly=True)) as db:
        for label, old_path, available in cases:
            uid, path = db.execute('SELECT id,storage_key FROM photos WHERE commentaire=?', (label,)).fetchone()
            assert report[uid]['reference_source'] == old_path
            assert report[uid]['reference_908'] == path
            if not old_path:
                assert path is None
            elif available:
                assert (output.parent / path).read_bytes() == original.read_bytes()
                assert (output.parent / path).stat().st_nlink == 1
            else:
                assert Path(path).stem == uid and not (output.parent / path).exists()
    return len(cases)


def check_files(target, db, reference, references):
    seen = set()
    absent = 0
    expected_names = set()
    for uid, path in db.execute('SELECT id,storage_key FROM photos'):
        source = reference / references[uid]
        file = target / path
        if source.is_file():
            assert path == f'photos/{uid}.jpg'
            assert file.read_bytes() == source.read_bytes()
            assert not file.is_symlink() and file.stat().st_nlink == 1
            seen.add((file.stat().st_dev, file.stat().st_ino))
            expected_names.add(file.name)
        else:
            assert not file.exists()
            absent += 1
    assert {file.name for file in (target / 'photos').iterdir()} == expected_names
    assert (len(seen), len(expected_names), absent) == (90, 90, 20)
    return {'disponibles': len(seen), 'indisponibles': absent}


def qualify(reference, target, scratch, reference_906=None):
    source = reference / 'montagny.sqlite'
    digest = sha256(source.read_bytes()).hexdigest()
    converted = convert(source, scratch / 'depuis-907')
    assert sha256(source.read_bytes()).hexdigest() == digest
    tables = re.findall(r'^CREATE TABLE (\w+) ', SCHEMA.read_text(encoding='utf-8'), re.M)
    business = [name for name in tables if not name.startswith('_')]
    with closing(connect(target / 'montagny.sqlite', 'Qualification 908', readonly=True)) as db, \
            closing(connect(converted, 'Témoin converti', readonly=True)) as comparison, \
            closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as old:
        old.enable_load_extension(True)
        old.load_extension('mod_spatialite')
        old.enable_load_extension(False)
        for table in business:
            columns = ','.join(row[1] for row in db.execute(f'PRAGMA table_xinfo({table})') if row[1] != 'storage_key')
            query = f'SELECT {columns} FROM {table} ORDER BY id'
            assert db.execute(query).fetchall() == comparison.execute(query).fetchall() == old.execute(query).fetchall(), table
        references = dict(old.execute('SELECT id,storage_key FROM photos'))
        assert len(references) == 110 and len(set(references.values())) == 25
        montage = check_files(target, db, reference, references)
        conversion = check_files(converted.parent, comparison, reference, references)
        for connection in (db, comparison):
            assert connection.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
            assert not connection.execute('PRAGMA foreign_key_check').fetchall()
            assert connection.execute('SELECT count(*),count(DISTINCT storage_key) FROM photos').fetchone() == (110, 110)
        assert db.execute('SELECT count(*) FROM photos WHERE observation_id IS NOT NULL').fetchone() == (5,)
        if reference_906:
            earlier = convert(reference_906 / 'montagny.sqlite', scratch / 'depuis-906')
            with closing(connect(earlier, 'Témoin 906 converti', readonly=True)) as check:
                # Les UUID des emplacements 906 et leurs chemins sont déterministes.
                assert check.execute('SELECT * FROM photos ORDER BY id').fetchall() == comparison.execute(
                    'SELECT * FROM photos ORDER BY id').fetchall()
                assert check_files(earlier.parent, check, reference_906, references) == conversion
    return {'version': 908, 'source_907_sha256': digest, 'tables_metier_comparees': len(business),
            'fiches': len(references), 'montagny': montage, 'conversion_907': conversion,
            'conversion_906': bool(reference_906), 'cas_historiques': historical_paths(reference, scratch),
            'integrite': 'ok', 'violations_fk': 0}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('reference', type=Path)
    cli.add_argument('target', type=Path)
    cli.add_argument('--reference-906', type=Path)
    args = cli.parse_args()
    with TemporaryDirectory(dir='audits') as scratch:
        print(json.dumps(qualify(args.reference.resolve(), args.target.resolve(), Path(scratch),
                                 args.reference_906), indent=2, ensure_ascii=False))
