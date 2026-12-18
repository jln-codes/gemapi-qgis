"""Le lien est stable, sa participation géométrique est explicite et réversible."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.spatialite import transaction
from tests.model.test_prestations_objets_912 import Fixture, CAPTURE, NEW_CAPTURE


class Contributions(unittest.TestCase):
    fixture = Fixture

    def test_roles(self):
        f = self.fixture(Path(self.enterContext(TemporaryDirectory()))/'test.sqlite')
        db = self.enterContext(closing(f.db))
        with transaction(db):
            p = f.prestation()
            a = f.objet('equipements_mesure', 'POINT(1 1)')
            d = f.objet('desordres', 'POINT(2 2)')
            b = f.objet('desordres', 'POINT(3 3)')
            x = f.link(p, a, contribute=0)
            y = f.link(p, d, 'desordre_id', contribute=0)
            q = f.prestation('LINESTRING(0 0,10 0)', origine='Patrimoine de rattachement')
            f.link(q, d, 'desordre_id', contribute=0)
        self.assertEqual(f.row(p)[6:8], ('Prestation', CAPTURE))
        self.assertEqual(f.row(q)[6:8], ('Patrimoine de rattachement', CAPTURE))
        self.assertFalse(db.execute('SELECT 1 FROM v_emprises_associations').fetchall())
        component = 'UPDATE prestations_objets SET contribue_emprise=? WHERE id=?'
        disorder = 'UPDATE prestations_objets SET contribue_emprise=? WHERE id=?'
        for invalid in [None, -1, 2, 0.5, 'oui', 1]:
            # Même un rôle valide sans la capture correspondante doit échouer.
            with self.subTest(invalid=invalid), self.assertRaises(sqlite3.IntegrityError), transaction(db):
                db.execute(component, (invalid, x))
        with transaction(db):
            db.execute(component, (1, x))
            f.capture(p)
        original = f.row(p)
        self.assertEqual(original[6], 'Objets associés')
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            db.execute(disorder, (1, y))
        with transaction(db):
            db.execute("UPDATE equipements_mesure SET geom_points=GeomFromText('MULTIPOINT(6 6)',2154)")
        with transaction(db):
            z = f.link(p, b, 'desordre_id', contribute=0)
        self.assertEqual(original, f.row(p))
        with transaction(db):
            db.execute(disorder, (1, y))
            db.execute(component, (0, x))
            f.capture(p, '2026-02-01T11:00:00+00:00')
        self.assertEqual(f.row(p)[6], 'Objets associés')
        self.assertEqual(db.execute('SELECT nombre_objets,AsText(geom) FROM v_emprises_associations').fetchall(),
                         [(1, 'POINT(2 2)')])
        self.assertEqual(db.execute('SELECT id,contribue_emprise FROM prestations_objets WHERE desordre_id IS NULL').fetchall(), [(x,0)])
        frozen = f.row(p)
        with transaction(db):
            db.execute('DELETE FROM prestations_objets WHERE id=?', (z,))
        self.assertEqual(f.row(p), frozen)
        with transaction(db):
            db.execute(disorder, (0, y))
            db.execute("""UPDATE prestations SET geom=GeomFromText('POINT(5 5)',2154),
                       origine_mesures='Prestation',capture_le=? WHERE id=?""", (NEW_CAPTURE, p))
        self.assertEqual(f.row(p)[6], 'Prestation')
        self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
