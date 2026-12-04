"""Générer le modèle v0.8.0 vide avec ses référentiels, ou la démo complète."""
import argparse
import os
from contextlib import closing
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

from plugin.gemapi_app.spatialite import APPLICATION_ID, VERSION, begin_context, connect, transaction
from plugin.gemapi_app.spatialite_operations import insert, reference
from .regles import REFS, rules

MODEL = Path(__file__).resolve().parent
ROOT = MODEL.parents[1]
SCHEMA = MODEL / "schema.sql"
FIXTURE_TIME = "2026-01-01T00:00:00.000000+00:00"


def statements(text):
    pending = ""
    for line in text.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            yield pending.strip()
            pending = ""
    if pending.strip():
        raise ValueError("Instruction SQL incomplète")


def load_demo(db):
    # Les sept exports du clone sont la seule source des objets fictifs.
    files = ("03_communes", "06_contour_administratif", "07_bassin_hydrographique", "11_cours_eau",
             "14_patrimoine", "15_prestations", "16_suivi")
    geometry = set(db.execute("SELECT f_table_name,f_geometry_column FROM geometry_columns"))
    stamped = {table for (table,) in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")
               if any(r[1]=="cree_le" for r in db.execute(f'PRAGMA table_xinfo("{table}")'))}
    for name in files:
        text = (ROOT / "demo/sql" / (name+".sql")).read_text(encoding="utf-8")
        for statement in statements(text):
            start = re.match(r"INSERT INTO gemapi\.(\w+)\s*\(([^)]+)\) VALUES\s*\((.*)\);$",
                             statement, re.S)
            if not start:
                if (statement.endswith("BEGIN;") or statement == "COMMIT;" or
                        statement.startswith("SELECT pg_catalog.set_config(")):
                    continue
                raise ValueError(f"{name} : instruction de fixture inconnue")
            table, columns, literals = start.groups()
            literals = re.sub(r"decode\('([0-9a-fA-F]+)','hex'\)", r"X'\1'", literals)
            literals = literals.replace("ST_Multi(", "CastToMulti(").replace("'::date","'")
            row = dict(zip((c.strip() for c in columns.split(",")), db.execute("SELECT "+literals).fetchone(), strict=True))
            for col, value in row.items():
                if (table,col) in geometry and isinstance(value,str):
                    raw = bytes.fromhex(value)
                    endian = "little" if raw[0]==1 else "big"
                    geomtype = int.from_bytes(raw[1:5],endian)
                    # Le décodeur EWKB SpatiaLite aplatit les Multi* à une seule partie.
                    # L'enveloppe WKB OGC conserve le type et toutes les coordonnées.
                    if not geomtype & 0x20000000 or int.from_bytes(raw[5:9],endian)!=2154:
                        raise ValueError(f"{table}.{col} : EWKB en Lambert-93 requis")
                    wkb = raw[:1] + (geomtype ^ 0x20000000).to_bytes(4,endian) + raw[9:]
                    blob = db.execute("SELECT GeomFromWKB(?,2154)",(wkb,)).fetchone()[0]
                    if blob is None:
                        raise ValueError(f"{table}.{col} : EWKB invalide")
                    row[col] = blob
            if table in stamped:
                row.setdefault("cree_le", FIXTURE_TIME)
            if table in REFS:
                row = reference(db,table,row)
            insert(db,table,row)


def referentiels():
    pg = (MODEL.parent/"schema.sql").read_text(encoding="utf-8")
    seeds = pg[pg.index("INSERT INTO gemapi.prestations_categorie"):pg.index("CREATE TABLE gemapi.techniciens")]
    return [query.replace("INSERT INTO gemapi.", "INSERT INTO ") for query in statements(seeds)]


def build(destination, demo=False, *, trigger_sql=None):
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp)/"gemapi.sqlite"
        with closing(connect(path,"postgres",create=True,clock=lambda:FIXTURE_TIME)) as db:
            if db.execute("SELECT InitSpatialMetadata(1,'NONE')").fetchone() != (1,):
                raise RuntimeError("Initialisation SpatiaLite impossible")
            with transaction(db, installation=True):
                if db.execute("SELECT InsertEpsgSrid(2154)").fetchone() != (1,):
                    raise RuntimeError("EPSG:2154 indisponible")
                sql = SCHEMA.read_text(encoding="utf-8")
                for statement in statements(sql):
                    result = db.execute(statement)
                    if result.description and result.fetchone() != (1,):
                        raise RuntimeError(statement)
                begin_context(db)
                tables = re.findall(r"^CREATE TABLE ([a-z]\w*) ", sql, re.M)
                if len(tables) != 48:
                    raise RuntimeError("Catalogue incomplet")
                # Le donneur charge les référentiels avant l'installation des stamps.
                for query in referentiels():
                    db.execute(query)
                previous = db.execute("SELECT max(rowid) FROM sqlite_schema").fetchone()[0]
                rules(db,tables)
                if trigger_sql is not None:
                    trigger_sql.extend(row[0] + ";" for row in db.execute(
                        "SELECT sql FROM sqlite_schema WHERE rowid>? AND type='trigger' ORDER BY rowid",
                        (previous,)))
                db.execute(f"PRAGMA application_id={APPLICATION_ID}")
                db.execute(f"PRAGMA user_version={VERSION}")
                if demo:
                    load_demo(db)
                if db.execute("""SELECT 1 FROM pragma_foreign_key_check WHERE "table"<>'_ecriture'""").fetchone():
                    raise RuntimeError("Clé étrangère non satisfaite")
                # Les horloges internes de SpatiaLite décrivent la construction du fichier.
                # Conserver les sentinelles qui signalent une opération jamais effectuée.
                db.execute("UPDATE spatialite_history SET timestamp='2026-01-01T00:00:00.000Z'")
                for field in ("last_insert","last_update","last_delete"):
                    db.execute(f"UPDATE geometry_columns_time SET {field}='2026-01-01T00:00:00.000Z' "
                               f"WHERE {field} NOT LIKE '0000-%'")
            db.execute("VACUUM")
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("Contrôle SQLite en échec")
        # Publication sans écraser un fichier créé par un autre processus.
        if os.name == "nt":
            path.rename(destination)  # Sous Windows, rename refuse une destination existante.
        else:
            os.link(path,destination)
    return destination


def export_sql(destination):
    """Installer les mêmes tables, référentiels et règles avec un client SQL natif."""
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        triggers = []
        build(Path(temp)/"catalogue.sqlite", trigger_sql=triggers)
    script = ["PRAGMA foreign_keys=ON;", "PRAGMA recursive_triggers=ON;",
              "PRAGMA ignore_check_constraints=OFF;", "SELECT InitSpatialMetadata(1,'NONE');",
              "BEGIN IMMEDIATE;", "SELECT InsertEpsgSrid(2154);", SCHEMA.read_text(encoding="utf-8"),
              *referentiels(), *triggers, f"PRAGMA application_id={APPLICATION_ID};",
              f"PRAGMA user_version={VERSION};", "COMMIT;"]
    with destination.open("x", encoding="utf-8") as output:
        output.write("\n".join(script) + "\n")
    return destination


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination",type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--demo",action="store_true")
    mode.add_argument("--sql",action="store_true",help="exporter le SQL complet d’installation à vide")
    args = cli.parse_args()
    print(export_sql(args.destination) if args.sql else build(args.destination,args.demo))
