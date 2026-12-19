"""Contrat de validation et de traçabilité d'un cours d’eau AH du modèle 910."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from gemapi_qgis.spatialite import connect, transaction
from model.generer import build


class SectionAH(unittest.TestCase):
    def test_creation_et_validation(self):
        with TemporaryDirectory() as work:
            database = build(Path(work) / 'montagny.sqlite', demo=True)
            with closing(connect(database, readonly=True)) as db:
                actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
            with closing(connect(database, actor)) as db:
                with transaction(db):
                    uid, = db.execute('INSERT INTO ah_sections(date_debut,ah_id,geom_reference) '
                                      'SELECT \'2024-01-01\',ah_id,geom_reference FROM ah_sections LIMIT 1 RETURNING id').fetchone()
                before = db.execute('SELECT ah_id,geom_reference,cree_par,valid,version FROM ah_sections WHERE id=?',
                                    (uid,)).fetchone()
                self.assertEqual(before[2:], (actor, 0, 1))
                with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                    db.execute('UPDATE ah_sections SET valid=NULL WHERE id=?', (uid,))
                with transaction(db):
                    db.execute('UPDATE ah_sections SET valid=1 WHERE id=?', (uid,))
                after = db.execute('SELECT ah_id,geom_reference,cree_par,valid,version FROM ah_sections WHERE id=?',
                                   (uid,)).fetchone()
                self.assertEqual(after, (*before[:3], 1, 2))
                self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())


if __name__ == '__main__':
    unittest.main()
