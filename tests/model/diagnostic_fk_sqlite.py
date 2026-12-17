"""Observer le moteur seul, sans extension ni catalogue GEMAPI."""
from contextlib import closing
import sqlite3


def observe(kind, before=(), after=(), *, close=False):
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        if db.execute("PRAGMA foreign_keys").fetchone() != (1,):
            raise RuntimeError("FK indisponibles")
        if kind == "fermeture":
            db.execute("""CREATE TABLE enfant(
                id INTEGER PRIMARY KEY CHECK(id=1),
                cible INTEGER GENERATED ALWAYS AS (2) STORED
                    REFERENCES enfant(id) DEFERRABLE INITIALLY DEFERRED
            ) STRICT""")
        else:
            db.execute("CREATE TABLE parent(id INTEGER PRIMARY KEY)")
            clause = " DEFERRABLE INITIALLY DEFERRED" if kind == "différée" else ""
            db.execute("CREATE TABLE enfant(id INTEGER REFERENCES parent(id)" + clause + ")")

        db.execute("BEGIN IMMEDIATE")
        for value in before:
            db.execute("PRAGMA defer_foreign_keys=" + value)
        try:
            db.execute("INSERT INTO enfant(id) VALUES(1)")
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
                raise
            db.rollback()
            return "INSERT refusé", "–", len(db.execute("PRAGMA foreign_key_check").fetchall())

        for value in after:
            db.execute("PRAGMA defer_foreign_keys=" + value)
        if close:
            db.execute("DELETE FROM enfant")
        violations = db.execute("PRAGMA foreign_key_check").fetchall()
        try:
            db.commit()
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY or not db.in_transaction:
                raise
            result = "COMMIT refusé"
            db.rollback()
        else:
            result = "COMMIT accepté"
        remaining = db.execute("PRAGMA foreign_key_check").fetchall()
        return result, len(violations), len(remaining)


if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version)
    print("FK | avant INSERT | après INSERT | résultat | violations avant COMMIT | après fin")
    for kind in ("immédiate", "différée", "fermeture"):
        cases = [((), ()), (("ON",), ()), (("ON",), ("OFF",))]
        if kind != "immédiate":
            cases.extend([((), ("OFF",)), ((), ("ON", "OFF"))])
        for before, after in cases:
            print(kind, *("→".join(seq) or "–" for seq in (before, after)),
                  *observe(kind, before, after), sep=" | ")
    print("fermeture", "–", "DELETE", *observe("fermeture", close=True), sep=" | ")
