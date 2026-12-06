"""Installer l'édition complète et son jeu de démonstration depuis le SQL natif."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_app.crs import EPSG_2154, argparse_business_crs, qualified_business_crs
from plugin.gemapi_app.spatialite import connect, transaction

MODEL = Path(__file__).resolve().parent
SCHEMA = MODEL / "schema.sql"
FIXTURE_TIME = "2026-01-01T00:00:00.000000+00:00"
DEMO_FILES = (
    "03_communes.sql", "06_contour_administratif.sql", "07_bassin_hydrographique.sql",
    "11_cours_eau.sql", "14_patrimoine.sql", "15_prestations.sql", "16_suivi.sql",
)


def schema_sql(srid):
    code = qualified_business_crs(srid).srid
    return SCHEMA.read_text(encoding="utf-8").replace("/*storage_srid*/2154", str(code))


def statements(path, srid=EPSG_2154.srid):
    pending = []
    sql = schema_sql(srid) if path == SCHEMA else path.read_text(encoding="utf-8")
    for line in sql.splitlines(keepends=True):
        pending.append(line)
        if line.rstrip().endswith(";") and sqlite3.complete_statement("".join(pending)):
            yield "".join(pending)
            pending.clear()
    if "".join(pending).strip():
        raise ValueError(f"Instruction SQL incomplète dans {path}")


def build(destination, demo=False, *, srid=EPSG_2154.srid):
    srid = qualified_business_crs(srid).srid
    if demo and srid != EPSG_2154.srid:
        raise ValueError("Les données de Montagny sont préparées en EPSG:2154.")
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / "gemapi.sqlite"
        # L’auteur de la fixture qualifiée fait partie des données historiques.
        with closing(connect(path, "postgres", create=True, clock=lambda: FIXTURE_TIME)) as db:
            for statement in statements(SCHEMA, srid):
                result = db.execute(statement)
                if result.description and result.fetchone() != (1,):
                    raise RuntimeError(f"Échec d’initialisation spatiale : {statement[:150]}")
            with transaction(db):
                if demo:
                    for name in DEMO_FILES:
                        for statement in statements(MODEL.parent / "demo/sql" / name):
                            db.execute(statement)
                db.execute("UPDATE spatialite_history SET timestamp='2026-01-01T00:00:00.000Z'")
                for field in ("last_insert", "last_update", "last_delete"):
                    db.execute(f"UPDATE geometry_columns_time SET {field}='2026-01-01T00:00:00.000Z' "
                               f"WHERE {field} NOT LIKE '0000-%'")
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


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--srid", type=argparse_business_crs, default=EPSG_2154, help="SCR de stockage (défaut EPSG:2154)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--sql", action="store_true")
    args = cli.parse_args()
    print(export_sql(args.destination, srid=args.srid) if args.sql else build(args.destination, args.demo, srid=args.srid))
