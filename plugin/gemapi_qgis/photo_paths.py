"""Resolve photo references relative to the active QGIS project."""

import os
import re
from pathlib import Path, PurePosixPath, PureWindowsPath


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


# Hiérarchie canonique 915 : racine, composant AH éventuel, composant secondaire éventuel.
MEDIA_DIRECTORY = (
    r'medias/(?:cours_eau/' + PHOTO_UUID
    + r'|(?:digues|milieux_naturels)/' + PHOTO_UUID
    + r'(?:/' + alternatives(SECONDARY) + '/' + PHOTO_UUID + r')?'
    + r'|ah/' + PHOTO_UUID + r'(?:/' + alternatives(AH_COMPONENTS) + '/' + PHOTO_UUID
    + r'(?:/' + alternatives(SECONDARY) + '/' + PHOTO_UUID + r')?)?)'
)
MEDIA_DIRECTORY_PATTERN = re.compile(MEDIA_DIRECTORY)
LEGACY_DIRECTORY = r'photos(?:/' + alternatives(PHOTO_FAMILIES) + r')?'
PHOTO_PREFIX = r'(?:' + LEGACY_DIRECTORY + '|' + MEDIA_DIRECTORY + ')/'
PHOTO_PATTERN = re.compile(PHOTO_PREFIX + PHOTO_UUID + r'\.[a-z0-9]{1,12}')
# QField peut conserver la casse et les suffixes composés du fichier sélectionné.
ATTACHMENT_PATTERN = re.compile(PHOTO_PREFIX + PHOTO_UUID + r'(?:\.[A-Za-z0-9_-]{1,24}){0,4}\.[A-Za-z0-9]{1,12}')


def media_archive_directory(path):
    if MEDIA_DIRECTORY_PATTERN.fullmatch(path.as_posix()):
        return True
    # Une entrée de répertoire ZIP peut désigner le niveau avant l’UUID.
    return bool(MEDIA_DIRECTORY_PATTERN.fullmatch(f'{path}/00000000-0000-0000-0000-000000000000'))


def patrimonial_directory(db, parent):
    """Dossier au moment de l’acquisition, à partir de la filiation principale."""
    from .patrimoine import ancetres, parent as parent_of

    if parent and parent[0] == 'desordres':
        parent = parent_of(db, parent)
    if not parent or db.execute(
            'SELECT 1 FROM v_objets_patrimoine WHERE famille=? AND objet_id=?', parent).fetchone() is None:
        raise ValueError('Patrimoine de la photographie introuvable.')
    lineage = [parent, *(item[:2] for item in ancetres(db, parent))]
    for depth, item in enumerate(lineage):
        if item[0] in MEDIA_ROOTS:
            directory = 'medias/' + '/'.join(part for node in reversed(lineage[:depth+1]) for part in node)
            if MEDIA_DIRECTORY_PATTERN.fullmatch(directory):
                return directory
            break
    raise ValueError('La filiation patrimoniale ne permet pas de classer la photographie.')


def managed_photo(root, reference, *, create=False, attachment=False):
    """Résoudre une référence UUID de la chaîne d'écriture sans suivre de lien."""
    pattern = ATTACHMENT_PATTERN if attachment else PHOTO_PATTERN
    if not isinstance(reference, str) or not pattern.fullmatch(reference):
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
