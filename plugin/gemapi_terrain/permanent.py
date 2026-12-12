"""Conserver une démonstration temporaire ouverte avec ses données enregistrées."""
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import QgsDataSourceUri

from gemapi_qgis.demo_storage import ordinary_entries, recognized, root_path
from gemapi_qgis.project_service import inspect_source
from gemapi_qgis.spatialite import connect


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


def copy_demo(source, original, destination):
    if not recognized(source.parent):
        raise ValueError('La base ouverte ne correspond pas à une démonstration temporaire reconnue.')
    destination = Path(destination).absolute()
    if destination.is_symlink():
        raise ValueError('La destination de la copie est un lien.')
    destination = destination.resolve()
    if destination.exists() or destination.is_relative_to(root_path()):
        raise ValueError('Choisissez un nouveau dossier en dehors des démonstrations temporaires.')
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
        photos = source.parent / 'photos'
        if photos.is_symlink():
            raise ValueError('La photothèque de démonstration est un lien.')
        if photos.is_dir():
            (stage / 'photos').mkdir()
            for path, is_dir in ordinary_entries(photos):
                copy = stage / path.relative_to(source.parent)
                if is_dir:
                    copy.mkdir()
                else:
                    shutil.copyfile(path, copy)
        qgz = stage / original.name
        copy_project_archive(original, qgz, source)
        if target not in inspect_source(qgz).databases:
            raise ValueError('Le projet copié ne référence pas sa propre base.')
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
        stage.rename(destination)
    return destination / original.name


def require_saved_demo(main, project):
    """Une bascule de projet ferme les fenêtres spécialisées de 0.9.19."""
    from gemapi_qgis import secteurs, surveillance
    creation = main.creation
    prestation = (creation is not None and not creation._save_completed
                  and creation.mode in ('create', 'edit') and creation._snapshot() != creation._saved_snapshot)
    surveillance_open = any(hasattr(dialog, 'committed') and not dialog.committed and not dialog.retired
                            for dialog in surveillance._dialogs)
    if prestation or surveillance_open or main.assistant is not None or main.reparent_dialog or secteurs._dialogs:
        raise ValueError('Terminez ou fermez vos saisies ouvertes avant de copier la démonstration.')
    if project.isDirty():
        raise ValueError('Enregistrez le projet QGIS ouvert avant de copier la démonstration.')
