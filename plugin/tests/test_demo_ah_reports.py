"""Rapports du patrimoine fictif de démonstration sur une copie indépendante de Montagny."""
from contextlib import closing
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.spatialite import connect, transaction

ROOT = Path(__file__).resolve().parents[2]


class DemoAhReports(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "montagny.sqlite"
        shutil.copyfile(os.environ.get("GEMAPI_RECETTE_MONTAGNY") or demo_directory() / "montagny.sqlite", path)
        self.db = connect(path, "Recette PDF")
        self.addCleanup(self.db.close)

    def test_memberships_and_snapshot(self):
        from gemapi_qgis.report_maps import location

        with transaction(self.db), closing(self.db.cursor()) as q:
            records = prepare_rows(q.execute(build_report_query({}, include_geometry=True)).fetchall())
            self.assertEqual(len(records), 100)
            self.assertEqual(len({record["id"] for record in records}), len(records))
            for parent, name in q.execute("SELECT id,designation FROM ah ORDER BY designation").fetchall():
                with self.subTest(name=name):
                    expected = {uid for uid, in q.execute(
                        "SELECT prestation_id FROM prestations__ah WHERE ah_id=?", (parent,))}
                    records = prepare_rows(q.execute(build_report_query({"ah": [parent]})).fetchall())
                    self.assertEqual({row["id"] for row in records}, expected)

            # Une prestation du cours d'eau touche la section. Seule sa FK définit son rattachement.
            uid = "d6dd30f8-d2d8-54bd-bc8d-6fd0f239139a"
            river, parent, section, shape = q.execute(
                """SELECT p.cours_eau_id,a.id,s.id,ST_StartPoint(s.geom_reference) FROM prestations p
                   JOIN ah a ON a.cours_eau_id=p.cours_eau_id JOIN ah_sections s ON s.ah_id=a.id
                   WHERE p.id=? ORDER BY s.id LIMIT 1""", (uid,)).fetchone()
            q.execute("UPDATE prestations SET geom=? WHERE id=?", (shape, uid))
            intersects, = q.execute("SELECT ST_Intersects(geom_reference,?) FROM ah_sections WHERE id=?",
                                    (shape, section)).fetchone()
            self.assertEqual(intersects, 1)
            rows = prepare_rows(q.execute(build_report_query({"cours_eau": [river]}, include_geometry=True)).fetchall())
            row, = [r for r in rows if r["id"] == uid]
            self.assertEqual((float(row["quantite"]), row["unite"]), (96, "m²"))
            self.assertEqual(location(row)[0][0], row["own_wkt"])
            for criterion, key in (("ah", parent), ("ah_sections", section)):
                rows = prepare_rows(q.execute(build_report_query({criterion: [key]})).fetchall())
                self.assertNotIn(uid, {r["id"] for r in rows})

            # L'axe du cours d'eau peut évoluer indépendamment des tracés historiques.
            section_before = q.execute("SELECT geom_reference,version FROM ah_sections WHERE id=?", (section,)).fetchone()
            q.execute("UPDATE cours_eau SET geom=ST_Translate(geom,1,0,0) WHERE id=?", (river,))
            section_after = q.execute("SELECT geom_reference,version FROM ah_sections WHERE id=?", (section,)).fetchone()
            self.assertEqual(section_before, section_after)
            self.assertEqual(q.execute("SELECT geom FROM prestations WHERE id=?", (uid,)).fetchone(), (shape,))

    @unittest.skipUnless(os.getenv("DEMO_AH_PDFS") == "1", "Génération PDF explicite")
    def test_pdf_100(self):
        from qgis.core import QgsApplication, QgsProject, QgsVectorLayer
        from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
        from gemapi_qgis.report_pdf import export_detailed_report
        from tempfile import TemporaryDirectory
        app = QgsApplication.instance() or QgsApplication([], False)
        app.initQgis()
        QgsProject.instance().setFileName(str(demo_directory() / "prestations_demo.qgz"))
        with transaction(self.db), closing(self.db.cursor()) as q, TemporaryDirectory(dir=ROOT / "audits") as folder:
            q.execute(build_report_query({}, include_geometry=True))
            records = prepare_rows(q.fetchall())
            self.assertEqual(len(records), 100)
            path = Path(folder) / "prestations.pdf"
            layer = QgsVectorLayer("Polygon?crs=EPSG:2154", "Fond de test", "memory")
            export_synthetic_portrait_report(records, {}, str(path), basemap_layer=layer)
            self.assertTrue(path.read_bytes().startswith(b"%PDF"))
            uid, parent = q.execute("""SELECT p.id,r.ah_id FROM prestations__ah r
                JOIN prestations p ON p.id=r.prestation_id WHERE p.ah_stockage_id IS NULL
                AND p.ah_ouvrage_id IS NULL AND p.ah_section_id IS NULL AND p.designation IS NOT NULL
                ORDER BY p.id LIMIT 1""").fetchone()
            q.execute(build_report_query({"ah": [parent]}, include_geometry=True))
            (row,) = [r for r in prepare_rows(q.fetchall()) if str(r["id"]) == uid]
            detail = Path(folder) / "prestation-indirecte.pdf"
            export_detailed_report([row], str(detail), export_dpi=90, _shared_basemap=layer)
            contents = subprocess.check_output(["pdftotext", "-layout", str(detail), "-"], text=True)
            self.assertIn(row["designation"].split(" — ")[0], " ".join(contents.split()))
            self.assertNotRegex(contents, r"(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
            self.assertEqual(len([p for p in contents.split("\f") if p.strip()]), 1)


if __name__ == "__main__":
    unittest.main()
