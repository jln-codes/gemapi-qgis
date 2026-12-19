"""Comparer les catalogues neufs, leurs données de référence et les métadonnées spatiales."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from model.generer import MODEL, build, export_sql
from model.profils import GEMAPI, SEAH, identify, profile_sql, read_catalogue, specialise
from plugin.gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
from plugin.gemapi_qgis.database_builder import SCHEMA, statements
from plugin.gemapi_qgis.spatialite import connect
from tests.model.test_referentiels_920 import COUNTS


RESOURCES = {
    "schema.sql": "f4a6aab287f4953d7fbc1c6909e180ea2e2c18c9ca3267eda8bc38b221aa07d1",
    "referentiels_920.csv": "33f2ea78d3051c398e61f0f31c684bd23a9e2dbab308d6a7240e7aa178858a69",
    "correspondances_916_920.csv": "b7f0cdabca2efb8217bf30641367d48c2974c3ef5bc407a5ed85cc9917f77621",
    "correspondances_sirs_v2_920.csv": "3f3f47586d5ef3f54f1e00156f3fe27facb038f21ce19f1e319803f3c5dcf098",
    "catalogue.sha256": "3f80e2306681bbeb27d2c2a1f738dee0dd618a07d95555f34f731786692df7c4",
}
FORBIDDEN = re.compile("milieux[ _]naturels|milieu[ _]naturel|bassin_hydrographique", re.I)
CHILDREN = {"cheminements", "vegetation", "ouvrages_particuliers", "reseaux_equipements", "prestations", "observations", "desordres"}


def objects(db):
    return {name: (kind, table, sql) for kind, name, table, sql in db.execute(
        "SELECT type,name,tbl_name,sql FROM sqlite_schema")}


class Profiles(unittest.TestCase):
    def test_resources(self):
        for name, digest in RESOURCES.items():
            self.assertEqual(sha256((MODEL / name).read_bytes()).hexdigest(), digest, name)

    def test_input_guards(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        out = folder / "base.sqlite"
        for options in (dict(profile="autre"), dict(profile=SEAH, demo=True), dict(profile=SEAH, srid=4326)):
            with self.assertRaises(ValueError):
                build(out, **options)
            self.assertFalse(out.exists())
        out.write_bytes(b"intact")
        for generate in (export_sql, build):
            with self.assertRaises(FileExistsError):
                generate(out, profile=SEAH)
            self.assertEqual(out.read_bytes(), b"intact")
        with self.assertRaises(ValueError):
            specialise(s.replace(" OR milieu_naturel_id IS NOT NULL", "") for s in statements(SCHEMA))
        with self.assertRaises(ValueError):
            specialise([*statements(SCHEMA), "CREATE VIEW err AS SELECT * FROM milieux_naturels;"])

    def test_sql_and_identity(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        for profile, app_id, other in ((GEMAPI, 1195724097, 1397047624), (SEAH, 1397047624, 1195724097)):
            with self.subTest(profile=profile), closing(connect(folder/profile, create=True)) as db:
                script = export_sql(folder/(profile+".sql"), profile=profile, srid=3950)
                db.executescript(script.read_text(encoding="utf-8"))
                self.assertEqual(identify(db), (profile, 3950))
                self.assertEqual(db.execute("PRAGMA application_id").fetchone(), (app_id,))
                db.execute(f"PRAGMA application_id={other}")
                with self.assertRaises(ValueError):
                    identify(db)
                db.execute(f"PRAGMA application_id={app_id}")
                db.execute("DROP TRIGGER verifier_emprise_insert")
                with self.assertRaises(ValueError):
                    identify(db)

    def test_storage_crs(self):
        self.assertEqual(set(QUALIFIED_BUSINESS_CRS), {2154, *range(3942, 3951)})
        for srid in QUALIFIED_BUSINESS_CRS:
            with self.subTest(srid=srid), TemporaryDirectory() as tmp:
                original = SCHEMA.read_text(encoding="utf-8").replace("/*storage_srid*/2154", str(srid))
                self.assertEqual(profile_sql(GEMAPI, srid), original)
                sql = profile_sql(SEAH, srid)
                self.assertEqual(sql, profile_sql(SEAH, srid))
                self.assertNotRegex(sql, FORBIDDEN)
                full = build(Path(tmp)/"complete.sqlite", srid=srid)
                reduced = build(Path(tmp)/"specialisee.sqlite", profile=SEAH, srid=srid)
                with self.assertRaisesRegex(ValueError, "GEMAPI"):
                    connect(reduced, readonly=True)
                with closing(connect(full, readonly=True)) as a, closing(read_catalogue(reduced)) as b:
                    self.assertEqual(identify(a), (GEMAPI, srid))
                    self.assertEqual(identify(b), (SEAH, srid))
                    self.compare(a, b)

    def compare(self, a, b):
        old, new = objects(a), objects(b)
        self.assertFalse(new.keys() - old.keys())
        self.assertEqual(old.keys() - new.keys(), {n for n in old if FORBIDDEN.search(n)})
        self.assertNotRegex(str(new), FORBIDDEN)
        self.assertEqual({n for n in new if old[n] != new[n]},
                         {n for n in new if FORBIDDEN.search(str(old[n]))})
        tables = {n for n, (kind, _, sql) in new.items() if kind == "table" and sql.endswith("STRICT")}
        self.assertEqual(len(tables), 49)
        self.assertIn("contour_administratif", tables)
        self.assertEqual(len(old)-len(new), 46)
        self.assertEqual(sum(new[k] != old[k] for k in new), 26)
        for table in sorted(tables):
            fields = f"PRAGMA table_xinfo({table})"
            fks = f"PRAGMA foreign_key_list({table})"
            before = [r[1:] for r in a.execute(fields)]
            after = [r[1:] for r in b.execute(fields)]
            self.assertEqual(after, [r for r in before if r[0] != "milieu_naturel_id"], table)
            self.assertEqual(len(before)-len(after), int(table in CHILDREN))
            self.assertCountEqual([r[1:] for r in a.execute(fks) if r[2] != "milieux_naturels"],
                                  [r[1:] for r in b.execute(fks)], table)
        # Les vues en SELECT * changent de projection sans changer de DDL.
        for name, (kind, _, _) in new.items():
            if kind == "view":
                query = f'PRAGMA table_xinfo("{name}")'
                self.assertEqual([r[1:] for r in b.execute(query)],
                                 [r[1:] for r in a.execute(query) if r[1] != "milieu_naturel_id"], name)
        for name, count in COUNTS.items():
            query = f"SELECT * FROM {name} ORDER BY id"
            expected = a.execute(query).fetchall()
            self.assertEqual(len(expected), count)
            self.assertEqual(b.execute(query).fetchall(), expected, name)
        for db, columns, indexes in ((a, 37, 32), (b, 35, 31)):
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM geometry_columns").fetchone(), (columns,))
            idx = db.execute("SELECT f_table_name, f_geometry_column FROM geometry_columns "
                             "WHERE spatial_index_enabled=1").fetchall()
            self.assertEqual(len(idx), indexes)
            # CheckSpatialIndex effectue des écritures de contrôle sous SpatiaLite 5.
            # Les connexions de relecture restent strictement en lecture seule.
            with closing(sqlite3.connect(":memory:")) as copy:
                db.backup(copy)
                copy.enable_load_extension(True)
                copy.load_extension("mod_spatialite")
                copy.enable_load_extension(False)
                for pair in idx:
                    self.assertEqual(copy.execute("SELECT CheckSpatialIndex(?,?)", pair).fetchone(), (1,), pair)
            for view, in db.execute("SELECT name FROM sqlite_schema WHERE type='view'"):
                db.execute(f'SELECT * FROM "{view}" LIMIT 0')
        for name in new:
            if "geometry_columns" in name and new[name][0] == "table":
                query = f'SELECT * FROM "{name}"'
                self.assertCountEqual([r for r in a.execute(query) if not FORBIDDEN.search(str(r))],
                                      b.execute(query).fetchall(), name)
        self.assertNotRegex(str(b.execute("SELECT * FROM spatialite_history").fetchall()), FORBIDDEN)
