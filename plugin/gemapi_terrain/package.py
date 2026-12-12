"""Préparer une copie terrain et son bordereau local de réintégration."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from gemapi_qgis.spatialite import VERSION, connect, installed_srid, require_actor
from gemapi_qgis.surveillance_media import fingerprint

from .data import (DATABASE, FORMAT, PHOTO_PATTERN, PROJECT, REFERENCE, STORE, canonical_uuid, create_store, digest,
                   exchange_db, historical_file, identity, mobile_state, office_state, parent_state, payload)
from .project import build_project


def write_exclusive(path, content):
    stream = path.open('xb')
    try:
        with stream:
            stream.write(content)
    except BaseException:
        path.unlink()
        raise


def terrain_photos(state, root, folder):
    (folder / 'photos').mkdir()
    paths = {}
    reserved = set()
    for uid, photo in state['photos'].items():
        key = photo['storage_key']
        if not key:
            paths[uid] = None
            continue
        file = historical_file(root, key)
        if file:
            suffix = file.suffix.lower()
            if not re.fullmatch(r'\.[a-z0-9]{1,12}', suffix):
                suffix = '.bin'
            preferred = key if PHOTO_PATTERN.fullmatch(key) else f'photos/{uid}{suffix}'
        else:
            preferred = key if re.fullmatch(r'photos/absente-test-pdf-[0-9a-f-]{36}-[12]\.jpg', key) else f'photos/{uid}.bin'
        if preferred in reserved:
            preferred = f'photos/{uuid4()}{Path(preferred).suffix}'
        reserved.add(preferred)
        paths[uid] = preferred
        if file:
            with file.open('rb') as original, (folder / preferred).open('xb') as copy:
                shutil.copyfileobj(original, copy)
            if fingerprint(folder / preferred) != photo['sha256']:
                raise ValueError(f'La photographie {uid} a changé pendant la préparation.')
        elif photo['sha256']:
            raise ValueError(f'La photographie {uid} a disparu pendant la préparation.')
    return paths


def archive(folder, destination):
    """Archive locale QField avec le QGZ à la racine."""
    output = destination.open('xb')
    try:
        with output, ZipFile(output, 'w', compression=ZIP_DEFLATED) as package:
            for path in sorted(folder.rglob('*')):
                if path.is_file():
                    info = ZipInfo(path.relative_to(folder).as_posix())
                    info.external_attr = 0o100644 << 16
                    info.compress_type = ZIP_DEFLATED
                    package.writestr(info, path.read_bytes())
    except BaseException:
        destination.unlink()
        raise


def prepare(source, media_root, destination, author_id, *, zip_path=None):
    if VERSION != 909:
        raise ValueError('GEMAPI Terrain 0.1.1 exige gemapi-qgis 0.9.19 et le modèle 909.')
    source = Path(source).resolve(strict=True)
    root = Path(media_root).resolve(strict=True)
    destination = Path(destination).absolute()
    receipt = destination.with_name(destination.name + '.reception.json')
    if destination.resolve().is_relative_to((root / 'photos').resolve()):
        raise ValueError('Choisissez un dossier terrain extérieur aux photographies du bureau.')
    if zip_path is not None:
        zip_path = Path(zip_path).absolute()
    for target in (destination, receipt, zip_path):
        if target is not None and (target.exists() or target.is_symlink()):
            raise FileExistsError(target)
    collection = str(uuid4())
    source_identity = identity(source)
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp) / 'terrain'
        folder.mkdir()
        with closing(connect(source, readonly=True)) as db:
            db.execute('BEGIN')
            author_id = require_actor(db, author_id)
            srid = installed_srid(db)
            state = office_state(db, root)
            parents = parent_state(db)
            # Une seule lecture transactionnelle alimente le catalogue, la référence et la copie cartographique.
            with closing(sqlite3.connect(folder / DATABASE)) as map_copy:
                db.backup(map_copy)
                map_copy.execute('PRAGMA journal_mode=DELETE')
            paths = terrain_photos(state, root, folder)
            create_store(folder, db, state, paths, srid, collection, author_id)
            build_project(folder, db, srid, author_id)
        with exchange_db(folder / STORE) as mobile:
            terrain = mobile_state(mobile, collection, srid, author_id)
        date = datetime.now(timezone.utc).isoformat()
        reference = payload({'format': FORMAT, 'modele': VERSION, 'identifiant': collection, 'srid': srid,
                             'auteur_id': author_id, 'depart': date, 'parents': parents, 'bureau': state, 'terrain': terrain})
        write_exclusive(folder / REFERENCE, reference)
        shutil.copyfile(Path(__file__).with_name(PROJECT + '.qml'), folder / (PROJECT + '.qml'))
        token = {'identifiant': collection, 'reference_sha256': digest(reference),
                 'source': str(source), 'fichier': source_identity, 'auteur_id': author_id}
        if source_identity != identity(source):
            raise ValueError('Le fichier Desktop a changé pendant la préparation.')
        # Le bordereau reste au bureau. Il authentifie l’état initial ainsi que la base de destination.
        write_exclusive(receipt, payload(token))
        written_zip = False
        try:
            if zip_path is not None:
                archive(folder, zip_path)
                written_zip = True
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
            folder.rename(destination)
        except BaseException:
            receipt.unlink()
            if written_zip:
                zip_path.unlink()
            raise
    return destination, receipt


def read_reference(folder, receipt, desktop):
    contents = (folder / REFERENCE).read_bytes()
    token = json.loads(receipt.read_bytes())
    if token['fichier'] != identity(desktop):
        raise ValueError('Ce retour a été préparé pour une autre base Desktop.')
    if digest(contents) != token['reference_sha256']:
        raise ValueError('L’état de référence du retour est incomplet ou modifié.')
    reference = json.loads(contents)
    if (reference['format'] != FORMAT or reference['modele'] != VERSION
            or reference['identifiant'] != token['identifiant']
            or canonical_uuid(reference['auteur_id']) != token['auteur_id']):
        raise ValueError('Provenance du retour terrain incompatible.')
    return reference
