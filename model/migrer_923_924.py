"""Reprise explicite d'une base 923 dans une nouvelle base 924, sans écriture sur la source."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_qgis.database_builder import SCHEMA, statements
from plugin.gemapi_qgis.spatialite import load_spatialite
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri
from .profils import APPLICATIONS, fingerprint
from .migrer_924_925 import source_profile

# Signatures des catalogues sources qualifiés (modèle 923).
SOURCE_CATALOGUES = {
    ('gemapi', 2154): '51679af1c70032cc71a9d513f91e8e89c791477d6ec03f8db37c867cde249408',
    ('gemapi', 3942): 'cb581f4adf0a948c3bcfb96d5b95db81c394cf16fd9859b4b41b0fa33a6d8bcc',
    ('gemapi', 3943): 'ae9c294ed08e1c9d6324695651908f9a91c9a987d91ea6f86c85c4972ff89eab',
    ('gemapi', 3944): '1a56ba5c941d5fbdf5992711b61dc3363d17447b85641a78c2c244b1374ea79c',
    ('gemapi', 3945): '6c8d0f8a8f8046163a37c82e9e152b6b61d047c6ba40195276f7d321f76ba510',
    ('gemapi', 3946): '44f3e24eefe842cc8778de4be8a6cf8df39cd2f942a553c3a8d37cb8d939bb8c',
    ('gemapi', 3947): '2204629f2479f418c478da7db71d21391164d7ea520a315530bdba7ff402a8d2',
    ('gemapi', 3948): 'dc6ae1db0461fd50976d48f98be302c59feab02bd1f02d371c98d640e5d29e05',
    ('gemapi', 3949): '0cf5bd163ad284d2be0bf8a1ecaee5ac7f89b4538a5f27a2d80523577d9a43b0',
    ('gemapi', 3950): 'e2098b04381d7276d3fcf80c0877d4092ad6d9c4b29329ed4927fd7a9a415e30',
    ('seah-suivi', 2154): 'acf81f331a6867123026ced0ff2e1c43b812c3b837188345940c386c0eddb115',
    ('seah-suivi', 3942): '5ac4ffded284cac8c87bca0174a0c5494a03ac9d842df289867d28c619c0a009',
    ('seah-suivi', 3943): '66a9fe40cfb67001805a7943211178d2a3134b6b4ca181a7b2691d46b97c0d76',
    ('seah-suivi', 3944): 'aa450edcc256a48d23f4a00a11b57861a193f2411b8f4a7a53fab622860378e8',
    ('seah-suivi', 3945): '75132800d4f5fec85544a6017bbf6b86dca32d27626435c0bb5793755b781637',
    ('seah-suivi', 3946): '4c74358343403c9b32cad1db343da6c400d53fe634334c22b5f2932d793a07b6',
    ('seah-suivi', 3947): '0f4ceabb0bc212aa4a84ba8759a98bc0738f9b53062d3344d15d4de56e515b76',
    ('seah-suivi', 3948): '9fb2e2cdd5e95d82b070d9990f24918630a6d1fe354ad5067b1907b3cc5c6ab9',
    ('seah-suivi', 3949): 'a5ec1018003d454d1f205e0adf61abca84fd1d4d9376b50568772a928864c953',
    ('seah-suivi', 3950): '613362bf09b8501e6d103145ffe21619261503c3830a9af9cc37e681d80c0d9e',
}
ROOTS = ('systemes', 'ah')


def check_integrity(db):
    if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)] or db.execute('PRAGMA foreign_key_check').fetchone():
        raise ValueError('Échec du contrôle d’intégrité SQLite.')


def migrate(source, destination):
    source, destination = Path(source).resolve(strict=True), Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / 'migration.sqlite'
        with closing(sqlite3.connect(sqlite_uri(source), uri=True)) as original, closing(sqlite3.connect(path)) as db:
            load_spatialite(original)
            original.backup(db)
            load_spatialite(db)
            for pragma in ('foreign_keys=ON', 'recursive_triggers=ON', 'ignore_check_constraints=OFF'):
                db.execute(f'PRAGMA {pragma}')
            app_id, = db.execute('PRAGMA application_id').fetchone()
            version, = db.execute('PRAGMA user_version').fetchone()
            profile = next((name for name, value in APPLICATIONS.items() if value == app_id), None)
            srids = db.execute('SELECT DISTINCT srid FROM geometry_columns').fetchall()
            if version != 923 or len(srids) != 1 or SOURCE_CATALOGUES.get((profile, srids[0][0])) != fingerprint(db):
                raise ValueError('Catalogue source 923 non reconnu.')
            srid = srids[0][0]
            check_integrity(db)
            commands = list(statements(SCHEMA, srid))
            with db:
                db.execute('BEGIN IMMEDIATE')
                for table in ROOTS:
                    definition = next(sql for sql in commands if re.search(rf'^CREATE TABLE {table} \(', sql, re.M))
                    column = re.search(rf'(geom BLOB CONSTRAINT {table}_geom_924[^\n]+),\n', definition)[1]
                    db.execute(f'ALTER TABLE {table} ADD COLUMN {column}')
                    for action in ('RecoverGeometryColumn', 'CreateSpatialIndex'):
                        sql = next(sql for sql in commands if f"SELECT {action}('{table}','geom'" in sql)
                        if db.execute(sql).fetchone() != (1,):
                            raise ValueError(f'Échec de {action} pour {table}.')
                    trigger = f'auteur_{table}_UPDATE'
                    db.execute(f'DROP TRIGGER {trigger}')
                    db.execute(next(sql for sql in commands if f'CREATE TRIGGER {trigger} ' in sql))
                db.execute('PRAGMA user_version=924')
                if source_profile(db) != (profile, srid):
                    raise ValueError('Catalogue cible incorrect.')
                check_integrity(db)
        if os.name == 'nt':
            path.rename(destination)
        else:
            os.link(path, destination)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print(migrate(args.source, args.destination))
