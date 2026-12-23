"""Recette des rapports 924, avec annexes de 300 liens et contrôle des PDF."""
from contextlib import closing
from pathlib import Path
import json
import re
import subprocess
import sys
from unittest.mock import patch

from qgis.core import QgsApplication
from qgis.PyQt.QtGui import QImage, QColor, QPainter

from gemapi_qgis import report_logo
from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.report_disorders import export_disorders
from gemapi_qgis.report_pdf import export_detailed_report, export_synthetic_report
from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.surveillance_report_data import prepare
from tests.model.test_prestations_objets_912 import Fixture
from plugin.tests.qualifier_rapports_01b_data import enrich, identity, reference_media


def text(path):
    return subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)


def render(path):
    subprocess.run(["pdftoppm", "-r", "90", "-png", str(path), str(path.with_suffix(""))],
                   check=True)
    return len(list(path.parent.glob(path.stem + "-*.png")))


def image(path, width, height):
    picture = QImage(width, height, QImage.Format_RGB32)
    picture.fill(QColor("#eaf3f8"))
    painter = QPainter(picture)
    painter.setPen(QColor("#173e61"))
    painter.drawRect(2, 2, width - 5, height - 5)
    painter.drawLine(0, 0, width - 1, height - 1)
    painter.end()
    assert picture.save(str(path))


def associations(output):
    fixture = Fixture(output / "associations.sqlite")
    with closing(fixture.db) as db, transaction(db):
        jobs = {n: fixture.prestation() for n in (0, 1, 20, 300)}
        for count, uid in jobs.items():
            db.execute("UPDATE prestations SET designation=? WHERE id=?",
                       (f"Prestation de recette avec {count} associations", uid))
        for index in range(300):
            fault = fixture.objet("desordres", f"POINT({index % 10} {index // 10})")
            db.execute("UPDATE desordres SET designation=? WHERE id=?",
                       (f"DES-RECETTE-{index:03d}", fault))
            for count, uid in jobs.items():
                if index < count:
                    fixture.link(uid, fault, "desordre_id", contribute=0)
    with closing(connect(output / "associations.sqlite", readonly=True)) as db:
        detailed = prepare_rows(db.execute(build_report_query({}, True, include_associations=True)))
        short = prepare_rows(db.execute(build_report_query({}, True)))
    for row in detailed:
        count = row["nb_desordres"]
        assert len({item["objet_id"] for item in row["desordres_associes"]}) == count
        path = output / f"associations-{count}.pdf"
        export_detailed_report([row], path, map_background="sans")
        content = text(path)
        assert sorted(re.findall(r"DES-RECETTE-\d{3}", content)) == [
            f"DES-RECETTE-{n:03d}" for n in range(count)]
        assert "Lien simple" not in content
        render(path)
    path = output / "sans-listes.pdf"
    export_detailed_report(short, path, map_background="sans")
    assert "DES-RECETTE-" not in text(path)
    render(path)
    return sorted(row["nb_desordres"] for row in detailed)


def network_reports(output):
    fixture = Fixture(output / "reseaux.sqlite")
    with closing(fixture.db) as db, transaction(db):
        for i, shape in enumerate(("POINT(100 200)", "LINESTRING(0 0,350 180)",
                                   "POLYGON((450 0,700 0,700 250,450 0))")):
            key = fixture.objet("reseaux_equipements", shape)
            db.execute("UPDATE reseaux_equipements SET designation=? WHERE id=?", (f"CAN-{i+1}", key))
            fixture.prestation(shape, parent=key, fk="reseau_equipement_id", origine="Patrimoine de rattachement")
    with closing(connect(output / "reseaux.sqlite", readonly=True)) as db:
        records = prepare_rows(db.execute(build_report_query({}, True)))
    assert len(records) == 3
    for name, export in (("reseaux", lambda path: export_detailed_report(records, path, map_background="sans")),
                         ("reseaux-synthese", lambda path: export_synthetic_portrait_report(
                             records, {}, path, map_background="sans"))):
        path = output / (name + ".pdf")
        export(path)
        assert render(path) > 0
        if name == "reseaux":
            content = text(path)
            assert all(f"CAN-{i}" in content for i in range(1, 4)), content


def main():
    demo, output = (Path(arg).resolve() for arg in sys.argv[1:])
    output.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    network_reports(output)
    import shutil
    reference = output / "Montagny"
    shutil.copytree(demo, reference)
    import os
    os.environ["GEMAPI_QGIS_PROJECT_FILE"] = str(reference / "prestations_demo.qgz")
    source = reference / "montagny.sqlite"
    figures = reference_media(reference)
    square = reference / "photos" / "qualification-carre.jpg"
    shutil.copyfile(Path(__file__).resolve().parents[2] / "demo/photos/photo_1x1.jpg", square)
    figures.append(("photos/qualification-carre.jpg", "Photographie carrée de recette"))
    exercise = enrich(source, figures)
    with closing(connect(source, readonly=True)) as db:
        records = prepare_rows(db.execute(build_report_query({}, True, photo_count=2)))
    records = [row for row in records if row.get("photo_1") and row.get("photo_2")][:1]
    assert records
    faults = prepare(source, {"disorders": exercise["disorders"], "states": ()},
                     detailed=True, albums=True)
    selected = next(row for row in faults if row["id"] == identity("polygon"))
    selected["designation"] += " " + "Désignation détaillée du désordre " * 8
    selected["commentaire"] = "Commentaire de contrôle. " * 40
    single = [selected]
    outputs = {
        "prestation": lambda dst: export_detailed_report(records, dst, map_background="sans"),
        "synthese": lambda dst: export_synthetic_report(records, {}, "", [], dst),
        "synthese-portrait": lambda dst: export_synthetic_portrait_report(records, {}, dst, map_background="sans"),
        "desordre": lambda dst: export_disorders(single, {}, "", dst, detailed=True, albums=True, map_background="sans"),
        "synthese-desordres": lambda dst: export_disorders(faults, {"groups": ("states",)}, "", dst,
                                                         detailed=False, albums=False, map_background="sans"),
    }
    sizes = ((1200, 600), (600, 600), (300, 900), (1600, 200), (4800, 2400))
    logo = output / "logo.png"
    results = {}
    for size in (None, *sizes):
        if size:
            image(logo, *size)
        else:
            logo = output / "absent.png"
        with patch.object(report_logo, "profile_logo", return_value=logo):
            folder = output / ("generique" if size is None else f"{size[0]}x{size[1]}")
            folder.mkdir()
            for name, export in outputs.items():
                path = folder / f"{name}.pdf"
                export(path)
                content = text(path)
                assert not re.search(r"\[[0-9a-f]{8}\]", content, re.I)
                assert "gemapi-qgis" not in content.casefold() and "seah-suivi" not in content.casefold()
                if name == "desordre":
                    for page in content.split("\f"):
                        if "HISTORIQUE DES OBSERVATIONS" in page:
                            history = page.split("HISTORIQUE DES OBSERVATIONS", 1)[1]
                            assert re.search(r"\d{2}/\d{2}/\d{4}\s+·", history), history
                dimensions = list(map(str, size or (1200, 600)))
                images = subprocess.check_output(["pdfimages", "-list", str(path)], text=True)
                logos = [line.split() for line in images.splitlines()
                         if line.split()[3:5] == dimensions]
                assert logos and all(abs(int(row[12]) - int(row[13])) <= 1 for row in logos)
                results[str(path.relative_to(output))] = render(path)
        logo = output / "logo.png"
    long_prestation = dict(records[0],
                           designation="Désignation de prestation détaillée " * 7 + "FIN-DESIGNATION",
                           description="Commentaire relatif à la prestation " * 30 + "FIN-COMMENTAIRE",
                           photos=[dict(records[0]["photos"][0], commentaire="Légende photographique documentée " * 10 + "FIN-LEGENDE"), *records[0]["photos"][1:]])
    long_path = output / "prestation-longue.pdf"
    export_detailed_report([long_prestation], long_path, map_background="sans")
    content = text(long_path)
    for marker in ("FIN-DESIGNATION", "FIN-COMMENTAIRE", "FIN-LEGENDE"):
        assert marker in content
    render(long_path)
    one = dict(selected, observations=[
        dict(observation, photos=[photo for photo in observation["photos"]
                                 if photo["designation"] == "Photographie carrée de recette"])
        for observation in selected["observations"]])
    one_path = output / "desordre-photo-unique.pdf"
    export_disorders([one], {}, "", one_path, detailed=True, albums=True, map_background="sans")
    assert text(one_path).count("Photographie carrée de recette") == 1
    render(one_path)
    full = output / "desordres-multiples.pdf"
    export_disorders(faults, {}, "", full, detailed=True, albums=True, map_background="sans")
    content = text(full)
    assert "OBSERVATIONS" in content and "04/04/2025" in content
    assert "Dernière observation" not in content and "Observations antérieures" not in content
    assert "prestations liées" not in content
    render(full)
    result = {"pages": results, "associations": associations(output)}
    (output / "resultat.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
