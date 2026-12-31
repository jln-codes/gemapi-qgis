"""Scénarios fictifs du pivot et du reclassement, communs aux deux éditions."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plugin.gemapi_qgis import reclassification as rc
from plugin.gemapi_qgis.spatialite import connect, create_technician, transaction
from tests.model.test_prestations_objets_912 import Fixture, uid

NETWORK = 'reseaux_equipements'
VALUES = dict(nature_id='BOR', implantation_id='IND', service_id='IND')


class Classification(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        f = self.f = Fixture(self.root / 'exercice.sqlite')
        self.db = self.enterContext(closing(f.db))
        self.actor = create_technician(f.db, 'Autre opérateur')
        self.other = self.enterContext(closing(connect(f.path, self.actor)))
        with transaction(f.db):
            self.obj = f.objet('desordres', 'POINT(1 1)')
            self.p = f.prestation()
            self.sensor = f.objet('equipements_mesure', 'POINT(1 1)')
            self.link = f.link(self.p, self.obj, 'desordre_id')
            f.db.execute("UPDATE desordres SET digue_id=? WHERE id=?", (f.autre, self.obj))
            self.a = f.link(self.p, self.sensor)
            f.capture(self.p)
            self.o = uid()
            f.db.execute("INSERT INTO observations(id,desordre_id,date_observation) VALUES (?,?,'2026-03-01')",
                         (self.o, self.obj))

    def plan(self, family='desordres', target=NETWORK):
        return rc.preview(self.other, family, self.obj, target, ('digues', self.f.autre))

    def save(self, plan, values=VALUES, **options):
        rc.reclassify(self.other, plan, 'Borne', values, append_note=True,
                      tracking_start='2026-03-01' if plan.source == 'desordres' else None, **options)

    def test_continuity(self):
        before = self.f.row(self.p)
        with transaction(self.db):
            self.db.execute("UPDATE desordres SET geom_points=GeomFromText('MULTIPOINT(8 8)',2154),valid=1 WHERE id=?",
                            (self.obj,))
        plan = self.plan()
        with self.assertRaisesRegex(ValueError, 'début du suivi'):
            rc.reclassify(self.other, plan, 'Borne', VALUES, append_note=True)
        self.save(plan)
        self.assertEqual(self.db.execute('SELECT date_debut,date_fin FROM reseaux_equipements WHERE id=?',
                                         (self.obj,)).fetchone(), ('2026-03-01', None))
        row = self.db.execute('SELECT cree_par,modifie_par,valid,geometry FROM reseaux_equipements WHERE id=?',
                              (self.obj,)).fetchone()
        self.assertEqual(row, (self.f.actor, self.actor, 0, plan.original['geometry']))
        self.assertEqual(self.db.execute('SELECT reseau_equipement_id FROM observations WHERE id=?',
                                         (self.o,)).fetchone(), (self.obj,))
        self.assertEqual(self.f.row(self.p), before)
        self.save(self.plan(NETWORK, 'ouvrages_particuliers'), dict(type_id=None))
        self.assertEqual(self.db.execute("SELECT ouvrage_particulier_id,contribue_emprise,cree_par "
                                         "FROM prestations_objets WHERE id=?", (self.link,)).fetchone(),
                         (self.obj, 1, self.f.actor))
        self.assertEqual(self.f.row(self.p), before)
        with transaction(self.db):
            self.db.execute('UPDATE prestations_objets SET contribue_emprise=0 WHERE id=?', (self.link,))
            self.f.capture(self.p, '2026-05-01T10:00:00+00:00')
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'Promotion'), transaction(self.db):
            self.db.execute('UPDATE prestations_objets SET contribue_emprise=1 WHERE id=?', (self.link,))

    def test_rollback(self):
        plan = self.plan()
        with patch.object(rc, 'verify_dependencies', side_effect=ValueError('Annulation')):
            with self.assertRaisesRegex(ValueError, 'Annulation'):
                self.save(plan)
        self.assertEqual(self.plan(), plan)
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'Rôle contributif'), transaction(self.db):
            self.db.execute("UPDATE prestations SET mode='PARENT',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(self.p,))
        self.assertEqual(self.plan(), plan)
        with transaction(self.db):
            self.db.execute("UPDATE observations SET commentaire='Actualisé' WHERE id=?", (self.o,))
        with self.assertRaisesRegex(ValueError, 'changé'):
            self.save(plan)
        with transaction(self.db):
            self.db.execute("UPDATE observations SET urgence_id=(SELECT id FROM urgences WHERE id<>'RefUrgence:99' "
                            "LIMIT 1) WHERE id=?", (self.o,))
        urgent = self.plan()
        self.assertEqual(urgent.reset_urgencies, 1)
        self.assertIn('1 observation', urgent.summary())
        with self.assertRaisesRegex(ValueError, 'Confirmez la remise'):
            self.save(urgent)
        with patch.object(rc, 'verify_dependencies', side_effect=ValueError('Annulation')):
            with self.assertRaisesRegex(ValueError, 'Annulation'):
                self.save(urgent, reset_urgencies=True)
        self.assertEqual(self.plan(), urgent)
        self.save(urgent, reset_urgencies=True)
        self.assertEqual(self.db.execute('SELECT reseau_equipement_id,urgence_id,commentaire FROM observations WHERE id=?',
                                         (self.o,)).fetchone(), (self.obj, 'RefUrgence:99', 'Actualisé'))

    def test_blockers(self):
        self.assertIn('Géométrie', self.plan(target='cheminements').blockers[0])
        with transaction(self.db):
            self.db.execute('INSERT INTO reseaux_equipements(date_debut,id,digue_id,geom_points) '
                            'SELECT \'2024-01-01\',id,digue_id,geom_points FROM desordres WHERE id=?', (self.obj,))
        self.assertIn('Collision', self.plan().blockers[0])

    def test_parent(self):
        self.obj = self.sensor
        with transaction(self.db):
            principal = self.f.prestation('POINT(1 1)', parent=self.sensor, fk='equipement_mesure_id',
                                          origine='Patrimoine de rattachement')
        before = self.f.row(principal)
        self.save(self.plan('equipements_mesure'))
        self.assertEqual(before, self.f.row(principal))
        with transaction(self.db):
            self.db.execute("UPDATE reseaux_equipements SET geom_points=GeomFromText('MULTIPOINT(5 5)',2154) "
                            "WHERE id=?", (self.sensor,))
        self.assertFalse(self.plan(NETWORK, 'ouvrages_hydrauliques').blockers)
        self.assertEqual(before, self.f.row(principal))
