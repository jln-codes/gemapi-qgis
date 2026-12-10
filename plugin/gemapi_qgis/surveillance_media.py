"""Import non destructif des originaux et journal des lots interrompus."""
import json
import os
import shutil
from pathlib import Path
from uuid import uuid4
from hashlib import sha256
from sqlite3 import Error as SqlError

from qgis.PyQt.QtGui import QImageReader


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


class MediaBatch:
    def __init__(self, root, photos):
        self.root = Path(root).resolve()
        self.photos = list(photos)
        self.directory = None
        self.created = []
        self.records = []

    def prepare(self):
        if not self.photos:
            return
        storage = self.root / 'photos'
        storage.mkdir(exist_ok=True)
        if storage.is_symlink() or storage.resolve().parent != self.root:
            raise ValueError('Le dossier photos doit appartenir au projet.')
        directory = storage / ('surveillance-' + str(uuid4()))
        directory.mkdir()  # Collision : ne jamais réutiliser un dossier existant.
        self.directory = directory
        manifest = []
        for item in self.photos:
            source, extension = image_source(item['source'])
            uid = str(uuid4())
            target = self.directory / (uid + extension)
            reference = target.relative_to(self.root).as_posix()
            manifest.append({'name': target.name, 'reference': reference,
                             'sha256': fingerprint(source)})
            self.records.append({'id': uid, 'values': {**item.get('values', {}), 'storage_key': reference}})
        journal = self.directory / 'pending.json'
        with journal.open('x', encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False)
            stream.flush(); os.fsync(stream.fileno())
        for item, entry in zip(self.photos, manifest):
            target = self.directory / entry['name']
            with target.open('xb') as destination:
                self.created.append(target)
                with Path(item['source']).open('rb') as source:
                    shutil.copyfileobj(source, destination)
                destination.flush(); os.fsync(destination.fileno())
            if fingerprint(target) != entry['sha256']:
                raise ValueError('La photographie source a changé pendant sa copie.')

    def compensate(self, db):
        if self.directory is None:
            return
        # Vérification après rollback, y compris si une erreur de commit est ambiguë.
        for target in self.created:
            ref = target.relative_to(self.root).as_posix()
            try:
                if not referenced(db, ref, self.root):
                    target.unlink(missing_ok=True)
            except (OSError, RuntimeError, SqlError):
                return  # Le journal demeure pour examen explicite.
        self.finish()
        try: self.directory.rmdir()
        except OSError: pass

    def finish(self):
        if self.directory:
            try: (self.directory / 'pending.json').unlink(missing_ok=True)
            except OSError: pass


def referenced(db, ref, root=None):
    # Les anciens emplacements acceptent aussi un chemin relatif à photos/.
    # Ce parcours conservateur n’est utilisé qu’après échec ou interruption.
    root = Path(root or db.path.parent).resolve()
    target = (root / ref).resolve()
    for (reference,) in db.execute('SELECT DISTINCT chemin FROM v_references_photographiques WHERE chemin IS NOT NULL'):
        if reference == ref or reference.replace('\\', '/') == ref.removeprefix('photos/'):
            return True
        normalized = reference.replace('\\', '/')
        path = Path(normalized)
        if not path.is_absolute(): path = (root if normalized.startswith('photos/') else root/'photos') / path
        if path.resolve() == target:
            return True
    return False


def pending(root):
    return sorted((Path(root) / 'photos').glob('surveillance-*/pending.json'))


def recover(db, root, journal):
    """Après confirmation : retirer uniquement les originaux intacts non référencés.

    Un journal ambigu, un fichier modifié ou un lien symbolique est conservé.
    Aucune suppression récursive, aucun chemin libre provenant du manifeste.
    """
    root, journal = Path(root).resolve(), Path(journal)
    folder = journal.parent
    if folder.is_symlink() or journal.is_symlink() or folder.resolve().parent != root / 'photos':
        raise ValueError('Journal hors du stockage photographique contrôlé.')
    entries = json.loads(journal.read_text(encoding='utf-8'))
    candidates = []
    for entry in entries:
        name = entry['name']
        if Path(name).name != name or name in ('.', '..', 'pending.json'):
            raise ValueError('Journal invalide : nom de fichier.')
        path = folder / name
        ref = path.relative_to(root).as_posix()
        if entry['reference'] != ref or path.is_symlink():
            raise ValueError('Journal invalide : référence.')
        if path.exists() and not referenced(db, ref, root):
            if fingerprint(path) != entry['sha256']:
                raise ValueError('Fichier modifié ou incomplet : examen manuel nécessaire, ' + str(path))
            candidates.append(path)
    for path in candidates: path.unlink()
    journal.unlink()
    try: folder.rmdir()
    except OSError: pass
    return len(candidates)
