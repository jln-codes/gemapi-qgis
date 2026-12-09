"""Comparer la reconstruction 904 aux références Montagny 901 à 903, en lecture seule."""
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
        for name, path, versions in (("avant", reference, (901, 902, 903)), ("apres", target, (904,))):
            db.execute(f"ATTACH ? AS {name}", (path.resolve().as_uri() + "?mode=ro",))
            assert db.execute(f"PRAGMA {name}.user_version").fetchone()[0] in versions
        version = db.execute("PRAGMA avant.user_version").fetchone()[0]
        additions = {('contour_administratif', 'nom'), ('bassin_hydrographique', 'nom')}
        for table, field in additions:
            old = {row[1] for row in db.execute(f"PRAGMA avant.table_xinfo({table})")}
            new = {row[1]: row for row in db.execute(f"PRAGMA apres.table_xinfo({table})")}
            assert field in new
            if version == 901:
                assert field not in old
            column = new[field]
            assert column[2] == 'TEXT' and column[3] == 0 and column[4] is None
            assert db.execute(f"SELECT COUNT(*) FROM apres.{table} WHERE {field} IS NOT NULL").fetchone() == (0,)
        for table in tables:
            fields = [row[1] for row in db.execute(f"PRAGMA avant.table_xinfo({table})")]
            if table == "ah_stockage" and version < 903:
                fields = [field for field in fields if field not in ("categorie", "surface_ha")]
            old_fields = ["COALESCE(urgence_id, 'RefUrgence:99')" if table == "observations"
                          and field == "urgence_id" else f'"{field}"' for field in fields]
            cols = ",".join(f'"{field}"' for field in fields)
            old = f"SELECT {','.join(old_fields)} FROM avant.{table}"
            new = f"SELECT {cols} FROM apres.{table}"
            for a, b in ((old, new), (new, old)):
                assert db.execute(f"{a} EXCEPT {b} LIMIT 1").fetchone() is None, table
        if version < 903:
            assert not db.execute("""SELECT ah_id FROM avant.ah_stockage GROUP BY ah_id
                                     HAVING count(DISTINCT categorie)>1""").fetchall()
            assert not db.execute("""SELECT a.id FROM apres.ah a WHERE a.categorie IS NOT
                                     (SELECT max(s.categorie) FROM avant.ah_stockage s WHERE s.ah_id=a.id)""").fetchall()
        assert not db.execute("""SELECT id FROM apres.ah_stockage
                                 WHERE surface_ha IS NOT ST_Area(geom)/10000.0""").fetchall()
        assert len(tables) == 48
    print("48 tables comparées avec le témoin, catégories transférées, surfaces calculées et urgences réconciliées.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    compare(args.reference, args.target)
