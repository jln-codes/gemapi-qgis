"""Registre privé des copies temporaires et collecte hors du processus QGIS."""
from contextlib import ExitStack, contextmanager
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import time
import tarfile


# Empreinte du TAR canonique de Montagny, indépendante de liblzma.
REFERENCE_NAME = "montagny.tar.xz"
TAR_SIZE = 10711040
TAR_SHA256 = "34ca03c5e9a6e94724c7f0e887ea8b0ccca6dd89b966b306e1af01610be55333"
DEMO_FILES = ("montagny.sqlite", "prestations_demo.qgz")
PHOTO_MANIFEST = "photos_montagny.json"
PHOTO_SOURCES = "sources-photos"


def verified_tar(payload):
    try:
        import lzma
    except ImportError as error:
        raise ValueError("Le module lzma du Python de QGIS est nécessaire pour ouvrir la démonstration.") from error
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
    try:
        data = decoder.decompress(payload, max_length=TAR_SIZE + 1)
    except lzma.LZMAError as error:
        raise ValueError("La référence Montagny installée est endommagée.") from error
    if (len(data) != TAR_SIZE or not decoder.eof or decoder.unused_data or
            hashlib.sha256(data).hexdigest() != TAR_SHA256):
        raise ValueError("La référence Montagny installée est endommagée.")
    return data


def extract_reference(folder):
    resource = Path(__file__).with_name("resources") / REFERENCE_NAME
    extract_payload(resource.read_bytes(), folder)


def extract_payload(payload, folder):
    with tarfile.open(fileobj=BytesIO(verified_tar(payload)), mode="r:") as archive:
        members = archive.getmembers()
        names = {member.name for member in members}
        if (len(members) != len(names) or not all(member.isfile() for member in members)
                or not names.issuperset((*DEMO_FILES, PHOTO_MANIFEST))):
            raise ValueError("Entrées de démonstration invalides.")
        with archive.extractfile(PHOTO_MANIFEST) as source:
            manifest = photo_manifest(source.read())
        expected = {*DEMO_FILES, PHOTO_MANIFEST, *(f"{PHOTO_SOURCES}/{name}" for name in manifest.values())}
        if names != expected:
            raise ValueError("Originaux de démonstration manquants ou inattendus.")
        for name in DEMO_FILES:
            with archive.extractfile(name) as source, (folder / name).open("xb") as target:
                shutil.copyfileobj(source, target)
        materialize_photos(folder, manifest, lambda name: archive.extractfile(f"{PHOTO_SOURCES}/{name}"))


def photo_manifest(content):
    manifest = json.loads(content)
    if (not isinstance(manifest, dict) or len(manifest) != 123
            or not all(re.fullmatch(r"photos/[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\.jpg", reference)
                       and isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_-]+\.jpg", name)
                       for reference, name in manifest.items())
            or len(set(manifest.values())) != 36):
        raise ValueError("Manifeste photographique de démonstration invalide.")
    return manifest


def materialize_photos(folder, manifest, open_original):
    (folder / "photos").mkdir()
    for reference, name in manifest.items():
        with open_original(name) as source, (folder / reference).open("xb") as target:
            shutil.copyfileobj(source, target)


def root_path():
    from qgis.PyQt.QtCore import QStandardPaths

    suffix = f"-{os.getuid()}" if hasattr(os, "getuid") else ""
    cache = QStandardPaths.writableLocation(QStandardPaths.GenericCacheLocation)
    if not cache:
        raise ValueError("Le dossier de cache utilisateur est indisponible.")
    return Path(cache).resolve() / ("gemapi-qgis-demos" + suffix)


def private_root():
    root = root_path()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = root.lstat()
    if (not stat.S_ISDIR(info.st_mode) or root.resolve() != root or
            hasattr(os, "getuid") and (info.st_uid != os.getuid() or info.st_mode & 0o077)):
        raise ValueError("Le dossier temporaire GEMAPI n’est pas privé.")
    return root


def lock(path, wait=0):
    from qgis.PyQt.QtCore import QLockFile
    handle = QLockFile(str(path))
    handle.setStaleLockTime(0)
    return handle if handle.tryLock(wait) else None


@contextmanager
def coordinated(root, wait=1000):
    guard = lock(root / "coordination.lock", wait)
    if guard is None:
        raise OSError("Le dossier temporaire GEMAPI est occupé.")
    try:
        yield
    finally:
        guard.unlock()


def ticket(folder):
    return folder.with_name(folder.name + ".owner")


def identity(folder):
    info = folder.lstat()
    return f"GEMAPI-QGIS/1 {folder.name} {info.st_dev} {info.st_ino}\n"


def recognized(folder):
    if folder.parent != root_path() or not re.fullmatch(r"montagny-[a-zA-Z0-9_-]+", folder.name):
        return False
    marker = ticket(folder)
    return (folder.is_dir() and folder.resolve() == folder and marker.is_file() and
            not marker.is_symlink() and marker.read_text() == identity(folder))


def acquire(folder):
    lease = lock(folder.with_name(f"{folder.name}.use-{os.getpid()}.lock"))
    if lease is None:
        raise OSError("La copie de démonstration est déjà en cours de prise en charge.")
    return lease


def prepare():
    root = private_root()
    with coordinated(root):
        folder = Path(tempfile.mkdtemp(prefix="montagny-", dir=root))
        try:
            with ticket(folder).open("x") as marker:
                marker.write(identity(folder))
        except BaseException:
            folder.rmdir()
            raise
        lease = acquire(folder)
    try:
        extract_reference(folder)
        return folder, lease
    except BaseException:
        lease.unlock()
        raise


def _exclusive_file(path, stack):
    if sys.platform.startswith("linux"):
        import fcntl
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        stack.callback(os.close, fd)
        # Le noyau refuse le bail si un descripteur ou mapping existe déjà.
        fcntl.fcntl(fd, fcntl.F_SETLEASE, fcntl.F_WRLCK)
    elif os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        create = kernel.CreateFileW
        create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                           wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
        create.restype = wintypes.HANDLE
        # GENERIC_READ, FILE_SHARE_DELETE, OPEN_EXISTING. Conserver les handles
        # jusqu’à la suppression de tous les fichiers, puis libérer les dossiers.
        handle = create(str(path), 0x80000000, 4, None, 3, 0x00200000, None)
        if handle == wintypes.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel.CloseHandle, wintypes.HANDLE(handle))
    else:
        raise OSError("Contrôle des fichiers ouverts indisponible sur ce système.")


def has_user(folder):
    for peer in folder.parent.glob(folder.name + ".use-*.lock"):
        probe = lock(peer)
        if probe is None:
            return True
        probe.unlock()
    return False


def ordinary_entries(folder):
    with os.scandir(folder) as entries:
        for entry in entries:
            path = Path(entry.path)
            info = entry.stat(follow_symlinks=False)
            if path.resolve() != path or path.is_mount():
                raise OSError("Lien ou montage dans la copie temporaire.")
            if stat.S_ISDIR(info.st_mode):
                yield path, True
                yield from ordinary_entries(path)
            elif stat.S_ISREG(info.st_mode):
                yield path, False
            else:
                raise OSError("Entrée temporaire non ordinaire.")


def collect(root):
    """Appelé exclusivement par le worker. Une erreur laisse le ticket pour la reprise."""
    pending = False
    for marker in root.glob("montagny-*.owner"):
        folder = marker.with_suffix("")
        try:
            with coordinated(root):
                if not recognized(folder):
                    continue
                if has_user(folder):
                    pending = True
                    continue
                with ExitStack() as stack:
                    files, directories = [], [folder]
                    for path, is_dir in ordinary_entries(folder):
                        if is_dir:
                            directories.append(path)
                        else:
                            _exclusive_file(path, stack)
                            files.append(path)
                    for path in files:
                        path.unlink()
                for directory in reversed(directories):
                    directory.rmdir()
                marker.unlink()
        except (OSError, ValueError):
            pending = True
    return pending


if __name__ == "__main__":
    if sys.platform.startswith("linux"):
        import signal
        signal.signal(signal.SIGIO, signal.SIG_IGN)
    root = private_root()
    deadline = time.monotonic() + (90 if "--exit" in sys.argv else 0)
    while collect(root) and time.monotonic() < deadline:
        time.sleep(2)
