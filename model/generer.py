"""Installer l'édition complète et son jeu de démonstration depuis le SQL natif."""
import argparse
from pathlib import Path

from plugin.gemapi_qgis.crs import EPSG_2154, argparse_business_crs
from plugin.gemapi_qgis.database_builder import SCHEMA, build_database, export_sql, schema_sql, statements

MODEL = Path(__file__).resolve().parent
DEMO_FILES = (
    "03_communes.sql", "06_contour_administratif.sql", "07_bassin_hydrographique.sql",
    "11_cours_eau.sql", "14_patrimoine.sql", "15_prestations.sql", "16_suivi.sql", "17_associations.sql", "18_cartographie.sql",
)


def build(destination, demo=False, *, srid=EPSG_2154.srid):
    files = tuple(MODEL.parent / "demo/sql" / name for name in DEMO_FILES) if demo else ()
    return build_database(destination, srid=srid, fixtures=files)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--srid", type=argparse_business_crs, default=EPSG_2154, help="SCR de stockage (défaut EPSG:2154)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--sql", action="store_true")
    args = cli.parse_args()
    print(export_sql(args.destination, srid=args.srid) if args.sql else build(args.destination, args.demo, srid=args.srid))
