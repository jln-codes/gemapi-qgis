"""Matrice commune des domaines canoniques, exercée sur des écritures réelles."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.domains import civil_date, capture_instant, photo_reference
from plugin.gemapi_qgis.spatialite import transaction
from tests.model.test_prestations_objets_912 import Fixture, uid

DATES = (
    ('0001-01-01', True), ('9999-12-31', True), ('2000-02-29', True),
    ('0004-02-29', True), ('1582-10-10', True), ('1900-02-29', False),
    ('2100-02-29', False), ('2024-02-30', False), ('2026-04-31', False),
    ('0000-01-01', False), ('10000-01-01', False), ('-0001-01-01', False),
    ('2026-01-1', False), ('2026-00-01', False), ('2026-01-00', False),
    ('20260101', False), ('2026-01-01 ', False), ('2026-01-01\0x', False),
    ('infinity', False), ('', False), (b'2026-01-01', False),
)
WHITE = tuple(chr(c) for c in (*range(9,14),32,133,160,5760,*range(8192,8203),
                                8232,8233,8239,8287,12288))
PHOTOS = (('', False), *((c, False) for c in WHITE), (''.join(WHITE), False),
          *((c+'x'+c, True) for c in WHITE), (' photos/a.jpg ', True),
          ('\u200b', True), ('\u180e', True), ('\ufeff', True), ('\x1c', True),
          ('x\0y', False), (b'photo.jpg', False), (None, True))
CAPTURES = (
    ('0001-01-01T00:00:00Z', True), ('0001-01-01T00:00:00.000001+00:00', True),
    ('9999-12-31T23:59:59.999999Z', True), ('9999-12-31T23:59:59.999999+00:00', True),
    ('2026-12-20T14:32:18.123456+00:00', True), ('2000-02-29T12:30:59.1Z', True),
    ('2024-02-29T23:59:59Z', True), ('0000-12-31T23:59:59Z', False),
    ('10000-01-01T00:00:00Z', False), ('1900-02-29T14:32:18Z', False),
    ('2024-02-30T14:32:18Z', False), ('2024-01-01T24:00:00Z', False),
    ('2024-01-01T23:60:00Z', False), ('2024-01-01T23:59:60Z', False),
    ('2024-01-01T00:00:00.Z', False), ('2024-01-01T00:00:00.1234567Z', False),
    ('2024-01-01T00:00:00.xZ', False), ('2024-01-01T00:00:00', False),
    ('0001-01-01T00:00:00+01:00', False), ('9999-12-31T23:59:59-01:00', False),
    ('2024-01-01T00:00:00+01:00', False), ('2024-01-01T00:00:00Z\0x', False),
    ('2024-01-01', False), ('infinity', False), (None, False),
)


class Domains(unittest.TestCase):
    def setUp(self):
        self.fixture = Fixture(Path(self.enterContext(TemporaryDirectory()))/'base.sqlite')
        self.db = self.fixture.db
        self.addCleanup(self.db.close)
        with transaction(self.db):
            self.prestation = self.fixture.prestation()

    def check(self, sql, args, accepted):
        if accepted:
            with transaction(self.db):
                self.db.execute(sql, args)
        else:
            with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
                self.db.execute(sql, args)

    def test_calendar(self):
        for index, (day, accepted) in enumerate(DATES):
            with self.subTest(day=day):
                self.check('UPDATE prestations SET date_debut=?, date_fin=? WHERE id=?',
                           (day, day, self.prestation), accepted)
                self.check("INSERT INTO systemes(id,designation,date_debut,date_fin) VALUES(?,?,?,?)",
                           (uid(),f'Domaine fictif {index}',day,day),accepted)
                if accepted:
                    self.assertEqual(self.db.execute('SELECT date_debut,date_fin FROM prestations WHERE id=?',
                                                     (self.prestation,)).fetchone(), (day,day))
        self.check('UPDATE digues SET date_fin=NULL WHERE id=?', (self.fixture.digue,), True)
        self.check('UPDATE digues SET date_debut=NULL WHERE id=?', (self.fixture.digue,), False)
        # Chaque colonne civile installée expose le même domaine, y compris les tronçons.
        for table, sql in self.db.execute("SELECT name,sql FROM sqlite_schema WHERE type='table' AND sql IS NOT NULL"):
            for field in ('date_debut','date_fin','date_observation','date_photo'):
                if field in {row[1] for row in self.db.execute(f'PRAGMA table_info("{table}")')}:
                    self.assertIn(civil_date(field), sql, (table, field))

    def test_photographs(self):
        photo = uid()
        self.check('INSERT INTO photos(id,prestation_id,storage_key) VALUES(?,?,?)',
                   (photo,self.prestation,'photos/a.jpg'), True)
        for value, accepted in PHOTOS:
            with self.subTest(value=value):
                self.check('UPDATE photos SET storage_key=? WHERE id=?',(value,photo),accepted)
                if accepted:
                    self.assertEqual(self.db.execute('SELECT storage_key FROM photos WHERE id=?',(photo,)).fetchone()[0],value)
                # Refus également à l'insertion. Libérer d'abord la référence UNIQUE.
                self.check('UPDATE photos SET storage_key=NULL WHERE id=?',(photo,),True)
                other = uid()
                self.check('INSERT INTO photos(id,prestation_id,storage_key) VALUES(?,?,?)',
                           (other,self.prestation,value),accepted)
                if accepted:
                    self.check('DELETE FROM photos WHERE id=?',(other,),True)
        self.assertIn(photo_reference('storage_key'), self.db.execute(
            "SELECT sql FROM sqlite_schema WHERE name='photos'").fetchone()[0])

    def test_capture(self):
        for stamp, accepted in CAPTURES:
            with self.subTest(stamp=stamp):
                self.check('UPDATE prestations SET capture_le=? WHERE id=?',(stamp,self.prestation),accepted)
                self.check('''INSERT INTO prestations(id,digue_id,type_prestation_id,prestataire_id,statut_id,
                           date_debut,date_fin,geom,technicien_id,origine_mesures,capture_le)
                           SELECT ?,digue_id,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,
                           geom,technicien_id,origine_mesures,? FROM prestations WHERE id=?''',
                           (uid(),stamp,self.prestation),accepted)
                if accepted:
                    self.assertEqual(self.db.execute('SELECT capture_le FROM prestations WHERE id=?',
                                                     (self.prestation,)).fetchone()[0],stamp)
        self.check("UPDATE prestations SET mode='PARENT',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",
                   (self.prestation,),True)
        self.check("UPDATE prestations SET capture_le='2024-01-01T00:00:00Z' WHERE id=?",(self.prestation,),False)
        self.assertIn(capture_instant('capture_le'), self.db.execute(
            "SELECT sql FROM sqlite_schema WHERE name='prestations'").fetchone()[0])

    def test_conversion_explicite_utc(self):
        # Les entrées avec décalage sont converties à l'import, en arithmétique
        # entière de datetime. PostgreSQL 909 effectue cette conversion lui-même.
        for value, expected in (
                ('0001-01-01T08:00:00+08:00','0001-01-01T00:00:00.000000Z'),
                ('9999-12-31T15:59:59.999999-08:00','9999-12-31T23:59:59.999999Z'),
                ('2024-02-29T17:26:31.123456+02:00','2024-02-29T15:26:31.123456Z')):
            stamp = datetime.fromisoformat(value).astimezone(timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z')
            self.assertEqual(stamp, expected)
            self.check('UPDATE prestations SET capture_le=? WHERE id=?',(stamp,self.prestation),True)
        for value in ('0001-01-01T00:00:00+01:00','9999-12-31T23:59:59.999999-01:00'):
            with self.assertRaises(OverflowError):
                datetime.fromisoformat(value).astimezone(timezone.utc)
