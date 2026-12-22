"""Choix par fiche, ordre métier et rendu des photographies sous PyQGIS."""
from contextlib import closing
import gc
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID

from qgis.core import QgsApplication, QgsProject
from qgis.PyQt.QtCore import QCoreApplication, QEvent

from plugin.gemapi_qgis.report_data import build_report_query, prepare_rows
from plugin.gemapi_qgis.report_dialog import ReportDialog
from plugin.gemapi_qgis.report_disorders import export_disorders
from plugin.gemapi_qgis.report_pdf import export_detailed_report
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.surveillance_report_data import prepare
from plugin.tests.test_reports_914 import pdf_text
from tests.model.test_prestations_objets_912 import Fixture, DAY


def populate(path):
    fixture = Fixture(path)

    def picture(number, parent, date, label, owner="observation_id"):
        key = f"photos/{number}.jpg"
        if number in (2, 6):
            shutil.copyfile(Path(__file__).resolve().parents[2] / "demo/photos/photo_4x3.jpg",
                            path.parent / key)
        db.execute(f"INSERT INTO photos(id,{owner},date_photo,commentaire,storage_key) VALUES(?,?,?,?,?)",
                   (str(UUID(int=number)), parent, date, label, key))

    def observe(disorder, day, comment):
        return db.execute("""INSERT INTO observations(desordre_id,date_observation,commentaire,suite_apporter_id)
            VALUES(?,?,?,'RefSuiteApporter:2') RETURNING id""", (disorder, day, comment)).fetchone()[0]

    (path.parent / "photos").mkdir()
    with closing(fixture.db) as db, transaction(db):
        service = fixture.prestation()
        db.execute("UPDATE prestations SET date_fin='2026-03-01' WHERE id=?", (service,))
        picture(3, service, "2026-03-01", "Ex aequo écartée", "prestation_id")
        picture(2, service, None, "Repli intervention", "prestation_id")
        picture(1, service, "2026-03-02", "Dernier relevé", "prestation_id")
        a = fixture.objet("desordres", "POINT(3 5)")
        b = fixture.objet("desordres", "POINT(7 5)")
        early = observe(a, "2026-01-15", "Contrôle initial")
        late = observe(a, DAY, "Contrôle suivant")
        picture(4, late, "2026-01-01", "Archive jointe")
        picture(5, late, None, "Repli observation")
        picture(6, early, "2026-02-02", "Vue récente")
        picture(7, observe(b, DAY, "Contrôle unique"), None, "Vue unique")
    return a, b


class Reports916(unittest.TestCase):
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

    def test_controls(self):
        iface = type("Interface", (), {"mainWindow": lambda self: None})()
        with patch.object(ReportDialog, "_load_options"):
            dialog = ReportDialog(iface)
            self.assertEqual(dialog.photoModeCombo.currentData(), 2)
            self.assertTrue(dialog.photoCountSpin.isHidden())
            dialog.configure_family("surveillance")
            self.assertEqual(dialog.photoModeCombo.currentData(), 2)
            dialog.photoModeCombo.setCurrentIndex(dialog.photoModeCombo.findData("custom"))
            self.assertFalse(dialog.photoCountSpin.isHidden())
            self.assertEqual(dialog.photoCountSpin.singleStep(), 2)
            dialog.photoCountSpin.setValue(5)
            with self.assertRaises(ValueError):
                dialog._photo_limit()
            dialog.photoCountSpin.setValue(4)
            self.assertEqual(dialog._photo_limit(), 4)
            dialog.reportKindCombo.setCurrentIndex(dialog.reportKindCombo.findData("synthetic"))
            self.assertTrue(dialog.photoCountSpin.isHidden())
            self.assertTrue(dialog.photoModeCombo.isHidden())
            dialog.reject()

    def test_photos(self):
        output = Path(self.enterContext(TemporaryDirectory()))
        self.qualify(output)

    def qualify(self, output):
        path = output / "photos.sqlite"
        a, b = populate(path)
        (output / "test.qgz").touch()
        self.enterContext(patch.dict(os.environ, {"GEMAPI_QGIS_PROJECT_FILE": str(output / "test.qgz")}))
        with closing(connect(path, readonly=True)) as db:
            for n in (0, 1, 2):
                sheets = prepare_rows(db.execute(build_report_query({}, True, photo_count=n)))
                self.assertEqual(len(sheets), 1)
                self.assertEqual(sheets[0]["photo_1"], "photos/1.jpg" if n else None)
                self.assertEqual(sheets[0]["photo_2"], "photos/2.jpg" if n == 2 else None)
                pdf = output / f"prestation-{n}.pdf"
                export_detailed_report(sheets, pdf, map_background="sans")
                text = pdf_text(pdf)
                self.assertEqual("Dernier relevé" in text, n >= 1)
                self.assertEqual("Repli intervention" in text, n == 2)
                self.assertEqual(text.count("Photographie indisponible"), int(n > 0))
                self.assertNotIn("Ex aequo écartée", text)
        for mode, keys in (("none", []), ("recent", [5, 6]), ("ends", [4, 6]), ("balanced", [5, 6]), ("all", [5, 4, 6])):
            rows = prepare(path, {}, detailed=True, photo_mode=mode, photo_count=2)
            history = {row["id"]: row["observations"] for row in rows}
            self.assertEqual(len(history[a]), 2)
            self.assertEqual([UUID(p["id"]).int for o in history[a] for p in o["photos"]], keys)
            self.assertEqual(len(history[b][0]["photos"]), int(mode != "none"))
            if keys:
                self.assertEqual(history[a][1]["photos"][0]["commentaire"], "Vue récente")
                self.assertIsNone(history[b][0]["photos"][0]["date_photo"])
            pdf = output / f"desordres-{mode}.pdf"
            export_disorders(rows, {}, "", pdf, detailed=True, albums=mode != "none", map_background="sans")
            text = pdf_text(pdf)
            self.assertEqual(text.count("Vue unique"), int(mode != "none"))
            self.assertEqual(text.count("Vue récente"), int(6 in keys))
            self.assertEqual(text.count("Repli observation"), int(5 in keys))
            self.assertEqual(text.count("Archive jointe"), int(4 in keys))
            self.assertIn("Contrôle initial", text)
            self.assertIn("Contrôle suivant", text)
            self.assertIn("Suite à apporter", text)
            self.assertEqual(text.count("Photographie indisponible"), len(keys))
        self.assertEqual(sum(len(o["photos"]) for r in prepare(
            path, {}, detailed=True, photo_mode="recent", photo_count=1) for o in r["observations"]), 2)
        with self.assertRaises(ValueError):
            prepare(path, {}, detailed=True, photo_mode="recent", photo_count=0)
