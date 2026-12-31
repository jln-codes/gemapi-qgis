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
from time import perf_counter
from uuid import uuid4
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

from ..spatialite import VERSION, connect, installed_srid, require_actor
from ..sqlite_uri import sqlite_uri
from ..surveillance_media import fingerprint
from ..photo_paths import (PHOTO_FAMILIES, managed_photo, media_archive_directory, photo_directory,
                           structural_designations, valid_photo_reference)

from . import association_store
from .data import (EDITION, FORMAT, PROJECT, RECEIPT, STORE, canonical_uuid, create_store, digest, dike_bounds,
                   exchange_db, historical_file, identity, mobile_state, office_state, parent_state, payload)
from .heritage import contracts
from .project import build_project
from .scope import calculate
from . import rasters


def write_exclusive(path, content):
    stream = path.open('xb')
    try:
        with stream:
            stream.write(content)
    except BaseException:
        path.unlink()
        raise


def terrain_photos(db, state, root, folder, scope=None, progress=None):
    paths = {}
    designations = structural_designations(db) if state['photos'] else {}
    for uid, photo in state['photos'].items():
        if progress:
            progress('Transfert des photographies')
        key = photo['storage_key']
        if not key or scope and uid in scope.retained:
            paths[uid] = None
            continue
        file = scope.available.get(uid) if scope else historical_file(root, key)
        if file:
            suffix = file.suffix.lower()
            if not re.fullmatch(r'\.[a-z0-9]{1,12}', suffix):
                suffix = '.bin'
        else:
            suffix = '.bin'
        preferred = f'{photo_directory(db, photo, designations=designations, transport=True)}/{uid}{suffix}'
        paths[uid] = preferred
        if file:
            destination = managed_photo(folder, preferred, create=True)
            with file.open('rb') as original, destination.open('xb') as copy:
                shutil.copyfileobj(original, copy)
            if fingerprint(destination) != photo['sha256']:
                raise ValueError(f'La photographie {uid} a changé pendant la préparation.')
        elif photo['sha256']:
            raise ValueError(f'La photographie {uid} a disparu pendant la préparation.')
    return paths


def archive(folder, destination, progress=None):
    """Archive locale QField avec le QGZ à la racine."""
    output = destination.open('xb')
    try:
        with output, ZipFile(output, 'w', compression=ZIP_DEFLATED) as package:
            for path in sorted(folder.rglob('*')):
                if path.is_symlink():
                    raise ValueError(f'Lien symbolique dans le projet terrain : {path.name}.')
                if path.is_file():
                    if progress:
                        progress('Compression du projet terrain')
                    info = ZipInfo(path.relative_to(folder).as_posix())
                    info.external_attr = 0o100644 << 16
                    info.compress_type = ZIP_DEFLATED
                    info.file_size = path.stat().st_size
                    with path.open('rb') as reader, package.open(info, 'w') as writer:
                        if progress and path.relative_to(folder).parts[0] == 'rasters':
                            while block := reader.read(4 << 20):
                                progress('Compression des rasters')
                                writer.write(block)
                        else:
                            shutil.copyfileobj(reader, writer)
    except BaseException:
        destination.unlink()
        raise


def require_exchange_model():
    if VERSION != 926:
        raise ValueError('Le format terrain 16 est réservé au modèle 926. '
                         'Terminez la mission avec la version de départ.')


def build_departure(source, root, folder, author_id, collection, title, *, selection=None,
                    confirmed=None, progress=None, timings=None, raster_requests=(), raster_buffer=25, raster_plan=None):
    require_exchange_model()
    folder.mkdir()
    timings = {} if timings is None else timings
    phase = perf_counter()

    def measure(name, label):
        nonlocal phase
        now = perf_counter()
        timings[name] = now - phase
        phase = now
        if progress:
            progress(label)

    source_identity = identity(source)
    with closing(connect(source, readonly=True)) as db:
        db.execute('BEGIN')
        author_id = require_actor(db, author_id)
        srid = installed_srid(db)
        specs = contracts(db, surveillance=True)
        scope = calculate(db, root, selection, srid, historical_file) if selection is not None else None
        if confirmed is not None and confirmed != scope:
            raise ValueError('Le périmètre a changé depuis l’aperçu. Vérifiez à nouveau la mission.')
        measure('perimetre', 'Calcul de l’état de référence')
        raster_layers = ()
        if raster_requests:
            plan = rasters.analyse(db, selection, scope, srid, raster_requests, raster_buffer, progress, timings)
            if raster_plan is not None and raster_plan != plan:
                raise ValueError('Les sources ou le périmètre raster ont changé. Vérifiez à nouveau l’aperçu.')
            measure('analyse_rasters', 'Copie des rasters locaux')
            raster_layers = rasters.materialize(folder, plan, progress, timings)
            measure('copie_rasters', 'Calcul de l’état de référence')
        ids = scope.ids if scope else None
        state = office_state(db, root, specs, ids=ids, retained=scope.retained if scope else None)
        all_links = association_store.office_rows(db)
        state[association_store.FAMILY] = (all_links if not scope else
            {uid: link for uid, link in all_links.items() if uid in ids[association_store.FAMILY]})
        parents = parent_state(db, ids)
        bounds = dike_bounds(db, state['digues'])
        measure('reference', 'Copie des ressources de travail')
        measure('ressources', 'Transfert des photographies')
        paths = terrain_photos(db, state, root, folder, scope, progress)
        measure('photographies', 'Construction du GeoPackage')
        create_store(folder, db, state, paths, srid, collection, author_id, specs, scope)
        measure('geopackage', 'Construction du projet QField')
        build_project(folder, db, srid, author_id, title, specs=specs, scope=scope, progress=progress, raster_layers=raster_layers)
    measure('projet', 'Vérification du départ')
    with exchange_db(folder / STORE) as mobile:
        terrain = mobile_state(mobile, collection, srid, author_id, specs=specs)
    shutil.copyfile(Path(__file__).with_name(PROJECT + '.qml'), folder / (PROJECT + '.qml'))
    if source_identity != identity(source):
        raise ValueError('Le fichier Desktop a changé pendant la préparation.')
    frame = {'edition': EDITION, 'format': FORMAT, 'modele': VERSION, 'identifiant': collection, 'srid': srid,
                     'auteur_id': author_id, 'depart': datetime.now(timezone.utc).isoformat(),
                     'intitule': title, 'fichier': source_identity,
                     'surveillance': True, 'parents': parents, 'bureau': state, 'terrain': terrain,
                     'troncons_digues': bounds}
    if scope:
        frame['selection'] = scope.receipt()
        # Référence privée exhaustive pour détecter les modifications concurrentes hors périmètre.
        frame['bureau'][association_store.FAMILY] = {
            uid: link for uid, link in all_links.items() if link['prestation_id'] in ids['prestations']}
    token = payload(frame)
    field = 'bordereau_selectif_sha256' if scope else 'bordereau_surveillance_sha256'
    with closing(sqlite3.connect(folder / STORE)) as db, db:
        db.execute(f'UPDATE collecte_info SET {field}=?', (digest(token),))
    measure('verification', 'Départ vérifié')
    return token


def prepare(source, media_root, destination, author_id, **options):
    """Construire un dossier de terrain et son bordereau séparé pour la qualification."""
    source = Path(source).resolve(strict=True)
    root = Path(media_root).resolve(strict=True)
    destination = Path(destination).absolute()
    receipt = destination.with_name(destination.name + '.reception.json')
    if destination.exists() or destination.is_symlink() or receipt.exists() or receipt.is_symlink():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as temp:
        folder = Path(temp) / 'terrain'
        token = build_departure(source, root, folder, author_id, str(uuid4()),
                                'Suivi du patrimoine et prestations', **options)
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


def prepare_mission(source, root, author_id, title, *, progress=None, timings=None, **options):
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
                                mobile, author_id, collection, title,
                                progress=progress, timings=timings, **options)
        office = stage / 'mission'
        office.mkdir()
        start = perf_counter()
        archive(mobile, office / name, progress)
        if timings is not None:
            timings['compression'] = perf_counter() - start
        write_exclusive(office / RECEIPT, token)
        if progress:
            progress('Publication de la mission')
        office.rename(folder / collection)
    return folder / collection / name


def project_edition(project):
    try:
        with ZipFile(project) as archive:
            documents = [i for i in archive.infolist() if i.filename.endswith(".qgs")]
            if len(documents) != 1 or documents[0].file_size > 32 << 20:
                raise ValueError("Document de mission invalide.")
            root = ElementTree.fromstring(archive.read(documents[0]))
    except (BadZipFile, ElementTree.ParseError) as error:
        raise ValueError("Projet de mission illisible.") from error
    return root.findtext("properties/Patrimoine/edition")


def check_project_edition(folder):
    project = folder / (PROJECT + ".qgz")
    if project.is_symlink() or not project.is_file():
        raise ValueError("Projet de mission absent ou extérieur au dossier.")
    if project_edition(project) != EDITION:
        raise ValueError("Édition du projet de mission incompatible.")


def check_edition(db):
    columns = {row[1] for row in db.execute("PRAGMA table_info(collecte_info)")}
    if "edition" not in columns or db.execute("SELECT edition FROM collecte_info").fetchall() != [(EDITION,)]:
        raise ValueError("Édition de mission incompatible. Utilisez l’édition de départ.")


def mobile_header(folder):
    store = folder / STORE
    if not store.is_file() or store.is_symlink():
        raise ValueError('GeoPackage terrain absent ou extérieur au dossier.')
    for suffix in ('-wal', '-shm', '-journal'):
        if (folder / (STORE + suffix)).is_symlink():
            raise ValueError('Fichier SQLite compagnon extérieur au dossier.')
    with closing(sqlite3.connect(sqlite_uri(store), uri=True)) as db:
        rows = db.execute('SELECT format,identifiant,srid,auteur_id FROM collecte_info').fetchall()
        if len(rows) == 1 and rows[0][0] == FORMAT:
            check_edition(db)
            check_project_edition(folder)
            fingerprint, = db.execute('SELECT bordereau_sha256 FROM collecte_info').fetchone()
            fields = {row[1] for row in db.execute('PRAGMA table_info(collecte_info)')}
            surveillance = 'bordereau_surveillance_sha256' in fields
            selective = 'bordereau_selectif_sha256' in fields
            if surveillance:
                if fingerprint is not None:
                    raise ValueError('En-tête de collecte Surveillance incohérent.')
                fingerprint, = db.execute('SELECT bordereau_surveillance_sha256 FROM collecte_info').fetchone()
            if selective:
                if fingerprint is not None or not surveillance:
                    raise ValueError('En-tête de mission sélective incohérent.')
                fingerprint, = db.execute('SELECT bordereau_selectif_sha256 FROM collecte_info').fetchone()
    if len(rows) != 1 or rows[0][0] != FORMAT:
        raise ValueError('Format de collecte incompatible. Terminez les anciennes missions sur leur base avec la version de départ.')
    format, uid, srid, author = rows[0]
    if not surveillance:
        raise ValueError('Le format des associations exige le périmètre Surveillance et associations.')
    if not isinstance(fingerprint, str) or not re.fullmatch(r'[0-9a-f]{64}', fingerprint):
        raise ValueError('Empreinte du bordereau absente de la collecte terrain.')
    return canonical_uuid(uid), srid, canonical_uuid(author), fingerprint, format, surveillance, selective


def locate_receipt(root, folder):
    uid, *_ = mobile_header(folder)
    mission = missions(root) / uid
    receipt = mission / RECEIPT
    if mission.is_symlink() or receipt.is_symlink():
        raise ValueError('Le bordereau doit rester dans son dossier de mission.')
    return receipt if receipt.is_file() else None


def read_reference(folder, receipt, desktop):
    require_exchange_model()
    uid, srid, author, expected, format, surveillance, selective = mobile_header(folder)
    content = receipt.read_bytes()
    if digest(content) != expected:
        raise ValueError('Le bordereau ne correspond pas à cette collecte terrain.')
    token = json.loads(content)
    if token.get('edition') != EDITION:
        raise ValueError("Édition du bordereau incompatible.")
    if token.get('surveillance', False) is not surveillance:
        raise ValueError('Le bordereau et le GeoPackage couvrent des familles différentes.')
    if ('selection' in token) != selective:
        raise ValueError('Le bordereau et le GeoPackage couvrent des périmètres différents.')
    # Les missions 924 et 925 gardent leur structure et leur fichier Desktop d’origine.
    # Au retour, seules les créations et promotions sont soumises à la nouvelle filiation.
    departure_model = token.get('modele')
    if departure_model not in (924, 925, VERSION):
        raise ValueError('Mission préparée avec un autre modèle ou format : terminez-la avec la version et la base de départ. '
                         'Cette extension accepte les missions 924 à 926 au format 16.')
    if (token['format'], token['identifiant'], token['srid'], token['auteur_id']) != (
            format, uid, srid, author):
        raise ValueError('Le bordereau ne correspond pas à cette collecte terrain.')
    if token['fichier'] != identity(desktop):
        raise ValueError('Ce retour a été préparé pour une autre base Desktop.')
    if departure_model != VERSION:
        with closing(connect(desktop, readonly=True)):
            pass
    return token


def entries(package, *, verify_edition=False):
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
    project = items.get(root / (PROJECT + '.qgz'))
    if project is None or project.is_dir():
        raise ValueError('Le projet QField est absent du ZIP retourné.')
    if verify_edition:
        # Une autre édition peut avoir des dossiers métier absents du catalogue local.
        try:
            with package.open(project) as stream:
                edition = project_edition(stream)
        except ValueError:
            # Le contrôle complet de l'en-tête et du QGZ reste obligatoire au retour.
            edition = None
        if edition and edition != EDITION:
            raise ValueError("Édition de mission incompatible. Utilisez l’édition de départ.")
    ignored = {STORE + '-shm', PROJECT + '.qgz.png'}
    project_files = {STORE, STORE + '-wal',
                     PROJECT + '.qgz', PROJECT + '.qml', 'LICENSE', 'NOTICE', 'SOURCES.md'}
    for path, entry in items.items():
        if entry.is_dir() and path in (root, *root.parents):
            continue
        if not path.is_relative_to(root):
            raise ValueError(f'Entrée hors du projet terrain : {path}.')
        relative = path.relative_to(root)
        path_text = relative.as_posix()
        if entry.is_dir():
            if (path_text in rasters.RASTER_DIRS or path_text in ('photos', 'medias')
                    or relative.parent.as_posix() == 'photos' and relative.name in PHOTO_FAMILIES
                    or media_archive_directory(relative)):
                continue
        elif path_text in ignored or rasters.RASTER_FILE.fullmatch(path_text):
            # Cartographie complémentaire : aucun raster ni VRT n'est extrait ou lu au retour.
            continue
        elif path_text in project_files or valid_photo_reference(path_text, attachment=True):
            yield relative, entry
            continue
        raise ValueError(f'Fichier inattendu dans le retour terrain : {path}.')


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
                files = list(entries(package, verify_edition=True))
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
