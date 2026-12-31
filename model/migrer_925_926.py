"""Reprendre un catalogue SQLite 925 sans réécrire les lignes métier."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import re
import sqlite3

from plugin.gemapi_qgis.database_builder import split_statements
from plugin.gemapi_qgis.spatialite import load_spatialite, utc_now
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri
from .designations import BEGIN, END
from .migrer_924_925 import integrity, save_source
from .profils import identify, profile_sql


VALIDATION = {'digues', 'ah', 'ah_ouvrage', 'ah_stockage', 'milieux_naturels', 'prestations'}
ASSOCIATIONS = {'garde_prestations_objets_INSERT', 'garde_prestations_objets_UPDATE'}


def source_profile(db):
    return identify(db, version=925)


def apply_catalogue(db, profile, srid, actor):
    sql = profile_sql(profile, srid)
    debut, fin = sql.index(BEGIN), sql.index(END)
    additions = sql[debut + len(BEGIN):fin]
    reference = re.search(r"^\s*(\('RefTypeDesordre:88', 'DPP', [^\n]+\)),\n", sql, re.M)
    if reference is None:
        raise ValueError('Entrée canonique « Dégradation de palplanches » absente.')
    db.execute('INSERT INTO _ecriture(id,auteur,instant) VALUES (1,?,?)', (actor, utc_now()))
    db.execute('INSERT INTO types_desordre (id,code,categorie_id,libelle) VALUES ' + reference[1])
    db.execute('DELETE FROM _ecriture')

    triggers = ASSOCIATIONS | {f'auteur_{table}_UPDATE' for table in VALIDATION
                               if table != 'milieux_naturels' or profile == 'gemapi'}
    tables = VALIDATION if profile == 'gemapi' else VALIDATION - {'milieux_naturels'}
    views = {'prestations_carte', 'prestations_fiches'}
    for statement in split_statements(sql[:debut]):
        ddl = re.sub(r'(?:^\s*--[^\n]*\n)+', '', statement).lstrip()
        match = re.match(r'^ALTER TABLE (\w+) ADD COLUMN valid ', ddl)
        if match and match[1] in tables:
            db.execute(statement)
            tables = tables - {match[1]}
        elif ddl.startswith('ALTER TABLE _ecriture ADD COLUMN designation_'):
            db.execute(statement)
        elif ddl.startswith('CREATE VIEW v_ascendance_desordres '):
            db.execute(statement)
        elif (match := re.match(r'^CREATE VIEW (\w+) ', ddl)) and match[1] in views:
            db.execute(f'DROP VIEW {match[1]}')
            db.execute(statement)
            views.remove(match[1])
        elif (match := re.match(r'^CREATE TRIGGER (\w+) ', ddl)) and match[1] in triggers:
            db.execute(f'DROP TRIGGER {match[1]}')
            db.execute(statement)
            triggers.remove(match[1])
    if tables or triggers or views:
        raise ValueError('Modifications attendues introuvables dans le SQL canonique.')
    for statement in split_statements(additions):
        db.execute(statement)
    errors = db.execute("""SELECT famille,id,designation FROM v_designations_portables
                           WHERE NOT portable OR portable IS NULL ORDER BY famille,id""").fetchall()
    duplicates = db.execute("""SELECT famille,perimetre,cle,group_concat(id)
                                FROM v_designations_portables GROUP BY famille,perimetre,cle
                                HAVING count(*)>1 ORDER BY famille,perimetre,cle""").fetchall()
    if errors or duplicates:
        raise ValueError(f'Désignations à arbitrer avant migration · non portables {errors!r} · doublons {duplicates!r}')
    db.execute('PRAGMA user_version=926')


def migrate(source, backup, *, actor=None):
    """Sauvegarder et migrer à inode constant, les anciennes missions restent liées."""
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
        if actor is None:
            row = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        else:
            row = db.execute('SELECT id FROM techniciens WHERE id=? AND actif=1', (actor,)).fetchone()
        if not row:
            raise ValueError('Un technicien actif est requis pour ajouter l’entrée au référentiel.')
        save_source(source, backup, source_profile, (profile, srid))
        apply_catalogue(db, profile, srid, row[0])
        if identify(db) != (profile, srid):
            raise ValueError('Catalogue cible 926 incorrect.')
        integrity(db)
    return backup


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Base 925 fermée dans QGIS')
    parser.add_argument('sauvegarde', type=Path, help='Chemin neuf de la sauvegarde 925')
    parser.add_argument('--technicien', help='UUID du technicien actif chargé de la mise à niveau')
    args = parser.parse_args()
    print(migrate(args.source, args.sauvegarde, actor=args.technicien))
