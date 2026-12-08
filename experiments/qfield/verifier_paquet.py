"""Contrôler le ZIP extrait et déplacé, les photos et le rendu des fiches de recette."""
import argparse
from collections import Counter
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()


def verifier(archive, audit):
    audit.mkdir(parents=True, exist_ok=True)
    # Le profil QGIS doit être vierge même si l'opérateur a une session ouverte.
    os.environ["QGIS_CUSTOM_CONFIG_PATH"] = str(audit / "profil")
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from qgis.core import QgsApplication, QgsProject
    sys.path.insert(0, str(ROOT / "plugin"))
    from gemapi_qgis.report_data import build_report_query, prepare_rows
    from gemapi_qgis.report_pdf import export_detailed_report, photo_slots
    from gemapi_qgis.spatialite import connect

    with ZipFile(archive) as source:
        assert source.testzip() is None
        scripts = [name for name in source.namelist() if name.endswith(".qml")]
        assert scripts == ["montagny_terrain.qml"]
        assert source.read(scripts[0]) == Path(__file__).with_name(scripts[0]).read_bytes()
        assert all(not Path(name).is_absolute() and ".." not in Path(name).parts for name in source.namelist())
        source.extractall(audit / "extraction")
    extracted, = (audit / "extraction").rglob("montagny_terrain.qgz")
    moved = audit / "Transfert hors connexion"
    shutil.move(extracted.parent, moved)
    db = moved / "montagny.sqlite"
    assert digest(db) == digest(ROOT / "dist/montagny.sqlite")
    photos = moved / "photos"
    assert sorted(p.name for p in photos.iterdir() if p.is_file()) == sorted(
        p.name for p in (ROOT / "dist/photos").glob("*.jpg"))
    for jpeg in photos.glob("*.jpg"):
        assert digest(jpeg) == digest(ROOT / "dist/photos" / jpeg.name)

    (audit / "profil").mkdir(exist_ok=True)
    os.environ["TMPDIR"] = str(audit)
    app = QgsApplication([b"qgis"], False, str(audit / "profil"))
    app.setPrefixPath("/usr", True)
    app.initQgis()
    project = QgsProject.instance()
    qgz = moved / "montagny_terrain.qgz"
    assert project.read(str(qgz))
    layers = list(project.mapLayers().values())
    for layer in layers:
        assert layer.isValid(), (layer.name(), layer.error().summary())
        assert str(moved) in layer.source(), (layer.name(), layer.source())
        layer.featureCount()
        if "montagny.sqlite" in layer.source():
            assert layer.readOnly(), layer.name()
    sql = connect(db, "recette", readonly=True)
    try:
        assert sql.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not sql.executeSql("PRAGMA foreign_key_check")
        rows = prepare_rows(sql.executeSql(build_report_query({}, True)))
    finally:
        sql.close()
    assert len(rows) == 100
    available = Counter()
    missing = []
    selected = []
    for row in rows:
        take = False
        for slot, (status, path, _, reference, _) in enumerate(photo_slots(row), 1):
            if status == "available":
                available[path.name] += 1
            elif status != "absent":
                assert reference == f"photos/absente-test-pdf-{row['id']}-{slot}.jpg", reference
                assert not (moved / reference).exists()
                missing.append(reference)
                take = True
        if take:
            selected.append(row)
    assert len(set(missing)) == len(missing) == len(selected) == 20
    assert len(available) == 5 and sum(available.values()) == 85
    pdf = audit / "photos-indisponibles.pdf"
    pages = export_detailed_report(selected, str(pdf), editor_name="Recette Montagny",
                                   map_background="sans", export_dpi=96)
    report = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
    assert report.count("Photographie indisponible") == 20
    with sqlite3.connect(moved / "collecte.gpkg") as collection:
        assert collection.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert collection.execute("PRAGMA foreign_key_check").fetchall() == []
        for table in ("collecte_points", "collecte_lignes", "collecte_polygones"):
            assert collection.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0
    print(f"{len(layers)} couches relues après déplacement, 100 prestations, "
          f"85 photos résolues, 20 absences attendues, {pages} pages. Dossier : {audit}")
    project.clear()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    audits = ROOT / "audits"
    audits.mkdir(exist_ok=True)
    verifier(args.archive, Path(tempfile.mkdtemp(prefix="qfield-transfert-", dir=audits)))
