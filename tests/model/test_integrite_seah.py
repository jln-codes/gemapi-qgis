"""Rejouer les contrats SQL communs sur le profil spécialisé, sans modifier Desktop."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from model.generer import export_sql
from model.profils import SEAH, identify, read_catalogue
from plugin.gemapi_qgis.database_builder import install_schema
from plugin.gemapi_qgis.spatialite import connect, create_technician, protect, transaction
from tests.model import test_contributions_914, test_integrite_913, test_prestations_mixtes_913
from tests.model.test_prestations_objets_912 import Fixture, POLYGON, uid


class SpecializedFixture(Fixture):
    def __init__(self, path, srid=2154):
        self.path, self.srid = path, srid
        sql = export_sql(path.with_suffix(".sql"), profile=SEAH, srid=srid)
        self.db = connect(path, create=True)
        try:
            install_schema(self.db, srid, schema=sql)
            if identify(self.db) != (SEAH, srid):
                raise ValueError("Profil inattendu")
            protect(self.db)
            self.actor = self.db.actor = create_technician(self.db, "Technicien fictif")
            self.seed(site=False)
        except BaseException:
            self.db.close()
            raise

    def reader(self):
        return read_catalogue(self.path)


class NativeWrites(test_integrite_913.NativeWrites):
    fixture = SpecializedFixture


class ControlledWrites(test_integrite_913.ControlledWrites):
    fixture = SpecializedFixture


class Contributions(test_contributions_914.Contributions):
    fixture = SpecializedFixture


class Associations(unittest.TestCase):
    # Reprise des seuls scénarios indépendants des services et requêtes Desktop.
    fixture = SpecializedFixture
    mixed = test_prestations_mixtes_913.Mixed.mixed
    test_mixed_ten_storage_crs = test_prestations_mixtes_913.Mixed.test_mixed_ten_storage_crs
    test_single_source_exact_and_null_dimensions = (
        test_prestations_mixtes_913.Mixed.test_single_source_exact_and_null_dimensions)
    test_two_dimensions_and_same_dimension_multifamily = (
        test_prestations_mixtes_913.Mixed.test_two_dimensions_and_same_dimension_multifamily)
    test_native_sql_cannot_skip_closure_or_forge_capture = (
        test_prestations_mixtes_913.Mixed.test_native_sql_cannot_skip_closure_or_forge_capture)
    test_direct_and_parent_capture = test_prestations_mixtes_913.Mixed.test_direct_and_parent_capture
    test_union_dimension_and_measure = test_prestations_mixtes_913.Mixed.test_union_dimension_and_measure
    test_admission_recapture_and_atomic_rollback = test_prestations_mixtes_913.Mixed.test_admission_recapture_and_atomic_rollback
    test_transfer_removal_and_deletions = test_prestations_mixtes_913.Mixed.test_transfer_removal_and_deletions
    test_three_dimensions_and_sources = test_prestations_mixtes_913.Mixed.test_three_dimensions_and_sources
    test_historical_capture_and_explicit_reassociation = (
        test_prestations_mixtes_913.Mixed.test_historical_capture_and_explicit_reassociation)
    test_invalid_shapes_and_forged_mixed_capture = (
        test_prestations_mixtes_913.Mixed.test_invalid_shapes_and_forged_mixed_capture)

    def setUp(self):
        self.temp = self.enterContext(TemporaryDirectory())
        self.f = self.fixture(Path(self.temp) / "seah.sqlite")
        self.db = self.enterContext(closing(self.f.db))

    def test_six_families(self):
        f, db = self.f, self.db
        with transaction(db):
            db.execute("INSERT INTO contour_administratif(id,geom) VALUES(1,CastToMultiPolygon(GeomFromText(?,2154)))",
                       (POLYGON,))
            ids = {
                "cheminements": f.objet("cheminements", "LINESTRING(0 0,1 0)"),
                "ouvrages_particuliers": f.objet("ouvrages_particuliers", "POINT(1 1)"),
                "desordres": f.objet("desordres", "POINT(1 1)"),
                "prestations": f.prestation(),
                "vegetation": uid(), "observations": uid(),
            }
            db.execute("""INSERT INTO vegetation(date_debut,id,digue_id,famille_vegetation,geom_points)
                          VALUES('2024-01-01',?,?,'HAIE',GeomFromText('MULTIPOINT(1 1)',2154))""", (ids["vegetation"], f.digue))
            db.execute("INSERT INTO observations(id,digue_id,date_observation) VALUES(?,?,'2026-01-02')",
                       (ids["observations"], f.digue))
            db.execute("INSERT INTO photos(observation_id,storage_key) VALUES(?,'medias/essai.jpg')",
                       (ids["observations"],))
        for table, key in ids.items():
            where = " WHERE id=?"
            revision = "date_modification" if table == "prestations" else "version"
            read = f"SELECT {revision},cree_par,modifie_par FROM {table}" + where
            before, *_ = db.execute(read, (key,)).fetchone()
            for fields, args in (("digue_id=NULL", ()), ("digue_id=?", (uid(),)), ("ah_section_id=?", (uid(),))):
                with self.subTest(table=table, fields=fields), self.assertRaises(sqlite3.IntegrityError), transaction(db):
                    db.execute(f"UPDATE {table} SET {fields}" + where, (*args, key))
            with transaction(db):
                db.execute(f"UPDATE {table} SET digue_id=?" + where, (f.autre, key))
            with closing(f.reader()) as reader:
                after, creator, actor = reader.execute(read, (key,)).fetchone()
                self.assertGreater(after, before)
                self.assertEqual((creator, actor), (f.actor, f.actor))
                self.assertEqual(reader.execute("SELECT parent_famille,parent_id FROM v_liens_patrimoine "
                                                "WHERE famille=? AND objet_id=?", (table, key)).fetchall(),
                                 [("digues", f.autre)])
        self.assertEqual(db.execute("SELECT designation FROM vegetation").fetchone(), ("Haie-1",))
        self.assertEqual(db.execute("SELECT surface_km2 FROM contour_administratif").fetchone(), (0.0001,))
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            db.execute("DELETE FROM observations")
        self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())

    def test_ah(self):
        db = self.db
        ah, section, storage = uid(), uid(), uid()
        with transaction(db):
            db.execute("INSERT INTO ah(date_debut,id,designation) VALUES('2024-01-01',?,'AH fictif')", (ah,))
            db.execute("""INSERT INTO ah_sections(date_debut,id,ah_id,designation,geom_reference)
                          VALUES('2024-01-01',?,?,'Section',GeomFromText('LINESTRING(0 0,10 0)',2154))""", (section, ah))
            db.execute("""INSERT INTO ah_stockage(date_debut,id,ah_id,designation,geom)
                          VALUES('2024-01-01',?,?,'Stockage',GeomFromText(?,2154))""", (storage, ah, POLYGON))
            for field, key in (("ah_section_id", section), ("ah_stockage_id", storage)):
                db.execute(f"""INSERT INTO vegetation(date_debut,{field},famille_vegetation,geom_points)
                               VALUES('2024-01-01',?,'HAIE',GeomFromText('MULTIPOINT(0 0)',2154))""", (key,))
            p = self.f.prestation(parent=storage, fk="ah_stockage_id", origine="Patrimoine de rattachement")
            v, = db.execute("SELECT id FROM vegetation WHERE ah_stockage_id=?", (storage,)).fetchone()
            self.f.link(p, v, "vegetation_id", contribute=0)
        self.assertEqual(db.execute("SELECT designation FROM vegetation ORDER BY designation").fetchall(),
                         [("Haie-1",), ("Haie-2",)])
        self.assertEqual(self.f.row(p)[4], 100)
        self.assertEqual(db.execute("SELECT prestation_id FROM prestations__ah").fetchall(), [(p,)])
