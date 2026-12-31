"""Installation SpatiaLite commune à la CLI et à l’extension."""
from contextlib import closing
import os
import re
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from .crs import EPSG_2154, qualified_business_crs
from .project_resources import resource_path
from .spatialite import connect, transaction

SCHEMA = resource_path("schema.sql")
FIXTURE_TIME = "2026-01-01T00:00:00.000000+00:00"


def schema_sql(srid):
    code = qualified_business_crs(srid).srid
    return SCHEMA.read_text(encoding="utf-8").replace("/*storage_srid*/2154", str(code))


def statements(path, srid=EPSG_2154.srid, *, template=False):
    sql = path.read_text(encoding="utf-8")
    if not template:
        sql = sql.replace("/*storage_srid*/2154", str(qualified_business_crs(srid).srid))
    yield from split_statements(sql)


def split_statements(sql):
    pending = []
    for line in sql.splitlines(keepends=True):
        pending.append(line)
        if line.rstrip().endswith(";") and sqlite3.complete_statement("".join(pending)):
            yield "".join(pending)
            pending.clear()
    if "".join(pending).strip():
        if not all(line.lstrip().startswith("--") or not line.strip() for line in pending):
            raise ValueError("Instruction SQL incomplète.")


def install_schema(db, srid, fixtures=(), *, restore=None, schema=SCHEMA):
    # Restauration des seules fixtures de démonstration dans une installation neuve.
    # Les CHECK, FK et typmods sont déjà installés. Les captures historiques sont
    # restaurées avant les gardes de saisie qui exigent un parent contemporain.
    pending = tuple(fixtures)
    for statement in statements(schema, srid):
        if (pending or restore is not None) and re.search(r"CREATE TRIGGER", statement):
            for fixture in pending:
                for command in statements(fixture):
                    db.execute(command)
            pending = ()
            if restore is not None:
                restore(db)
                restore = None
            if db.execute('SELECT 1 FROM observations o JOIN desordres d ON o.desordre_id=d.id '
                          'WHERE o.date_observation<d.date_debut LIMIT 1').fetchone():
                raise ValueError('Observation antérieure au début du désordre dans la démonstration.')
        result = db.execute(statement)
        # SQLite peut annoncer le résultat du contrôle interne d'un ALTER TABLE
        # ajoutant un CHECK sans produire de ligne à lire.
        if result.description and not statement.lstrip().startswith('ALTER TABLE') and result.fetchone() != (1,):
            raise RuntimeError(f"Échec d’initialisation spatiale : {statement[:150]}")


def build_database(destination, *, srid=EPSG_2154.srid, fixtures=()):
    srid = qualified_business_crs(srid).srid
    if fixtures and srid != EPSG_2154.srid:
        raise ValueError("Les données de Montagny sont préparées en EPSG:2154.")
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / "gemapi.sqlite"
        with closing(connect(path, create=True, clock=lambda: FIXTURE_TIME)) as db:
            install_schema(db, srid, fixtures)
            with transaction(db, installation=True):
                db.execute("UPDATE spatialite_history SET timestamp='2026-01-01T00:00:00.000Z'")
                for field in ("last_insert", "last_update", "last_delete"):
                    db.execute(f"UPDATE geometry_columns_time SET {field}='2026-01-01T00:00:00.000Z' "
                               f"WHERE {field} NOT LIKE '0000-%'")
            if fixtures:
                mismatch = db.execute("""
                    SELECT p.id FROM prestations p JOIN _mesures m USING(id)
                    WHERE (p.nombre_points,p.longueur_m,p.surface_m2,p.type_geometrie,p.type_geometrie_postgis)
                       IS NOT (m.nombre_points,m.longueur_m,m.surface_m2,m.type_geometrie,m.type_geometrie_postgis)
                """).fetchall()
                if mismatch:
                    raise RuntimeError("Mesures historiques incohérentes dans les fixtures")
            db.execute("VACUUM")
            if db.execute("PRAGMA foreign_key_check").fetchall() or db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("Échec du contrôle d’intégrité de la base construite")
        if os.name == "nt":
            path.rename(destination)
        else:
            os.link(path, destination)
    return destination


def export_sql(destination, *, srid=EPSG_2154.srid):
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = schema_sql(srid).encode("utf-8")
    with destination.open("xb") as dst:
        dst.write(payload)
    return destination
