"""Découpage analytique de digue : état final accessible à un deuxième lecteur."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from model.generer import build
from plugin.gemapi_qgis.spatialite import connect, transaction


class Secteurs(unittest.TestCase):
    def test_decoupage_transactionnel(self):
        with TemporaryDirectory() as folder:
            path = build(Path(folder) / 'secteurs.sqlite', srid=3946)
            with closing(connect(path, 'Agent')) as db, closing(connect(path, 'Lecture', readonly=True)) as reader:
                with transaction(db):
                    systeme, = db.execute("INSERT INTO systemes(libelle) VALUES('SE') RETURNING id").fetchone()
                    digue, = db.execute("INSERT INTO digues(systeme_endiguement_id, nom, geom) "
                                        "VALUES(?,'D',GeomFromText('LINESTRING(1700000 5200000,1701000 5200000)',3946)) RETURNING id",
                                        (systeme,)).fetchone()
                first, second = str(uuid4()), str(uuid4())
                def sector(uid, debut, fin):
                    db.execute('INSERT INTO troncons_virtuels(id,digue_id,debut_m,fin_m) VALUES(?,?,?,?)',
                               (uid,digue,debut,fin))
                with transaction(db):
                    sector(first, 0, 400)
                    sector(second, 400, 1000)
                for debut, fin in [(400, 409), (380, 420), (1000, 1001), (-1, 0), (600, 500)]:
                    with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                        sector(str(uuid4()), debut, fin)
                    self.assertEqual(reader.execute('SELECT count(*) FROM troncons_virtuels').fetchone(), (2,))
                with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                    db.execute('UPDATE digues SET geom=ST_Reverse(geom) WHERE id=?',(digue,))
                with transaction(db):
                    # Chevauchement intermédiaire, limites communes cohérentes au COMMIT.
                    db.execute('UPDATE troncons_virtuels SET fin_m=500 WHERE id=?',(first,))
                    db.execute('UPDATE troncons_virtuels SET debut_m=500 WHERE id=?',(second,))
                self.assertEqual(reader.execute('SELECT id,ST_Length(geom) FROM qgis_troncons_virtuels_carte ORDER BY debut_m').fetchall(),
                                 [(first,500),(second,500)])
                with transaction(db):
                    db.execute('DELETE FROM troncons_virtuels')
                    db.execute('UPDATE digues SET geom=ST_Reverse(geom) WHERE id=?',(digue,))
                    sector(first, 0, 200)
                    sector(second, 800, 1000)
                self.assertEqual(reader.execute('SELECT ST_X(ST_StartPoint(geom)) FROM qgis_troncons_virtuels_carte WHERE id=?', (first,)).fetchone(),(1701000,))
                self.assertEqual(reader.execute('PRAGMA foreign_key_check').fetchall(),[])
