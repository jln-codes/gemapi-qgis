"""Découverte de la base locale et cache de session QGIS."""

from hashlib import sha256
import os
from pathlib import Path
from time import perf_counter

from qgis.core import QgsDataSourceUri, QgsProject, QgsSettings

from .perf import ENABLED as PERF_ENABLED, cache_event, connect as timed_connect, profiled
from .record import TARGETS
from .spatialite import connect, installed_srid


CACHE_ENABLED = os.environ.get("GEMAPI_QGIS_CACHE", "1").strip().lower() not in (
    "0", "false", "no")
AUTHOR_SETTING = "gemapi_qgis/technicien_actif"
DIMENSIONS = ("points", "lignes", "polygones")
ANCHORS = {"prestations", "prestations_fiches", "prestations_carte"}
BUSINESS_TABLES = ANCHORS | TARGETS.keys()


def _author_key(path):
    return AUTHOR_SETTING + "/" + sha256(os.fsencode(Path(path).resolve())).hexdigest()


def local_author(path):
    return QgsSettings().value(_author_key(path), "", type=str) or None


def set_local_author(path, technician_id):
    QgsSettings().setValue(_author_key(path), technician_id)


def business_table(uri):
    table = uri.table().removeprefix("qgis_")
    for dimension in DIMENSIONS:
        family = table.removesuffix("_" + dimension)
        if family == "desordres_effectifs":
            return "desordres"
        if family in {"prestations_carte", "desordres", *TARGETS}:
            return family
    return table


def source_path(uri, project=None):
    path = Path(uri.database())
    if not path.is_absolute():
        project = project or QgsProject.instance()
        path = Path(project.fileName()).parent / path
    return path.resolve()


def _connection_info(project):
    from .project_context import current
    context = current(project)
    if context.path is None:
        raise ValueError(context.reason or "Aucune base GEMAPI compatible dans le projet.")
    return context.path


def writable_database(path, project=None):
    from .project_context import is_derived_database
    return (os.access(path, os.W_OK) and os.access(path.parent, os.W_OK)
            and not is_derived_database(path, project or QgsProject.instance()))


def _open(path, actor, project=None):
    writable = writable_database(path, project)
    return timed_connect(connect, path, actor, readonly=not writable)


def connection_for_layer(layer, allowed_tables):
    if layer is None or not layer.isValid() or layer.providerType() != "spatialite":
        raise ValueError("La couche SpatiaLite GEMAPI est indisponible.")
    uri = QgsDataSourceUri(layer.source())
    if business_table(uri) not in allowed_tables:
        raise ValueError("L’action ne correspond pas à cette couche GEMAPI.")
    path = source_path(uri)
    if path != _connection_info(QgsProject.instance()):
        raise ValueError("La couche ne correspond pas à la base GEMAPI active.")
    return _open(path, local_author(path))


@profiled("manager.connection")
def connection_from_project():
    path = _connection_info(QgsProject.instance())
    return _open(path, local_author(path))


class SessionData:
    """Keep only read-only UI options; never cache prestation rows or write checks."""

    def __init__(self, project=None, *, fixed=False):
        self.project = project or QgsProject.instance()
        self._connection = None
        self._scope = None
        self._closed = False
        self._fixed = fixed
        self._identity = None
        self._values = {}
        self.scope_generation = 0
        self.prestations_generation = 0
        for signal in (self.project.cleared, self.project.readProject,):
            signal.connect(self._project_changed)

    def _project_changed(self, *_):
        self.clear("project")

    def connection(self):
        if self._closed:
            raise ValueError("Cette session GEMAPI est fermée.")
        path = _connection_info(self.project)
        stat = path.stat()
        identity = (path, stat.st_dev, stat.st_ino)
        if self._fixed and self._identity not in (None, identity):
            raise ValueError("Le projet a changé. Rouvrez la fiche depuis le panneau GEMAPI.")
        self._identity = identity
        scope = (path, stat.st_dev, stat.st_ino, writable_database(path, self.project), local_author(path))
        if self._connection is not None and scope == self._scope:
            version, = self._connection.execute("PRAGMA data_version").fetchone()
            if version != self._data_version:
                self._data_version = version
                self.invalidate_native()
            return self._connection
        self.clear("connection")
        self._connection = _open(path, scope[-1], self.project)
        self._scope = scope
        self._data_version, = self._connection.execute("PRAGMA data_version").fetchone()
        return self._connection

    def get(self, key, loader, avoided_queries=1):
        self.connection()  # Detect a changed project or connection before every hit.
        started = perf_counter() if PERF_ENABLED else None
        if CACHE_ENABLED and key in self._values:
            cache_event("hit", key, started, avoided_queries)
            return self._values[key]
        value = loader()
        if CACHE_ENABLED:
            self._values[key] = value
        cache_event("miss", key, started, 0)
        return value

    def invalidate_prestations(self):
        self.prestations_generation += 1
        self._values.pop("filters.years", None)
        cache_event("invalidate", "prestations")

    def invalidate_native(self):
        self._values.clear()
        self.prestations_generation += 1
        cache_event("invalidate", "native")

    def invalidate_family(self, table):
        keys = [f"family.layer.{table}", f"family.options.{table}"]
        if table == "cours_eau":
            keys.extend(("family.hydro_options", "family.hydro_catalogue"))
        for key in keys:
            self._values.pop(key, None)
        cache_event("invalidate", "family")

    def clear(self, reason="manual"):
        self._values.clear()
        if self._connection is not None:
            self._connection.close()
        self._connection = None
        self._scope = None
        self.scope_generation += 1
        self.prestations_generation += 1
        cache_event("invalidate", reason)

    def close(self):
        self._closed = True
        for signal in (self.project.cleared, self.project.readProject,):
            signal.disconnect(self._project_changed)
        self.clear("unload")
