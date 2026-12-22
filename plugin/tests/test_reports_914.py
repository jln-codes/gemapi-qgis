"""Fiches et registres hors ligne, avec deux catégories de liens simultanées."""
from contextlib import closing
import gc
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unicodedata import normalize
import unittest

from qgis.core import QgsApplication, QgsProject
from qgis.PyQt.QtCore import QCoreApplication, QEvent

from plugin.gemapi_qgis.report_data import build_report_query, own_totals, prepare_rows
from plugin.gemapi_qgis.report_disorders import export_disorders
from plugin.gemapi_qgis.report_pdf import export_detailed_report
from plugin.gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.surveillance_report_data import prepare
from tests.model.test_prestations_objets_912 import Fixture, NEW_CAPTURE


def scenario(path):
    f = Fixture(path)
    with closing(f.db) as db:
        with transaction(db):
            point = f.objet("equipements_mesure", "POINT(120 80)")
            line = f.objet("cheminements", "LINESTRING(0 1,160 1)")
            first = f.objet("desordres", "POINT(3 5)")
            second = f.objet("desordres", "POINT(9 5)")
            db.execute("UPDATE desordres SET designation='Affaissement' WHERE id=?", (first,))
            db.execute("UPDATE desordres SET designation='Fissure' WHERE id=?", (second,))
            own = f.prestation()
            parent = f.prestation("LINESTRING(0 0,10 0)", origine="Patrimoine de rattachement")
            mixed = f.prestation()
            disorder = f.prestation()
            for uid, name in ((own, "Relevé de zone"), (parent, "Inspection complète"),
                              (mixed, "Contrôle des équipements"), (disorder, "Reprise locale")):
                db.execute("UPDATE prestations SET designation=? WHERE id=?", (name, uid))
                f.link(uid, point, contribute=int(uid == mixed))
                f.link(uid, line, "cheminement_id", contribute=int(uid == mixed))
                f.link(uid, first, "desordre_id", contribute=int(uid == disorder))
                f.link(uid, second, "desordre_id", contribute=0)
                if uid in (mixed, disorder):
                    f.capture(uid)
        # Évolution ultérieure de l’objet source. La carte et le métrage doivent
        # conserver le tracé historique de 160 mètres.
        with transaction(db):
            db.execute("""UPDATE cheminements SET geom_lignes=CastToMultiLinestring(
                GeomFromText('LINESTRING(0 1,60 1)',2154)) WHERE id=?""", (line,))
    return own, parent, mixed, disorder


def pdf_text(path):
    data = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"])
    return " ".join(normalize("NFKC", data.decode("utf-8")).split())


class Reports914(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication([], True)
        cls.app.initQgis()

    @classmethod
    def tearDownClass(cls):
        QgsProject.instance().clear()
        cls.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        gc.collect()
        cls.app.exitQgis()

    def test_links_and_sources(self):
        self.qualify(Path(self.enterContext(TemporaryDirectory())))

    def qualify(self, output):
        path = output / "fictif.sqlite"
        own, parent, mixed, disorder = scenario(path)
        with closing(connect(path, readonly=True)) as db:
            sheets = prepare_rows(db.execute(build_report_query({}, True, include_associations=True)))
            register = prepare_rows(db.execute(build_report_query({}, True)))
        self.assertEqual(len(sheets), 4)
        self.assertEqual(register, [{k: v for k, v in row.items()
                                    if k not in ("desordres_associes", "composants_associes")}
                                   for row in sheets])
        self.assertEqual(own_totals(register), (170, 100))
        self.assertEqual(sum(float(row["quantite"]) for row in register), 5)
        for row in sheets:
            self.assertEqual((row["nb_desordres"], row["nb_composants"]), (2, 2))
            expected = {own: 0, parent: 0, mixed: 2, disorder: 1}[row["id"]]
            self.assertEqual(row["nb_sources_associees"], expected)
            for key, source in (("desordres_associes", disorder), ("composants_associes", mixed)):
                self.assertEqual(sum(item["contribue_emprise"] for item in row[key]),
                                 expected if source == row["id"] else 0)
            if row["id"] == mixed:
                self.assertEqual(row["capture_le"], NEW_CAPTURE)
                self.assertEqual((row["own_points"], row["own_length"]), (1, 160))

        detail, summary = output / "prestations.pdf", output / "synthese.pdf"
        export_detailed_report(sheets, detail, map_background="sans")
        export_synthetic_portrait_report(register, {}, summary, map_background="sans")
        text, totals = pdf_text(detail), pdf_text(summary)
        for label in ("Géométrie propre", "provenance Prestation",
                      "provenance Patrimoine de rattachement", "provenance Objets associés"):
            self.assertNotIn(label, text)
            self.assertNotIn(label, totals)
        self.assertEqual(text.count("objets à rôle contributif"), 3)
        self.assertIn("Longueur cartographiée : 160,0 m", text)
        self.assertIn("Surface cartographiée : 100,0 m", text)
        self.assertIn("1,25", text)
        self.assertNotIn("Capture :", text)
        self.assertNotIn("Lien simple", text)
        self.assertNotIn("Affaissement", totals)
        self.assertEqual(totals.count("2 désordres, 2 composants"), 4)

        for detailed, name in ((True, "desordres.pdf"), (False, "registre.pdf")):
            items = prepare(path, {}, detailed=detailed)
            self.assertEqual(len(items), 2)
            self.assertTrue(all(not {"nb_prestations", "nb_emprises", "prestations_associees"}.intersection(row) for row in items))
            export_disorders(items, {}, "Digue fictive", output / name, detailed=detailed,
                             albums=False, map_background="sans")
            content = pdf_text(output / name)
            self.assertNotIn("Source de l’emprise", content)
            self.assertNotIn("Lien simple", content)
            self.assertNotIn("prestations liées", content)
            self.assertNotIn("Reprise locale", content)
