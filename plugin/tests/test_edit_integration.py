"""Parcours écriture, lecture et révision du plugin sur la base de Montagny."""

from contextlib import closing
from decimal import Decimal
from pathlib import Path
import shutil
import sqlite3
import os
from tempfile import TemporaryDirectory
import unittest

from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.assistant import load_catalog
from gemapi_qgis.management import load_prestation
from gemapi_qgis.record import (FIELDS, LINKS, PrestationAbsente, delete_prestation,
                               insert_prestation, update_prestation)
from gemapi_qgis.report_data import build_report_query, measure_lines, prepare_rows
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.spatialite_operations import Conflit

ROOT = Path(__file__).resolve().parents[2]


class PrestationWrites(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "montagny.sqlite"
        shutil.copyfile(demo_directory() / "montagny.sqlite", self.path)
        with closing(connect(self.path, readonly=True)) as reader:
            self.actor = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()[0]
        self.db = connect(self.path, self.actor)
        self.addCleanup(self.db.close)
        self.values = dict(
            type_prestation_id=self.one("SELECT id FROM types_prestations LIMIT 1"),
            prestataire_id=self.one("SELECT id FROM prestataires LIMIT 1"),
            statut_id=self.one("SELECT id FROM statuts_prestations WHERE code='PLANIFIE'"),
            technicien_id=self.one("SELECT id FROM techniciens LIMIT 1"),
            date_debut="2027-01-02", date_fin="2027-01-18",
            quantite="2,500000000000000000001", unite="m",
            designation="Relevé de l’écluse d'Ouest")
        self.parent = self.one("SELECT id FROM ah_stockage LIMIT 1")
        self.attached = [("ah_stockage", self.parent)]

    def one(self, sql, *params):
        return self.db.execute(sql, params).fetchone()[0]

    def snapshot(self, identifier):
        row, links = load_prestation(self.db, identifier)
        fields = [*row[1:5], row[15], *row[5:10], row[21], row[17], row[18]]
        return row[14], dict(zip(FIELDS, fields)), [(family, uid) for family, uid, _ in links], row[10]

    def update(self, identifier, snapshot, changes, *, links=None, geometry=...):
        revision, old, parents, old_geometry = snapshot
        return update_prestation(self.db, identifier, revision, old, {**old, **changes}, parents,
                                 links or parents, old_geometry, old_geometry if geometry is ... else geometry, srid=2154)

    def test_create_update_delete_and_exact_decimal(self):
        identifier = insert_prestation(self.db, self.values, self.attached, None, srid=2154)
        snapshot = self.snapshot(identifier)
        self.assertEqual(Decimal(snapshot[1]["quantite"]), Decimal("2.500000000000000000001"))
        self.assertEqual(snapshot[2], self.attached)
        self.assertEqual(self.one("SELECT modifie_par FROM prestations WHERE id=?", identifier),
                         self.actor)
        self.assertEqual(self.one("SELECT technicien_id FROM prestations WHERE id=?", identifier),
                         self.values["technicien_id"])
        self.assertFalse(self.update(identifier, snapshot, {}))
        self.assertEqual(self.snapshot(identifier)[0], snapshot[0])

        course = self.one("SELECT id FROM cours_eau LIMIT 1")
        new_link = [("cours_eau", course)]
        self.assertTrue(self.update(identifier, snapshot, {"designation": "Vérifié"},
                                    links=new_link, geometry="LINESTRING(0 0,3 4)"))
        updated = self.snapshot(identifier)
        self.assertNotEqual(updated[0], snapshot[0])
        self.assertEqual(updated[2], new_link)
        self.assertEqual(self.one("SELECT longueur_m FROM prestations WHERE id=?", identifier), 5)
        with self.assertRaises(Conflit):
            self.update(identifier, snapshot, {"designation": "Édition périmée"})
        with self.assertRaises(Conflit):
            delete_prestation(self.db, identifier, snapshot[0])
        delete_prestation(self.db, identifier, updated[0])
        with self.assertRaises(PrestationAbsente):
            delete_prestation(self.db, identifier, updated[0])

    def test_external_writer_and_incomplete_writes_roll_back(self):
        identifier = insert_prestation(self.db, self.values, self.attached, None, srid=2154)
        snapshot = self.snapshot(identifier)
        second_actor = self.one("SELECT id FROM techniciens WHERE actif=1 AND id<>? ORDER BY id LIMIT 1", self.actor)
        with closing(connect(self.path, second_actor)) as other, transaction(other):
            other.execute("UPDATE prestations SET description=? WHERE id=?", ("Nouveau texte", identifier))
        with self.assertRaises(Conflit):
            self.update(identifier, snapshot, {"designation": "Édition périmée"})
        refreshed = self.snapshot(identifier)
        self.assertEqual(refreshed[1]["description"], "Nouveau texte")
        invalid = [("ah_stockage", "11111111-1111-4111-8111-111111111111")]
        with self.assertRaisesRegex((ValueError, sqlite3.IntegrityError), "géométrie|support|[Pp]atrimoine|FOREIGN KEY"):
            self.update(identifier, refreshed, {"designation": "Révision invalide"}, links=invalid)
        self.assertEqual(self.snapshot(identifier), refreshed)
        with self.assertRaisesRegex(ValueError, "texte de la géométrie"):
            self.update(identifier, refreshed, {"designation": "WKT invalide"}, geometry="INVALIDE")
        self.assertEqual(self.snapshot(identifier), refreshed)
        self.assertEqual(self.one("SELECT count(*) FROM _ecriture"), 0)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_assistant_catalogues_and_draft_without_own_geometry(self):
        catalog = load_catalog(self.db, "ah_stockage", for_interpretation=True)
        parent, name, context = catalog["patrimoine"][0]
        self.assertTrue(name and context)
        self.assertEqual(set(catalog["patrimoines"]),
                         set(LINKS))
        self.assertEqual(self.one("SELECT count(*) FROM prestations"), 100)
        identifier = insert_prestation(self.db, self.values, [("ah_stockage", parent)], None, srid=2154)
        records = prepare_rows(self.db.executeSql(build_report_query({"ah_stockage": [parent]}, True)))
        (record,) = [row for row in records if row["id"] == identifier]
        self.assertIsNotNone(record["own_wkt"])
        self.assertEqual(record["mode"], "PARENT")
        self.assertIsNone(record["origine_mesures"])
        self.assertIsNone(record["capture_le"])
        self.assertIn("Quantité déclarée : 2.500000000000000000001 m", measure_lines(record))

    def test_all_direct_attachments_and_business_uuid(self):
        for family in LINKS:
            with self.subTest(family=family):
                parent = self.one(f"SELECT id FROM {family} LIMIT 1")
                wkt = "MULTIPOINT((833450 6508500))" if family == "milieux_naturels" else "POINT(833450 6508500)"
                identifier = insert_prestation(self.db, self.values, [(family, parent)], wkt, srid=2154)
                revision, _, links, actual_wkt = self.snapshot(identifier)
                self.assertEqual(links, [(family, parent)])
                self.assertTrue(actual_wkt)
                delete_prestation(self.db, identifier, revision)


if __name__ == "__main__":
    unittest.main()
