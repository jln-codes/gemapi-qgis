"""Contrat de connexion GEMAPI. Le fichier reste utilisable en SQL natif."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

APPLICATION_ID = 1195724108
VERSION = 1
MEASURES = ("nombre_points", "longueur_m", "surface_m2", "type_geometrie",
            "type_geometrie_postgis", "possede_geometrie", "origine_mesures")


PATRIMOINE = {"ah", "ah_ouvrage", "ah_stockage", "ah_sections", "cours_eau", "digues",
              "digues_reperes", "sites_terrestres", "sites_zones"}
REFERENTIELS = {"techniciens", "prestataires", "communes", "prestations_categorie",
               "types_prestations", "statuts_prestations"}
TABLES_METIER = PATRIMOINE | REFERENTIELS | {"prestations"}
PROFILES = {"consultation", "prestations", "patrimoine"}


def may_write(profile, table):
    return ((profile in ("prestations", "patrimoine") and table == "prestations") or
            (profile == "patrimoine" and table in PATRIMOINE))


class GemapiConnection(sqlite3.Connection):
    """Le contexte de l’auteur appartient à l’opération sur ce fichier."""

    def executeSql(self, sql, parameters=()):
        return self.execute(sql, parameters).fetchall()



def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def connect(path, actor, *, create=False, readonly=False, clock=utc_now, timeout=5.0, profile="consultation"):
    if not isinstance(actor, str) or not actor.strip():
        raise ValueError("Auteur local explicite requis")
    if profile not in PROFILES:
        raise ValueError("Profil legacy inconnu")
    readonly = readonly or (not create and profile == "consultation")
    path = Path(path).resolve()
    mode = "rwc" if create else ("ro" if readonly else "rw")
    uri = path.as_uri() + f"?mode={mode}"
    db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=timeout, factory=GemapiConnection)
    try:
        db.enable_load_extension(True)
        try:
            db.load_extension("mod_spatialite")
        finally:
            db.enable_load_extension(False)
        for pragma, value in (("foreign_keys", 1), ("recursive_triggers", 1), ("ignore_check_constraints", 0)):
            db.execute(f"PRAGMA {pragma}={value}")
            if db.execute(f"PRAGMA {pragma}").fetchone() != (value,):
                raise RuntimeError(f"Configuration SQLite incorrecte : {pragma}")
        db.actor = actor.strip()
        db.path = path
        db.readonly = readonly
        db.profile = "consultation" if readonly else profile
        db.create_function("casefold", 1, lambda value: value.casefold() if value is not None else None,
                           deterministic=True)
        db.clock = clock
        if create:
            if db.execute("SELECT count(*) FROM sqlite_schema").fetchone()[0]:
                raise ValueError("Installation neuve requise")
        elif (db.execute("PRAGMA application_id").fetchone()[0],
              db.execute("PRAGMA user_version").fetchone()[0]) != (APPLICATION_ID, VERSION):
            raise ValueError("Ce fichier ne porte pas la version GEMAPI legacy (schéma 1) attendue")
        if not create:
            protect(db)
        return db
    except BaseException:
        db.close()
        raise


def begin_context(db):
    db.execute("INSERT INTO _ecriture_legacy(id,auteur,instant) VALUES(1,?,?)", (db.actor, db.clock()))


@contextmanager
def transaction(db, *, installation=False):
    """Réserver l'écriture avant lecture des révisions, annuler aussi un commit refusé."""
    db.execute("BEGIN IMMEDIATE")
    try:
        if not installation:
            begin_context(db)
        yield db
        db.execute("DELETE FROM _ecriture_legacy")
        db.commit()
    except BaseException:
        db.rollback()
        raise


def protect(db):
    """Empêcher un appelant de désactiver les garanties de la connexion publiée."""
    protected = {"date_modification", "modifie_par", "version", *MEASURES}
    ddl = {getattr(sqlite3, "SQLITE_"+op) for op in (
        "DROP_TRIGGER", "DROP_TABLE", "DROP_VIEW", "DROP_INDEX", "ALTER_TABLE", "CREATE_TRIGGER",
        "CREATE_TEMP_TRIGGER", "ATTACH", "DETACH")}
    def authorize(action, name, field, database, source):
        if (database == "main" and source is None and
            action in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE) and
            name in TABLES_METIER and not may_write(db.profile, name)):
            return sqlite3.SQLITE_DENY
        if action in ddl or (action == sqlite3.SQLITE_PRAGMA and field is not None and
            name.lower() in {"foreign_keys","recursive_triggers","ignore_check_constraints",
                             "defer_foreign_keys","writable_schema","schema_version","user_version","application_id"}):
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_UPDATE and field in protected and source is None:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    db.set_authorizer(authorize)
