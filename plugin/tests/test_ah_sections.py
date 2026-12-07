"""Recette des commandes de digues et sections AH sur SpatiaLite."""

from contextlib import closing
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from gemapi_qgis.ah_sections import SectionStore
from gemapi_qgis.digues import DigueStore
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.spatialite_operations import Conflit

ROOT = Path(__file__).resolve().parents[2]


class HydroReferences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from model.generer import build
        folder = TemporaryDirectory(dir=ROOT / "audits")
        cls.addClassCleanup(folder.cleanup)
        cls.reference = build(Path(folder.name) / "montagny.sqlite", demo=True)

    def setUp(self):
        folder = TemporaryDirectory(dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "montagny.sqlite"
        shutil.copyfile(self.reference, self.path)
        self.db = connect(self.path, "Atelier hydraulique")
        self.addCleanup(self.db.close)
        self.sections = SectionStore(self.db)
        self.digues = DigueStore(self.db)
        self.course, self.ah = self.db.execute(
            "SELECT cours_eau_id,ah_id FROM ah_sections ORDER BY id LIMIT 1").fetchone()

    def test_sections_candidates_create_revalidate_and_delete(self):
        initial = self.db.execute("SELECT id FROM ah_sections ORDER BY id").fetchall()
        candidates = [row for (parent,) in self.db.executeSql("SELECT id FROM ah")
                      for row in self.sections.candidates(parent)]
        self.assertEqual(len(candidates), 2)
        self.assertTrue(all(length > 0 and wkt.startswith("LINESTRING")
                            for _, _, _, _, length, _, wkt in candidates))
        self.assertEqual(self.db.execute("SELECT id FROM ah_sections ORDER BY id").fetchall(), initial)

        wkt, signature = self.sections.preview(self.ah, self.course, .021, .034)
        identifier = self.sections.accept(self.ah, self.course, .021, .034, signature)
        self.assertEqual(self.sections.reference(identifier)[-2:], (1, "CONFORME"))
        with closing(connect(self.path, "Agent métier")) as other, transaction(other):
            other.execute("UPDATE ah_sections SET commentaire=? WHERE id=?", ("Commentaire conservé", identifier))
            other.execute("UPDATE cours_eau SET geom=ST_Translate(geom,0,1,0) WHERE id=?", (self.course,))
            other.execute("UPDATE cours_eau SET direction=1 WHERE id=?", (self.course,))
        self.assertEqual(self.sections.reference(identifier)[-1], "REFERENTIEL_MODIFIE")
        self.assertEqual(self.db.execute("SELECT AsWKT(geom_reference,17) FROM ah_sections WHERE id=?",
                                         (identifier,)).fetchone(), (wkt,))
        with self.assertRaises(Conflit):
            self.sections.revalidate(identifier, self.course, 1, .022, .040, signature)
        _, fresh = self.sections.preview(self.ah, self.course, .022, .040)
        self.assertEqual(self.sections.revalidate(identifier, self.course, 1, .022, .040, fresh),
                         identifier)
        self.assertEqual(self.db.execute("SELECT commentaire,valide_par FROM ah_sections WHERE id=?",
                                         (identifier,)).fetchone(), ("Commentaire conservé", self.db.actor))
        with self.assertRaises(Conflit):
            self.sections.delete(identifier, 1)
        self.sections.delete(identifier, 2)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_digue_and_repere_are_atomic_and_revision_checked(self):
        system, _ = self.digues.systems()[0]
        _, signature = self.digues.preview(self.course, .021, .034)
        reference = self.digues.save(None, None, "Digue test", "", "Nouvelle",
                                     self.course, "G", .021, .034, signature, system)
        original = self.digues.reference(reference)
        self.assertEqual(original[1], "Digue test")
        self.assertEqual(original[2], "")
        self.assertEqual(original[9], 1)
        with self.assertRaises(Conflit):
            self.digues.save(reference, original, "Échec", "", None,
                             self.course, "D", .023, .039, "0" * 32, system)
        self.assertEqual(self.digues.reference(reference), original)
        self.digues.save(reference, original, "Digue vérifiée", None, None,
                         self.course, "D", .023, .039, signature, system)
        revised = self.digues.reference(reference)
        self.assertEqual(revised[9], 2)
        with self.assertRaises(Conflit):
            self.digues.delete(reference, original)
        with transaction(self.db):
            self.db.execute("DELETE FROM digues_reperes WHERE id=?", (reference,))
        standalone = self.digues.reference(revised[0], by_digue=True)
        self.assertIsNone(standalone[12])
        self.assertEqual(standalone[10], "SANS_REPERE")
        with self.assertRaises(Conflit):
            self.digues.delete(reference, revised)
        self.digues.delete(standalone[0], standalone)
        self.assertEqual(self.db.execute("SELECT count(*) FROM digues WHERE id=?", (revised[0],)).fetchone(), (0,))
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_creer_digue_sans_repere_puis_lui_attribuer_un_repere(self):
        system, _ = self.digues.systems()[0]
        uid = self.digues.save(None, None, "Digue autonome", None, None, None, None, 0, 1, None, system)
        initial = self.digues.reference(uid, by_digue=True)
        self.assertIsNone(initial[12])
        _, signature = self.digues.preview(self.course, .021, .034)
        repere = self.digues.save(uid, initial, initial[1], None, None,
                                 self.course, "G", .021, .034, signature, system)
        self.assertNotEqual(uid, repere)
        self.assertEqual(self.digues.reference(repere)[0], uid)
        self.assertEqual(self.db.execute("SELECT geom FROM digues WHERE id=?", (uid,)).fetchone(), (None,))


if __name__ == "__main__":
    unittest.main()
