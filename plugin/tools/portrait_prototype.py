"""Render the experimental portrait report from the 12 original 2026 demo records."""

import argparse
import sys
from pathlib import Path

from qgis.core import QgsApplication

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin"))
from gemapi_app.report_pdf import export_detailed_report, export_synthetic_report  # noqa: E402
from gemapi_app.report_data import report_warnings  # noqa: E402


def main():
    from contextlib import closing
    from gemapi_app.spatialite import connect
    from gemapi_app.report_data import build_report_query, prepare_rows, resolve_report_editor
    parser = argparse.ArgumentParser()
    parser.add_argument("--editor-login", default="Démonstration", help="Auteur local du PDF")
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    app = QgsApplication([], True)
    app.initQgis()
    with closing(connect(ROOT/"demo/legacy.sqlite",args.editor_login,readonly=True)) as db:
        records = prepare_rows(db.executeSql(build_report_query({"years":[2026]}, include_geometry=True)))[:12]
        editor_login, editor_name = resolve_report_editor(db)
    output_dir = ROOT / "audits"
    output_dir.mkdir(exist_ok=True)
    print(f"Éditeur : {editor_name or 'identité non résolue'} (login : {editor_login})", flush=True)
    if args.synthetic:
        output = output_dir / "prestations_synthetique_paysage_01.pdf"
        filters = {"groups": ("year", "type", "status")}
        pages = export_synthetic_report(
            records, filters, "Prestations de 2026",
            report_warnings(records, filters), output)
    else:
        output = output_dir / "prestations_detaille_validation.pdf"
        pages = export_detailed_report(
            records, output,
            editor_login=editor_login, editor_name=editor_name)
    print(f"{pages} pages : {output}", flush=True)


if __name__ == "__main__":
    main()
