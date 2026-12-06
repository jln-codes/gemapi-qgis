"""Qualifier les sources locales du projet selon le contrat de l'édition installée."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import sqlite3

from .project_service import inspect_source, local_database_path


@dataclass(frozen=True)
class Context:
    path: Path | None = None
    identity: tuple = ()
    reason: str = ""


def layer_path(layer, project):
    return local_database_path(layer.providerType(), layer.source(), project.fileName())


@lru_cache(maxsize=64)
def _inspect(path, stamp):
    return inspect_source(path, find_projects=False)


def qualify(paths):
    candidates = {}
    unavailable = False
    for path in sorted(set(paths)):
        try:
            stat = path.stat()
            identity = (stat.st_dev, stat.st_ino) if stat.st_ino else (path,)
            wal = Path(str(path) + "-wal")
            try:
                wal_time = wal.stat().st_mtime_ns
            except FileNotFoundError:
                wal_time = None
            result = _inspect(path, (identity, stat.st_ctime_ns, stat.st_mtime_ns, wal_time))
            if result.kind in ("database", "incompatible"):
                candidates[identity] = Context(path, identity) if result.kind == "database" else Context(reason=result.reason)
        except (OSError, sqlite3.Error, ValueError):
            unavailable = True
    if len(candidates) > 1:
        return Context(reason="Plusieurs bases GEMAPI dans le projet.")
    if candidates:
        return next(iter(candidates.values()))
    return Context(reason="Source locale indisponible." if unavailable else "")


def current(project):
    return qualify(path for layer in project.mapLayers().values()
                   if (path := layer_path(layer, project)) is not None)
