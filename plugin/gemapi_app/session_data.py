"""Découverte de la base locale et cache de session QGIS."""

from getpass import getuser
import os
from pathlib import Path
from time import perf_counter

from qgis.core import QgsDataSourceUri, QgsProject, QgsSettings

from .perf import ENABLED as PERF_ENABLED, cache_event, connect as timed_connect, profiled
from .record import TARGETS
from .spatialite import PROFILES, connect


CACHE_ENABLED = os.environ.get("SIG_PRESTATIONS_CACHE", "1").strip().lower() not in (
    "0", "false", "no")
AUTHOR_SETTING = "gemapi_app/local_author"
DIMENSIONS = ("points", "lignes", "polygones")
ANCHORS = {"prestations", "prestations_fiches", "prestations_carte"}
BUSINESS_TABLES = ANCHORS | TARGETS.keys() | {"ah_sections_carte", "digues_carte", "digues_reperes"}


def local_profile():
    value = QgsSettings().value("gemapi_legacy/profil", "consultation", type=str)
    return value if value in PROFILES else "consultation"


def local_author():
    return QgsSettings().value(AUTHOR_SETTING, "", type=str).strip() or getuser()


def business_table(uri):
    table = uri.table().removeprefix("qgis_")
    for dimension in DIMENSIONS:
        family = table.removesuffix("_" + dimension)
        if family in {"prestations_carte", "sites_zones"}:
            return family
    return table


def source_path(uri, project=None):
    path = Path(uri.database())
    if not path.is_absolute():
        project = project or QgsProject.instance()
        path = Path(project.fileName()).parent / path
    return path.resolve()


def _connection_info(project):
    has_anchor = False
    paths = set()
    for layer in project.mapLayers().values():
        if not layer.isValid() or layer.providerType() != "spatialite":
            continue
        uri = QgsDataSourceUri(layer.source())
        table = business_table(uri)
        if table in BUSINESS_TABLES:
            has_anchor |= table in ANCHORS
            paths.add(source_path(uri, project))
    if len(paths) > 1:
        raise ValueError("Plusieurs bases SpatiaLite GEMAPI sont présentes dans le projet.")
    if not has_anchor:
        raise ValueError("Chargez une couche de prestations depuis une base SpatiaLite GEMAPI.")
    return paths.pop()


def installed_srid(connection):
    rows = connection.executeSql("SELECT DISTINCT srid FROM geometry_columns")
    if len(rows) != 1 or rows[0][0] != 3950:
        raise ValueError("La base GEMAPI legacy requiert le Lambert CC50.")
    return int(rows[0][0])


def _open(path, actor):
    writable = os.access(path, os.W_OK) and os.access(path.parent, os.W_OK)
    return timed_connect(connect, path, actor, readonly=not writable, profile=local_profile())


def connection_for_layer(layer, allowed_tables):
    if layer is None or not layer.isValid() or layer.providerType() != "spatialite":
        raise ValueError("La couche SpatiaLite GEMAPI est indisponible.")
    uri = QgsDataSourceUri(layer.source())
    if business_table(uri) not in allowed_tables:
        raise ValueError("L’action ne correspond pas à cette couche GEMAPI.")
    return _open(source_path(uri), local_author())


@profiled("manager.connection")
def connection_from_project():
    return _open(_connection_info(QgsProject.instance()), local_author())


class SessionData:
    """Keep only read-only UI options; never cache prestation rows or write checks."""

    def __init__(self, project=None):
        self.project = project or QgsProject.instance()
        self._connection = None
        self._scope = None
        self._values = {}
        self.scope_generation = 0
        self.prestations_generation = 0
        for signal in (self.project.cleared, self.project.readProject,
                       self.project.fileNameChanged):
            signal.connect(self._project_changed)

    def _project_changed(self, *_):
        self.clear("project")

    def connection(self):
        path = _connection_info(self.project)
        stat = path.stat()
        scope = (path, stat.st_dev, stat.st_ino, local_author())
        if self._connection is not None and scope == self._scope:
            version, = self._connection.execute("PRAGMA data_version").fetchone()
            if version != self._data_version:
                self._data_version = version
                self.invalidate_native()
            return self._connection
        self.clear("connection")
        self._connection = _open(path, scope[-1])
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
        for signal in (self.project.cleared, self.project.readProject,
                       self.project.fileNameChanged):
            signal.disconnect(self._project_changed)
        self.clear("unload")
