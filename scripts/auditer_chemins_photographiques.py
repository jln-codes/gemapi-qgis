"""Diagnostic en lecture seule des références photographiques d'une base 925."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from plugin.gemapi_qgis.patrimoine import parent
from plugin.gemapi_qgis.photo_paths import HISTORICAL_ROOTS, PHOTO_UUID, patrimonial_directory
from plugin.gemapi_qgis.spatialite import connect
from plugin.gemapi_qgis.surveillance_media import fingerprint

FILENAME = re.compile(rf'({PHOTO_UUID})(\.[a-z0-9]{{1,12}})', re.IGNORECASE)


def current_path(root, reference):
    """Résoudre uniquement les fichiers ordinaires à l'intérieur du dossier audité."""
    value = reference.replace('\\', '/')
    path = PurePosixPath(value)
    if not path.parts or '..' in path.parts:
        return None
    if path.is_absolute() or PureWindowsPath(value).drive:
        candidate = Path(value)
        if not candidate.is_absolute() or not candidate.is_relative_to(root):
            return None
        return candidate
    if ':' in value:
        return None
    return (root if path.parts[0] in ('medias', *HISTORICAL_ROOTS) else root / 'photos') / path


def local_file(root, candidate):
    for path in (candidate, *candidate.parents):
        if path == root:
            break
        if path.is_symlink():
            return False
    return candidate.is_file()


def fingerprint_entry(path, entry):
    before = path.stat()
    entry['sha256'] = fingerprint(path)
    after = path.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        entry['sha256'] = None
        entry['alertes'].append('Fichier modifié pendant le diagnostic.')
    return before.st_dev, before.st_ino


def plan(db, root):
    rows = db.execute('SELECT id,observation_id,prestation_id,storage_key FROM photos ORDER BY id')
    entries, physical, destinations = [], Counter(), Counter()
    for uid, observation, prestation, reference in rows:
        owner = ('observations', observation) if observation else ('prestations', prestation)
        entry = dict(id=uid, proprietaire=owner, actuel=reference, dossier_attendu=None,
                     destination=None, sha256=None, alertes=[])
        entries.append(entry)
        if reference is None:
            continue
        path = current_path(root, reference)
        if path is None:
            entry['alertes'].append('Référence extérieure ou invalide.')
        else:
            entry['fichier'] = path.relative_to(root).as_posix()
            try:
                if local_file(root, path):
                    entry['_identity'] = fingerprint_entry(path, entry)
                    physical[entry['_identity']] += 1
                else:
                    entry['alertes'].append('Fichier manquant ou lien symbolique.')
            except OSError:
                entry['alertes'].append('Fichier inaccessible pendant le diagnostic.')
        try:
            entry['dossier_attendu'] = patrimonial_directory(db, parent(db, owner))
        except ValueError as error:
            entry['alertes'].append(str(error))
            continue
        name = path.name if path else PurePosixPath(reference.replace('\\', '/')).name
        if not (match := FILENAME.fullmatch(name)):
            entry['alertes'].append('Identité de fichier à attribuer avant régularisation.')
            continue
        destination = f"{entry['dossier_attendu']}/{match[0].lower()}"
        entry['destination'] = destination
        destinations[destination.casefold()] += 1
        target = root / destination
        if any(part.is_symlink() for part in (target, *target.parents) if part.is_relative_to(root)):
            entry['alertes'].append('Lien symbolique sur la destination.')
        elif target != path and target.exists():
            entry['alertes'].append('Destination déjà occupée.')
    for entry in entries:
        if physical.get(entry.pop('_identity', None), 0) > 1:
            entry['alertes'].append('Fichier partagé entre plusieurs références.')
        if entry['destination'] and destinations[entry['destination'].casefold()] > 1:
            entry['alertes'].append('Collision entre destinations prévues.')
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--dossier', type=Path, help='Dossier du projet et des médias, par défaut celui de la base.')
    args = parser.parse_args()
    base = args.base.resolve(strict=True)
    root = (args.dossier or base.parent).resolve(strict=True)
    with closing(connect(base, readonly=True)) as db:
        db.execute('BEGIN')
        entries = plan(db, root)
    terrain = root / 'terrain'
    missions = []
    if not terrain.is_symlink() and terrain.is_dir():
        missions = sorted(p.relative_to(root).as_posix() for p in terrain.iterdir()
                          if p.name.endswith(('.reception.json', '.zip')))
    print(json.dumps(dict(mode='diagnostic', base=str(base), dossier=str(root),
                          missions_detectees=missions,
                          missions='Recenser aussi les missions conservées hors de ce dossier avant toute régularisation.',
                          references=entries), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
