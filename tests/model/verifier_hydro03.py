"""Contrôles du lot corrigé et de la proposition, avec le témoin reconstruit e84bcb5."""
import argparse
import csv
from collections import Counter
import json
import math
import sys
from pathlib import Path
from contextlib import closing

from verifier_reaffectation import ROOT, database

REPORT = ROOT / "docs/historique/montagny/hydro-03"
PARENT_COLUMNS = {
    "cours_eau": "cours_eau_id", "digues": "digue_id", "ah_ouvrage": "ah_ouvrage_id",
    "ah_stockage": "ah_stockage_id", "ah_sections": "ah_section_id", "troncons": "troncon_id",
    "sites_terrestres": "site_terrestre_id", "mobilier": "mobilier_id", "vegetation": "vegetation_id",
    "cheminements": "cheminement_id",
}


def rows(name):
    with (REPORT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_disconnected_and_point_contacts(db):
    sys.path.insert(0, str(ROOT / "demo/data"))
    from generer_patrimoine import section_fractions

    uid, = db.execute("SELECT cours_eau_id FROM ah_sections ORDER BY id LIMIT 1").fetchone()
    separated, x, y, x1, y1 = db.execute("""
        SELECT AsText(ST_Union(ST_Buffer(ST_Line_Interpolate_Point(ligne,0.2),3),
                               ST_Buffer(ST_Line_Interpolate_Point(ligne,0.8),3))),
               X(ST_StartPoint(ligne)), Y(ST_StartPoint(ligne)),
               X(ST_PointN(ligne,2)), Y(ST_PointN(ligne,2)) FROM _axes WHERE id=?
    """, (uid,)).fetchone()
    distance = math.hypot(x1-x, y1-y)
    dx, dy = (x1-x)/distance, (y1-y)/distance
    point_only = (f"POLYGON(({x} {y},{x-5*dx-dy} {y-5*dy+dx},"
                  f"{x-5*dx+dy} {y-5*dy-dx},{x} {y}))")
    for storage, expected in ((separated, "MULTILINESTRING"), (point_only, "POINT")):
        actual, = db.execute("SELECT GeometryType(ST_Intersection(ligne,GeomFromText(?,2154))) "
                             "FROM _axes WHERE id=?", (storage, uid)).fetchone()
        assert actual == expected, actual
        section = {"id": "test", "ah_id": "parent", "cours_eau_id": uid}
        batch = [("ah_stockage", {"ah_id": "parent", "geom": storage}), ("ah_sections", section)]
        try:
            section_fractions(batch)
        except ValueError as error:
            assert "Intersection" in str(error), error
        else:
            raise AssertionError("Une section unique a été produite pour une intersection incompatible")


def check(before, after):
    check_disconnected_and_point_contacts(after)
    for table in ("cours_eau", "communes", "contour_administratif", "bassin_hydrographique", "ah",
                  "ah_stockage", "ah_ouvrage", "sites_terrestres", "systemes", "digues", "prestataires",
                  "observations", "photos"):
        query = f"SELECT * FROM {table} ORDER BY id"
        assert before.execute(query).fetchall() == after.execute(query).fetchall(), table
    for table in ("prestations", "desordres", "troncons", "digues_reperes", "ah_sections", "mobilier",
                  "cheminements", "vegetation", "equipements_mesure", "ouvrages_hydrauliques", "ouvrages_particuliers"):
        exclude = {"geom", "geometry", "geometry_reperage", "geom_reference", "debut_fraction", "fin_fraction",
                   "longueur_m", "surface_m2", "nombre_points"}
        fields = [r[1] for r in after.execute(f"PRAGMA table_info({table})") if r[1] not in exclude]
        query = f"SELECT {','.join(fields)} FROM {table} ORDER BY id"
        assert before.execute(query).fetchall() == after.execute(query).fetchall(), table
        for field in ("geometry", "geom"):
            if field in {r[1] for r in after.execute(f"PRAGMA table_info({table})")}:
                query = f'SELECT id,GeometryType({field}) FROM {table} ORDER BY id'
                assert before.execute(query).fetchall() == after.execute(query).fetchall(), table

    plan = rows("prestations_100.csv")
    ids = {i for i, in after.execute("SELECT id FROM prestations")}
    assert len(plan) == len(ids) == 100 and {r["uuid"] for r in plan} == ids
    targets = rows("scenario_objets.csv")
    shapes = json.loads((REPORT / "scenario.geojson").read_text())["features"]
    for f in shapes:
        assert after.execute("SELECT ST_Covers(geom,SetSRID(GeomFromGeoJSON(?),2154)) "
                             "FROM contour_administratif", (json.dumps(f["geometry"]),)).fetchone() == (1,)
    families = {"digue": "digues", "site": "sites_terrestres", "ah": "ah"}
    for kind, table in families.items():
        current = {i for i, in after.execute(f"SELECT id FROM {table}")}
        kept = {r["code"] for r in targets if r["famille"] == kind and r["statut"].startswith("conservé")}
        proposed = {r["code"] for r in targets if r["famille"] == kind and r["statut"] == "proposé"}
        assert current == kept and len(current) == 3 and len(proposed) == 2 and not current & proposed
    for r in plan:
        field = PARENT_COLUMNS[r["table_avant"]]
        assert after.execute(f"SELECT {field} FROM prestations WHERE id=?", (r["uuid"],)).fetchone() == (r["parent_avant"],)
    for name, col, key in (("avant", "table_avant", "parent_avant"), ("propose", "table_proposee", "parent_propose")):
        direct = {(r["table"], r["parent"]): int(r[name]) for r in rows("parents_directs_proposes.csv") if int(r[name])}
        assert Counter((r[col], r[key]) for r in plan) == direct
        assert Counter(r[col] for r in plan) == {r["table"]: int(r[name]) for r in rows("effectifs_directs.csv") if int(r[name])}
    print("Réseau et relations conservés. Trois familles de trois objets en base, scénario à cinq et 100 UUID vérifiés.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("temoin", type=Path)
    cli.add_argument("livraison", type=Path)
    args = cli.parse_args()
    with closing(database(args.temoin)) as before, closing(database(args.livraison)) as after:
        check(before, after)
