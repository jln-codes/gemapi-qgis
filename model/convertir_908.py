"""Convertir une base 906 ou 907 en un dossier 908 autonome et neuf."""
import argparse
from contextlib import closing
from itertools import zip_longest
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from uuid import UUID

from plugin.gemapi_qgis.database_builder import SCHEMA, install_schema
from plugin.gemapi_qgis.spatialite import APPLICATION_ID, VERSION, GemapiConnection, connect, installed_srid
from .photos_907 import prestation_photos


def assert_integrity(db):
    if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Le contrôle d’intégrité SQLite ou des clés étrangères a échoué.')


def resolve_historical(reference, root):
    normal = reference.strip().replace('\\', '/')
    relative = PurePosixPath(normal)
    if PureWindowsPath(normal).drive or relative.is_absolute():
        candidate = Path(normal)
        if not candidate.is_absolute():
            return None, 'chemin historique d’un autre système'
    else:
        allowed = (root / 'photos').resolve()
        if not relative.parts or '..' in relative.parts or not allowed.is_relative_to(root):
            return None, 'chemin relatif hors du dossier photographique'
        parts = relative.parts[1:] if relative.parts[0] == 'photos' else relative.parts
        candidate = allowed.joinpath(*parts).resolve()
        if not candidate.is_relative_to(allowed):
            return None, 'lien sortant du dossier photographique'
    return (candidate, 'copié') if candidate.is_file() else (None, 'fichier indisponible')


def photos_from(old, version):
    query = 'SELECT * FROM photos ORDER BY id'
    if version == 906:
        query = ('SELECT *,row_number() OVER (PARTITION BY observation_id ORDER BY date_photo DESC,id) AS ordre '
                 'FROM photos ORDER BY id')
    for row in old.execute(query):
        yield dict(row)
    if version == 906:
        for row in old.execute('SELECT * FROM prestations ORDER BY id'):
            yield from prestation_photos(dict(row))


def transfer_photos(db, old, revision, root, stage):
    records = []
    for photo in photos_from(old, revision):
        uid, previous = photo['id'], photo['storage_key']
        if previous is None or not previous.strip():
            path, state = None, 'fiche sans fichier'
        else:
            if str(UUID(uid)) != uid:
                raise ValueError(f'Identité photographique invalide : {uid}')
            source, state = resolve_historical(previous, root)
            suffix = PurePosixPath(previous.strip().replace('\\', '/')).suffix.lower()
            extension = suffix if re.fullmatch(r'\.[a-z0-9]{1,12}', suffix) else '.bin'
            path = f'photos/{uid}{extension}'
            if source:
                with source.open('rb') as original, (stage / path).open('xb') as copy:
                    shutil.copyfileobj(original, copy)
        photo['storage_key'] = path
        columns = ','.join(photo)
        db.execute(f'INSERT INTO photos ({columns}) VALUES ({",".join("?" for _ in photo)})',
                   tuple(photo.values()))
        installed = db.execute(f'SELECT {columns} FROM photos WHERE id=?', (uid,)).fetchone()
        if installed != tuple(photo.values()):
            raise ValueError(f'Différence de données pour la photographie {uid}.')
        records.append({'id': uid, 'reference_source': previous, 'reference_908': path, 'etat': state})
    return records


def transfer(db, old, version, root, stage):
    tables = re.findall(r'^CREATE TABLE (\w+) ', SCHEMA.read_text(encoding='utf-8'), re.M)
    db.execute('PRAGMA defer_foreign_keys=ON')
    for table in (name for name in tables if not name.startswith('_') and name != 'photos'):
        old_fields = {row[1] for row in old.execute(f'PRAGMA table_xinfo({table})')}
        fields = [r[1] for r in db.execute(f'PRAGMA table_xinfo({table})') if r[6] == 0 and r[1] in old_fields]
        columns = ','.join(fields)
        db.execute(f'DELETE FROM {table}')
        query = f'SELECT {columns} FROM {table} ORDER BY id'
        rows = (tuple(row) for row in old.execute(query))
        db.executemany(f'INSERT INTO {table} ({columns}) VALUES ({",".join("?" for _ in fields)})', rows)
        before = (tuple(row) for row in old.execute(query))
        if any(a != b for a, b in zip_longest(before, db.execute(query))):
            raise ValueError(f'Différence de données pour {table}.')
    with (stage / 'conversion-photographies.json').open('x', encoding='utf-8') as report:
        json.dump(transfer_photos(db, old, version, root, stage), report, indent=2, ensure_ascii=False)
        report.write('\n')


def convert(source, destination, *, media_root=None):
    if VERSION != 908:
        raise ValueError("Utilisez l’outil livré avec gemapi-qgis 0.9.18 pour convertir d’abord en 908.")
    source, destination = Path(source).resolve(strict=True), Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    media_root = Path(media_root or source.parent).resolve(strict=True)
    if not media_root.is_dir():
        raise NotADirectoryError(media_root)
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True, factory=GemapiConnection)) as old:
        old.enable_load_extension(True)
        old.load_extension('mod_spatialite')
        old.enable_load_extension(False)
        version, = old.execute('PRAGMA user_version').fetchone()
        if old.execute('PRAGMA application_id').fetchone()[0] != APPLICATION_ID or version not in (906, 907):
            raise ValueError('Une base GEMAPI 906 ou 907 est requise.')
        old.execute('BEGIN')
        assert_integrity(old)
        old.row_factory = sqlite3.Row
        srid = installed_srid(old)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=destination.parent) as folder:
            stage = Path(folder)
            (stage / 'photos').mkdir()
            database = stage / source.name
            with closing(connect(database, 'Conversion GEMAPI', create=True)) as db:
                install_schema(db, srid, restore=lambda target: transfer(target, old, version, media_root, stage))
                assert_integrity(db)
            destination.mkdir()
            published = []
            try:
                for path in (stage / 'photos', stage / 'conversion-photographies.json', database):
                    target = destination / path.name
                    path.rename(target)
                    published.append(target)
            except BaseException:
                for path in reversed(published):
                    shutil.rmtree(path) if path.is_dir() else path.unlink()
                destination.rmdir()
                raise
    return destination / source.name


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path, help='Dossier de projet neuf')
    parser.add_argument('--racine-medias', type=Path, help='Dossier de l’ancien projet si différent de celui de la base')
    args = parser.parse_args()
    print(convert(args.source, args.destination, media_root=args.racine_medias))
