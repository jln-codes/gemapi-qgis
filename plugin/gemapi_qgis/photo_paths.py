"""Resolve photo references relative to the active QGIS project."""

import json
import os
import re
from pathlib import Path, PurePosixPath, PureWindowsPath
from unicodedata import normalize


# Les répertoires sont des identifiants de tables, indépendants du libellé et du SCR.
OBSERVATION_PHOTO_FAMILIES = frozenset({
    'digues', 'ah_ouvrage', 'ah_sections', 'ah_stockage', 'milieux_naturels',
    'parties_physiques', 'structures_constitutives', 'ouvrages_hydrauliques',
    'ouvrages_particuliers', 'reseaux_equipements', 'equipements_mesure', 'cheminements', 'vegetation',
})
PHOTO_FAMILIES = OBSERVATION_PHOTO_FAMILIES | {'prestations'}
PHOTO_UUID = r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
MEDIA_ROOTS = frozenset({'digues', 'ah', 'cours_eau', 'milieux_naturels'})
HISTORICAL_ROOTS = ('photos', 'photo')
AH_COMPONENTS = frozenset({'ah_ouvrage', 'ah_sections', 'ah_stockage'})
SECONDARY = OBSERVATION_PHOTO_FAMILIES - AH_COMPONENTS - MEDIA_ROOTS


def alternatives(names):
    return '(?:' + '|'.join(sorted(names)) + ')'


# Les missions antérieures gardent leur grammaire à la lecture.
LEGACY_MEDIA_DIRECTORY = (
    r'medias/(?:cours_eau/' + PHOTO_UUID
    + r'|(?:digues|milieux_naturels)/' + PHOTO_UUID
    + r'(?:/' + alternatives(SECONDARY) + '/' + PHOTO_UUID + r')?'
    + r'|ah/' + PHOTO_UUID + r'(?:/' + alternatives(AH_COMPONENTS) + '/' + PHOTO_UUID
    + r'(?:/' + alternatives(SECONDARY) + '/' + PHOTO_UUID + r')?)?)'
)
FORBIDDEN_NAME = r'[\x00-\x1f<>:"/\\|?*]'
RESERVED_NAME = r'(?i)^(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³]) *(?:\.|$)'
NAME = r'[^\x00-\x1f<>:"/\\|?*]{0,59}[^\x00-\x1f<>:"/\\|?*. ]'
BRANCH = alternatives(SECONDARY | {'desordres', 'prestations'})
DIRECT_ROOTS = MEDIA_ROOTS - {'ah', 'cours_eau'}
MEDIA_DIRECTORY = (
    rf'medias/(?:{alternatives(DIRECT_ROOTS)}/{NAME}(?:/{BRANCH})?'
    rf'|ah/{NAME}/{alternatives(AH_COMPONENTS)}(?:/{BRANCH})?'
    rf'|cours_eau/{NAME}/prestations)'
)
MEDIA_DIRECTORY_PATTERN = re.compile(MEDIA_DIRECTORY)
LEGACY_DIRECTORY = r'photos(?:/' + alternatives(PHOTO_FAMILIES) + r')?'
PHOTO_PREFIX = r'(?:' + '|'.join((LEGACY_DIRECTORY, LEGACY_MEDIA_DIRECTORY, MEDIA_DIRECTORY)) + ')/'
PHOTO_PATTERN = re.compile(PHOTO_PREFIX + PHOTO_UUID + r'\.[a-z0-9]{1,12}')
# QField peut conserver la casse et les suffixes composés du fichier sélectionné.
ATTACHMENT_PATTERN = re.compile(PHOTO_PREFIX + PHOTO_UUID + r'(?:\.[A-Za-z0-9_-]{1,24}){0,4}\.[A-Za-z0-9]{1,12}')


def media_archive_directory(path):
    name = path.as_posix()
    if any(re.match(RESERVED_NAME, part) for part in path.parts):
        return False
    for suffix in ('', '/Temoin', '/Temoin/ah_ouvrage', '/ah_ouvrage', '/prestations',
                   '/00000000-0000-0000-0000-000000000000'):
        if MEDIA_DIRECTORY_PATTERN.fullmatch(name + suffix) or re.fullmatch(LEGACY_MEDIA_DIRECTORY, name + suffix):
            return True
    return False


def portable_designation(value):
    """Alias de transport des références historiques, conservé pour le format 16."""
    name = re.sub(FORBIDDEN_NAME, '_', value or '').strip(' .')[:60].rstrip(' .')
    if re.match(RESERVED_NAME, name):
        name = '_' + name[:59].rstrip(' .')
    return name or 'Sans désignation'


def designation_key(value):
    return normalize('NFC', ' '.join(normalize('NFC', value).split()).casefold())


def new_photo_designation(name):
    value = normalize('NFC', name)
    if (not re.fullmatch(NAME, value) or value != value.strip() or re.match(RESERVED_NAME, value)):
        raise ValueError('La désignation du patrimoine ne permet pas de créer un dossier photographique portable.')
    return value


def check_historical_photo_directory(db, root, folder):
    family, uid = root
    prefix = f'medias/{family}/'
    key = designation_key(folder)
    photos = [photo for photo, reference in db.execute("""
        SELECT id,replace(storage_key,char(92),'/') FROM photos
        WHERE substr(replace(storage_key,char(92),'/'),1,length(?))=? COLLATE NOCASE
        """, (prefix, prefix))
        if designation_key(reference[len(prefix):].split('/', 1)[0]) == key]
    if not photos:
        return
    owners = dict(db.execute("""
        WITH RECURSIVE ascendance(photo,famille,id) AS (
            SELECT value,'photos',value FROM json_each(?)
            UNION
            SELECT a.photo,l.parent_famille,l.parent_id FROM ascendance a
            JOIN v_liens_patrimoine l ON l.famille=a.famille AND l.objet_id=a.id
        )
        SELECT photo,id FROM ascendance WHERE famille=?
        """, (json.dumps(photos), family)))
    if any(owners.get(photo) != uid for photo in photos):
        raise ValueError('Ce dossier contient des références historiques d’un autre patrimoine. '
                         'Vérifiez leur classement avant une nouvelle acquisition.')


def patrimonial_directory(db, parent, kind=None, *, designations=None, transport=False):
    """Dossier au moment de l’acquisition, à partir de la filiation principale."""
    from .patrimoine import libelle_metier, parent as parent_of

    if parent and parent[0] == 'desordres':
        kind = 'desordres'
        parent = parent_of(db, parent)
    secondary = parent[0] if parent and parent[0] in SECONDARY else None
    structure = parent_of(db, parent) if secondary else parent
    component = structure[0] if structure and structure[0] in AH_COMPONENTS else None
    root = parent_of(db, structure) if component else structure
    if root and (root[0] in MEDIA_ROOTS - {'ah'} or component and root[0] == 'ah'):
        if designations is None:
            row = db.execute(f'SELECT designation FROM {root[0]} WHERE id=?', (root[1],)).fetchone()
            name = row[0] if row is not None else None
        else:
            name = designations.get(root)
        if name is not None:
            if transport:
                # La mission embarque une copie, indépendante du chemin conservé au bureau.
                folder = portable_designation(libelle_metier(name))
            else:
                folder = new_photo_designation(name)
                if root[0] == 'cours_eau':
                    key = designation_key(folder)
                    if any(designation_key(other) == key for other, in db.execute(
                            'SELECT designation FROM cours_eau WHERE id<>?', (root[1],))):
                        raise ValueError('Cours d’eau homonyme : arbitrer le dossier photographique avant une acquisition.')
                check_historical_photo_directory(db, root, folder)
            parts = ['medias', root[0], folder]
            parts.extend(filter(None, (component, kind or secondary)))
            directory = '/'.join(parts)
            if MEDIA_DIRECTORY_PATTERN.fullmatch(directory):
                return directory
    raise ValueError('La filiation patrimoniale ne permet pas de classer la photographie.')


def photo_directory(db, photo, *, designations=None, transport=False):
    from .patrimoine import parent as parent_of

    prestation = photo.get('prestation_id')
    owner = ('prestations', prestation) if prestation else ('observations', photo['observation_id'])
    return patrimonial_directory(db, parent_of(db, owner), 'prestations' if prestation else None,
                                 designations=designations, transport=transport)


def structural_designations(db):
    placeholders = ','.join('?' for _ in MEDIA_ROOTS)
    return {(family, uid): name for family, uid, name in db.execute(
        "SELECT famille,objet_id,designation FROM v_objets_patrimoine "
        f"WHERE famille IN ({placeholders})", tuple(MEDIA_ROOTS))}


def valid_photo_reference(reference, *, attachment=False):
    pattern = ATTACHMENT_PATTERN if attachment else PHOTO_PATTERN
    return (isinstance(reference, str) and pattern.fullmatch(reference) is not None
            and not any(re.match(RESERVED_NAME, part) for part in PurePosixPath(reference).parts[:-1]))


def managed_photo(root, reference, *, create=False, attachment=False):
    """Résoudre une référence UUID de la chaîne d'écriture sans suivre de lien."""
    if not valid_photo_reference(reference, attachment=attachment):
        raise ValueError(f'Chemin photographique non autorisé : {reference!r}.')
    root = Path(root).resolve(strict=True)
    file = root
    for part in PurePosixPath(reference).parts[:-1]:
        file /= part
        if file.is_symlink() or (file.exists() and not file.is_dir()):
            raise ValueError(f'Dossier photographique non autorisé : {part}.')
        if create:
            file.mkdir(exist_ok=True)
    file /= PurePosixPath(reference).name
    if file.is_symlink() or (file.exists() and not file.is_file()):
        raise ValueError(f'Fichier photographique non autorisé : {reference!r}.')
    return file


def project_file():
    """Return the opened QGIS file, also in the separate PDF process."""
    try:
        from qgis.core import QgsProject

        value = QgsProject.instance().fileName()
    except ImportError:
        value = ""
    if not value:
        value = os.environ.get("GEMAPI_QGIS_PROJECT_FILE", "").strip()
    if not value:
        return None
    try:
        source = Path(value).expanduser()
        if not source.is_absolute():
            return None
        source = source.resolve()
        return source if source.is_file() else None
    except (OSError, ValueError):
        return None


def project_root():
    source = project_file()
    if source is None:
        return None
    # Après « Enregistrer sous », les photos de la démo suivent sa base.
    from .demo_storage import root_path, recognized
    if root_path().is_dir():
        from .project_context import current
        from qgis.core import QgsProject
        project = QgsProject.instance()
        if project.fileName():
            context = current(project)
            if context.path and context.path.parent.parent == root_path() and recognized(context.path.parent):
                return context.path.parent
    return source.parent


def photo_root():
    """Compatibility root for references saved before the photos/ convention."""
    value = os.environ.get("GEMAPI_QGIS_PHOTOS_DIR", "").strip()
    if value:
        root = Path(value).expanduser()
        return root.resolve() if root.is_absolute() else None
    root = project_root()
    return (root / "photos") if root and (root / "photos").is_dir() else None


def reference_for(path):
    source = Path(path).expanduser().resolve()
    root = project_root()
    if root:
        for directory in ('medias', *HISTORICAL_ROOTS):
            allowed = root / directory
            if not allowed.is_symlink() and source.is_relative_to(allowed):
                return source.relative_to(root).as_posix()
    return str(source)


def resolve_reference(root, reference, *, legacy_root=None):
    """Lire un chemin historique sans modifier la référence ni le fichier."""
    if not reference:
        return None
    try:
        normalized = str(reference).replace('\\', '/')
        path = PurePosixPath(normalized)
        drive = PureWindowsPath(normalized).drive
        if drive and os.name != 'nt':
            return None
        if path.is_absolute() or drive:
            source = Path(normalized)
            return source if source.is_absolute() and source.is_file() else None
        if not path.parts or '..' in path.parts or ':' in normalized:
            return None
        if path.parts[0] in (*HISTORICAL_ROOTS, 'medias'):
            if root is None:
                return None
            allowed = Path(root) / path.parts[0]
            parts = path.parts[1:]
        else:
            allowed = (Path(legacy_root) if legacy_root is not None
                       else Path(root) / 'photos' if root is not None else None)
            parts = path.parts
        if allowed is None or allowed.is_symlink():
            return None
        file = allowed
        for part in parts:
            file /= part
            if file.is_symlink():
                return None
        return file if parts and file.is_file() else None
    except (OSError, ValueError):
        return None


def resolve_photo(reference):
    return resolve_reference(project_root(), reference, legacy_root=photo_root())
