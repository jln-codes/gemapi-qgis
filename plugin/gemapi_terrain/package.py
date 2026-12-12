"""Préparer une copie terrain et son bordereau local de réintégration."""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sqlite3
import stat
import unicodedata
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

from gemapi_qgis.spatialite import VERSION, connect, installed_srid, require_actor
from gemapi_qgis.surveillance_media import fingerprint

from .data import (DATABASE, FORMAT, PHOTO_PATTERN, PROJECT, RECEIPT, STORE, canonical_uuid, create_store, digest,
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


def build_departure(source, root, folder, author_id, collection, title):
    folder.mkdir()
    source_identity = identity(source)
    with closing(connect(source, readonly=True)) as db:
        db.execute('BEGIN')
        author_id = require_actor(db, author_id)
        srid = installed_srid(db)
        state = office_state(db, root)
        parents = parent_state(db)
        # Le catalogue, la référence et la copie cartographique partagent la même lecture.
        with closing(sqlite3.connect(folder / DATABASE)) as map_copy:
            db.backup(map_copy)
            map_copy.execute('PRAGMA journal_mode=DELETE')
        paths = terrain_photos(state, root, folder)
        create_store(folder, db, state, paths, srid, collection, author_id)
        build_project(folder, db, srid, author_id, title)
    with exchange_db(folder / STORE) as mobile:
        terrain = mobile_state(mobile, collection, srid, author_id)
    shutil.copyfile(Path(__file__).with_name(PROJECT + '.qml'), folder / (PROJECT + '.qml'))
    if source_identity != identity(source):
        raise ValueError('Le fichier Desktop a changé pendant la préparation.')
    token = payload({'format': FORMAT, 'modele': VERSION, 'identifiant': collection, 'srid': srid,
                     'auteur_id': author_id, 'depart': datetime.now(timezone.utc).isoformat(),
                     'intitule': title, 'fichier': source_identity,
                     'parents': parents, 'bureau': state, 'terrain': terrain})
    with closing(sqlite3.connect(folder / STORE)) as db, db:
        db.execute('UPDATE collecte_info SET bordereau_sha256=?', (digest(token),))
    return token


def prepare(source, media_root, destination, author_id):
    """Construire un dossier de terrain et son bordereau séparé pour la qualification."""
    source = Path(source).resolve(strict=True)
    root = Path(media_root).resolve(strict=True)
    destination = Path(destination).absolute()
    receipt = destination.with_name(destination.name + '.reception.json')
    if destination.exists() or destination.is_symlink() or receipt.exists() or receipt.is_symlink():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp) / 'terrain'
        token = build_departure(source, root, folder, author_id, str(uuid4()), 'Prestations terrain')
        write_exclusive(receipt, token)
        try:
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
            folder.rename(destination)
        except BaseException:
            receipt.unlink()
            raise
    return destination, receipt


def missions(root):
    root = Path(root).resolve(strict=True)
    folder = root / 'terrain'
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise ValueError('Le répertoire terrain doit être un dossier du projet.')
    return folder


def prepare_mission(source, root, author_id, title):
    title = title.strip()
    if not title:
        raise ValueError('Saisissez un intitulé de mission.')
    folder = missions(root)
    folder.mkdir(exist_ok=True)
    collection = str(uuid4())
    slug = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode().lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')[:72] or 'mission'
    name = f'{slug}-terrain.zip'
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        mobile = stage / 'mobile'
        token = build_departure(Path(source).resolve(strict=True), Path(root).resolve(strict=True),
                                mobile, author_id, collection, title)
        office = stage / 'mission'
        office.mkdir()
        archive(mobile, office / name)
        write_exclusive(office / RECEIPT, token)
        office.rename(folder / collection)
    return folder / collection / name


def mobile_header(folder):
    store = folder / STORE
    if not store.is_file() or store.is_symlink():
        raise ValueError('GeoPackage terrain absent ou extérieur au dossier.')
    for suffix in ('-wal', '-shm', '-journal'):
        if (folder / (STORE + suffix)).is_symlink():
            raise ValueError('Fichier SQLite compagnon extérieur au dossier.')
    with closing(sqlite3.connect(store.as_uri() + '?mode=ro', uri=True)) as db:
        rows = db.execute('SELECT format,identifiant,srid,auteur_id FROM collecte_info').fetchall()
        if len(rows) == 1 and rows[0][0] == FORMAT:
            fingerprint, = db.execute('SELECT bordereau_sha256 FROM collecte_info').fetchone()
    if len(rows) != 1 or rows[0][0] != FORMAT:
        raise ValueError('Format de collecte incompatible. Terminez les anciens retours avec Terrain 0.1.1.')
    _, uid, srid, author = rows[0]
    if not isinstance(fingerprint, str) or not re.fullmatch(r'[0-9a-f]{64}', fingerprint):
        raise ValueError('Empreinte du bordereau absente de la collecte terrain.')
    return canonical_uuid(uid), srid, canonical_uuid(author), fingerprint


def locate_receipt(root, folder):
    uid, _, _, _ = mobile_header(folder)
    mission = missions(root) / uid
    receipt = mission / RECEIPT
    if mission.is_symlink() or receipt.is_symlink():
        raise ValueError('Le bordereau doit rester dans son dossier de mission.')
    return receipt if receipt.is_file() else None


def read_reference(folder, receipt, desktop):
    uid, srid, author, expected = mobile_header(folder)
    content = receipt.read_bytes()
    if digest(content) != expected:
        raise ValueError('Le bordereau ne correspond pas à cette collecte terrain.')
    token = json.loads(content)
    if (token['format'], token['modele'], token['identifiant'], token['srid'], token['auteur_id']) != (
            FORMAT, VERSION, uid, srid, author):
        raise ValueError('Le bordereau ne correspond pas à cette collecte terrain.')
    if token['fichier'] != identity(desktop):
        raise ValueError('Ce retour a été préparé pour une autre base Desktop.')
    return token


def entries(package):
    items = {}
    seen = set()
    for entry in package.infolist():
        name = entry.filename
        path = PurePosixPath(name)
        mode = stat.S_IFMT(entry.external_attr >> 16)
        compact = name.rstrip('/') if entry.is_dir() else name
        if (not path.parts or '..' in path.parts or path.is_absolute() or path.as_posix() != compact
                or '\\' in name or ':' in name or PureWindowsPath(name).drive
                or entry.orig_filename != name or compact.casefold() in seen
                or mode not in (0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG)):
            raise ValueError(f'Entrée ZIP non autorisée : {name!r}.')
        seen.add(compact.casefold())
        items[path] = entry
    roots = [path.parent for path, entry in items.items() if not entry.is_dir() and path.name == STORE]
    if len(roots) != 1:
        raise ValueError('Le ZIP doit contenir exactement un projet de collecte GEMAPI.')
    root = roots[0]
    ignored = {STORE + '-shm', PROJECT + '.qgz.png'}
    project_files = {STORE, STORE + '-wal', DATABASE,
                     PROJECT + '.qgz', PROJECT + '.qml', 'LICENSE', 'NOTICE', 'SOURCES.md'}
    for path, entry in items.items():
        if entry.is_dir() and path in (root, *root.parents):
            continue
        if not path.is_relative_to(root):
            raise ValueError(f'Entrée hors du projet terrain : {path}.')
        relative = path.relative_to(root)
        path_text = relative.as_posix()
        if entry.is_dir():
            if path_text == 'photos':
                continue
        elif path_text in ignored:
            continue
        elif path_text in project_files or PHOTO_PATTERN.fullmatch(path_text):
            yield relative, entry
            continue
        raise ValueError(f'Fichier inattendu dans le retour terrain : {path}.')
    if root / (PROJECT + '.qgz') not in items:
        raise ValueError('Le projet QField est absent du ZIP retourné.')


@contextmanager
def open_return(path):
    path = Path(path).resolve(strict=True)
    if path.is_dir():
        yield path
        return
    with TemporaryDirectory(prefix='gemapi-retour-') as temp:
        output = Path(temp)
        try:
            with ZipFile(path) as package:
                files = list(entries(package))
                if sum(entry.file_size for _, entry in files) > shutil.disk_usage(output).free:
                    raise ValueError('Espace libre insuffisant pour lire le retour terrain.')
                for relative, entry in files:
                    file = output / relative
                    file.parent.mkdir(parents=True, exist_ok=True)
                    with package.open(entry) as reader, file.open('xb') as writer:
                        shutil.copyfileobj(reader, writer)
        except BadZipFile as exc:
            raise ValueError('ZIP terrain incomplet ou illisible.') from exc
        yield output
