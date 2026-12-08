"""Comparer la reconstruction 902 à la référence Montagny 901, en lecture seule."""
import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3


def compare(reference, target):
    root = Path(__file__).resolve().parents[2]
    tables = re.findall(r"^CREATE TABLE (\w+) ", (root / "model/schema.sql").read_text(), re.M)
    with closing(sqlite3.connect(":memory:", uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension("mod_spatialite")
        db.enable_load_extension(False)
        for name, path, version in (("avant", reference, 901), ("apres", target, 902)):
            db.execute(f"ATTACH ? AS {name}", (path.resolve().as_uri() + "?mode=ro",))
            assert db.execute(f"PRAGMA {name}.user_version").fetchone() == (version,)
        additions = {('contour_administratif', 'nom'), ('bassin_hydrographique', 'nom')}
        for table, field in additions:
            old = {row[1] for row in db.execute(f"PRAGMA avant.table_xinfo({table})")}
            new = {row[1]: row for row in db.execute(f"PRAGMA apres.table_xinfo({table})")}
            assert field not in old and field in new
            column = new[field]
            assert column[2] == 'TEXT' and column[3] == 0 and column[4] is None
            assert db.execute(f"SELECT COUNT(*) FROM apres.{table} WHERE {field} IS NOT NULL").fetchone() == (0,)
        for table in tables:
            cols = ",".join('"' + row[1] + '"' for row in db.execute(f"PRAGMA avant.table_xinfo({table})"))
            old = f"SELECT {cols} FROM avant.{table}"
            new = f"SELECT {cols} FROM apres.{table}"
            for a, b in ((old, new), (new, old)):
                assert db.execute(f"{a} EXCEPT {b} LIMIT 1").fetchone() is None, table
        assert len(tables) == 48
    print("48 tables comparées sur les colonnes communes ; contour_administratif.nom et bassin_hydrographique.nom supplémentaires, facultatifs et NULL dans Montagny.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    compare(args.reference, args.target)
