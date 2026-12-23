"""Contrat de connexion GEMAPI. Le fichier reste utilisable en SQL natif."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from uuid import uuid4

from .crs import qualified_business_crs
from .sqlite_uri import sqlite_uri

EDITION = "gemapi"
APPLICATION_ID = 1195724097
VERSION = 924
MEASURES = ("nombre_points", "longueur_m", "surface_m2", "type_geometrie",
            "type_geometrie_postgis")


# La colonne des prestations existe aussi dans une base de patrimoine vide.
STORAGE_SRID_SQL = "(SELECT srid FROM geometry_columns WHERE f_table_name='prestations' AND f_geometry_column='geom')"


def installed_srid(connection):
    rows = connection.executeSql(
        "SELECT DISTINCT g.srid, lower(s.auth_name), s.auth_srid FROM geometry_columns g "
        "LEFT JOIN spatial_ref_sys s ON s.srid=g.srid")
    if len(rows) != 1:
        raise ValueError("Le catalogue GEMAPI doit déclarer un unique SCR de stockage.")
    srid, authority, code = rows[0]
    if authority != "epsg" or code != srid:
        raise ValueError("Le référentiel spatial doit identifier le SCR de stockage par son code EPSG.")
    return qualified_business_crs(srid).srid


class GemapiConnection(sqlite3.Connection):
    """Le contexte de l’auteur appartient à l’opération sur ce fichier."""

    def executeSql(self, sql, parameters=()):
        return self.execute(sql, parameters).fetchall()



def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class SpatialiteLoadError(sqlite3.OperationalError):
    """Extension loading failed after SQLite opened the database."""


def load_spatialite(db):
    try:
        db.enable_load_extension(True)
        try:
            db.load_extension("mod_spatialite")
        finally:
            db.enable_load_extension(False)
    except sqlite3.Error as error:
        raise SpatialiteLoadError("Chargement SpatiaLite impossible.") from error


def connect(path, actor=None, *, create=False, readonly=False, clock=utc_now, timeout=5.0):
    path = Path(path).resolve()
    mode = "rwc" if create else ("ro" if readonly else "rw")
    uri = sqlite_uri(path, mode)
    db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=timeout, factory=GemapiConnection)
    try:
        load_spatialite(db)
        for pragma, value in (("foreign_keys", 1), ("recursive_triggers", 1), ("ignore_check_constraints", 0)):
            db.execute(f"PRAGMA {pragma}={value}")
            if db.execute(f"PRAGMA {pragma}").fetchone() != (value,):
                raise RuntimeError(f"Configuration SQLite incorrecte : {pragma}")
        db.actor = actor
        db.path = path
        db.readonly = readonly
        db.create_function("casefold", 1, lambda value: value.casefold() if value is not None else None,
                           deterministic=True)
        db.clock = clock
        if create:
            if db.execute("SELECT count(*) FROM sqlite_schema").fetchone()[0]:
                raise ValueError("Installation neuve requise")
        elif (db.execute("PRAGMA application_id").fetchone()[0],
              db.execute("PRAGMA user_version").fetchone()[0]) != (APPLICATION_ID, VERSION):
            raise ValueError(f"Base GEMAPI de version SQLite {VERSION} attendue · édition incompatible")
        if not create:
            installed_srid(db)
            protect(db)
        return db
    except BaseException:
        db.close()
        raise


def technician_name(db, technician_id, *, active=False):
    row = db.execute(
        "SELECT trim(coalesce(prenom || ' ', '') || nom) FROM techniciens "
        "WHERE id=? AND (NOT ? OR actif=1)", (technician_id, active)
    ).fetchone()
    return row[0] if row else None


def require_actor(db, actor):
    row = db.execute("SELECT id FROM techniciens WHERE id=? AND actif=1", (actor,)).fetchone()
    if row is None:
        raise ValueError("Sélectionnez un technicien actif pour écrire dans cette base.")
    return row[0]


def begin_context(db, *, verified_dike=None, reclassification=None):
    require_actor(db, db.actor)
    db.execute("INSERT INTO _ecriture(id,auteur,instant,digue_revalidee,reclassement) VALUES(1,?,?,?,?)",
               (db.actor, db.clock(), verified_dike, reclassification))


@contextmanager
def transaction(db, *, installation=False, bootstrap=False, verified_dike=None, reclassification=None):
    """Réserver l'écriture avant lecture des révisions, annuler aussi un commit refusé."""
    db.execute("BEGIN IMMEDIATE")
    try:
        if bootstrap:
            db.execute("INSERT INTO _ecriture(id,auteur,instant) VALUES(1,NULL,?)", (db.clock(),))
        elif not installation:
            begin_context(db, verified_dike=verified_dike, reclassification=reclassification)
        yield db
        db.execute("DELETE FROM _ecriture")
        db.commit()
    except BaseException:
        db.rollback()
        raise


def create_technician(db, nom, prenom=None):
    nom, prenom = nom.strip(), (prenom or "").strip() or None
    if not nom:
        raise ValueError("Le nom du technicien est obligatoire.")
    uid = str(uuid4())
    with transaction(db, bootstrap=not db.execute("SELECT 1 FROM techniciens LIMIT 1").fetchone()):
        db.execute("INSERT INTO techniciens(id,nom,prenom) VALUES (?,?,?)", (uid, nom, prenom))
    return uid


def protect(db):
    """Empêcher un appelant de désactiver les garanties de la connexion publiée."""
    protected = {"cree_le", "cree_par", "date_modification", "modifie_par", "version", *MEASURES}
    ddl = {getattr(sqlite3, "SQLITE_"+op) for op in (
        "DROP_TRIGGER", "DROP_TABLE", "DROP_VIEW", "DROP_INDEX", "ALTER_TABLE", "CREATE_TRIGGER",
        "CREATE_TEMP_TRIGGER", "ATTACH", "DETACH")}
    def authorize(action, name, field, database, source):
        if action in ddl or (action == sqlite3.SQLITE_PRAGMA and field is not None and
            name.lower() in {"foreign_keys","recursive_triggers","ignore_check_constraints",
                             "defer_foreign_keys","writable_schema","schema_version","user_version","application_id"}):
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_UPDATE and field in protected and source is None:
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_UPDATE and name == "_ecriture" and source is None:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    db.set_authorizer(authorize)
