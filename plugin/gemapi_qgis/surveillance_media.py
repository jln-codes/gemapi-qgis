"""Import non destructif des originaux et journal des lots interrompus."""
from contextlib import contextmanager
import json
import os
import shutil
from pathlib import Path
from uuid import UUID, uuid4
from hashlib import sha256
from sqlite3 import Error as SqlError

from qgis.PyQt.QtGui import QImageReader

from .photo_paths import MEDIA_DIRECTORY_PATTERN, managed_photo, resolve_reference


def fingerprint(path):
    digest = sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''): digest.update(chunk)
    return digest.hexdigest()


def image_source(filename):
    path = Path(filename).resolve(strict=True)
    reader = QImageReader(str(path))
    try:
        reader.setAutoTransform(True)
        if not path.is_file() or not reader.canRead() or not reader.size().isValid():
            raise ValueError('Photographie illisible : ' + path.name)
        extension = bytes(reader.format()).decode('ascii').lower()
        # Valider le décodage sans conserver l’image originale en mémoire.
        from qgis.PyQt.QtCore import QSize, Qt
        reader.setScaledSize(reader.size().scaled(QSize(64, 64), Qt.KeepAspectRatio))
        if reader.read().isNull():
            raise ValueError('Photographie illisible : ' + path.name)
    finally:
        # Libérer le QFile aussi lorsqu’une exception conserve le traceback.
        from qgis.PyQt import sip
        sip.delete(reader)
    if not extension.isalnum():
        raise ValueError('Format photographique non reconnu.')
    return path, (path.suffix.lower() if path.suffix.lower().lstrip('.') in
                  (extension, 'jpg' if extension == 'jpeg' else extension) else '.' + extension)


def sync_directory(path):
    if os.name == 'posix':
        descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


class MediaBatch:
    def __init__(self, root, photos, *, directory=None):
        self.root = Path(root).resolve()
        self.photos = list(photos)
        self.destination = directory
        self.directory = None
        self.created = []
        self.records = []

    def prepare(self, db=None):
        if not self.photos:
            return
        storage = self.root / 'medias'
        if storage.is_symlink() or (storage.exists() and not storage.is_dir()):
            raise ValueError('Le dossier medias doit appartenir au projet.')
        storage.mkdir(exist_ok=True)
        directory = storage / ('import-' + str(uuid4()))
        directory.mkdir()  # Collision : ne jamais réutiliser un dossier existant.
        self.directory = directory
        manifest = []
        for item in self.photos:
            source, extension = image_source(item['source'])
            uid = str(uuid4())
            reference = item.get('reference')
            if reference is not None:
                # Un échange terrain peut demander de garder son chemin relatif UUID.
                if managed_photo(self.root, reference).suffix != extension:
                    raise ValueError('Chemin ou extension de photographie terrain invalide.')
                if db is not None and referenced(db, reference, self.root):
                    raise ValueError('Ce chemin photographique terrain est déjà référencé.')
            else:
                if not self.destination or not MEDIA_DIRECTORY_PATTERN.fullmatch(self.destination):
                    raise ValueError('Dossier patrimonial photographique inconnu.')
                reference = f'{self.destination}/{uid}{extension}'
            target = self.directory / (uid + extension)
            if db is not None and db.execute('SELECT 1 FROM photos WHERE storage_key=?', (reference,)).fetchone():
                raise ValueError('Ce chemin photographique est déjà réservé. Relancez l’enregistrement.')
            manifest.append({'name': target.name, 'reference': reference,
                             'sha256': fingerprint(source)})
            self.records.append({'id': uid, 'values': {**item.get('values', {}), 'storage_key': reference}})
        journal = self.directory / 'pending.json'
        with journal.open('x', encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False)
            stream.flush(); os.fsync(stream.fileno())
        sync_directory(directory)
        sync_directory(storage)
        for item, entry in zip(self.photos, manifest):
            target = self.directory / entry['name']
            with target.open('xb') as destination:
                with Path(item['source']).open('rb') as source:
                    shutil.copyfileobj(source, destination)
                destination.flush(); os.fsync(destination.fileno())
            if fingerprint(target) != entry['sha256']:
                raise ValueError('La photographie source a changé pendant sa copie.')
            destination = managed_photo(self.root, entry['reference'], create=True)
            sync_directory(directory)
            os.link(target, destination)
            self.created.append((destination, target))
            # Assurer la persistance du chemin entier si plusieurs niveaux viennent d’être créés.
            for parent in destination.parents:
                sync_directory(parent)
                if parent == self.root:
                    break
        sync_directory(storage)

    def compensate(self, db):
        if self.directory is None:
            return
        # Vérification après rollback, y compris si une erreur de commit est ambiguë.
        for target, stage in self.created:
            ref = target.relative_to(self.root).as_posix()
            try:
                managed_photo(self.root, ref)
                if (not target.is_symlink() and stage.exists() and target.exists() and stage.samefile(target)
                        and not referenced(db, ref, self.root)):
                    target.unlink()
            except (OSError, RuntimeError, ValueError, SqlError):
                return  # Le journal demeure pour examen explicite.
        self.finish()
    def finish(self):
        if self.directory is not None:
            try:
                for path in self.directory.iterdir():
                    if path.name != 'pending.json':
                        path.unlink()
                (self.directory / 'pending.json').unlink(missing_ok=True)
                self.directory.rmdir()
            except OSError:
                pass


@contextmanager
def photo_batch(db, root, photos, *, directory=None):
    if not photos:
        yield ()
        return
    batch = MediaBatch(root or db.path.parent, photos, directory=directory)
    try:
        batch.prepare(db)
        yield batch.records
    except BaseException:
        batch.compensate(db)
        raise
    else:
        batch.finish()


def referenced(db, ref, root=None):
    # Les anciens emplacements acceptent aussi un chemin relatif à photos/.
    # Ce parcours conservateur n’est utilisé qu’après échec ou interruption.
    root = Path(root or db.path.parent).resolve()
    target = (root / ref).resolve()
    for (reference,) in db.execute('SELECT DISTINCT chemin FROM v_references_photographiques WHERE chemin IS NOT NULL'):
        normalized = reference.strip().replace('\\', '/')
        if normalized == ref:
            return True
        path = resolve_reference(root, reference)
        if path is not None and path.resolve() == target:
            return True
    return False


def pending(root):
    journals = []
    for name in ('photos', 'medias'):
        directory = Path(root) / name
        if not directory.is_symlink():
            journals.extend(directory.glob('import-*/pending.json'))
            if name == 'photos':
                journals.extend(directory.glob('surveillance-*/pending.json'))
    return sorted(journals)


def recover(db, root, journal):
    """Après confirmation : retirer uniquement les originaux intacts non référencés.

    Un journal ambigu, un fichier modifié ou un lien symbolique est conservé.
    Aucune suppression récursive, aucun chemin libre provenant du manifeste.
    """
    root, journal = Path(root).resolve(), Path(journal)
    folder = journal.parent
    storage = folder.parent
    if (folder.is_symlink() or journal.is_symlink() or storage.is_symlink()
            or storage.resolve() not in (root / 'photos', root / 'medias')
            or storage.name == 'medias' and not folder.name.startswith('import-')):
        raise ValueError('Journal hors du stockage photographique contrôlé.')
    entries = json.loads(journal.read_text(encoding='utf-8'))
    modern = folder.name.startswith('import-')
    staging = []
    candidates = []
    for entry in entries:
        name = entry['name']
        if Path(name).name != name or name in ('.', '..', 'pending.json'):
            raise ValueError('Journal invalide : nom de fichier.')
        stage = folder / name
        path = stage
        if modern:
            stem, suffix = Path(name).stem, Path(name).suffix
            if str(UUID(stem)) != stem or not suffix.lstrip('.').isalnum() or stage.is_symlink():
                raise ValueError('Journal invalide : fichier de préparation.')
            path = managed_photo(root, entry['reference'])
            staging.append(stage)
        ref = path.relative_to(root).as_posix()
        if entry['reference'] != ref or path.is_symlink():
            raise ValueError('Journal invalide : référence.')
        if path.exists() and not referenced(db, ref, root):
            # Un fichier homonyme préexistant ne peut appartenir au lot.
            if modern and (not stage.exists() or not stage.samefile(path)):
                continue
            if fingerprint(path) != entry['sha256']:
                raise ValueError('Fichier modifié ou incomplet : examen manuel nécessaire, ' + str(path))
            candidates.append(path)
    for path in candidates: path.unlink()
    for path in staging: path.unlink(missing_ok=True)
    journal.unlink()
    try: folder.rmdir()
    except OSError: pass
    return len(candidates)
