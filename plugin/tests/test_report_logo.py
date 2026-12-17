"""Qualifier le rendu du logo dans les cinq modèles PDF."""

from contextlib import closing
from datetime import datetime
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from qgis.core import QgsApplication, QgsExpression
from qgis.PyQt.QtGui import QImage, QImageReader

from gemapi_qgis import report_logo
from gemapi_qgis.date_display import display_timestamp, timestamp_expression
from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.report_disorders import export_disorders
from gemapi_qgis.report_pdf import export_detailed_report, export_synthetic_report
from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance_report_data import prepare
from plugin.tools.demo_reference import demo_directory


class ReportLogo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication([], False)
        cls.app.initQgis()

    def test_timestamp_at_local_time_without_seconds(self):
        value = "2026-12-17T14:32:59.234567+01:00"
        expected = datetime.fromisoformat(value).astimezone().strftime("%d/%m/%Y à %H:%M")
        self.assertEqual(display_timestamp(value), expected)
        expression = QgsExpression(timestamp_expression("instant").replace('"instant"', f"'{value}'"))
        self.assertEqual(expression.evaluate(), expected)

    def test_logo_in_each_pdf(self):
        source = demo_directory() / "montagny.sqlite"
        with closing(connect(source, readonly=True)) as db:
            records = prepare_rows(db.execute(build_report_query({}, include_geometry=True, photo_count=0)))
        sample = records[:1]
        sample[0].update(date_debut="2026-12-17", date_fin="2026-12-17")
        faults = prepare(source, {}, detailed=True)[:1]
        with TemporaryDirectory() as work:
            folder = Path(work)
            selected = folder / "portrait.png"
            image = QImage(133, 217, QImage.Format_RGB32)
            image.fill(0xFF4682B4)
            self.assertTrue(image.save(str(selected)))
            saved = folder / "profil" / "logo-rapports"
            with patch.object(report_logo, "profile_logo", return_value=saved):
                self.assertEqual(QImageReader(str(report_logo.DEFAULT_LOGO)).size().width(), 1200)
                report_logo.save_logo(selected)
                self.assertEqual(saved.read_bytes(), selected.read_bytes())
                invalid = folder / "invalide.png"
                invalid.write_bytes(b"Image illisible")
                with self.assertRaises(ValueError):
                    report_logo.save_logo(invalid)
                self.assertEqual(saved.read_bytes(), selected.read_bytes())
                outputs = {
                    "prestation": lambda dst: export_detailed_report(sample, dst, map_background="sans"),
                    "synthese": lambda dst: export_synthetic_report(sample, {}, "", [], dst),
                    "registre": lambda dst: export_synthetic_portrait_report(sample, {}, dst, map_background="sans")[0],
                    "desordre": lambda dst: export_disorders(faults, {}, "", dst, detailed=True, albums=False,
                                                            map_background="sans"),
                    "suivi": lambda dst: export_disorders(faults, {}, "", dst, detailed=False, albums=False,
                                                         map_background="sans"),
                }
                for name, export in outputs.items():
                    with self.subTest(name=name):
                        path = folder / (name + ".pdf")
                        self.assertGreater(export(str(path)), 0)
                        images = subprocess.check_output(["pdfimages", "-list", str(path)], text=True)
                        # Le logo conserve sa résolution et ses proportions dans le PDF.
                        logo = [line.split() for line in images.splitlines() if line.split()[3:5] == ["133", "217"]]
                        self.assertTrue(logo, images)
                        for row in logo:
                            self.assertLessEqual(abs(int(row[12]) - int(row[13])), 1, row)
                        if name == "prestation":
                            text = subprocess.check_output(["pdftotext", str(path), "-"], text=True)
                            self.assertIn("17/12/2026", text)


if __name__ == "__main__":
    unittest.main()
