"""Scénario fictif et contrôle des documents Surveillance avec PyQGIS et Poppler."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import subprocess
import sys
from unicodedata import normalize
from time import perf_counter
from uuid import NAMESPACE_URL, uuid5

from gemapi_qgis.spatialite import EDITION, connect, transaction
from gemapi_qgis.spatialite_operations import insert
from gemapi_qgis.surveillance_report_data import count, prepare


def identity(name):
    return str(uuid5(NAMESPACE_URL, f"gemapi-rapports-01b/{name}"))


def enrich(path, figures=None):
    figures = figures or []
    with closing(connect(path, readonly=True)) as reader:
        actor = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()[0]
    with closing(connect(path, actor)) as db, transaction(db):
        parent = db.execute("SELECT id,systeme_endiguement_id FROM digues "
                            "ORDER BY designation,id LIMIT 1").fetchone()
        digue, systeme = parent
        secondary = db.execute("""SELECT id,digue_id FROM ouvrages_hydrauliques
                                  WHERE digue_id IS NOT NULL ORDER BY id LIMIT 1""").fetchone()
        fk = "ouvrage_hydraulique_id"
        if not secondary:
            secondary = db.execute("""SELECT id,digue_id FROM parties_physiques
                                      WHERE digue_id IS NOT NULL ORDER BY id LIMIT 1""").fetchone()
            fk = "partie_physique_id"
        secondary_parent, secondary_digue = secondary
        category, kind = db.execute(
            "SELECT categorie_id,id FROM types_desordre WHERE categorie_id IS NOT NULL "
            "AND libelle IS NOT NULL ORDER BY id LIMIT 1").fetchone()
        # A long line with real topological contact crosses several communes on this copy.
        commune_points = db.execute("""SELECT X(ST_PointOnSurface(geom)),Y(ST_PointOnSurface(geom))
            FROM communes ORDER BY ST_Distance(geom, (SELECT geom FROM digues WHERE id=?)),id LIMIT 8""",
            (digue,)).fetchall()
        x, y = commune_points[0]
        x2, y2 = commune_points[-1]
        sx, sy = db.execute(f"""SELECT X(ST_PointOnSurface(geometry)),Y(ST_PointOnSurface(geometry))
            FROM {"ouvrages_hydrauliques" if fk == "ouvrage_hydraulique_id" else "parties_physiques"}
            WHERE id=?""", (secondary_parent,)).fetchone()
        polygon_ring = ",".join(f"{sx+a} {sy+b}" for a, b in
                                ((-20, -20), (-20, 25), (30, 25), (30, -20), (-20, -20)))
        cr = lambda a, b: f"{x+a} {y+b}"
        ring = ",".join(cr(a, b) for a, b in ((0, 0), (0, 45), (50, 45), (50, 0), (0, 0)))
        triangle = ",".join(cr(a, b) for a, b in ((90, 0), (120, 45), (145, 0), (90, 0)))
        fixtures = {
            "point": ("Borne déchaussée", f"POINT({cr(13, 30)})"),
            "multipoint": ("Traces ponctuelles", f"MULTIPOINT(({cr(0,0)}),({cr(25,20)}))"),
            "line": ("Fissure du chemin de service", f"LINESTRING({cr(0,0)},{x2} {y2})"),
            "multiline": ("Fissures discontinues", f"MULTILINESTRING(({cr(0,0)},{cr(75,22)}))"),
            "polygon": ("Érosion du talus au droit du chemin de service", f"POLYGON(({polygon_ring}))"),
            "multipolygon": ("Deux affaissements contrôlés", f"MULTIPOLYGON((({ring})),(({triangle})))"),
        }
        for name, (title, wkt) in fixtures.items():
            geom = db.execute("SELECT GeomFromText(?,?)", (wkt, 2154)).fetchone()[0]
            key, uid = (fk, secondary_parent) if name == "polygon" else ("digue_id", digue)
            record = dict(id=identity(name), designation=title, geometry=geom,
                          date_debut="2025-03-07", type_desordre_id=kind, categorie_desordre_id=category,
                          valid=1)
            record[key] = uid
            if name in ("multiline", "multipolygon"):
                record["date_fin"] = "2025-07-18"
            if name == "polygon":
                record["commentaire"] = (
                    "Le ruissellement a raviné la couverture du talus à proximité du chemin de service. "
                    "Le pied de l’ouvrage est visible depuis la piste. Le secteur est accessible à pied.")
            insert(db, "desordres", record)
        urgent = db.execute("SELECT id FROM urgences WHERE id<>'RefUrgence:99' ORDER BY id LIMIT 1").fetchone()[0]
        same_day = sorted(identity(name) for name in ("observation-a", "observation-b"))
        for index, (uid, day, title, urgency) in enumerate((
                (same_day[0], "2025-04-04", "Relevé de contrôle", urgent),
                (same_day[1], "2025-04-04", "Passage en fin de journée", "RefUrgence:99"),
                (identity("initial"), "2025-03-07", "Constat initial", "RefUrgence:99"))):
            values = dict(id=uid, date_observation=day, desordre_id=identity("polygon"),
                          urgence_id=urgency, designation=title, suite_apporter_id="RefSuiteApporter:2",
                          commentaire="La zone érodée a été mesurée à nouveau. "
                                      "Maintenir le suivi à pied. Vérifier la couverture après le prochain épisode pluvieux.")
            if index == 2:
                values["commentaire"] = "\n\n".join(
                    f"Point de contrôle {i + 1:02d}. Inspection du pied de talus et des accès par le chemin."
                    for i in range(10))
            insert(db, "observations", values)
        insert(db, "observations", dict(id=identity("direct"), date_observation="2026-03-03",
               designation="Visite directe hors historique des désordres", digue_id=secondary_digue,
               urgence_id="RefUrgence:99"))
        insert(db, "observations", dict(id=identity("undefined"), date_observation="2025-04-04",
               designation="Contrôle sans urgence renseignée", desordre_id=identity("line"),
               urgence_id="RefUrgence:99"))
        for number, (reference, title) in enumerate(figures, 1):
            insert(db, "photos", dict(id=identity(f"photo-{number}"), observation_id=same_day[0],
                   designation=title, commentaire="Vue jointe au relevé de contrôle.",
                   date_photo="2025-04-04", storage_key=reference))
        return {"digues": digue, "systemes": systeme, "secondary": (fk, secondary_parent),
                "secondary_digue": secondary_digue, "category": category, "type": kind, "urgent": urgent,
                "same_day": same_day, "disorders": [identity(key) for key in fixtures]}


def alternative_database(path):
    from gemapi_qgis.spatialite import create_technician
    from model.generer import build

    build(path, srid=3948)
    with closing(connect(path)) as db:
        actor = create_technician(db, "Qualification", "Technicien fictif")
    with closing(connect(path, actor)) as db, transaction(db):
        parent = identity("cc48-parent")
        polygon = "POLYGON((1800000 7200000,1800500 7200000,1800500 7200500,1800000 7200500,1800000 7200000))"
        if EDITION == "gemapi":
            db.execute("INSERT INTO milieux_naturels(date_debut,id,designation,geom) VALUES('2024-01-01',?,?,CastToMultiPolygon(GeomFromText(?,3948)))",
                       (parent, "Site fictif CC48", polygon))
            link = {"milieu_naturel_id": parent}
        else:
            ah = identity("cc48-ah")
            db.execute("INSERT INTO ah(date_debut,id,designation) VALUES('2024-01-01',?,?)", (ah, "Aménagement fictif CC48"))
            db.execute("INSERT INTO ah_stockage(date_debut,id,ah_id,designation,geom) VALUES('2024-01-01',?,?,?,GeomFromText(?,3948))",
                       (parent, ah, "Stockage fictif CC48", polygon))
            link = {"ah_stockage_id": parent}
        wkts = ("POINT(1800100 7200120)",
                "MULTIPOINT((1800100 7200100),(1800300 7200200))",
                "LINESTRING(1800100 7200100,1800300 7200200)",
                "MULTILINESTRING((1800100 7200100,1800300 7200200))",
                "POLYGON((1800110 7200110,1800120 7200200,1800200 7200200,1800110 7200110))",
                "MULTIPOLYGON(((1800110 7200110,1800120 7200200,1800200 7200200,1800110 7200110)))")
        for index, wkt in enumerate(wkts):
            geometry = db.execute("SELECT GeomFromText(?,3948)", (wkt,)).fetchone()[0]
            insert(db, "desordres", dict(id=identity(f"cc48-{index}"), date_debut="2025-01-01", **link,
                   designation=f"Désordre fictif CC48 n° {index+1}", geometry=geometry))
    return path


def reference_media(root):
    from PIL import Image, ImageOps

    paths = sorted((root / "photos").glob("*.jpg"))
    if not paths:
        paths = sorted((Path(__file__).resolve().parents[2] / "demo/photos").glob("*.jpg"))
    selected = {}
    for path in paths:
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source)
            if image.width != image.height:
                index = int(image.width > image.height)
                selected.setdefault(index, path)
        if len(selected) == 2:
            break
    assert len(selected) == 2
    for index, name in enumerate(("portrait", "paysage")):
        target = root / "photos" / f"qualification-{name}.jpg"
        shutil.copyfile(selected[index], target)
    # JPEG à 30 Mpx stocké horizontalement avec orientation EXIF, distinct des originaux.
    with Image.open(selected[0]) as source:
        large = ImageOps.exif_transpose(source).resize((5400, 5600)).transpose(Image.Transpose.ROTATE_90)
        exif = large.getexif()
        exif[274] = 6
        large.save(root / "photos/qualification-grand.jpg", quality=86, exif=exif)
    (root / "photos/qualification-illisible.jpg").write_bytes(b"fixture non-image")
    return [("photos/qualification-paysage.jpg", "Vue générale du talus"),
            ("photos/qualification-portrait.jpg", "Détail du pied de talus"),
            ("photos/qualification-indisponible.jpg", "Archive photographique de référence"),
            ("photos/qualification-grand.jpg", "Fichier de grand format orienté"),
            ("photos/qualification-illisible.jpg", "Fichier non lisible"),
            (None, "Commentaire conservé sans fichier")]


def measured(operation):
    begin = perf_counter()
    result = operation()
    return result, round((perf_counter() - begin) * 1000, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("montagny", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    root = args.output / "Montagny"
    shutil.copytree(args.montagny, root)
    fixture = enrich(root / "montagny.sqlite", reference_media(root))
    alternative = alternative_database(args.output / "cc48.sqlite")
    results = {}
    designs = (
        ("fiche", {"scope": ("desordres", identity("polygon")), "states": ()}, True, True),
        ("catalogue", {"disorders": fixture["disorders"], "states": ()}, True, False),
        ("registre", {"disorders": fixture["disorders"], "states": (),
                      "groups": ("communes", "states")}, False, False),
        ("catalogue-106", {"states": ()}, True, True),
        ("cc48", {"states": ()}, True, False),
    )
    for name, filters, detailed, albums in designs:
        path = alternative if name == "cc48" else root / "montagny.sqlite"
        total, selection_ms = measured(lambda: count(path, filters))
        records, preparation_ms = measured(lambda: prepare(path, filters, detailed=detailed, albums=albums))
        assert len(records) == total
        summary = "État : tous · Sélection de désordres fictifs" + (
            " · Regroupements : Communes › États" if not detailed else "")
        request = args.output / (name + ".json")
        request.write_text(json.dumps(dict(records=records, filters=filters, summary=summary, albums=albums,
            report_kind="disorders_detailed" if detailed else "disorders_synthetic",
            map_background="sans"), ensure_ascii=False))
        pdf = args.output / (name + ".pdf")
        renderer = Path(__file__).resolve().parents[1] / "gemapi_qgis/report_worker.py"
        import os
        run, total_ms = measured(lambda: subprocess.run(
            [sys.executable, str(renderer), str(request), str(pdf)], check=True,
            text=True, capture_output=True, env=dict(os.environ, GEMAPI_QGIS_PERF="1",
            GEMAPI_QGIS_PROJECT_FILE=str(root / "prestations_demo.qgz"))))
        events = [json.loads(line) for line in run.stdout.splitlines()]
        results[name] = dict(selection_ms=selection_ms, preparation_ms=preparation_ms, total_ms=total_ms,
                             events=events, stderr=run.stderr, octets=pdf.stat().st_size)
        text = normalize("NFKC", subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True))
        assert "Visite directe hors" not in text
        if name == "fiche":
            assert text.count("OBSERVATIONS") == 1
            assert text.count("Relevé de contrôle") == 1
            assert "Point de contrôle 10" in text
            for phrase in ("Photographie indisponible", "Fichier image illisible",
                           "Référence photographique vide", "Vue générale du talus"):
                assert phrase in text, phrase
        if name == "catalogue":
            assert text.count("OBSERVATIONS") == 6
            assert "Vue générale du talus" not in text
            assert "LOCALISATION" in text
        if name == "registre":
            assert "6 désordres distincts" in text
            assert "Jamais observé" in text and "Indéfini" in text
        if name == "cc48":
            assert total == 6 and "LOCALISATION" in text
    (args.output / "mesures.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
