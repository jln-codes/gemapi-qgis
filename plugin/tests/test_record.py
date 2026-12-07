"""Validation métier des prestations avant écriture."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gemapi_qgis.record import LINKS, validate  # noqa: E402


PRESTATAIRE = "11111111-1111-1111-1111-111111111111"
OBJECT = "22222222-2222-2222-2222-222222222222"
TYPE = "33333333-3333-3333-3333-333333333333"
STATUT = "44444444-4444-4444-4444-444444444444"
TECHNICIEN = "55555555-5555-5555-5555-555555555555"
REQUIRED = {"type_prestation_id": TYPE, "prestataire_id": PRESTATAIRE,
            "statut_id": STATUT, "technicien_id": TECHNICIEN,
            "date_debut": "2026-10-29",
            "date_fin": "2026-10-30"}


class RecordTests(unittest.TestCase):
    def test_section_accepts_snapshot_or_own_geometry(self):
        links = [("ah_sections", OBJECT)]
        self.assertEqual(validate(REQUIRED, links)[1], links)
        values = {**REQUIRED, "position": "Berge", "rive": "Gauche"}
        self.assertEqual(validate(values, links, "POINT(0 0)")[1], links)
        for other in ("cours_eau", "digues", "ah_stockage", "ah_ouvrage", "sites_terrestres", "vegetation"):
            with self.subTest(other=other), self.assertRaises(ValueError):
                validate(values, links + [(other, OBJECT)], "POINT(0 0)")

    def test_required_fields_and_association(self):
        for values, links in (({}, []), ({"intitule": "Travaux"}, [("ah_stockage", OBJECT)]),
                              (REQUIRED, [])):
            with self.assertRaises(ValueError):
                validate(values, links)

    def test_date_order_and_quantity(self):
        values = {**REQUIRED, "date_fin": "2026-10-28"}
        with self.assertRaisesRegex(ValueError, "date de fin"):
            validate(values, [("ah_stockage", OBJECT)], "POINT(0 0)")
        values["date_fin"] = ""
        values["quantite"] = "NaN"
        with self.assertRaisesRegex(ValueError, "obligatoires"):
            validate(values, [("ah_stockage", OBJECT)], "POINT(0 0)")

    def test_decimal_and_deduplication(self):
        values = {**REQUIRED, "intitule": "L'étang", "quantite": "12,5"}
        validated, links = validate(values, [("ah_stockage", OBJECT), ("ah_stockage", OBJECT)])
        self.assertEqual(validated["quantite"], "12.5")
        self.assertEqual(validated["intitule"], "L'étang")
        self.assertEqual(links, [("ah_stockage", OBJECT)])

    def test_rejects_unknown_category_and_nul(self):
        values = dict(REQUIRED)
        with self.assertRaises(ValueError):
            validate(values, [("inconnue", OBJECT)], "POINT(0 0)")
        values["description"] = "abc\x00def"
        with self.assertRaises(ValueError):
            validate(values, [("ah_stockage", OBJECT)], "POINT(0 0)")

    def test_attachment_mappings(self):
        values = dict(REQUIRED)
        for category, foreign_key in (
            ("ah_stockage", "ah_stockage_id"),
            ("ah_ouvrage", "ah_ouvrage_id"),
            ("cours_eau", "cours_eau_id"),
            ("digues", "digue_id"),
            ("sites_terrestres", "site_terrestre_id"),
            ("vegetation", "vegetation_id"),
            ("ouvrages_particuliers", "ouvrage_particulier_id"),
            ("cheminements", "cheminement_id"),
            ("parties_physiques", "partie_physique_id"),
            ("structures_constitutives", "structure_id"),
            ("equipements_mesure", "equipement_mesure_id"),
            ("ouvrages_hydrauliques", "ouvrage_hydraulique_id"),
            ("ah_sections", "ah_section_id"),
        ):
            self.assertEqual(LINKS[category], ("prestations", foreign_key))

    def test_category_and_position_rules(self):
        with self.assertRaisesRegex(ValueError, "Une seule catégorie"):
            validate(REQUIRED, [("cours_eau", OBJECT), ("ah_stockage", OBJECT)], "POINT(0 0)")
        with self.assertRaisesRegex(ValueError, "nécessite un cours d'eau"):
            validate({**REQUIRED, "position": "Berge"},
                         [("ah_stockage", OBJECT)], "POINT(0 0)")
        with self.assertRaisesRegex(ValueError, "Position inconnue"):
            validate({**REQUIRED, "position": "Amont"}, [], "POINT(0 0)")
        values, _ = validate({**REQUIRED, "position": "Crête"}, [("cours_eau", OBJECT)], "POINT(0 0)")
        self.assertEqual(values["position"], "Crête")

    def test_single_patrimony_including_zones(self):
        second = "66666666-6666-6666-6666-666666666666"
        for family in ("cours_eau", "digues", "ah_stockage", "ah_ouvrage", "vegetation"):
            with self.subTest(family=family), self.assertRaisesRegex(ValueError, "seul"):
                validate(REQUIRED, [(family, OBJECT), (family, second)],
                         None if family == "vegetation" else "POINT(0 0)")

    def test_vegetation_supports_reference_or_own_geometry(self):
        self.assertEqual(validate(REQUIRED, [("vegetation", OBJECT)])[1], [("vegetation", OBJECT)])
        for geometry in ("POINT(0 0)", "LINESTRING(0 0,1 1)",
                         "POLYGON((0 0,1 0,1 1,0 0))", "MULTIPOINT((0 0),(1 1))"):
            with self.subTest(geometry=geometry):
                validate(REQUIRED, [("vegetation", OBJECT)], geometry)

    def test_rattachement_obligatoire_et_geometrie(self):
        values = dict(REQUIRED)
        point = "Point (700000 6600000)"
        with self.assertRaisesRegex(ValueError, "rattachement patrimonial"):
            validate(values, [], point)
        self.assertEqual(validate(values, [("ah_stockage", OBJECT)], point)[1], [("ah_stockage", OBJECT)])
        self.assertEqual(validate(values, [("ah_stockage", OBJECT)])[1], [("ah_stockage", OBJECT)])
        self.assertEqual(validate(values, [("cours_eau", OBJECT)])[1], [("cours_eau", OBJECT)])


if __name__ == "__main__":
    unittest.main()
