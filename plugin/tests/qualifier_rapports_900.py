"""Recette en lecture seule sur le Montagny 900, avec quatre PDF hors ligne."""
import argparse
from collections import Counter
import os
from pathlib import Path
import sys
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("base", type=Path)
parser.add_argument("projet", type=Path, help="QGZ dont le dossier contient les cinq JPEG dans photos/")
parser.add_argument("sortie", type=Path)
args = parser.parse_args()
args.sortie.mkdir(parents=True, exist_ok=True)
plugin_parent = Path(os.getenv("GEMAPI_PLUGIN_PARENT", Path(__file__).resolve().parents[1])).resolve()
sys.path.insert(0, str(plugin_parent))
os.environ["GEMAPI_QGIS_PROJECT_FILE"] = str(args.projet.resolve())
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from qgis.core import QgsApplication
from gemapi_qgis.report_analytics import analytics_pdf, visits, sector_balances
from gemapi_qgis.report_data import build_report_query, filter_option_queries, prepare_rows
from gemapi_qgis.report_pdf import export_detailed_report, photo_slots
from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
from gemapi_qgis.spatialite import connect

import gemapi_qgis
assert Path(gemapi_qgis.__file__).resolve().parent.parent == plugin_parent
app = QgsApplication([], False)
if os.environ.get("QGIS_PREFIX_PATH"):
    app.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
app.initQgis()
try:
    db = connect(args.base, "recette", readonly=True)
    for query in filter_option_queries(True, True).values():
        db.executeSql(query)
    rows = prepare_rows(db.executeSql(build_report_query({}, True)))
    assert len(rows) == len({row["id"] for row in rows}) == 100
    assert Counter(row["origine_mesures"] for row in rows) == {"Prestation": 88, "Patrimoine de rattachement": 12}
    found, missing, selected, illustrated = Counter(), [], [], set()
    for row in rows:
        take = False
        for status, path, _, reference, _ in photo_slots(row):
            if status == "available":
                found[path.name] += 1
                if path.name not in illustrated:
                    illustrated.add(path.name)
                    take = True
            elif status != "absent":
                assert "absente-test-pdf-" in reference, (reference, status)
                missing.append(reference)
                take = True
        if take:
            selected.append(row)
    assert sum(found.values()) == 85 and len(found) == 5, found
    assert len(set(missing)) == len(missing) == 20
    captures = [r for r in rows if r["origine_mesures"] == "Patrimoine de rattachement"]
    if captures[0] not in selected:
        selected.append(captures[0])
    observations = visits(db)
    balances = sector_balances(db)
    assert len(observations) == len({r["id"] for r in observations}) == 161
    assert sum(r["photos"] for r in observations) == 5
    assert any(not r["desordre_id"] for r in observations)
    assert len(balances) == 5
    db.close()
    fiches = args.sortie / "fiches.pdf"
    pages = export_detailed_report(selected, str(fiches), editor_name="Recette GEMAPI", map_background="sans")
    pdf_text = subprocess.check_output(["pdftotext", "-layout", str(fiches), "-"]).decode()
    assert pdf_text.count("Photographie indisponible") == 20
    assert "Patrimoine de rattachement" in pdf_text
    print(f"{pages} pages de fiches, {len(selected)} prestations, {found}, 20 images indisponibles.")
    sample = rows[:4] + captures[:1]
    result = export_synthetic_portrait_report(sample, {"groups": ("type",)}, str(args.sortie / "synthese.pdf"),
                                               map_background="sans")
    print("Synthèse", result)
    for kind, records in (("visits", observations), ("sectors", balances)):
        output = args.sortie / (kind + ".pdf")
        print(kind, len(records), analytics_pdf(kind, records, output), "pages")
        text = subprocess.check_output(["pdftotext", "-layout", str(output), "-"]).decode()
        assert ("Visite directe" if kind == "visits" else "Quantités déclarées") in text
finally:
    app.exitQgis()
