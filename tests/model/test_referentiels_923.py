"""Contrôler le contrat publié sur une installation neuve, sans ancien moteur."""
from contextlib import closing
import csv
from hashlib import sha256
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.spatialite import EDITION, transaction
from tests.model.test_prestations_objets_912 import Fixture, uid

MODEL = Path(__file__).resolve().parents[2] / "model"
COUNTS = {
    "rives": 4, "cotes": 4, "positions": 11, "urgences": 4, "statuts_prestations": 4,
    "suites_apporter": 7, "fonctions_structure": 12, "materiaux_structure": 24,
    "types_partie_physique": 7, "types_structure": 11, "types_cheminement": 8,
    "types_ouvrage_hydraulique": 22, "types_ouvrage_particulier": 12,
    "natures_reseau": 12, "services_reseau": 14, "implantations_reseau": 4,
    "types_equipement_mesure": 9, "familles_vegetation": 7, "prestations_categorie": 7,
    "types_prestations": 63, "categories_desordre": 10, "types_desordre": 69,
}


def records(filename):
    with (MODEL / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class Referentiels(unittest.TestCase):
    def setUp(self):
        self.f = Fixture(Path(self.enterContext(TemporaryDirectory())) / "base.sqlite")
        self.db = self.enterContext(closing(self.f.db))

    def test_catalogue_installe(self):
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (926,))
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
        self.assertFalse(self.db.execute("PRAGMA foreign_key_check").fetchall())
        rows = self.db.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema "
                               "WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name")
        payload = "".join("\t".join("" if v is None else str(v) for v in r) + "\n" for r in rows)
        self.assertEqual(sha256(payload.encode()).hexdigest(),
                         next(r["sha256"] for r in records("catalogues_926.csv")
                              if r["profil"] == EDITION and r["srid"] == "2154"))
        snapshot = records("referentiels_926.csv")
        self.assertEqual(len(snapshot), sum(COUNTS.values()))
        for table, count in COUNTS.items():
            with self.subTest(table=table):
                cur = self.db.execute(f"SELECT * FROM {table} ORDER BY id")
                fields = [col[0] for col in cur.description]
                rows = [dict(zip(fields, r)) for r in cur]
                self.assertEqual(len(rows), count)
                self.assertEqual(len({r['id'] for r in rows}), count)
                codes = [r["code"] for r in rows if r.get("code") is not None]
                self.assertEqual(len(set(codes)), len(codes))
                expected = [r for r in snapshot if r["table"] == table]
                actual = [dict(table=table, **{k: str(r.get(k, "")) if r.get(k) is not None else ""
                               for k in ("id", "code", "libelle", "categorie_id", "ordre", "actif")})
                          for r in rows]
                self.assertEqual(actual, expected)
        for t, counts in [("types_prestations", [15, 10, 13, 8, 6, 10, 1]),
                          ("types_desordre", [5, 6, 7, 7, 10, 7, 7, 4, 9, 7])]:
            self.assertEqual(sorted(r[0] for r in self.db.execute(
                f"SELECT count(*) FROM {t} GROUP BY categorie_id")), sorted(counts))
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {t} WHERE libelle='Indéfini'").fetchone(), (1,))

    def test_complements(self):
        self.assertEqual(self.db.execute("SELECT nom,actif FROM prestataires WHERE nom='Indéfini'").fetchall(),
                         [('Indéfini', 1)])
        self.assertEqual(self.db.execute("""SELECT t.libelle FROM types_prestations t
            JOIN prestations_categorie c ON c.id=t.categorie_id WHERE c.libelle='Entretien'
            AND t.code IN ('FAUCARDAGE','ENTRETIEN_GENERAL') ORDER BY t.libelle""").fetchall(),
                         [('Entretien général',), ('Faucardage',)])
        self.assertFalse(self.db.execute("SELECT id FROM types_ouvrage_particulier WHERE code='BRE'").fetchall())
        self.assertEqual(self.db.execute("SELECT count(*) FROM types_desordre "
                                         "WHERE code IN ('CAT','CAL','CHS','RUP')").fetchone(), (4,))

    def test_correspondances(self):
        dest = {(r["table"], r["id"]): r for r in records("referentiels_926.csv")}
        rows = records("correspondances_916_926.csv")
        self.assertEqual(len({(r['table'], r['id_916']) for r in rows}), 239)
        for r in rows + records("correspondances_sirs_v2_926.csv"):
            if not r["id_926"]:
                self.assertIn(r["qualification"], {"Suppression", "Arbitrage historique nécessaire"})
                self.assertTrue(r["instruction"])
                continue
            current = dest[r.get("table", "types_prestations"), r["id_926"]]
            for field in ("categorie_id", "code", "libelle"):
                self.assertEqual(r[field + "_926"], current[field])

    def test_invasive_et_designations(self):
        db = self.db
        key = uid()
        with transaction(db):
            db.execute("""INSERT INTO vegetation(date_debut,id,digue_id,famille_vegetation,geom_points)
                          VALUES('2024-01-01',?,?,'HAIE',CastToMultiPoint(GeomFromText('POINT(1 1)',2154)))""",
                       (key, self.f.digue))
        sql = "SELECT invasive,designation,version FROM vegetation WHERE id=?"
        flag, name, rev = db.execute(sql, (key,)).fetchone()
        self.assertEqual((flag, name), (0, "Haie-1"))
        with transaction(db):
            db.execute("UPDATE vegetation SET invasive=1 WHERE id=?", (key,))
        for invalid in [None, -1, 2, 0.5, "oui"]:
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                db.execute("UPDATE vegetation SET invasive=0 WHERE id=?", (key,))
                db.execute("UPDATE vegetation SET invasive=? WHERE id=?", (invalid, key))
        with closing(sqlite3.connect(self.f.path)) as independent:
            self.assertEqual(independent.execute(sql, (key,)).fetchone(), (1, name, rev + 1))
            self.assertEqual(independent.execute("SELECT count(*) FROM desordres").fetchone(), (0,))
            self.assertFalse(independent.execute("PRAGMA foreign_key_check").fetchall())
