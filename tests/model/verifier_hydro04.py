"""Comparer la livraison dispersée à la base validée de DEMO-HYDRO-03."""
import argparse
import csv
from collections import Counter
from contextlib import closing
from pathlib import Path

from verifier_hydro03 import PARENT_COLUMNS, ROOT, database, rows
from test_demo_import import check_database


def inspect(before, after):
    check_database(after.cursor())
    assert after.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
    assert not after.execute("PRAGMA foreign_key_check").fetchall()
    with (ROOT / "demo/data/extension_montagny.csv").open() as stream:
        mapping = {r["code"]: r for r in csv.DictReader(stream)}
    for table in ("digues", "systemes", "troncons", "digues_reperes", "ah", "ah_stockage",
                  "ah_sections", "ah_ouvrage", "sites_terrestres", "cheminements", "vegetation",
                  "mobilier", "equipements_mesure", "ouvrages_particuliers", "ouvrages_hydrauliques",
                  "techniciens", "prestataires", "desordres", "observations", "photos",
                  "communes", "contour_administratif", "bassin_hydrographique", "cours_eau"):
        fields = [r[1] for r in before.execute(f"PRAGMA table_info({table})")
                  if table != "cours_eau" or r[1] != "direction"]
        query = f"SELECT {','.join(fields)} FROM {table}"
        new_ids = {row["uuid"] for row in mapping.values() if row["table"] == table}
        index = fields.index("id")
        old = set(before.execute(query))
        new = set(after.execute(query))
        assert old <= new and {r[index] for r in new-old} == new_ids, table
    plan = rows("prestations_100.csv")
    def prestations(db):
        result = db.execute("SELECT * FROM prestations")
        columns = [field[0] for field in result.description]
        records = [dict(zip(columns, row)) for row in result]
        return {record["id"]: record for record in records}

    old, new = prestations(before), prestations(after)
    assert len(plan) == 100 and {r["uuid"] for r in plan} == old.keys() == new.keys()
    changes = Counter()
    for entry in plan:
        uid = entry["uuid"]
        a, b = old[uid], new[uid]
        code = entry["parent_propose"]
        dest = mapping[code]["uuid"] if code in mapping else code
        assert a[PARENT_COLUMNS[entry["table_avant"]]] == entry["parent_avant"]
        assert b[PARENT_COLUMNS[entry["table_proposee"]]] == dest
        if entry["action"] == "conserver":
            assert a == b, uid
            changes["conservées"] += 1
        else:
            assert a["geom"] != b["geom"] and a["description"] != b["description"], uid
            assert all(a[k] == b[k] for k in a if k.startswith("photo") or
                       k in ("prestataire_id", "technicien_id", "type_prestation_id", "unite")), uid
            if code in mapping:
                table = mapping[code]["table"]
                if table == "digues":
                    parent = "SELECT ST_Union(geometry) FROM troncons WHERE digue_id=?"
                else:
                    geom = {"troncons": "geometry", "ah_sections": "geom_reference",
                            "vegetation": "geometry", "cheminements": "geometry"}.get(table, "geom")
                    parent = f"SELECT {geom} FROM {table} WHERE id=?"
                query = f"SELECT ST_Covers(ST_Buffer(({parent}), 0.000001),geom) FROM prestations WHERE id=?"
                assert after.execute(query, (dest, uid)).fetchone() == (1,), uid
            if b["unite"] in ("m", "m²"):
                measure = "ST_Length" if b["unite"] == "m" else "ST_Area"
                actual, = after.execute(f"SELECT {measure}(geom) FROM prestations WHERE id=?", (uid,)).fetchone()
                assert abs(float(b["quantite"]) - actual) < 0.1, uid
            changes["nouveaux parents" if code in mapping else "changements de cours"] += 1
    assert changes == {"conservées": 74, "nouveaux parents": 22, "changements de cours": 4}
    print(dict(changes), "• 38 rattachements directs aux cours d’eau, 62 au patrimoine.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=Path)
    cli.add_argument("livraison", type=Path)
    args = cli.parse_args()
    with closing(database(args.reference)) as before, closing(database(args.livraison)) as after:
        inspect(before, after)
