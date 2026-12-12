"""Convertir une base 908 en une nouvelle base 909 et établir un relevé privé."""
import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_qgis.database_builder import SCHEMA, install_schema
from plugin.gemapi_qgis.spatialite import APPLICATION_ID, VERSION, GemapiConnection, connect, installed_srid
from .convertir_908 import assert_integrity

REMOVED = {'techniciens': 'login', 'observations': 'observateur', 'photos': 'photographe'}
TECHNICAL = {'postgres', 'postgresql', 'sqlite', 'system', 'système', 'systeme'}


def normalized(value):
    return ' '.join((value or '').casefold().split())


def identity_resolver(db):
    by_name = defaultdict(set)
    ids = set()
    for uid, nom, prenom, login in db.execute('SELECT id,nom,prenom,login FROM techniciens'):
        ids.add(uid)
        names = (f'{prenom} {nom}', f'{nom} {prenom}') if normalized(prenom) and normalized(nom) else ()
        for label in (login, *names):
            if key := normalized(label):
                by_name[key].add(uid)

    def resolve(value):
        if value in ids:
            return value, 'uuid exact'
        key = normalized(value)
        if not key:
            return None, 'vide'
        if key in TECHNICAL:
            return None, 'identité technique'
        candidates = by_name.get(key, set())
        if len(candidates) == 1:
            return next(iter(candidates)), 'référentiel exact et unique'
        return None, 'ambigu' if candidates else 'inconnu'

    return resolve


def transfer(db, old, report):
    tables = re.findall(r'^CREATE TABLE (\w+) ', SCHEMA.read_text(encoding='utf-8'), re.M)
    resolve = identity_resolver(old)
    db.execute('PRAGMA defer_foreign_keys=ON')
    for table in (name for name in tables if not name.startswith('_')):
        source_fields = {row[1] for row in old.execute(f'PRAGMA table_xinfo({table})')}
        fields = [r[1] for r in db.execute(f'PRAGMA table_xinfo({table})') if r[6] == 0 and r[1] in source_fields]
        if 'modifie_par' in fields:
            fields.append('cree_par')
            if 'cree_le' not in source_fields:
                fields.append('cree_le')
        rows = []
        removed = REMOVED.get(table)
        for row in old.execute(f'SELECT * FROM {table} ORDER BY id'):
            values = dict(row)
            uid = values['id']
            if 'modifie_par' in fields:
                previous = values['modifie_par']
                author, result = resolve(previous)
                if previous is not None:
                    report['derniers_auteurs'].append({'table': table, 'id': uid, 'source': previous,
                                                       'technicien_id': author, 'résolution': result})
                values['modifie_par'] = author
                values['cree_par'] = None
            if removed and values[removed] is not None:
                report['champs_supprimés'].append({'table': table, 'id': uid, 'champ': removed,
                                                  'valeur': values[removed]})
            rows.append(tuple(values.get(name) for name in fields))
        columns = ','.join(fields)
        db.execute(f'DELETE FROM {table}')
        db.executemany(f'INSERT INTO {table} ({columns}) VALUES ({",".join("?" for _ in fields)})', rows)
        if rows != db.execute(f'SELECT {columns} FROM {table} ORDER BY id').fetchall():
            raise ValueError(f'Différence de données pour {table}.')
        report['effectifs'][table] = len(rows)


def copy_photos(old, root, target):
    """Les chemins relatifs restent identiques. Les références externes sont signalées."""
    source = root / 'photos'
    target.mkdir()
    had_safe_folder = source.is_dir() and source.resolve().is_relative_to(root)
    if had_safe_folder:
        for path in sorted(source.rglob('*')):
            relative = path.relative_to(source)
            if path.is_file() and path.resolve().is_relative_to(source.resolve()):
                copy = target / relative
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, copy)
    issues = []
    for uid, key in old.execute('SELECT id,storage_key FROM photos WHERE storage_key IS NOT NULL ORDER BY id'):
        normal = key.strip().replace('\\', '/')
        path = PurePosixPath(normal)
        if path.is_absolute() or PureWindowsPath(normal).drive:
            issues.append({'id': uid, 'chemin': key, 'état': 'chemin absolu historique conservé'})
        elif not path.parts or '..' in path.parts:
            issues.append({'id': uid, 'chemin': key, 'état': 'chemin relatif historique non portable'})
        else:
            local = path.parts[1:] if path.parts[0] == 'photos' else path.parts
            if not (target.joinpath(*local)).is_file():
                issues.append({'id': uid, 'chemin': key, 'état': 'fichier absent ou hors du dossier autorisé'})
    return issues


def convert(source, destination, *, media_root=None):
    if VERSION != 909:
        raise ValueError('Utilisez la version de cet outil livrée avec le modèle 909.')
    source = Path(source).resolve(strict=True)
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    root = Path(media_root or source.parent).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True, factory=GemapiConnection)) as old:
        old.enable_load_extension(True)
        old.load_extension('mod_spatialite')
        old.enable_load_extension(False)
        old.execute('BEGIN')
        version, = old.execute('PRAGMA user_version').fetchone()
        app_id, = old.execute('PRAGMA application_id').fetchone()
        if (app_id, version) != (APPLICATION_ID, 908):
            raise ValueError('Une base GEMAPI 908 est requise.')
        if old.execute('SELECT count(*) FROM _ecriture').fetchone()[0]:
            raise ValueError('Le contexte d’écriture source doit être fermé.')
        assert_integrity(old)
        srid = installed_srid(old)
        old.row_factory = sqlite3.Row
        destination.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=destination.parent) as temp:
            stage = Path(temp)
            database = stage / source.name
            report = {'modèle_source': 908, 'modèle_cible': 909, 'effectifs': {},
                      'derniers_auteurs': [], 'champs_supprimés': []}
            report['références_photo'] = copy_photos(old, root, stage / 'photos')
            with closing(connect(database, create=True)) as db:
                install_schema(db, srid, restore=lambda target: transfer(target, old, report))
                assert_integrity(db)
            filename = stage / 'conversion-identites-909.json'
            filename.touch(mode=0o600, exist_ok=False)
            filename.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            destination.mkdir()
            published = []
            try:
                for entry in stage.iterdir():
                    path = destination / entry.name
                    entry.rename(path)
                    published.append(path)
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
