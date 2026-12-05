"""Reproduire les exports du patrimoine fictif depuis les dessins Lambert-93."""
import argparse
import json

from osgeo import ogr
from generer_territoires import DEMO, FIXTURE_TIME, literal


def value(column, item):
    if item is None:
        return "NULL"
    if column in ("geom", "geometry", "geometry_reperage"):
        shape = ogr.CreateGeometryFromWkt(item)
        if shape.IsEmpty() or not shape.IsValid():
            raise ValueError(f"Géométrie invalide dans {column}")
        return f"GeomFromWKB(X'{shape.ExportToWkb(ogr.wkbNDR).hex()}',2154)"
    return str(item) if isinstance(item, (int, float)) else literal(item)


def insert(table, record):
    fields = {key: value(key, item) for key, item in record.items()}
    fields["cree_le"] = literal(FIXTURE_TIME)
    if table in ("digues_reperes", "ah_sections"):
        is_digue = table == "digues_reperes"
        axis = fields["riviere_id" if is_digue else "cours_eau_id"]
        source = f" FROM _axes WHERE id={axis} AND admissible=1)"
        fields["geom_riviere_signature" if is_digue else "geom_cours_eau_signature"] = "(SELECT signature" + source
        fields["geom_reference"] = (f"(SELECT ST_Line_Substring(ligne,{fields['debut_fraction']},"
                                    f"{fields['fin_fraction']})" + source)
        if not is_digue:
            fields.update(valide_par=literal("postgres"), date_validation=literal(FIXTURE_TIME))
    return f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(fields.values())});"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verifier", action="store_true")
    args = cli.parse_args()
    for name in ("14_patrimoine", "15_prestations", "16_suivi"):
        rows = json.loads((DEMO / "data" / (name + ".json")).read_text())
        data = ("\n".join(insert(table, record) for table, record in rows) + "\n").encode()
        target = DEMO / "sql" / (name + ".sql")
        if args.verifier:
            if target.read_bytes() != data:
                cli.exit(1, f"Export à régénérer : {target.name}\n")
        else:
            target.write_bytes(data)
