"""Comparer le patrimoine Montagny à une base témoin de development avant réaffectation."""
import argparse
import csv
from contextlib import closing
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]


def records(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def database(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.enable_load_extension(True)
    db.load_extension("mod_spatialite")
    db.enable_load_extension(False)
    return db


def compare(before_path, after_path):
    supports = {r["ancien_uuid"]: r["uuid"] for r in records("demo/data/supports_montagny.csv")}
    with closing(database(before_path)) as before, closing(database(after_path)) as after:
        for record in records("docs/historique/montagny/identites_relations.csv"):
            table = record["table"]
            columns = record["colonnes_comparees"].split(",")
            query = f"SELECT {','.join(columns)} FROM {table} ORDER BY id"
            expected = before.execute(query).fetchall()
            assert len(expected) == int(record["nombre"]), table
            for old, new in zip(expected, after.execute(query), strict=True):
                for key, a, b in zip(columns, old, new, strict=True):
                    if key in ("cours_eau_id", "riviere_id") and a is not None:
                        a = supports[a]
                    assert a == b, (table, new[columns.index("id")], key)
        # Contrôler aussi les géométries absentes. Une géométrie héritée est affichée par la vue.
        for table, field in after.execute("SELECT f_table_name, f_geometry_column FROM geometry_columns "
                                          "WHERE f_table_name NOT IN ('cours_eau','_qgis_types') "
                                          "AND f_geometry_column <> 'geometry_reperage'"):
            sql = f'SELECT id FROM "{table}" WHERE "{field}" IS NULL ORDER BY id'
            assert before.execute(sql).fetchall() == after.execute(sql).fetchall(), (table, field)
        # Les distances sont propres à ce dessin de référence et peuvent évoluer lors des retouches.
        geom = dict(after.execute("SELECT f_table_name,f_geometry_column FROM geometry_columns "
                                  "WHERE f_geometry_column <> 'geometry_reperage'"))
        for row in records("docs/historique/montagny/hydro-03/parents.csv"):
            parent = row["parent"]
            table = row["table"]
            parent_table, parent_key, parent_geom = (("digues_carte", "digue_id", "geom") if parent == "digues"
                                                     else (parent, "id", geom[parent]))
            child_geom = geom[table]
            gap, outside = after.execute(
                f"SELECT ST_Distance(c.{child_geom},p.{parent_geom}),"
                f"ST_Area(ST_Difference(c.{child_geom},p.{parent_geom})) FROM {table} c "
                f"JOIN {parent_table} p ON p.{parent_key}=? WHERE c.id=?",
                (row["parent_uuid"], row["uuid"])).fetchone()
            assert abs(gap-float(row["distance_apres_m"])) < .001, row["uuid"]
            if row["aire_hors_parent_m2"]:
                assert abs((outside or 0)-float(row["aire_hors_parent_m2"])) < .001, row["uuid"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("temoin", type=Path)
    cli.add_argument("livraison", type=Path)
    args = cli.parse_args()
    compare(args.temoin, args.livraison)
    print("Identités, attributs, rattachements, médias, géométries absentes et distances vérifiés.")
