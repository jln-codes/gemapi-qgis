"""Fermeture du contexte en SQL natif et sur une connexion contrôlée 913."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.spatialite import transaction, utc_now
from tests.model.test_prestations_objets_912 import Fixture


class NativeWrites(unittest.TestCase):
    fixture = Fixture

    def test_off_alone_cannot_commit_open_context(self):
        root = self.enterContext(TemporaryDirectory())
        f = self.fixture(Path(root) / "native.sqlite")
        f.db.close()
        with closing(sqlite3.connect(f.path, isolation_level=None)) as db:
            db.enable_load_extension(True)
            db.load_extension("mod_spatialite")
            db.enable_load_extension(False)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA recursive_triggers=ON")
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO _ecriture(id,auteur,instant) VALUES(1,?,?)", (f.actor, utc_now()))
            self.assertEqual(db.execute("PRAGMA defer_foreign_keys").fetchone(), (0,))
            db.execute("PRAGMA defer_foreign_keys=OFF")
            self.assertEqual(len(db.execute("PRAGMA foreign_key_check").fetchall()), 1)
            with self.assertRaises(sqlite3.IntegrityError) as error:
                db.commit()
            self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY)
            self.assertTrue(db.in_transaction)
            db.rollback()
        with closing(f.reader()) as reader:
            self.assertEqual(reader.execute("SELECT * FROM _ecriture").fetchall(), [])
            self.assertEqual(reader.execute("PRAGMA foreign_key_check").fetchall(), [])


class ControlledWrites(unittest.TestCase):
    fixture = Fixture

    def setUp(self):
        root = self.enterContext(TemporaryDirectory())
        self.f = self.fixture(Path(root) / "controle.sqlite")
        self.db = self.f.db
        self.addCleanup(self.db.close)
        with transaction(self.db):
            self.p = self.f.prestation()
        self.initial = self.snapshot()

    def snapshot(self):
        with closing(self.f.reader()) as reader:
            self.assertEqual(reader.execute("SELECT * FROM _ecriture").fetchall(), [])
            self.assertEqual(reader.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(reader.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            return {table: reader.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
                    for table in ("prestations", "prestations_objets", "equipements_mesure")}

    def assert_rolled_back(self):
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(self.snapshot(), self.initial)

    def add_link(self):
        obj = self.f.objet("equipements_mesure", "POINT(1 1)")
        self.f.link(self.p, obj)
        self.assertEqual(self.db.execute("SELECT value FROM _ecriture, "
                                         "json_each(emprises_a_controler)").fetchall(), [(self.p,)])

    def test_authorizer(self):
        for sql in ("PRAGMA foreign_keys=OFF", "PRAGMA recursive_triggers=OFF",
                    "PRAGMA ignore_check_constraints=ON", "PRAGMA defer_foreign_keys=ON",
                    "PRAGMA main.defer_foreign_keys(0)", "PRAGMA writable_schema=ON",
                    "PRAGMA schema_version=1", "PRAGMA user_version=1", "PRAGMA application_id=1",
                    "DROP TRIGGER verifier_emprises_associees", "ATTACH ':memory:' AS autre",
                    "UPDATE prestations SET nombre_points=0",
                    "UPDATE _ecriture SET emprises_a_controler='[]'"):
            with self.subTest(sql=sql):
                with self.assertRaises(sqlite3.DatabaseError) as error:
                    self.db.execute(sql)
                self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
        for pragma, value in (("foreign_keys", 1), ("recursive_triggers", 1),
                              ("ignore_check_constraints", 0), ("defer_foreign_keys", 0)):
            self.assertEqual(self.db.execute("PRAGMA " + pragma).fetchone(), (value,))
        for value in ("ON", "OFF"):
            with self.assertRaises(sqlite3.DatabaseError) as error, transaction(self.db):
                self.add_link()
                self.db.execute("PRAGMA defer_foreign_keys=" + value)
            self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
            self.assert_rolled_back()

    def test_open_context_prevents_commit(self):
        with self.assertRaises(sqlite3.IntegrityError) as error, transaction(self.db):
            self.add_link()
            self.f.capture(self.p)
            self.assertEqual(self.db.execute("SELECT id,fermeture FROM _ecriture").fetchall(), [(1, 2)])
            with self.assertRaises(sqlite3.DatabaseError) as denied:
                self.db.execute("PRAGMA defer_foreign_keys=OFF")
            self.assertEqual(denied.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
            self.assertEqual([row[:3] for row in self.db.execute("PRAGMA foreign_key_check")],
                             [("_ecriture", 1, "_ecriture")])
            self.db.commit()
            self.fail("Contexte ouvert validé")
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY)
        self.assert_rolled_back()

    def test_closure_and_recovery(self):
        for invalid_mode, message in (('PARENT','Rôle contributif'),('ASSOCIATIONS','Emprise effective')):
            with self.subTest(mode=invalid_mode), self.assertRaisesRegex(sqlite3.IntegrityError,message), transaction(self.db):
                self.add_link()
                self.db.execute("UPDATE prestations SET mode=?,geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(invalid_mode,self.p))
                if invalid_mode == 'ASSOCIATIONS':
                    self.db.execute("DELETE FROM prestations_objets WHERE prestation_id=?",(self.p,))
            self.assert_rolled_back()
        with transaction(self.db):
            self.add_link()
            self.f.capture(self.p)
            self.assertEqual(self.snapshot(), self.initial)
        self.assertFalse(self.db.in_transaction)
        saved = self.snapshot()
        self.assertEqual(len(saved["prestations_objets"]), 1)
        self.assertEqual(len(saved["equipements_mesure"]), 1)
        self.assertEqual(self.f.row(self.p)[6], "Objets associés")

    def test_rollback_after_rejected_final_commit(self):
        # La fermeture est possible, mais la FK différée du principal reste en défaut.
        trace = []
        self.db.set_trace_callback(trace.append)
        with self.assertRaises(sqlite3.IntegrityError) as error, transaction(self.db):
            self.f.objet("equipements_mesure", "POINT(1 1)")
            self.db.execute("UPDATE prestations SET digue_id=NULL WHERE id=?", (self.p,))
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY)
        self.assertIn("DELETE FROM _ecriture", trace[:-2])
        self.assertEqual(trace[-2:], ["COMMIT", "ROLLBACK"])
        self.assert_rolled_back()
