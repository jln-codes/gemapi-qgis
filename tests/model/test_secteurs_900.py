"""Découpage continu, référentiels et rattachements sur une base neuve."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.spatialite import EDITION, transaction
from tests.model.test_prestations_objets_912 import Fixture, POLYGON, uid


class Patrimoine(unittest.TestCase):
    def setUp(self):
        self.f = Fixture(Path(self.enterContext(TemporaryDirectory())) / "base.sqlite")
        self.db = self.enterContext(closing(self.f.db))

    def test_decoupage_transactionnel(self):
        db, digue = self.db, self.f.digue
        self.assertNotIn("fin_m", {r[1] for r in db.execute("PRAGMA table_xinfo(troncons_virtuels)")})
        for table in ("troncons_virtuels", "v_bornes_troncons", "qgis_troncons_virtuels_carte"):
            fields = {r[1] for r in db.execute(f"PRAGMA table_xinfo({table})")}
            self.assertFalse(fields & {"date_debut", "date_fin"})
            self.assertTrue({"id", "digue_id", "debut_m", "version", "cree_le", "date_modification"} <= fields)
        reader = self.enterContext(closing(self.f.reader()))

        def add(m):
            return db.execute("INSERT INTO troncons_virtuels(digue_id,debut_m) VALUES(?,?) RETURNING id",
                              (digue, m)).fetchone()[0]

        def bounds():
            return reader.execute("SELECT id,debut_m,fin_m,ST_Length(geom) "
                                  "FROM qgis_troncons_virtuels_carte ORDER BY debut_m").fetchall()

        with transaction(db):
            db.execute("UPDATE digues SET geom=GeomFromText('LINESTRING(0 0,1000 0)',2154)")
        for start in (1, -1, 1000, 1001, None):
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                add(start)
        with transaction(db):
            a, b, c = add(0), add(300), add(600)
        for start in (0, 300, 600, 1000, 1001, -1):
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                add(start)
        for key, start in ((a, 1), (b, 700), (c, 1000)):
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                db.execute("UPDATE troncons_virtuels SET debut_m=? WHERE id=?", (start, key))
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            db.execute("UPDATE digues SET geom=ST_Reverse(geom) WHERE id=?", (digue,))
        with transaction(db):
            db.execute("DELETE FROM troncons_virtuels WHERE id=?", (b,))
            self.assertEqual(len(bounds()), 3)
        self.assertEqual(bounds(), [(a, 0, 450, 450), (c, 450, 1000, 550)])
        with transaction(db):
            db.execute("UPDATE troncons_virtuels SET debut_m=500 WHERE id=?", (c,))
        self.assertEqual(bounds(), [(a, 0, 500, 500), (c, 500, 1000, 500)])
        with transaction(db):
            add(750)
            db.execute("DELETE FROM troncons_virtuels WHERE debut_m=750")
            db.execute("DELETE FROM troncons_virtuels WHERE id=?", (a,))
        self.assertEqual(bounds(), [(c, 0, 1000, 1000)])
        with transaction(db):
            db.execute("DELETE FROM troncons_virtuels")
            db.execute("UPDATE digues SET geom=ST_Reverse(geom) WHERE id=?", (digue,))
            add(0)
        self.assertEqual(reader.execute("SELECT ST_X(ST_StartPoint(geom)) FROM qgis_troncons_virtuels_carte"
                                        ).fetchone(), (1000,))
        with transaction(db):
            db.execute("DELETE FROM troncons_virtuels")
        self.assertEqual(bounds(), [])

    def test_reseaux(self):
        f, db = self.f, self.db
        fields = {r[3] for r in db.execute("PRAGMA foreign_key_list(reseaux_equipements)")}
        parents = {"digue_id": f.digue}
        if EDITION == "gemapi":
            parents["milieu_naturel_id"] = f.site
        else:
            self.assertNotIn("milieu_naturel_id", fields)
        with transaction(db):
            ah = uid()
            db.execute("INSERT INTO ah(date_debut,id,designation) VALUES('2024-01-01',?,'AH')", (ah,))
            for table, field, geom in (("ah_sections", "ah_section_id", "geom_reference"),
                                       ("ah_ouvrage", "ah_ouvrage_id", "geom"),
                                       ("ah_stockage", "ah_stockage_id", "geom")):
                parents[field] = uid()
                db.execute(f"INSERT INTO {table}(date_debut,id,ah_id,designation,{geom}) VALUES('2024-01-01',?,?,'A',GeomFromText(?,2154))",
                           (parents[field], ah, POLYGON if table == "ah_stockage" else "LINESTRING(0 0,1 0)"))
            for key, value in parents.items():
                db.execute(f"""INSERT INTO reseaux_equipements(date_debut,{key},nature_id,geom_points)
                               VALUES('2024-01-01',?,'PYL',GeomFromText('MULTIPOINT(1 1)',2154))""", (value,))
            for shape in ("MULTIPOINT(1 1,2 2)", "LINESTRING(0 0,1 1)", POLYGON):
                f.objet("reseaux_equipements", shape)
        self.assertEqual(fields, set(parents) | {"nature_id", "service_id", "implantation_id", "cote_id",
                                                "position_id", "cree_par", "modifie_par"})
        self.assertEqual(db.execute("SELECT designation FROM reseaux_equipements WHERE ah_section_id IS NOT NULL "
                                    "OR ah_ouvrage_id IS NOT NULL OR ah_stockage_id IS NOT NULL ORDER BY 1").fetchall(),
                         [("PYL-1",), ("PYL-2",), ("PYL-3",)])
        key, = db.execute("SELECT id FROM reseaux_equipements WHERE digue_id=? AND nature_id='PYL'",
                          (f.digue,)).fetchone()
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            db.execute("UPDATE reseaux_equipements SET ah_section_id=? WHERE id=?", (parents["ah_section_id"], key))
        for change in ("digue_id=NULL", "ah_section_id='x'", "service_id='ZZZ'", "nature_id=NULL",
                       "implantation_id='ZZZ'", "geom_lignes=GeomFromText('MULTILINESTRING((1 1,2 2))',2154)"):
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                db.execute(f"UPDATE reseaux_equipements SET {change} WHERE id=?", (key,))
        fk = "reseau_equipement_id"
        with transaction(db):
            d = f.objet("desordres", "POINT(1 1)", key, fk)
            obs = uid()
            db.execute("INSERT INTO observations(id,reseau_equipement_id,date_observation) VALUES(?,?,'2026-01-01')",
                       (obs, key))
            db.execute("INSERT INTO photos(observation_id,storage_key) VALUES(?,'medias/photo.jpg')", (obs,))
            for urgency, in db.execute("SELECT id FROM urgences"):
                db.execute("INSERT INTO observations(desordre_id,date_observation,urgence_id) VALUES(?,'2026-01-02',?)",
                           (d, urgency))
            direct = f.prestation("POINT(1 1)", parent=key, fk=fk, origine="Patrimoine de rattachement")
            p = f.prestation()
            link = f.link(p, key, fk)
            f.link(p, f.objet("cheminements", "LINESTRING(0 0,2 0)"), "cheminement_id")
            f.link(p, d, "desordre_id", contribute=0)
            f.capture(p)
        for urgency in ("RefUrgence:1", "RefUrgence:3", "RefUrgence:4", None):
            with self.assertRaises(sqlite3.IntegrityError), transaction(db):
                db.execute("UPDATE observations SET urgence_id=? WHERE id=?", (urgency, obs))
        before = f.row(p), f.row(direct)
        with transaction(db):
            db.execute("UPDATE reseaux_equipements SET digue_id=?,nature_id='CAN',service_id='TEL',"
                       "implantation_id='AER' WHERE id=?", (f.autre, key))
        self.assertEqual(db.execute("SELECT designation FROM reseaux_equipements WHERE id=?", (key,)).fetchone(),
                         ("PYL-1",))
        self.assertEqual(before, (f.row(p), f.row(direct)))
        self.assertEqual(db.execute("SELECT id FROM prestations_objets WHERE reseau_equipement_id=?", (key,)
                                    ).fetchone(), (link,))
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            db.execute("DELETE FROM reseaux_equipements WHERE id=?", (key,))
        self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
