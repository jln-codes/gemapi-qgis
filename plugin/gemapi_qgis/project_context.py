"""Qualifier les sources locales du projet selon le contrat de l'édition installée."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import sqlite3

from .project_service import inspect_source, local_database_path
from .cartography import SECTOR_VIEW, sector_database, spatialize_roots, sector_map_source
from .project_resources import resource_path
from .project_template import complete_template
from xml.etree import ElementTree as ET
from qgis.core import QgsDataSourceUri
from .spatialite import SpatialiteLoadError


@dataclass(frozen=True)
class Context:
    path: Path | None = None
    identity: tuple = ()
    reason: str = ""


def layer_path(layer, project):
    return local_database_path(layer.providerType(), layer.source(), project.fileName())


def is_derived_database(path, project):
    """Une base métier intégrée depuis un maître reste consultable dans le dérivé."""
    for layer in project.mapLayers().values():
        if project.layerIsEmbedded(layer.id()) and layer_path(layer, project) == path:
            return True
    return False


@lru_cache(maxsize=64)
def _inspect(path, stamp):
    return inspect_source(path, find_projects=False)


def _source(path):
    stat = path.stat()
    identity = (stat.st_dev, stat.st_ino) if stat.st_ino else (path,)
    wal = Path(str(path) + "-wal")
    try:
        wal_time = wal.stat().st_mtime_ns
    except FileNotFoundError:
        wal_time = None
    return identity, _inspect(path, (identity, stat.st_ctime_ns, stat.st_mtime_ns, wal_time))


def owns_layer(layer, project, *, include_sectors=False):
    # La vue des tronçons ne participe jamais aux sessions d’édition native.
    if layer.providerType() != "spatialite" and not (include_sectors and layer.providerType() == "virtual"):
        return False
    path = layer_path(layer, project)
    if path is None:
        return False
    try:
        return _source(path)[1].kind == "database"
    except (OSError, sqlite3.Error, ValueError):
        return False


def qualify(paths, *, project=False):
    candidates = {}
    failure = ""
    other_edition = False
    for path in sorted(set(paths)):
        try:
            identity, result = _source(path)
            if project and result.other_edition:
                other_edition = True
                continue
            if result.kind in ("database", "incompatible"):
                candidates[identity] = Context(path, identity) if result.kind == "database" else Context(reason=result.reason)
        except SpatialiteLoadError:
            failure = "Chargement SpatiaLite impossible."
        except OSError:
            failure = "Source absente ou inaccessible."
        except sqlite3.Error:
            failure = "Connexion SQLite impossible."
        except ValueError:
            failure = "Qualification du modèle impossible."
    if len(candidates) > 1 or (candidates and other_edition):
        return Context(reason="Plusieurs bases métier dans le projet.")
    if candidates:
        return next(iter(candidates.values()))
    return Context(reason=failure)


def current(project):
    try:
        paths = [path for layer in project.mapLayers().values()
                 if (path := layer_path(layer, project)) is not None]
    except (OSError, ValueError):
        return Context(reason="Source absente ou inaccessible.")
    return qualify(paths, project=True)


def source_signature(provider, source):
    """Identité physique indépendante du nom affiché, du filtre et du chemin."""
    if provider == "virtual" and sector_database(source):
        return ("virtual", SECTOR_VIEW)
    if provider == "spatialite":
        uri = QgsDataSourceUri(source)
        return (provider, uri.table(), uri.geometryColumn(), uri.keyColumn())
    return (provider, source)


@lru_cache(maxsize=1)
def canonical_sources():
    root = ET.parse(resource_path("project.qgs.in")).getroot()
    complete_template(root)
    spatialize_roots(root)
    sector_map_source(root)
    return {layer.findtext("id"): source_signature(layer.findtext("provider"), layer.findtext("datasource"))
            for layer in root.findall("projectlayers/maplayer")}


def canonical_layer(layer, project, path=None):
    """Une copie QGIS garde la même base mais reçoit un autre identifiant."""
    if layer.id() not in canonical_sources():
        return False
    if source_signature(layer.providerType(), layer.source()) != canonical_sources()[layer.id()]:
        return False
    if layer.providerType() == "wms":
        return True
    return layer_path(layer, project) == path if path is not None else owns_layer(layer, project, include_sectors=True)
