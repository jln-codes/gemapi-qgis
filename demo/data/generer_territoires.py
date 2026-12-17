"""Exporter le lot territorial versionné de Montagny."""
import argparse
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

DEMO = Path(__file__).resolve().parents[1]
from osgeo import ogr

FIXTURE_TIME = "2026-01-01T00:00:00.000000+00:00"


def literal(value):
    return "'" + str(value).replace("'", "''") + "'"


SOURCES = (
    ("communes", "communes", "communes", "03_communes.sql", 64),
    ("territoire_administratif", "administratif", "contour_administratif", "06_contour_administratif.sql", 1),
    ("bassin_versant", "bassin", "bassin_hydrographique", "07_bassin_hydrographique.sql", 1),
)
def exports():
    ogr.UseExceptions()
    for name, ensemble, table, filename, count in SOURCES:
        path = DEMO / "gpkg" / (name + ".gpkg")
        dataset = ogr.Open(str(path), 0)
        layer = dataset.GetLayerByName(name)
        if layer.GetSpatialRef().GetAuthorityCode(None) != "2154" or layer.GetFeatureCount() != count:
            raise ValueError(f"{path.name} doit contenir {count} entités en Lambert-93")
        features = []
        for feature in layer:
            polygon = feature.GetGeometryRef()
            if (polygon is None or polygon.GetGeometryType() != ogr.wkbMultiPolygon
                    or polygon.IsEmpty() or not polygon.IsValid()):
                raise ValueError(f"Géométrie inattendue dans {name}, entité {feature.GetFID()}")
            code, label = (feature["insee"], feature["nom"]) if ensemble == "communes" else ("", "")
            features.append((code, label, polygon.ExportToWkb(ogr.wkbNDR).hex()))
        lines = [f"-- Source : {path.name}. © les contributeurs d'OpenStreetMap sous licence ODbL."]
        for code, label, wkb in sorted(features):
            geom = f"GeomFromWKB(X'{wkb}',2154)"
            if ensemble == "communes":
                uid = uuid5(NAMESPACE_URL, "gemapi.dev/demo/montagny/insee/" + code)
                columns = "id,insee,nom,geom,cree_le,modifie_par,date_modification"
                values = f"'{uid}',{literal(code)},{literal(label)},{geom},{literal(FIXTURE_TIME)},NULL,{literal(FIXTURE_TIME)}"
            else:
                columns, values = "id,geom,cree_le", f"1,{geom},NULL"
            lines.append(f"INSERT INTO {table} ({columns}) VALUES ({values});")
        yield DEMO / "sql" / filename, "\n".join([*lines, ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verifier", action="store_true", help="Comparer les trois exports sans les écrire.")
    args = parser.parse_args()
    for path, source in exports():
        if args.verifier:
            if path.read_bytes() != source.encode():
                parser.exit(1, f"Export à régénérer : {path.name}\n")
        else:
            path.write_bytes(source.encode())


if __name__ == "__main__":
    main()
