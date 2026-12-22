"""Local, fictional preflight; never sets defer_foreign_keys in a transaction."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import os
import unittest

from plugin.gemapi_qgis.spatialite import begin_context, transaction
from tests.model.test_prestations_objets_912 import Fixture
from tests.model.test_integrite_seah import SpecializedFixture


class Preflight(unittest.TestCase):
    def test_protections_and_commit(self):
        for fixture in (Fixture, SpecializedFixture):
            with self.subTest(profile=fixture.__name__), TemporaryDirectory(dir=os.environ.get('GEMAPI_TEST_NETWORK')) as tmp:
                f = fixture(Path(tmp) / 'fiction.sqlite')
                with closing(f.db) as db:
                    # Authorizer tests stay outside a transaction, including OFF.
                    for sql in ('PRAGMA foreign_keys=OFF', 'PRAGMA recursive_triggers=OFF',
                                'PRAGMA ignore_check_constraints=ON', 'PRAGMA defer_foreign_keys=ON',
                                'PRAGMA defer_foreign_keys=OFF', 'PRAGMA writable_schema=ON',
                                'PRAGMA user_version=1', "ATTACH ':memory:' AS autre"):
                        self.assertFalse(db.in_transaction)
                        with self.assertRaises(sqlite3.DatabaseError) as error:
                            db.execute(sql)
                        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
                    for pragma, expected in (('foreign_keys', 1), ('recursive_triggers', 1),
                                             ('ignore_check_constraints', 0), ('defer_foreign_keys', 0)):
                        self.assertEqual(db.execute('PRAGMA '+pragma).fetchone(), (expected,))
                    db.execute('BEGIN IMMEDIATE')
                    try:
                        begin_context(db)
                        with self.assertRaises(sqlite3.IntegrityError) as error:
                            db.commit()
                        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY)
                        self.assertTrue(db.in_transaction)
                    finally:
                        db.rollback()
                    with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                        p = f.prestation()
                        db.execute('UPDATE prestations SET digue_id=NULL WHERE id=?', (p,))
                with closing(f.reader()) as reader:
                    self.assertEqual(reader.execute('SELECT * FROM _ecriture').fetchall(), [])
                    self.assertEqual(reader.execute('PRAGMA foreign_key_check').fetchall(), [])
                    self.assertEqual(reader.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
                    self.assertEqual(reader.execute('SELECT count(*) FROM prestations').fetchone(), (0,))
