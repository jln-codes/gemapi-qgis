"""Rapports du patrimoine fictif de démonstration sur une base neuve du cluster de test."""
from contextlib import closing
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.spatialite import connect, transaction

ROOT = Path(__file__).resolve().parents[2]


class DemoAhReports(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=ROOT / "audits")
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "montagny.sqlite"
        shutil.copyfile(os.environ.get("GEMAPI_RECETTE_MONTAGNY", ROOT / "dist/montagny.sqlite"), path)
        self.db = connect(path, "Recette PDF")
        self.addCleanup(self.db.close)

    def indirect(self, cursor):
        # La géométrie de ce témoin croise une section dans la transaction du test.
        uid = "d6dd30f8-d2d8-54bd-bc8d-6fd0f239139a"
        cursor.execute("""SELECT p.cours_eau_id, s.ah_id, s.id
                           FROM prestations p JOIN ah_sections s USING(cours_eau_id)
                           WHERE p.id=? AND p.ah_stockage_id IS NULL AND p.ah_ouvrage_id IS NULL""", (uid,))
        river, parent, section = cursor.fetchone()
        cursor.execute("""UPDATE prestations AS p SET geom=ST_Translate(p.geom,
            ST_X(anchor)-ST_X(ST_PointOnSurface(p.geom)), ST_Y(anchor)-ST_Y(ST_PointOnSurface(p.geom)),0)
            FROM (SELECT ST_Line_Interpolate_Point(ST_LineMerge(geom_reference),0.5) anchor
                  FROM ah_sections WHERE id=?) s WHERE p.id=?""", (section, uid))
        return uid, river, parent

    def test_memberships_and_snapshot(self):
        with transaction(self.db), closing(self.db.cursor()) as q:
            q.execute(build_report_query({}, include_geometry=True))
            records = prepare_rows(q.fetchall())
            self.assertEqual(len(records), len({r["id"] for r in records}))
            self.assertEqual(len(records), 100)
            q.execute("SELECT id,nom FROM ah ORDER BY nom")
            for uid, name in q.fetchall():
                with self.subTest(name=name):
                    q.execute("""SELECT prestation_id FROM prestations__ah WHERE ah_id=?
                                 UNION SELECT p.id FROM prestations p JOIN ah_sections_carte s USING(cours_eau_id)
                                 WHERE s.ah_id=? AND s.etat_reference='CONFORME' AND s.cours_eau_qualifie
                                 AND ST_Intersects(p.geom,s.geom_reference)=1""", (uid, uid))
                    expected = {r[0] for r in q.fetchall()}
                    # Inclure les prestations sur les composants portés par un ouvrage, stockage ou section AH.
                    from gemapi_qgis.linked_objects import SUPPORTS
                    from gemapi_qgis.record import TARGETS
                    for component, supports in SUPPORTS.items():
                        for support in set(supports) & {"ah_ouvrage", "ah_stockage", "ah_sections"}:
                            q.execute(f"SELECT p.id FROM prestations p JOIN {component} c ON c.id=p.{TARGETS[component].fk} "
                                      f"JOIN {support} s ON s.id=c.{TARGETS[support].fk} WHERE s.ah_id=?", (uid,))
                            expected.update(row[0] for row in q.fetchall())
                    q.execute(build_report_query({"ah":[str(uid)]}, include_geometry=True))
                    self.assertEqual({str(r["id"]) for r in prepare_rows(q.fetchall())}, expected)
            from gemapi_qgis.report_maps import location
            uid, river, parent = self.indirect(q)
            for scope in ({"cours_eau": [river]}, {"ah": [parent]}):
                q.execute(build_report_query(scope, include_geometry=True))
                (row,) = [r for r in prepare_rows(q.fetchall()) if str(r["id"]) == uid]
                self.assertEqual((float(row["quantite"]), row["unite"]), (96, "m²"))
                self.assertEqual(location(row)[0][0], row["own_wkt"])
            for family in ("ah_stockage", "ah_ouvrage"):
                q.execute("SELECT id FROM " + family + " WHERE ah_id=?", (parent,))
                children = [r[0] for r in q.fetchall()]
                self.assertTrue(children)
                q.execute(build_report_query({family: children}, include_geometry=True))
                self.assertNotIn(uid, {str(r["id"]) for r in prepare_rows(q.fetchall())})
            q.execute("SELECT id,cours_eau_id,geom_cours_eau_signature FROM ah_sections ORDER BY id LIMIT 1")
            section, river, signature = q.fetchone()
            q.execute("UPDATE cours_eau SET geom=ST_Translate(geom,1,0,0) WHERE id=?", (river,))
            q.execute("SELECT etat_reference,geom_cours_eau_signature FROM ah_sections_carte WHERE id=?", (section,))
            self.assertEqual(q.fetchone(), ("REFERENTIEL_MODIFIE",signature))

    @unittest.skipUnless(os.getenv("DEMO_AH_PDFS") == "1", "Génération PDF explicite")
    def test_pdf_100(self):
        from qgis.core import QgsApplication, QgsProject, QgsVectorLayer
        from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
        from gemapi_qgis.report_pdf import export_detailed_report
        from tempfile import TemporaryDirectory
        app = QgsApplication.instance() or QgsApplication([], False)
        app.initQgis()
        QgsProject.instance().setFileName(str(ROOT / "dist/prestations_demo.qgz"))
        with transaction(self.db), closing(self.db.cursor()) as q, TemporaryDirectory(dir=ROOT / "audits") as folder:
            q.execute(build_report_query({}, include_geometry=True))
            records = prepare_rows(q.fetchall())
            self.assertEqual(len(records), 100)
            path = Path(folder) / "prestations.pdf"
            layer = QgsVectorLayer("Polygon?crs=EPSG:2154", "Fond de test", "memory")
            export_synthetic_portrait_report(records, {}, str(path), basemap_layer=layer)
            self.assertTrue(path.read_bytes().startswith(b"%PDF"))
            uid, _, parent = self.indirect(q)
            q.execute(build_report_query({"ah": [parent]}, include_geometry=True))
            (row,) = [r for r in prepare_rows(q.fetchall()) if str(r["id"]) == uid]
            detail = Path(folder) / "prestation-indirecte.pdf"
            export_detailed_report([row], str(detail), export_dpi=90, _shared_basemap=layer)
            contents = subprocess.check_output(["pdftotext", "-layout", str(detail), "-"], text=True)
            self.assertIn("reconnaissance indirecte", contents)
            self.assertNotRegex(contents, r"(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
            self.assertEqual(len([p for p in contents.split("\f") if p.strip()]), 1)


if __name__ == "__main__":
    unittest.main()
