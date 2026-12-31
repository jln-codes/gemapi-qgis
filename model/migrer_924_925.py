"""Mettre à niveau sur place un catalogue 924, après sauvegarde SQLite."""
import argparse
from contextlib import closing
import csv
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_qgis.database_builder import SCHEMA, statements
from plugin.gemapi_qgis.spatialite import load_spatialite
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri
from .profils import APPLICATIONS, fingerprint, identify

TRIGGER = 'auteur_cours_eau_UPDATE'
SOURCE_CATALOGUES = Path(__file__).with_name('catalogues_924.csv')


def integrity(db):
    if (db.execute('PRAGMA integrity_check').fetchall() != [('ok',)]
            or db.execute('PRAGMA foreign_key_check').fetchone()):
        raise ValueError('Échec du contrôle d’intégrité SQLite.')


def source_profile(db):
    with SOURCE_CATALOGUES.open(encoding='ascii', newline='') as stream:
        digest = fingerprint(db)
        matches = [(r['profil'], int(r['srid'])) for r in csv.DictReader(stream)
                   if r['sha256'] == digest]
    app_id, = db.execute('PRAGMA application_id').fetchone()
    if (db.execute('PRAGMA user_version').fetchone() != (924,) or len(matches) != 1
            or APPLICATIONS[matches[0][0]] != app_id
            or db.execute('SELECT DISTINCT srid FROM geometry_columns').fetchall() != [(matches[0][1],)]):
        raise ValueError('Catalogue source 924 non reconnu.')
    return matches[0]


def save_source(source, backup, check, expected):
    """Sauvegarder sous le verrou réservé que détient l'appelant."""
    with TemporaryDirectory(dir=backup.parent) as temp:
        path = Path(temp) / 'sauvegarde.sqlite'
        with (closing(sqlite3.connect(sqlite_uri(source), uri=True)) as reader,
              closing(sqlite3.connect(path)) as saved):
            reader.backup(saved)
            load_spatialite(saved)
            if check(saved) != expected:
                raise ValueError('Catalogue de la sauvegarde incorrect.')
            integrity(saved)
        if os.name == 'nt':
            path.rename(backup)
        else:
            os.link(path, backup)


def migrate(source, backup):
    """Sauvegarder et migrer sans remplacer le fichier ni son identité de mission."""
    source = Path(source).resolve(strict=True)
    backup = Path(backup).absolute()
    if os.path.lexists(backup):
        raise FileExistsError(backup)
    with closing(sqlite3.connect(sqlite_uri(source, 'rw'), uri=True)) as db, db:
        load_spatialite(db)
        for pragma in ('foreign_keys=ON', 'recursive_triggers=ON', 'ignore_check_constraints=OFF'):
            db.execute(f'PRAGMA {pragma}')
        db.execute('BEGIN IMMEDIATE')
        profile, srid = source_profile(db)
        integrity(db)
        if db.execute('SELECT 1 FROM _ecriture').fetchone():
            raise ValueError('Un contexte d’écriture est encore présent dans la base.')

        # Le verrou réservé empêche un écrivain de modifier la base entre
        # la qualification, le cliché de sauvegarde et le changement de SQL.
        save_source(source, backup, source_profile, (profile, srid))

        definition = next(sql for sql in statements(SCHEMA, srid)
                          if f'CREATE TRIGGER {TRIGGER} ' in sql)
        db.execute(f'DROP TRIGGER {TRIGGER}')
        db.execute(definition)
        db.execute('PRAGMA user_version=925')
        if identify(db, version=925) != (profile, srid):
            raise ValueError('Catalogue cible 925 incorrect.')
        integrity(db)
    return backup


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Base 924 fermée dans QGIS')
    parser.add_argument('sauvegarde', type=Path, help='Chemin neuf de la sauvegarde 924')
    args = parser.parse_args()
    print(migrate(args.source, args.sauvegarde))
