"""Conserver une démonstration temporaire ouverte avec ses données enregistrées."""
from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory, mkdtemp
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from qgis.core import QgsDataSourceUri

from ..demo_storage import DEMO_FILES, ordinary_entries, recognized, root_path
from ..project_service import _publish_folder, inspect_source
from ..spatialite import connect


MARKER = '.gemapi-montagny.json'
# Signatures des copies 0.1.2, créées avant l’ajout du marqueur.
MONTAGNY = (
    ('systemes', '162c4869-a992-4ae2-8d95-32388a74076d'),
    ('ah', '1d016359-02e8-51b2-8b39-8b9e141de520'),
    # BEGIN GEMAPI
    ('milieux_naturels', '05446c45-bafe-4260-61dc-06a83477dfc1'),
    # END GEMAPI
    ('digues', '0b603afc-4782-5b91-a191-1e679fcce037'),
)


@dataclass(frozen=True)
class PermanentDemo:
    project: Path
    database: Path
    identity: tuple
    has_missions: bool


def file_identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino


def permanent_destination(path):
    path = Path(path).absolute()
    if path.resolve().is_relative_to(root_path().resolve()):
        raise ValueError('Choisissez une destination hors de l’espace des démonstrations temporaires.')
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError('Le chemin de destination contient un lien symbolique.')
    return path.resolve()


def existing_demo(destination):
    destination = permanent_destination(destination)
    if not destination.exists():
        return None
    database, project = (destination / name for name in DEMO_FILES)
    if not destination.is_dir() or any(p.is_symlink() or not p.is_file() for p in (database, project)):
        raise ValueError('Ce dossier existe déjà. Choisissez un dossier neuf ou une copie permanente de Montagny.')
    try:
        if inspect_source(database, find_projects=False).kind != 'database':
            raise ValueError('Le catalogue GEMAPI 926 est requis.')
        if inspect_source(project).databases != (database,):
            raise ValueError('Le projet utilise une autre base.')
        with ZipFile(project) as archive:
            document, = [name for name in archive.namelist() if name.endswith('.qgs')]
            nodes = ET.fromstring(archive.read(document)).findall('projectlayers/maplayer')
            for layer in nodes:
                if layer.findtext('provider') == 'spatialite':
                    uri = QgsDataSourceUri(layer.findtext('datasource'))
                    if Path(uri.database()).is_absolute():
                        raise ValueError('Le projet doit référencer sa base par un chemin relatif.')
        marker = destination / MARKER
        if marker.is_symlink():
            raise ValueError('Le marqueur est un lien symbolique.')
        marked = marker.is_file() and json.loads(marker.read_text(encoding='utf-8')) == list(file_identity(database))
        if not marked:
            with closing(connect(database, readonly=True)) as db:
                matches = sum(db.execute(f'SELECT 1 FROM {table} WHERE id=?', (uid,)).fetchone() is not None
                              for table, uid in MONTAGNY)
            if matches < 3:
                raise ValueError('Les identités fictives de Montagny ne sont pas reconnues.')
    except (ValueError, RuntimeError, OSError, sqlite3.Error, ET.ParseError, BadZipFile) as exc:
        raise ValueError(f'Le dossier existant ne correspond pas à une copie permanente compatible de Montagny. {exc}') from exc
    for _ in ordinary_entries(destination):
        pass
    return PermanentDemo(project, database, tuple(map(file_identity, (destination, project, database))),
                         (destination / 'terrain').exists())


def copy_project_archive(original, target, database):
    """Réécrire les URI SpatiaLite de la base copiée en chemins relatifs."""
    changed = False
    with ZipFile(original) as reader:
        document, = [name for name in reader.namelist() if name.endswith('.qgs')]
        project = ET.fromstring(reader.read(document))
        for layer in project.findall('projectlayers/maplayer'):
            if layer.findtext('provider') != 'spatialite':
                continue
            element = layer.find('datasource')
            uri = QgsDataSourceUri(element.text)
            path = (original.parent / uri.database()).resolve()
            if path != database or uri.database() == './' + database.name:
                continue
            before = element.text
            uri.setDatabase('./' + database.name)
            element.text = uri.uri(False)
            for item in project.iter('layer-tree-layer'):
                if item.get('source') == before:
                    item.set('source', element.text)
            changed = True
        if changed:
            with ZipFile(target, 'x') as writer:
                for entry in reader.infolist():
                    writer.writestr(entry, ET.tostring(project, encoding='utf-8') if entry.filename == document
                                    else reader.read(entry))
    if not changed:
        shutil.copyfile(original, target)


def copy_demo(source, original, destination, *, replace=None):
    if not recognized(source.parent):
        raise ValueError('La base ouverte ne correspond pas à une démonstration temporaire reconnue.')
    destination = permanent_destination(destination)
    if existing_demo(destination) != replace:
        raise ValueError('La destination a changé. Vérifiez le dossier avant de recommencer.')
    saved = None
    with TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / 'projet'
        stage.mkdir()
        target = stage / source.name
        with closing(connect(source, readonly=True)) as db, closing(sqlite3.connect(target)) as backup:
            db.backup(backup)
            backup.enable_load_extension(True)
            backup.load_extension('mod_spatialite')
            backup.enable_load_extension(False)
            if (backup.execute('PRAGMA integrity_check').fetchall() != [('ok',)]
                    or backup.execute('PRAGMA foreign_key_check').fetchone()):
                raise ValueError('La copie SQLite de Montagny est incomplète.')
        from ..photo_paths import HISTORICAL_ROOTS
        for folder in (*HISTORICAL_ROOTS, 'medias'):
            photos = source.parent / folder
            if photos.is_symlink():
                raise ValueError('La photothèque de démonstration est un lien.')
            if photos.is_dir():
                (stage / folder).mkdir()
                for path, is_dir in ordinary_entries(photos):
                    copy = stage / path.relative_to(source.parent)
                    if is_dir:
                        copy.mkdir()
                    else:
                        shutil.copyfile(path, copy)
        qgz = stage / original.name
        copy_project_archive(original, qgz, source)
        if inspect_source(qgz).databases != (target,):
            raise ValueError('Le projet copié ne référence pas sa propre base.')
        (stage / MARKER).write_text(json.dumps(list(file_identity(target))), encoding='utf-8')
        if existing_demo(destination) != replace:
            raise ValueError('La destination a changé pendant la préparation de la copie.')
        if replace is not None:
            backup = Path(mkdtemp(prefix=f'{destination.name}-sauvegarde-', dir=destination.parent))
            saved = backup / destination.name
            _publish_folder(destination, saved)
        try:
            _publish_folder(stage, destination)
        except OSError:
            if saved is not None:
                try:
                    _publish_folder(saved, destination)
                except OSError as exc:
                    raise OSError(f'La copie précédente est conservée dans {saved}.') from exc
                backup.rmdir()
            raise
    return destination / original.name, saved


def require_saved_demo(main, project):
    """Ne pas fermer des fenêtres de saisie avec des modifications en attente."""
    from .. import secteurs, surveillance
    creation = main.creation
    prestation = (creation is not None and not creation._save_completed
                  and creation.mode in ('create', 'edit') and creation._snapshot() != creation._saved_snapshot)
    surveillance_open = any(hasattr(dialog, 'committed') and not dialog.committed and not dialog.retired
                            for dialog in surveillance._dialogs)
    if prestation or surveillance_open or main.assistant is not None or main.reparent_dialog or secteurs._dialogs:
        raise ValueError('Terminez ou fermez vos saisies ouvertes avant de copier la démonstration.')
    if project.isDirty():
        raise ValueError('Enregistrez le projet QGIS ouvert avant de copier la démonstration.')
