"""Opérations descendantes du modèle existant, sur une base fictive protégée."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.lifecycle import execute, prepare
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.spatialite_operations import insert
from tests.model.test_prestations_objets_912 import Fixture, uid


class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.fixture = Fixture(self.folder / 'cycle.sqlite')
        self.db = self.enterContext(closing(self.fixture.db))
        self.branch = ('digues', self.fixture.digue)
        self.observation, self.photo, self.prestation_photo = uid(), uid(), uid()
        self.image = self.folder / 'photos' / 'fiche-fictive.jpg'
        self.image.parent.mkdir()
        self.image.write_bytes(b'contenu fictif non utilise pour le rendu')
        with transaction(self.db):
            self.disorder = self.fixture.objet('desordres', 'POINT(1 1)', parent=self.fixture.autre)
            self.other_disorder = self.fixture.objet('desordres', 'POINT(2 2)')
            insert(self.db, 'observations', dict(id=self.observation, desordre_id=self.disorder,
                                                date_observation='2025-01-03'))
            self.owned = self.fixture.prestation()
            self.kept = self.fixture.prestation(parent=self.fixture.autre)
            self.frozen = self.fixture.prestation(parent=self.fixture.autre)
            insert(self.db, 'photos', dict(id=self.photo, observation_id=self.observation,
                                           storage_key='photos/fiche-fictive.jpg'))
            insert(self.db, 'photos', dict(id=self.prestation_photo, prestation_id=self.owned))
            self.fixture.link(self.owned, self.other_disorder, 'desordre_id', contribute=0)
            self.db.execute("UPDATE desordres SET digue_id=? WHERE id=?", (self.fixture.autre, self.other_disorder))
            self.link = self.fixture.link(self.kept, self.disorder, 'desordre_id')
            self.survivor = self.fixture.link(self.kept, self.other_disorder, 'desordre_id')
            self.fixture.link(self.frozen, self.disorder, 'desordre_id')
            self.db.execute("UPDATE desordres SET digue_id=? WHERE id=?", (self.fixture.digue, self.disorder))
            self.db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,"
                            "capture_le=NULL WHERE id=?", (self.kept,))
            self.sectors = [uid(), uid(), uid()]
            self.db.executemany('INSERT INTO troncons_virtuels(id,digue_id,debut_m) VALUES(?,?,?)',
                                [(key, self.fixture.digue, i * 3) for i, key in enumerate(self.sectors)])

    def test_suppression_et_liens(self):
        records = lambda: self.db.execute("SELECT id,mode,geom,quantite,capture_le FROM prestations WHERE id<>? ORDER BY id",
                                          (self.owned,)).fetchall()
        before = records()
        plan = prepare(self.db, 'delete', (self.branch, ('desordres', self.disorder), self.branch))
        self.assertFalse(plan.blockers)
        children = {key for key, _, _ in plan.changes}
        self.assertEqual(len(children), len(plan.changes))
        self.assertIn(('photos', self.photo), children)
        self.assertIn(('photos', self.prestation_photo), children)
        self.assertIn(('prestations', self.owned), children)
        self.assertNotIn(('desordres', self.other_disorder), children)
        self.assertIn((('desordres', self.other_disorder), 'Association retirée'), plan.affected)
        execute(self.db, plan)
        self.assertEqual(records(), before)
        self.assertEqual(self.db.execute('SELECT AsText(geom) FROM v_emprises_associations WHERE prestation_id=?',
                                        (self.kept,)).fetchone(), ('POINT(2 2)',))
        self.assertEqual(self.db.execute('SELECT id FROM prestations_objets').fetchall(), [(self.survivor,)])
        self.assertFalse(self.db.execute('SELECT 1 FROM observations WHERE id=?', (self.observation,)).fetchone())
        self.assertFalse(self.db.execute('SELECT 1 FROM troncons_virtuels').fetchone())
        self.assertTrue(self.image.is_file())
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_dernier_contributeur_et_concurrence(self):
        plan = prepare(self.db, 'delete', (('desordres', self.disorder),))
        with transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?', (self.survivor,))
        with self.assertRaisesRegex(ValueError, 'changé'):
            execute(self.db, plan)
        plan = prepare(self.db, 'delete', (('desordres', self.disorder),))
        self.assertIn('Dernier contributeur', plan.blockers[0][1])
        with self.assertRaisesRegex(ValueError, 'bilan'):
            execute(self.db, plan)
        self.assertTrue(self.db.execute('SELECT 1 FROM observations WHERE id=?', (self.observation,)).fetchone())
        plan = prepare(self.db, 'delete', (('desordres', self.disorder), ('prestations', self.kept)))
        self.assertFalse(plan.blockers)
        execute(self.db, plan)
        self.assertFalse(self.db.execute('SELECT 1 FROM prestations WHERE id=?', (self.kept,)).fetchone())

    def test_dates_et_validation(self):
        with transaction(self.db):
            self.db.execute("UPDATE desordres SET date_fin='2025-06-01', valid=NULL WHERE id=?", (self.disorder,))
        plan = prepare(self.db, 'archive', (self.branch,), '2023-01-01')
        self.assertTrue(plan.blockers)
        with self.assertRaises(ValueError):
            execute(self.db, plan)
        self.assertEqual(self.db.execute('SELECT date_fin FROM digues WHERE id=?', (self.fixture.digue,)).fetchone(), (None,))
        dates = self.db.execute('SELECT date_debut,date_fin,statut_id FROM prestations ORDER BY id').fetchall()
        execute(self.db, prepare(self.db, 'archive', (self.branch,), '2026-03-01'))
        self.assertEqual(self.db.execute('SELECT date_fin FROM desordres WHERE id=?', (self.disorder,)).fetchone(),
                         ('2025-06-01',))
        execute(self.db, prepare(self.db, 'validate', (self.branch,)))
        for family, key in (('photos', self.photo), ('photos', self.prestation_photo),
                            ('desordres', self.disorder), ('observations', self.observation)):
            self.assertEqual(self.db.execute(f'SELECT valid FROM {family} WHERE id=?', (key,)).fetchone(), (1,))
        self.assertFalse(prepare(self.db, 'validate', (self.branch,)).changes)
        execute(self.db, prepare(self.db, 'review', (self.branch,)))
        self.assertEqual(self.db.execute('SELECT valid FROM photos WHERE id=?', (self.photo,)).fetchone(), (0,))
        execute(self.db, prepare(self.db, 'unarchive', (self.branch,)))
        self.assertEqual(self.db.execute('SELECT date_fin FROM desordres WHERE id=?', (self.disorder,)).fetchone(), (None,))
        self.assertEqual(self.db.execute('SELECT date_fin FROM digues WHERE id=?', (self.fixture.digue,)).fetchone(), (None,))
        self.assertEqual(self.db.execute('SELECT date_debut,date_fin,statut_id FROM prestations ORDER BY id').fetchall(), dates)

    def test_cours_eau_troncon_et_rollback(self):
        stream = uid()
        with transaction(self.db):
            self.db.execute("INSERT INTO cours_eau(id,designation,geom) VALUES(?,'Fictif',"
                            "GeomFromText('MULTILINESTRING((0 0,10 0))',2154))", (stream,))
            self.db.execute('UPDATE digues SET cours_eau_id=? WHERE id=?', (stream, self.fixture.digue))
            ah = uid()
            insert(self.db, 'ah', dict(id=ah, designation='AH fictif', date_debut='2025-01-01', cours_eau_id=stream))
            service = self.fixture.prestation(parent=stream, fk='cours_eau_id')
        plan = prepare(self.db, 'delete', (('cours_eau', stream),))
        self.assertEqual(len(plan.references), 2)
        execute(self.db, plan)
        self.assertEqual(self.db.execute('SELECT cours_eau_id FROM ah WHERE id=?', (ah,)).fetchone(), (None,))
        self.assertFalse(self.db.execute('SELECT 1 FROM prestations WHERE id=?', (service,)).fetchone())
        sector = self.sectors[0]
        execute(self.db, prepare(self.db, 'delete', (('troncons_virtuels', sector),)))
        self.assertEqual(self.db.execute('SELECT debut_m FROM troncons_virtuels WHERE id=?',
                                        (self.sectors[1],)).fetchone(), (0.,))
        # Un déclencheur d’essai refuse une feuille après le retrait prévu
        # des liens. SQLite doit annuler aussi ce retrait.
        with closing(sqlite3.connect(self.fixture.path)) as writer:
            writer.execute("CREATE TRIGGER refus_cycle BEFORE DELETE ON observations "
                           "BEGIN SELECT RAISE(ABORT,'Refus expérimental'); END")
        plan = prepare(self.db, 'delete', (self.branch,))
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'Refus expérimental'):
            execute(self.db, plan)
        self.assertTrue(self.db.execute('SELECT 1 FROM prestations_objets WHERE id=?', (self.link,)).fetchone())
        self.assertTrue(self.db.execute('SELECT 1 FROM photos WHERE id=?', (self.photo,)).fetchone())
        with closing(connect(self.fixture.path, readonly=True)) as reader:
            with self.assertRaisesRegex(ValueError, 'lecture seule'):
                prepare(reader, 'delete', (self.branch,))
