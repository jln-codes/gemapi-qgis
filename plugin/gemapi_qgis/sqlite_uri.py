"""SQLite connection representation, separate from canonical database identity."""
from pathlib import Path, PurePath, PureWindowsPath
from urllib.parse import quote


def sqlite_uri(path, mode="ro"):
    """Encode an absolute filename without putting a Windows server in authority.

    Callers retain responsibility for canonical resolution and identity. SQLite
    builds without ALLOW_URI_AUTHORITY accept UNC filenames in the URI path.
    Other file URI consumers must continue using their own representation.
    """
    if mode not in ("ro", "rw", "rwc"):
        raise ValueError("Mode SQLite invalide.")
    path = path if isinstance(path, PurePath) else Path(path)
    if not path.is_absolute():
        raise ValueError("Chemin SQLite absolu requis.")
    uri = path.as_uri()
    if isinstance(path, PureWindowsPath) and path.drive.startswith("\\\\"):
        uri = "file://" + quote(path.as_posix(), safe="/:")
    return uri + "?mode=" + mode
