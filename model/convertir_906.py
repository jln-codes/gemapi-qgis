"""Copier une base GEMAPI 906 vers un fichier 907 neuf, sans déplacer de médias."""
import argparse
from contextlib import closing
from itertools import zip_longest
import os
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_qgis.database_builder import SCHEMA, install_schema
from plugin.gemapi_qgis.spatialite import APPLICATION_ID, GemapiConnection, connect, installed_srid
from .photos_907 import prestation_photos


def assert_integrity(db):
    if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Le contrôle d’intégrité SQLite ou des clés étrangères a échoué.')


def transfer(db, old):
    tables = re.findall(r'^CREATE TABLE (\w+) ', SCHEMA.read_text(encoding='utf-8'), re.M)
    db.execute('PRAGMA defer_foreign_keys=ON')
    for table in (name for name in tables if not name.startswith('_')):
        old_fields = {row[1] for row in old.execute(f'PRAGMA table_xinfo({table})')}
        fields = [r[1] for r in db.execute(f'PRAGMA table_xinfo({table})') if r[6] == 0 and r[1] in old_fields]
        columns = ','.join(fields)
        db.execute(f'DELETE FROM {table}')
        if table == 'photos':
            order = 'row_number() OVER (PARTITION BY observation_id ORDER BY date_photo DESC,id)'
            rows = old.execute(f'SELECT {columns},{order} FROM photos')
            db.executemany(f'INSERT INTO photos ({columns},ordre) VALUES ({",".join("?" for _ in range(len(fields)+1))})', rows)
        else:
            db.executemany(f'INSERT INTO {table} ({columns}) VALUES ({",".join("?" for _ in fields)})',
                           old.execute(f'SELECT {columns} FROM {table}'))
        query = f'SELECT {columns} FROM {table} ORDER BY id'
        if any(before != after for before, after in zip_longest(old.execute(query), db.execute(query))):
            raise ValueError(f'Différence de données pour {table}.')
    source = old.execute('SELECT * FROM prestations ORDER BY id')
    fields = [column[0] for column in source.description]
    for row in source:
        for record in prestation_photos(dict(zip(fields, row))):
            db.execute(f'INSERT INTO photos ({",".join(record)}) VALUES ({",".join("?" for _ in record)})',
                       tuple(record.values()))


def convert(source, destination):
    source, destination = Path(source).resolve(strict=True), Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    uri = source.as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True, factory=GemapiConnection)) as old:
        old.enable_load_extension(True)
        old.load_extension('mod_spatialite')
        old.enable_load_extension(False)
        if (old.execute('PRAGMA application_id').fetchone()[0],
                old.execute('PRAGMA user_version').fetchone()[0]) != (APPLICATION_ID, 906):
            raise ValueError('Une base GEMAPI 906 est requise.')
        old.execute('BEGIN')
        assert_integrity(old)
        srid = installed_srid(old)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=destination.parent) as folder:
            path = Path(folder) / 'conversion.sqlite'
            with closing(connect(path, 'Conversion GEMAPI', create=True)) as db:
                install_schema(db, srid, restore=lambda target: transfer(target, old))
                assert_integrity(db)
            os.link(path, destination)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print(convert(args.source, args.destination))
