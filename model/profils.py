"""Différentiel SQL du profil SEAH-Suivi, avant installation SpatiaLite."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sqlite3

from plugin.gemapi_qgis.crs import qualified_business_crs
from plugin.gemapi_qgis.database_builder import SCHEMA, schema_sql, statements
from plugin.gemapi_qgis.spatialite import APPLICATION_ID, VERSION
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri

GEMAPI = "gemapi"
SEAH = "seah-suivi"
TITLES = {GEMAPI: "GEMAPI", SEAH: "SEAH-Suivi"}
APPLICATIONS = {GEMAPI: APPLICATION_ID, SEAH: int.from_bytes(b"SEAH", "big")}
CATALOGUES = Path(__file__).with_name("catalogues_926.csv")

CHILDREN = ("cheminements", "vegetation", "ouvrages_particuliers", "reseaux_equipements",
            "desordres", "observations", "prestations")
EXCLUDED = {"milieux_naturels", "bassin_hydrographique"}
REMOVED = {
    *EXCLUDED, "verifier_sources_milieux_naturels", "prestations__milieux_naturels", "qgis_prestations__milieux_naturels",
    "designation_milieux_naturels_INSERT", "designation_milieux_naturels_UPDATE",
    *(f"{table}_milieu_naturel_id_idx" for table in CHILDREN),
    *(pattern.format(table) for table in EXCLUDED for pattern in (
        "garde_{}_INSERT", "garde_{}_UPDATE", "garde_{}_DELETE", "creation_{}",
        "auteur_creation_immuable_{}", "attribution_{}", "auteur_{}_INSERT", "auteur_{}_UPDATE")),
    "revision_bassin_hydrographique",
}
SPATIAL = {("RecoverGeometryColumn", table) for table in EXCLUDED} | {
    ("CreateSpatialIndex", "milieux_naturels")}

# Les fragments sont propres à une instruction nommée. Chaque retrait doit
# correspondre exactement une fois, même dans les listes UPDATE OF (SQLite
# accepte silencieusement les colonnes inconnues dans ces listes).
MILIEU_COLUMN = r"^    milieu_naturel_id TEXT REFERENCES milieux_naturels\(id\) ON DELETE RESTRICT[^\n]*,\n"
MILIEU_TERM = r" \+ \(milieu_naturel_id IS NOT NULL\)"
CHANGES = {
    **{table: (MILIEU_COLUMN, MILIEU_TERM) for table in CHILDREN if table != "prestations"},
    "prestations": (MILIEU_COLUMN, MILIEU_TERM, " OR milieu_naturel_id IS NOT NULL"),
    **{f"auteur_{table}_UPDATE": (",milieu_naturel_id",) for table in CHILDREN},
    "prestations_fiches": (r" p\.milieu_naturel_id,",),
    **{f"qgis_prestations_carte_{dim}": (r"^       p\.milieu_naturel_id,\n",)
       for dim in ("points", "lignes", "polygones")},
    "v_liens_patrimoine": tuple(
        f"^UNION ALL\nSELECT 'milieux_naturels', milieu_naturel_id, '{table}', id "
        f"FROM {table} WHERE milieu_naturel_id IS NOT NULL\n" for table in CHILDREN),
    "_sources_designations": (r"^UNION ALL\nSELECT 'milieux_naturels',id,NULL,designation FROM milieux_naturels\n",),
    "v_perimetres_numerotation": (
        " ou un milieu naturel", "^    UNION ALL SELECT 'milieux_naturels', id, 'milieux_naturels', id FROM milieux_naturels\n"),
    "v_objets_patrimoine": (r"^    UNION ALL\n    SELECT 'milieux_naturels', id, [^\n]+ FROM milieux_naturels o\n",),
    "_emprises_rattachement": (
        r"^UNION ALL\nSELECT p\.id AS prestation_id, o\.geom AS geom\n"
        r"FROM prestations p JOIN milieux_naturels o ON o\.id=p\.milieu_naturel_id\n",),
    "garde_prestations_objets_INSERT": (",'milieux_naturels'",),
    "patrimoine_principal_associe": (r"^      OR NEW\.milieu_naturel_id IS NOT OLD\.milieu_naturel_id\n",),
    **{name: (r"^        WHEN p\.milieu_naturel_id IS NOT NULL THEN .*\n",)
       for name in ("v_desordres_geometrie", "v_observations_geometrie")},
    "prestations_carte": (r"^    p\.milieu_naturel_id,\n",),
}


def specialise(commands):
    expected = REMOVED | set(CHANGES) | SPATIAL | {"application_id"}
    output = []
    for sql in commands:
        ddl = re.search(r"^CREATE (?:UNIQUE )?(?:TABLE|INDEX|VIEW|TRIGGER) (\w+)", sql, re.M)
        spatial = re.search(r"^SELECT (RecoverGeometryColumn|CreateSpatialIndex)\('(\w+)'", sql, re.M)
        addition = re.search(r"^ALTER TABLE (\w+) ADD COLUMN valid ", sql, re.M)
        if addition and addition[1] in EXCLUDED:
            continue
        if ddl and ddl[1] in REMOVED:
            expected.remove(ddl[1])
            continue
        if spatial and spatial.groups() in SPATIAL:
            expected.remove(spatial.groups())
            continue
        if ddl and ddl[1] in CHANGES:
            expected.remove(ddl[1])
            for fragment in CHANGES[ddl[1]]:
                sql, count = re.subn(fragment, "", sql, flags=re.M)
                if count != 1:
                    raise ValueError(f"{ddl[1]} · {count} occurrences de {fragment!r}, une attendue")
        if sql.strip() == f"PRAGMA application_id={APPLICATION_ID};":
            expected.remove("application_id")
            sql = f"\nPRAGMA application_id={APPLICATIONS[SEAH]};\n"
        output.append(sql)
    if expected:
        raise ValueError(f"Différentiel SEAH incomplet, instructions manquantes {expected}")
    result = "".join(output)
    if re.search(r"milieu_naturel|milieux_naturels|bassin_hydrographique", result, re.I):
        raise ValueError("Référence résiduelle à une famille exclue")
    return result


def profile_sql(profile, srid):
    if profile == GEMAPI:
        return schema_sql(srid)
    if profile == SEAH:
        return specialise(statements(SCHEMA, srid))
    raise ValueError(f"Profil inconnu {profile!r}")


def fingerprint(db):
    rows = db.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema "
                      "WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name")
    payload = "".join("\t".join(v or "" for v in row) + "\n" for row in rows)
    return sha256(payload.encode()).hexdigest()


def identify(db, *, version=VERSION):
    """Contrôler un catalogue installé, y compris si son en-tête a été altéré."""
    app_id, = db.execute("PRAGMA application_id").fetchone()
    installed, = db.execute("PRAGMA user_version").fetchone()
    profile = next((p for p, code in APPLICATIONS.items() if app_id == code), None)
    if profile is None or installed != version:
        raise ValueError("Profil ou version SQLite inconnu")
    refs = db.execute("SELECT DISTINCT g.srid, lower(s.auth_name), s.auth_srid FROM geometry_columns g "
                      "LEFT JOIN spatial_ref_sys s ON s.srid=g.srid").fetchall()
    if len(refs) != 1:
        raise ValueError("Un seul SCR de stockage attendu")
    code, authority, declared = refs[0]
    if authority != "epsg" or code != declared:
        raise ValueError("SCR de stockage incohérent")
    srid = qualified_business_crs(code).srid
    catalogue = CATALOGUES if version == VERSION else CATALOGUES.with_name(f"catalogues_{version}.csv")
    with catalogue.open(encoding="ascii", newline="") as stream:
        hashes = [r["sha256"] for r in csv.DictReader(stream)
                  if r["profil"] == profile and int(r["srid"]) == srid]
    if hashes != [fingerprint(db)]:
        raise ValueError(f"Catalogue incompatible avec {profile} EPSG:{srid}")
    return profile, srid


def read_catalogue(path):
    """Ouvrir en lecture seule un des deux catalogues pour la documentation."""
    db = sqlite3.connect(sqlite_uri(Path(path).resolve()), uri=True)
    try:
        identify(db)
        db.enable_load_extension(True)
        try:
            db.load_extension("mod_spatialite")
        finally:
            db.enable_load_extension(False)
        return db
    except BaseException:
        db.close()
        raise
