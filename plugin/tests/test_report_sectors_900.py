"""Rejeu de l’exemple chiffré du contrat 08B et de la convention des bornes."""
from contextlib import closing
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import shutil
import unittest
from uuid import uuid4

from model.generer import build
from gemapi_qgis.report_analytics import sector_balances, visits
from gemapi_qgis.spatialite import connect, transaction


class Bilans(unittest.TestCase):
    def test_intersections_histoire_et_visite_directe(self):
        with tempfile.TemporaryDirectory() as folder:
            path = build(Path(folder) / "controle.sqlite", srid=3946)
            with closing(connect(path, "Auteur")) as db, closing(connect(path, "Lecteur", readonly=True)) as reader:
                with transaction(db):
                    db.execute("INSERT INTO systemes(designation) VALUES('SE')")
                    digue, = db.execute("INSERT INTO digues(systeme_endiguement_id,designation,geom) SELECT id,'D',"
                                        "GeomFromText('LINESTRING(1700000 5200000,1701000 5200000)',3946) FROM systemes RETURNING id").fetchone()
                    db.execute("INSERT INTO techniciens(nom) VALUES('Agent')")
                    db.execute("INSERT INTO prestataires(nom) VALUES('Equipe')")
                    db.execute("INSERT INTO observations(digue_id,date_observation,designation) VALUES(?,'2026-03-15','Visite directe')",(digue,))
                    sql = """INSERT INTO prestations(digue_id,geom,quantite,unite,date_debut,date_fin,origine_mesures,capture_le,
                        technicien_id,prestataire_id,type_prestation_id,statut_id)
                        SELECT ?,GeomFromText(?,3946),?,?,'2026-03-15','2026-03-15','Prestation','2026-03-15T12:00:00Z',
                        (SELECT id FROM techniciens LIMIT 1),(SELECT id FROM prestataires LIMIT 1),
                        (SELECT id FROM types_prestations LIMIT 1),(SELECT id FROM statuts_prestations LIMIT 1)"""
                    db.execute(sql, (digue,'LINESTRING(1700350 5200000,1700650 5200000)','320','m'))
                    db.execute(sql, (digue,'MULTIPOINT((1700400 5200000),(1701000 5200000))','2','u'))
                self.assertIsNone(visits(reader)[0]["desordre_id"])
                def cut(bounds):
                    with transaction(db):
                        db.execute("DELETE FROM troncons_virtuels")
                        db.executemany("INSERT INTO troncons_virtuels(id,digue_id,debut_m,fin_m) VALUES(?,?,?,?)",
                                       [(str(uuid4()),digue,a,b) for a,b in bounds])
                    summary, = sector_balances(reader)
                    sectors = summary.pop("secteurs")
                    return summary, [(s["count"],s["points"],s["longueur"]) for s in sectors]
                summary, sectors = cut([(0,400),(400,700),(700,1000)])
                self.assertEqual((summary["count"],summary["longueur"],summary["points"],summary["quantites"]),
                                 (2,300,2,{"m":"320","u":"2"}))
                self.assertEqual(sectors,[(1,0,50),(2,1,250),(1,1,0)])
                other, sectors = cut([(0,500),(500,1000)])
                self.assertEqual(summary,other)
                self.assertEqual(sectors,[(2,1,150),(2,1,150)])
                other, sectors = cut([(0,100),(900,1000)])
                self.assertEqual(summary,other)
                self.assertEqual(sectors,[(0,0,0),(1,1,0)])

                precision = "2.500000000000000000000000000001"
                with transaction(db):
                    db.execute(sql, (digue, "POINT(1700000 5200000)", precision, "kg"))
                single, = sector_balances(reader)
                self.assertEqual(single["quantites"]["kg"], precision)

                with transaction(db):
                    for amount in ("3.2e-29", "-0.200000000000000000000000000003"):
                        db.execute(sql, (digue, "POINT(1700000 5200000)", amount, "kg"))
                combined, = sector_balances(reader)
                expected = "2.300000000000000000000000000030"
                self.assertEqual(combined["quantites"]["kg"], expected)
                self.assertEqual(combined["quantites"]["m"], "320")
                # Le processus d’export utilisé par le panneau conserve tous les chiffres et l’unité.
                payload = Path(folder) / "secteurs.json"
                payload.write_text(json.dumps({"report_kind": "sectors", "records": [combined]}))
                output = Path(folder) / "secteurs.pdf"
                worker = Path(__file__).resolve().parents[1] / "gemapi_qgis/report_worker.py"
                subprocess.run([sys.executable, str(worker), str(payload), str(output)], check=True,
                               stdout=subprocess.PIPE)
                text = subprocess.check_output([shutil.which("pdftotext") or str(Path.home()/"AppData/Local/Programs/Git/mingw64/bin/pdftotext.exe"), "-enc", "UTF-8", "-layout", str(output), "-"], text=True, encoding="utf-8")
                self.assertIn(expected + " kg", text)
