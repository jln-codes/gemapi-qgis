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
        for table in tables:
            cols = ",".join('"' + row[1] + '"' for row in db.execute(f"PRAGMA avant.table_xinfo({table})"))
            old = f"SELECT {cols} FROM avant.{table}"
            new = f"SELECT {cols} FROM apres.{table}"
            for a, b in ((old, new), (new, old)):
                assert db.execute(f"{a} EXCEPT {b} LIMIT 1").fetchone() is None, table
        assert len(tables) == 48
    print("48 tables identiques sur toutes les colonnes métier, géométries et révisions du témoin.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    compare(args.reference, args.target)
