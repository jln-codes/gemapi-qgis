"""Services de construction et de découverte appelables depuis le Python de QGIS."""
from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import dataclass
import errno
from functools import lru_cache
import os
from pathlib import Path, PureWindowsPath
import re
import sqlite3
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from qgis.core import QgsDataSourceUri

from .cartography import ROOT_EXTENTS, SECTOR_VIEW, sector_database
from .crs import qualified_business_crs
from .database_builder import build_database, install_schema, schema_sql
from .project_resources import resource_path
from .project_template import IGN_BACKGROUND_IDS, IGN_BACKGROUND_ORDER, OSM_ID, complete_template, generate, project_bytes
from .spatialite import APPLICATION_ID, EDITION, VERSION, connect, installed_srid, load_spatialite
from .sqlite_uri import sqlite_uri


@dataclass(frozen=True)
class ProjectSource:
    kind: str
    path: Path
    srid: int | None = None
    projects: tuple[Path, ...] = ()
    databases: tuple[Path, ...] = ()
    reason: str = ""
    other_edition: bool = False


def _spatial_metadata(db):
    geometry = db.execute("SELECT f_table_name,f_geometry_column,geometry_type,coord_dimension,srid,"
                          "spatial_index_enabled FROM geometry_columns")
    views = db.execute("SELECT view_name,view_geometry,view_rowid,f_table_name,f_geometry_column,"
                       "read_only FROM views_geometry_columns")
    return set(geometry), set(views)


def _catalogue_rows(db, table):
    qualified = f'"{table}"'
    row = db.execute(f'PRAGMA table_list({qualified})').fetchone()
    order = 'rowid'
    if row and row[4]:  # Les tables WITHOUT ROWID sont ordonnées par leur clé primaire.
        fields = sorted((column[5], column[1]) for column in db.execute(f'PRAGMA table_info({qualified})')
                        if column[5])
        order = ','.join(f'"{name}"' for _, name in fields)
    return db.execute(f'SELECT * FROM {qualified} ORDER BY {order}').fetchall()


@lru_cache(maxsize=10)
def _model_contract(srid):
    # Laisser SQLite et la version locale de SpatiaLite interpréter le DDL canonique.
    with closing(sqlite3.connect(":memory:")) as db:
        load_spatialite(db)
        install_schema(db, srid)
        ddl = schema_sql(srid)
        tables = set(re.findall(r"^CREATE TABLE (\w+)", ddl, re.M))
        views = set(re.findall(r"^CREATE VIEW (\w+)", ddl, re.M))
        definitions = {(kind, name): sql for kind, name, table, sql in db.execute(
            "SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE sql IS NOT NULL")
            if table in tables or kind == "view" and name in views}
        seeds = {name: _catalogue_rows(db, name) for name in tables}
        return definitions, _spatial_metadata(db), seeds


# Les chaînes SQL gardent leurs espaces et leur casse. Les commentaires et la
# mise en forme d'un export SQLite ne changent pas le contrat.
_SQL_TOKENS = re.compile(r"""'(?:''|[^'])*'|"(?:""|[^"])*"|`[^`]*`|\[[^\]]*\]|--[^\n]*|/\*.*?\*/|[\w$]+|[^\s]""", re.S)


def _definition_tokens(definition):
    return [word.lower() if word.isidentifier() else word for word in _SQL_TOKENS.findall(definition)
            if not word.startswith(("--", "/*"))]


def _qualified_srid(db, *, blank=False):
    srid = installed_srid(db)
    expected, (geometry, views), seeds = _model_contract(srid)
    installed = {(kind, name): sql for kind, name, sql in db.execute(
        "SELECT type,name,sql FROM sqlite_schema WHERE sql IS NOT NULL")}
    for key, definition in expected.items():
        actual = installed.get(key)
        if actual is None or (actual != definition and _definition_tokens(actual) != _definition_tokens(definition)):
            raise ValueError(f"Définition GEMAPI absente ou incompatible : {key[1]}")
    actual_geometry, actual_views = _spatial_metadata(db)
    if not geometry <= actual_geometry or not views <= actual_views:
        raise ValueError("Métadonnées des géométries ou des vues GEMAPI incomplètes.")
    for table, field, _, _, _, indexed in geometry:
        if indexed and ("table", f"idx_{table}_{field}") not in installed:
            raise ValueError(f"Index spatial absent : {table}.{field}")
    for table, rows in seeds.items():
        if (blank or table.startswith('_unicode_')) and _catalogue_rows(db, table) != rows:
            raise ValueError(f"Contenu initial incorrect : {table}")
    return srid


def _read_qgz(path):
    with ZipFile(path) as archive:
        projects = [name for name in archive.namelist() if name.endswith(".qgs")]
        if len(projects) != 1:
            raise ValueError(f"Le QGZ doit contenir un document QGIS unique : {path.name}")
        root = ET.fromstring(archive.read(projects[0]))
    if root.tag != "qgis":
        raise ValueError(f"Document QGIS invalide : {path.name}")
    return root


def local_database_path(provider, source, project):
    if provider == "spatialite":
        value = QgsDataSourceUri(source).database()
    elif provider == "virtual":
        value = sector_database(source)
    elif provider == "ogr":
        value = source.split("|", 1)[0]
        if Path(value).suffix.lower() not in (".sqlite", ".sqlite3", ".db", ".gpkg"):
            return None
    else:
        return None
    if value:
        return (Path(project).parent / value).resolve()


def project_layers(root, project, ancestors=()):
    """Résoudre les intégrations natives en suivant le QGZ maître et le groupe choisi."""
    project = Path(project).resolve()
    if project in ancestors:
        raise ValueError("Référence circulaire entre projets QGIS.")
    ancestors = (*ancestors, project)
    result = {}
    masters = {}

    def master(value):
        if not value:
            raise ValueError("Projet maître non renseigné.")
        path = (project.parent / value).resolve()
        if path not in masters:
            document = _read_qgz(path)
            masters[path] = document, project_layers(document, path, ancestors)
        return masters[path]

    def add(identifier, layer):
        if not identifier or identifier in result and result[identifier] != layer:
            raise ValueError("Identifiant de couche absent ou ambigu dans les projets intégrés.")
        result[identifier] = layer

    for layer in root.findall("projectlayers/maplayer"):
        if layer.get("embedded") == "1":
            _, sources = master(layer.get("project"))
            identifier = layer.get("id") or layer.findtext("id")
            if identifier not in sources:
                raise ValueError("Couche intégrée absente du projet maître.")
            add(identifier, sources[identifier])
        else:
            add(layer.findtext("id"), (layer, project))
    for group in root.findall("./layer-tree-group//layer-tree-group"):
        embedded = group.find("./customproperties/Option/Option[@name='embedded_project']")
        if embedded is None:
            continue
        document, sources = master(embedded.get("value"))
        matches = [node for node in document.findall("./layer-tree-group//layer-tree-group")
                   if node.get("name") == group.get("name")]
        if len(matches) != 1:
            raise ValueError("Groupe intégré absent ou ambigu dans le projet maître.")
        for node in matches[0].iter("layer-tree-layer"):
            identifier = node.get("id")
            if identifier not in sources:
                raise ValueError("Couche intégrée absente du projet maître.")
            add(identifier, sources[identifier])
        if matches[0].find(".//Option[@name='embedded_project']") is not None:
            raise ValueError("Groupes intégrés imbriqués : ouvrir le projet maître.")
    return result


def _database_paths(root, project):
    paths = {local_database_path(layer.findtext("provider"), layer.findtext("datasource") or "", owner)
             for layer, owner in project_layers(root, project).values()}
    return tuple(sorted(paths - {None}))


def _associated_projects(database):
    matches = []
    for path in database.parent.iterdir():
        if path.suffix.lower() == ".qgz" and path.is_file():
            try:
                sources = _database_paths(_read_qgz(path), path)
            except (BadZipFile, ET.ParseError, OSError, ValueError):
                continue
            if database in sources:
                matches.append(path)
    return tuple(sorted(matches))


def inspect_source(path, *, find_projects=True):
    """Décrire une sélection sans ouvrir de projet dans l’interface QGIS."""
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Sélectionnez un fichier SQLite ou QGZ.")
    if path.suffix.lower() == ".qgz":
        return ProjectSource("qgz", path, databases=_database_paths(_read_qgz(path), path))
    with closing(sqlite3.connect(sqlite_uri(path), uri=True)) as db:
        identity, = db.execute("PRAGMA application_id").fetchone()
        version, = db.execute("PRAGMA user_version").fetchone()
    if identity != APPLICATION_ID and identity in (1195724097, 1397047624):
        return ProjectSource("incompatible", path, reason="Édition incompatible avec cette extension.",
                             other_edition=True)
    if identity != APPLICATION_ID:
        return ProjectSource("foreign", path)
    if version != VERSION:
        return ProjectSource("incompatible", path, reason=(
            f"Version GEMAPI {version}, modèle {VERSION} requis. Aucune migration automatique."))
    try:
        with closing(connect(path, "Qualification du modèle", readonly=True)) as db:
            srid = _qualified_srid(db)
    except ValueError as error:
        return ProjectSource("incompatible", path, reason=str(error))
    except sqlite3.DatabaseError as error:
        if str(error).startswith(("no such table:", "no such column:")):
            return ProjectSource("incompatible", path, reason=str(error))
        raise
    return ProjectSource("database", path, srid, projects=_associated_projects(path) if find_projects else ())


def _validate_pair(project, database, *, published_path=None, blank=False):
    """Vérifier sur disque sans charger de fournisseur externe dans le projet courant."""
    root = _read_qgz(project)
    if root.findtext("properties/Patrimoine/edition") != EDITION:
        raise ValueError("Édition du projet incompatible.")
    template = ET.parse(resource_path("project.qgs.in")).getroot()
    complete_template(template)
    local_layers = root.findall("projectlayers/maplayer")
    from .native_layouts import PRINT_DIKE_ID
    private = [layer for layer in local_layers if layer.findtext("id") == PRINT_DIKE_ID]
    if private and (blank or len(private) != 1 or private[0].findtext("provider") != "ogr"
                    or private[0].findtext("flags/Private") != "1"
                    or root.find(f"./layer-tree-group//layer-tree-layer[@id='{PRINT_DIKE_ID}']") is not None):
        raise ValueError("Couche privée de mise en page incorrecte.")
    expected = {layer.findtext("id") for layer in template.findall("projectlayers/maplayer")} | IGN_BACKGROUND_IDS
    if ({layer.findtext("id") for layer in local_layers if layer not in private} != expected
            or len(local_layers) != len(expected) + len(private)
            or _database_paths(root, published_path or project) != (database,)):
        raise ValueError("Couches ou chemin de base incorrects dans le projet construit.")
    backgrounds = root.find("./layer-tree-group/layer-tree-group[@name='Fonds de carte']")
    nodes = backgrounds.findall("layer-tree-layer") if backgrounds is not None else []
    if (tuple(node.get("id") for node in nodes) != (*IGN_BACKGROUND_ORDER, OSM_ID)
            or backgrounds.get("mutually-exclusive") != "1" or nodes[-1].get("checked") != "Qt::Unchecked"):
        raise ValueError("Ordre, exclusivité ou visibilité des fonds standard incorrects.")
    relations = root.findall("relations/relation")
    if ({r.get("id") for r in relations} != {r.get("id") for r in template.findall("relations/relation")}
            or root.find("transaction").get("mode") != template.find("transaction").get("mode")):
        raise ValueError("Relations ou configuration transactionnelle incorrectes.")
    with closing(connect(database, "Vérification du projet", readonly=True)) as db:
        db.execute("BEGIN")
        srid = _qualified_srid(db, blank=blank)
        if root.findtext("projectCrs/spatialrefsys/authid") != f"EPSG:{srid}":
            raise ValueError("SCR du projet différent de celui de la base.")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)] or db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Échec du contrôle d’intégrité SQLite.")
        fields = {}
        for layer in local_layers:
            provider = layer.findtext("provider")
            source = layer.findtext("datasource")
            if provider == "spatialite":
                uri = QgsDataSourceUri(source)
                table, geometry = uri.table(), uri.geometryColumn()
                if table in ROOT_EXTENTS and geometry != "geom":
                    raise ValueError(f"Couche racine non spatialisée : {table}")
            elif provider == "virtual" and sector_database(source):
                table, geometry = SECTOR_VIEW, "geom"
            else:
                continue
            columns = {r[1] for r in db.execute("SELECT * FROM pragma_table_xinfo(?)", (table,))}
            if not columns or (geometry and geometry not in columns):
                raise ValueError(f"Source de couche incomplète : {layer.findtext('layername')}")
            fields[layer.findtext("id")] = columns
        for relation in relations:
            for pair in relation.findall("fieldRef"):
                for side in ("referencing", "referenced"):
                    if pair.get(side + "Field") not in fields.get(relation.get(side + "Layer"), ()):
                        raise ValueError(f"Relation QGIS invalide : {relation.get('id')}")


def _publish_folder(staged, destination):
    # rename() POSIX peut écraser un dossier vide créé entre la vérification et le renommage.
    if os.name == "nt":
        os.rename(staged, destination)
        return
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, os.fsencode(staged), -100, os.fsencode(destination), 1)  # RENAME_NOREPLACE
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(os.fsencode(staged), os.fsencode(destination), 4)  # RENAME_EXCL
    else:
        raise OSError(errno.ENOTSUP, "Publication exclusive de dossier indisponible sur ce système.")
    if result:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(destination))


def project_target(name, destination):
    """Valider le chemin sans créer de fichier, pour l’aperçu et le constructeur."""
    if (not isinstance(name, str) or not name.strip() or name in (".", "..") or name.endswith((" ", "."))
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or PureWindowsPath(name).is_reserved()):
        raise ValueError("Nom de projet invalide pour un dossier portable.")
    if not str(destination).strip():
        raise ValueError("Choisissez un dossier de travail existant.")
    parent = Path(destination).resolve(strict=True)
    if not parent.is_dir():
        raise NotADirectoryError(parent)
    target = parent / name
    if os.path.lexists(target):
        raise FileExistsError(target)
    return target


def create_project(name, destination, srid=2154):
    """Créer destination/nom/{nom.qgz, nom.sqlite, medias/} et renvoyer le chemin du QGZ."""
    srid = qualified_business_crs(srid).srid
    target = project_target(name, destination)
    with TemporaryDirectory(prefix=".gemapi-qgis-", dir=target.parent) as tmp:
        staged = Path(tmp) / name
        staged.mkdir()
        (staged / "medias").mkdir()
        database = build_database(staged / (name + ".sqlite"), srid=srid)
        project = staged / (name + ".qgz")
        generate(project, database)
        _validate_pair(project, database, blank=True)
        _publish_folder(staged, target)
    return target / project.name


@contextmanager
def staged_associated_project(project, database):
    """Générer le projet avec son nom final, sur le même volume que la destination."""
    staged = write_qgz_temporary(project.parent, project_bytes(project, database))
    try:
        _validate_pair(staged, database, published_path=project)
        yield staged
    finally:
        staged.unlink(missing_ok=True)


def write_qgz_temporary(directory, payload, *, prefix=".gemapi-qgis-", suffix=".qgz", mode=0o600):
    """Écrire et synchroniser un fichier neuf, sans rouvrir son chemin."""
    staged = None
    try:
        with NamedTemporaryFile(dir=directory, prefix=prefix, suffix=suffix, delete=False) as output:
            staged = Path(output.name)
            output.write(payload)
            output.flush()
            os.fsync(output.fileno())
        os.chmod(staged, mode)
        return staged
    except BaseException:
        if staged is not None:
            staged.unlink(missing_ok=True)
        raise


def create_associated_project(database, destination=None):
    """Publier un QGZ standard à côté d'une base conforme, sans écrasement."""
    selection = inspect_source(database, find_projects=destination is None)
    if selection.kind != "database":
        raise ValueError(selection.reason or "Base GEMAPI conforme requise.")
    if selection.projects and destination is None:
        raise FileExistsError(f"Un projet référence déjà cette base : {selection.projects[0]}")
    project = selection.path.with_suffix(".qgz") if destination is None else Path(destination).absolute()
    if project.suffix.lower() != ".qgz":
        raise ValueError("Choisissez un chemin de projet avec l’extension .qgz.")
    if project.parent.resolve(strict=True) != selection.path.parent:
        raise ValueError("Placez le QGZ à côté de la base pour conserver les chemins relatifs des photographies.")
    if os.path.lexists(project):
        raise FileExistsError(project)
    with staged_associated_project(project, selection.path) as staged:
        if os.name == "nt":
            staged.rename(project)
        else:
            os.link(staged, project)
    return project
