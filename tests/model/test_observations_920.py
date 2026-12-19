"""Observations du modèle courant, sur connexion protégée."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.spatialite import transaction
from plugin.gemapi_qgis.spatialite_operations import insert, physical_values
from tests.model.test_prestations_objets_912 import Fixture, POLYGON, uid


class Observations(unittest.TestCase):
    def test_periodes_patrimoniales(self):
        from shutil import copyfile
        from plugin.gemapi_qgis.spatialite import EDITION, connect
        from plugin.tools.demo_reference import demo_directory

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'montagny.sqlite'
            copyfile(demo_directory() / path.name, path)
            with closing(connect(path)) as db:
                db.actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
                families = [table for table, in db.execute(
                    "SELECT name FROM sqlite_schema WHERE type='table' AND sql LIKE '%date_debut TEXT%' "
                    "AND name NOT IN ('prestations','desordres','troncons_virtuels')")]
                self.assertEqual(len(families), 15 if EDITION == 'gemapi' else 14)
                for table in families:
                    with self.subTest(table=table):
                        columns = {r[1]: r for r in db.execute(f'PRAGMA table_xinfo({table})')}
                        self.assertEqual((columns['date_debut'][3], columns['date_debut'][4]), (1, None))
                        self.assertEqual(columns['date_fin'][3], 0)
                        skip = {'id', 'version', 'date_debut', 'date_fin', 'date_modification', 'cree_le',
                                'cree_par', 'modifie_par', 'valide_par', 'date_validation'}
                        names = ','.join(k for k, r in columns.items() if not r[6] and k not in skip)
                        key = uid()
                        with self.assertRaisesRegex(sqlite3.IntegrityError, 'date_debut'), transaction(db):
                            db.execute(f'INSERT INTO {table}(id,{names}) SELECT ?,{names} FROM {table} LIMIT 1', (key,))
                        with transaction(db):
                            db.execute(f'INSERT INTO {table}(id,date_debut,{names}) '
                                       f'SELECT ?,?,{names} FROM {table} LIMIT 1', (key, '2020-02-29'))
                            for end in ('2020-02-29', '2020-03-01', None):
                                db.execute(f'UPDATE {table} SET date_fin=? WHERE id=?', (end, key))
                            db.execute(f'UPDATE {table} SET designation=? WHERE id=?', ('Essai de suivi', key))
                        for start, end in ((None, None), ('2025-02-29', None), ('31/01/2025', None),
                                           ('2020-02-29', '2020-02-28'), ('2020-02-29', '2020-04-31')):
                            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                                db.execute(f'UPDATE {table} SET date_debut=?,date_fin=? WHERE id=?', (start, end, key))
                        self.assertEqual(db.execute(f'SELECT date_debut,date_fin FROM {table} WHERE id=?',
                                                    (key,)).fetchone(), ('2020-02-29', None))
                self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())

    def test_locations_and_dates(self):
        with TemporaryDirectory() as tmp:
            f = Fixture(Path(tmp) / 'observations.sqlite')
            with closing(f.db) as db:
                visit, linked, photo = uid(), uid(), uid()

                def locate(wkt):
                    blob = db.execute('SELECT GeomFromText(?,2154)', (wkt,)).fetchone()[0] if wkt else None
                    values = physical_values(db, 'observations', dict(geometry=blob))
                    sql = ','.join(key + '=?' for key in values)
                    db.execute('UPDATE observations SET ' + sql + ' WHERE id=?', (*values.values(), visit))
                    self.assertEqual(db.execute('SELECT geometry FROM observations WHERE id=?', (visit,)).fetchone(), (blob,))

                with transaction(db):
                    disorder = f.objet('desordres', 'POINT(4 5)')
                    insert(db, 'observations', dict(id=visit, digue_id=f.digue, date_observation='2025-01-03'))
                    insert(db, 'photos', dict(id=photo, observation_id=visit, date_photo='2004-01-01'))
                    self.assertIsNone(db.execute('SELECT geometry FROM observations').fetchone()[0])
                    db.execute("UPDATE desordres SET date_fin='2025-01-01'")
                    insert(db, 'observations', dict(id=linked, desordre_id=disorder, date_observation='2025-01-01'))
                    db.execute("UPDATE observations SET date_observation='2025-01-02' WHERE id=?", (linked,))
                    for wkt in ('POINT(1 1)', 'MULTIPOINT(1 1,2 2)', 'LINESTRING(1 2,3 4)',
                                'MULTILINESTRING((1 2,3 4))', POLYGON, 'MULTIPOLYGON(((1 1,2 2,2 1,1 1)))'):
                        locate(wkt)
                    locate(None)
                    locate('POINT(3 4)')
                    db.execute('UPDATE desordres SET date_fin=NULL')
                for sql, args in (
                        ("UPDATE desordres SET date_debut=NULL", ()),
                        ("UPDATE desordres SET date_fin='2024-12-31'", ()),
                        ("UPDATE desordres SET date_debut='2025-01-03'", ()),
                        ("INSERT INTO observations(desordre_id,date_observation) VALUES(?,'2024-12-31')", (disorder,)),
                        ("UPDATE observations SET date_observation='2024-12-31' WHERE id=?", (linked,)),
                        ("UPDATE observations SET desordre_id=?,digue_id=NULL WHERE id=?", (disorder, visit)),
                        ("UPDATE observations SET geom_points=GeomFromText('MULTIPOINT(1 1)',2154) WHERE id=?", (linked,)),
                        ("UPDATE observations SET geom_lignes=GeomFromText('MULTILINESTRING((1 2,3 4))',2154) WHERE id=?", (visit,)),
                        ("UPDATE observations SET geom_points=GeomFromText('MULTIPOINT(1 1)',4326) WHERE id=?", (visit,)),
                        ("UPDATE observations SET geom_points=GeomFromText('MULTIPOINT Z(1 1 1)',2154) WHERE id=?", (visit,)),
                        ("UPDATE observations SET geom_points=NULL,geom_polygones=GeomFromText("
                         "'MULTIPOLYGON(((0 0,1 1,0 1,1 0,0 0)))',2154) WHERE id=?", (visit,))):
                    with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError), transaction(db):
                        db.execute("UPDATE observations SET commentaire='à annuler' WHERE id=?", (visit,))
                        db.execute(sql, args)
                self.assertEqual(db.execute('SELECT observation_id,commentaire,ST_X(geometry) FROM observations '
                                            'JOIN (SELECT observation_id FROM photos WHERE id=?) ON observation_id=id',
                                            (photo,)).fetchone(), (visit, None, 3))
                self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])
