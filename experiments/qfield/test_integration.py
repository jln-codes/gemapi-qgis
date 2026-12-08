"""Recette du retour de collecte sur de vraies copies de Montagny et du GeoPackage."""
from contextlib import closing
from datetime import datetime
import hashlib
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from collecte import create_store
from import_collecte import LAYERS, ROOT, integrate
from plugin.gemapi_qgis.record import FIELDS, TARGETS, insert_prestation
from plugin.gemapi_qgis.spatialite import connect, transaction

GEOMETRIES = (
    "MULTIPOINT((833450.123456789 6508500),(833451 6508501))",
    "MULTILINESTRING((833450 6508500,833453 6508504),(833455 6508510,833461 6508518))",
    "MULTIPOLYGON(((833450 6508500,833454 6508500,833450 6508503,833450 6508500)),"
    "((833460 6508510,833468 6508510,833460 6508513,833460 6508510)))",
)
MEASURES = ((2, None, None), (None, 15.0, None), (None, None, 18.0))
CAPTURED = "2026-03-19T13:42:19.831+01:00"


class Integration(unittest.TestCase):
    def setUp(self):
        audits = ROOT / "audits"
        audits.mkdir(exist_ok=True)
        self.folder = TemporaryDirectory(dir=audits)
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.project = self.root / "terrain"
        self.project.mkdir()
        original = ROOT / "dist"
        self.path = self.project / "montagny.sqlite"
        shutil.copyfile(original / self.path.name, self.path)
        shutil.copytree(original / "photos", self.project / "photos")
        create_store(self.project)
        self.target = self.root / "intégration"
        with closing(connect(self.path, "Lecture", readonly=True)) as db:
            self.attrs = dict(zip(FIELDS, db.execute(f"SELECT {','.join(FIELDS)} FROM prestations LIMIT 1").fetchone()))
            self.parents = {family: db.execute(f"SELECT id FROM {family} ORDER BY id LIMIT 1").fetchone()[0]
                            for family in TARGETS}
        self.attrs.update(intitule="Recette terrain", date_debut="2026-03-19", date_fin="2026-03-20",
                          photo_1="photos/photo_4x3.jpg", photo_1_commentaire="Fiction", photo_2=None,
                          photo_2_commentaire=None, quantite="2.5", position="Indéfini", rive="Indéfinie")

    def gpkg(self):
        db = sqlite3.connect(self.project / "collecte.gpkg")
        db.enable_load_extension(True)
        db.load_extension("mod_spatialite")
        db.enable_load_extension(False)
        return db

    def feature(self, db, dim, family, **overrides):
        identifier = str(uuid4())
        attrs = dict(self.attrs, famille=family, parent_id=self.parents[family], id=identifier, capture_le=CAPTURED)
        attrs.update(overrides)
        table = tuple(LAYERS)[dim]
        db.execute(f"INSERT INTO {table} ({','.join(attrs)},geom) "
                   f"VALUES ({','.join('?' for _ in attrs)}, AsGPB(GeomFromText(?,2154)))",
                   (*attrs.values(), GEOMETRIES[dim]))
        return attrs["id"]

    def test_treize_familles_trois_dimensions(self):
        initials = hashlib.sha256(self.path.read_bytes()).digest()
        photo = self.project / "DCIM" / "terrain.jpg"
        photo.parent.mkdir()
        shutil.copyfile(self.project / "photos/photo_3x4.jpg", photo)
        with closing(self.gpkg()) as mobile, mobile:
            rows = {self.feature(mobile, i % 3, family, photo_2="DCIM/terrain.jpg",
                                 photo_2_commentaire="Après intervention"): (family, i % 3)
                    for i, family in enumerate(TARGETS)}
        result = integrate(self.project, self.target, "Recette d’intégration")
        self.assertEqual(set(result), set(rows))
        self.assertTrue(filecmp_photo(self.target / "photos/DCIM/terrain.jpg", photo))
        with closing(connect(self.target / self.path.name, "Contrôle", readonly=True)) as db:
            for uid, (family, dim) in rows.items():
                with self.subTest(family=family):
                    row = db.execute(
                        f"SELECT {TARGETS[family].fk},origine_mesures,capture_le,modifie_par,date_modification,"
                        "nombre_points,longueur_m,surface_m2,ST_SRID(geom),photo_2,photo_2_commentaire,"
                        "AsBinary(geom)=AsBinary(GeomFromText(?,2154)) FROM prestations WHERE id=?",
                        (GEOMETRIES[dim], uid)).fetchone()
                    self.assertEqual(row[:4], (self.parents[family], "Prestation", CAPTURED, "Recette d’intégration"))
                    self.assertNotEqual(row[4], CAPTURED)
                    self.assertIsNotNone(datetime.fromisoformat(row[4]).utcoffset())
                    self.assertEqual(row[5:], (*MEASURES[dim], 2154, "photos/DCIM/terrain.jpg", "Après intervention", 1))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM prestations").fetchone(), (113,))
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM _ecriture").fetchone(), (0,))
            with closing(connect(self.path, "Lecture", readonly=True)) as src:
                definition = "SELECT type,name,sql FROM sqlite_schema ORDER BY type,name"
                self.assertEqual(db.execute(definition).fetchall(), src.execute(definition).fetchall())
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).digest(), initials)
        with self.assertRaises(FileExistsError):
            integrate(self.project, self.target, "Recette")

    def test_changement_parent_et_refus_invalide(self):
        with closing(self.gpkg()) as db, db:
            uid = self.feature(db, 0, "digues", position="Berge", rive="Droite")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "Objet incompatible"):
                db.execute("UPDATE collecte_points SET famille='sites_terrestres' WHERE id=?", (uid,))
            db.execute("UPDATE collecte_points SET famille='sites_terrestres',parent_id=? WHERE id=?",
                       (self.parents["sites_terrestres"], uid))
        with closing(self.gpkg()) as reader:
            self.assertEqual(reader.execute("SELECT famille,parent_id,rive,position FROM collecte_points WHERE id=?",
                                            (uid,)).fetchone(),
                             ("sites_terrestres", self.parents["sites_terrestres"], "Indéfinie", "Indéfini"))

    def test_lot_invalide_non_publie(self):
        with closing(self.gpkg()) as db, db:
            uid = self.feature(db, 0, "cours_eau")
            self.feature(db, 1, "digues", id=uid)  # Collision entre deux couches.
        with self.assertRaisesRegex(ValueError, "Collision"):
            integrate(self.project, self.target, "Recette")
        self.assertFalse(self.target.exists())
        with closing(self.gpkg()) as db, db:
            db.execute("UPDATE collecte_lignes SET id=?,photo_1='../image.jpg'", (str(uuid4()),))
        with self.assertRaisesRegex(ValueError, "hors projet"):
            integrate(self.project, self.target, "Recette")
        self.assertFalse(self.target.exists())

    def test_capture_heritee_cote_bureau(self):
        with closing(connect(self.path, "Recette patrimoine")) as db:
            parent = self.parents["ah_stockage"]
            uid = insert_prestation(db, self.attrs, [("ah_stockage", parent)], None, srid=2154)
            snapshot = "SELECT AsBinary(geom),capture_le,surface_m2,origine_mesures FROM prestations WHERE id=?"
            with closing(connect(self.path, "Lecture", readonly=True)) as reader:
                original = reader.execute(snapshot, (uid,)).fetchone()
                self.assertEqual(original[::2], reader.execute(
                    "SELECT AsBinary(geom),ST_Area(geom) FROM ah_stockage WHERE id=?", (parent,)).fetchone())
                self.assertTrue(original[1])
                self.assertEqual(original[3], "Patrimoine de rattachement")
                with transaction(db):
                    db.execute("UPDATE ah_stockage SET geom=ST_Translate(geom,1,1,0) WHERE id=?", (parent,))
                self.assertNotEqual(reader.execute("SELECT AsBinary(geom) FROM ah_stockage WHERE id=?",
                                                   (parent,)).fetchone()[0], original[0])
                self.assertEqual(reader.execute(snapshot, (uid,)).fetchone(), original)
                self.assertEqual(reader.execute("PRAGMA foreign_key_check").fetchall(), [])


def filecmp_photo(dest, source):
    return dest.is_file() and dest.read_bytes() == source.read_bytes()


if __name__ == "__main__":
    unittest.main()
