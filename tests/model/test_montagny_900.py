"""Comparer deux livraisons de Montagny avec des connexions SpatiaLite indépendantes."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from hashlib import sha256
from pathlib import Path
import sqlite3

SOURCE_SHA = "d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e"
CAPTURE = "2026-12-06T22:57:04.095026+00:00"
ESCALIER = "6fde92b1-c157-5c08-874f-ee65acaa302b"
TRON_07 = "e61e3cf4-07e9-5137-8473-a74ae9f8f442"
TABLES = (
    "communes", "contour_administratif", "bassin_hydrographique", "cours_eau", "techniciens",
    "prestataires", "systemes", "digues", "digues_reperes", "ah", "ah_stockage", "ah_ouvrage",
    "ah_sections", "sites_terrestres", "troncons", "ouvrages_particuliers", "ouvrages_hydrauliques",
    "equipements_mesure", "mobilier", "cheminements", "vegetation", "desordres", "observations",
    "prestations", "photos", "ouvrages_hydrauliques__objets_lies",
)
PHOTOS = {
    "photo_16x9.jpg": "eed126c8a7052c8a0360732753bd1898d819435fe03101406aae07a39724245e",
    "photo_1x1.jpg": "5aa47d7a987a573150091288ae4888cee8bfdbdda6c51151b0332aa6d80912bf",
    "photo_3x4.jpg": "6eac21f17c62b9e42a0a172ce25c3ac1b7ed1e9dbd43dc24bc7de7c0235a50ae",
    "photo_4x3.jpg": "999b2b893621219db51c5192fd43a13404d28a13cd5282a7c67b6bd17826032a",
    "photo_9x16.jpg": "1e6269eee44a96b5bf7dbc5ee2fb2585c0863bdefa883d0634ad0c5f3e421938",
}


def ouvrir(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.enable_load_extension(True)
    db.load_extension("mod_spatialite")
    db.enable_load_extension(False)
    db.row_factory = sqlite3.Row
    return db


def scalaire(db, sql, *params):
    return db.execute(sql, params).fetchone()[0]


def destination(table, row, source):
    """Prédire les valeurs cible à partir de la seule base 800 qualifiée."""
    values = dict(row)
    if table == "troncons":
        table = "parties_physiques"
        kind = values.pop("type_troncon_id")
        if kind == "TALUS_RISBERME":
            assert values["id"] == TRON_07
            kind = "TALUS"
        values["type_partie_id"] = kind
        for key in ("num_couche", "nature_id", "fonction_id", "materiau_id",
                    "nature_haut_id", "nature_bas_id", "fonction_haut_id", "fonction_bas_id",
                    "materiau_haut_id", "materiau_bas_id"):
            assert values.pop(key) is None
    elif table in ("mobilier", "ouvrages_particuliers", "equipements_mesure",
                   "ouvrages_hydrauliques", "cheminements", "vegetation"):
        part = values.pop("troncon_id")
        values["digue_id"] = scalaire(source, "SELECT digue_id FROM troncons WHERE id=?", part) if part else None
        if table == "mobilier":
            assert values["type_id"] == "PAN"
            values["type_id"] = "RefOuvrageParticulier:8"
            table = "ouvrages_particuliers"
        elif table == "ouvrages_particuliers":
            assert values["id"] == ESCALIER and values.pop("type_id") == "RefOuvrageParticulier:3"
            values["type_cheminement_id"] = "ESC"
            table = "cheminements"
        elif table == "cheminements":
            assert values["type_cheminement_id"] == "AUT"
            values["type_cheminement_id"] = "IND"
    elif table in ("prestations", "observations", "desordres"):
        values["partie_physique_id"] = values.pop("troncon_id")
        panel = values.pop("mobilier_id")
        if values.get("ouvrage_particulier_id"):
            assert values["ouvrage_particulier_id"] == ESCALIER
            values["cheminement_id"] = values["ouvrage_particulier_id"]
        values["ouvrage_particulier_id"] = panel
        if table == "prestations":
            assert values.pop("possede_geometrie") == 1
            if values["geom"] is None:
                parents = [(family, row[field]) for family, field in (
                    ("mobilier", "mobilier_id"), ("vegetation", "vegetation_id"), ("cheminements", "cheminement_id")
                ) if row[field] is not None]
                assert len(parents) == 1 and values["origine_mesures"] == "Patrimoine de rattachement"
                family, uid = parents[0]
                values["geom"] = scalaire(source, f"SELECT geometry FROM {family} WHERE id=?", uid)
            else:
                assert values["origine_mesures"] == "Prestation"
            values["capture_le"] = CAPTURE
    return table, values


def comparer_lignes(source, cible):
    """Comparer toutes les valeurs conservées et les FK après transposition par UUID."""
    journal = []
    ids = defaultdict(set)
    for table in TABLES:
        for row in source.execute(f'SELECT * FROM "{table}" ORDER BY id'):
            dest, expected = destination(table, row, source)
            uid = row["id"]
            assert uid not in ids[dest], (dest, uid)
            ids[dest].add(uid)
            actual = cible.execute(f'SELECT * FROM "{dest}" WHERE id=?', (uid,)).fetchone()
            assert actual is not None, (dest, uid)
            assert set(expected) <= set(actual.keys()), (dest, uid, expected.keys()-set(actual.keys()))
            for field in actual.keys():
                if dest == "digues" and field in ("geom", "source_trace"):
                    continue
                assert expected.get(field) == actual[field], (dest, uid, field)
            journal.append((table, uid, dest, uid))
    for table, expected_ids in ids.items():
        assert expected_ids == {r[0] for r in cible.execute(f'SELECT id FROM "{table}"')}, table
    for table, n in (("structures_constitutives", 3), ("troncons_virtuels", 5)):
        objects = [r[0] for r in cible.execute(f"SELECT id FROM {table} ORDER BY id")]
        assert len(objects) == n and not any(existing.intersection(objects) for existing in ids.values())
        ids[table] = set(objects)
        journal.extend(("", "", table, uid) for uid in objects)
    return journal


def comparer_emprises(cible):
    # Les cinq lignes propres sont orientées comme les axes physiques déjà reconnus.
    preuves = cible.execute("""
        SELECT d.id,d.nom,d.source_trace,ST_IsValid(d.geom),ST_IsSimple(d.geom),
               GeometryType(d.geom),ST_SRID(d.geom),ST_Distance(d.geom,r.geom_reference),
               HausdorffDistance(d.geom,ST_Union(p.geometry_reperage)),
               ST_Distance(ST_StartPoint(d.geom),ST_StartPoint(r.geom_reference)),
               ST_Distance(ST_EndPoint(d.geom),ST_EndPoint(r.geom_reference))
        FROM digues d JOIN digues_reperes r ON r.digue_id=d.id
        JOIN parties_physiques p ON p.digue_id=d.id GROUP BY d.id
    """).fetchall()
    assert len(preuves) == 5
    for uid, name, origin, valid, simple, kind, srid, offset, hausdorff, first, last in preuves:
        assert origin and (valid, simple, kind, srid) == (1, 1, "LINESTRING", 2154), (uid, name)
        assert offset > 1 and hausdorff < 0.000001 and max(first, last) < 11, (uid, name)
    for digue, affluent in (("Digue des Prés", "Torrent Béal de Mons"), ("Digue des Prés — section aval", "Béal du Rival")):
        distance = scalaire(cible, """SELECT min(ST_Distance(d.geom,c.geom))
            FROM digues d JOIN cours_eau c ON c.nom=? WHERE d.nom=?""", affluent, digue)
        assert distance > 100, (digue, affluent, distance)
    sections = cible.execute("""SELECT s.id,GeometryType(ST_LineMerge(ST_CollectionExtract(ST_Intersection(a.ligne,b.geom),2))),
        HausdorffDistance(s.geom_reference, ST_LineMerge(ST_CollectionExtract(ST_Intersection(a.ligne,b.geom),2)))
        FROM ah_sections s JOIN _axes a ON s.cours_eau_id=a.id JOIN ah_stockage b ON s.ah_id=b.ah_id""").fetchall()
    assert len(sections) == 5
    assert all(kind == "LINESTRING" and h < 0.000001 for uid, kind, h in sections)
    assert scalaire(cible, """SELECT count(*) FROM structures_constitutives WHERE valid
        AND commentaire LIKE '%fictif%' AND GeometryType(geometry)='LINESTRING'
        AND ST_IsValid(geometry) AND ST_Length(geometry)>0""") == 3
    for start, end, length, previous in cible.execute("""
        SELECT debut_m,fin_m,ST_Length(d.geom),lag(fin_m) OVER (PARTITION BY digue_id ORDER BY debut_m)
        FROM troncons_virtuels v JOIN digues d ON d.id=v.digue_id"""):
        assert 0 <= start < end <= length and (previous is None or previous <= start)
    assert scalaire(cible, """SELECT count(*) FROM troncons_virtuels v JOIN digues d ON d.id=v.digue_id
        WHERE fin_m=ST_Length(d.geom)""") == 2


def comparer_photos(cible, photos):
    assert set(PHOTOS) == {p.name for p in photos.iterdir() if p.is_file()}
    for name, digest in PHOTOS.items():
        assert sha256((photos/name).read_bytes()).hexdigest() == digest, name
    manques, presentes = set(), 0
    for uid, p1, p2 in cible.execute("SELECT id, photo_1, photo_2 FROM prestations"):
        for slot, path in enumerate((p1,p2), 1):
            if path is None:
                continue
            if path == f"photos/absente-test-pdf-{uid}-{slot}.jpg":
                assert not (photos/Path(path).name).exists()
                manques.add(uid)
            else:
                assert path in {f"photos/{name}" for name in PHOTOS}, path
                presentes += 1
    assert (len(manques), presentes) == (20, 85)
    assert {r[0] for r in cible.execute("SELECT storage_key FROM photos")} == {f"photos/{name}" for name in PHOTOS}
    histogramme = Counter(r[0] for r in cible.execute("""SELECT count(p.id) FROM observations o
        LEFT JOIN photos p ON p.observation_id=o.id GROUP BY o.id"""))
    assert histogramme == {0:158, 1:1, 2:2}


def verifier(reference, base, photos, correspondances=None):
    assert sha256(reference.read_bytes()).hexdigest() == SOURCE_SHA, "La référence doit provenir d’INIT-06"
    with closing(ouvrir(reference)) as source, closing(ouvrir(base)) as cible:
        assert scalaire(source,"PRAGMA user_version") == 800
        assert scalaire(cible,"PRAGMA user_version") == 900
        assert scalaire(cible,"PRAGMA integrity_check") == "ok"
        assert not cible.execute("PRAGMA foreign_key_check").fetchall()
        journal = comparer_lignes(source, cible)
        comparer_emprises(cible)
        comparer_photos(cible, photos)
        if correspondances:
            with correspondances.open("x", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("table_source","identite_source","table_cible","identite_cible"))
                writer.writerows(journal)
    return journal


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=Path)
    cli.add_argument("base", type=Path)
    cli.add_argument("photos", type=Path)
    cli.add_argument("--correspondances", type=Path)
    args = cli.parse_args()
    rows = verifier(args.reference, args.base, args.photos, args.correspondances)
    print(f"{sum(bool(row[0]) for row in rows)} identités reprises, {sum(not row[0] for row in rows)} créées. Comparaison réussie.")
