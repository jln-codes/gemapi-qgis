"""Construire un profil SQL 923. La démonstration concerne le profil GEMAPI."""
import argparse
from contextlib import closing
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from plugin.gemapi_qgis.crs import EPSG_2154, argparse_business_crs, qualified_business_crs
from plugin.gemapi_qgis.database_builder import SCHEMA, build_database, install_schema
from plugin.gemapi_qgis.spatialite import connect
from .profils import APPLICATIONS, GEMAPI, SEAH, identify, profile_sql

MODEL = Path(__file__).resolve().parent
DEMO_FILES = (
    "03_communes.sql", "06_contour_administratif.sql", "07_bassin_hydrographique.sql",
    "11_cours_eau.sql", "14_patrimoine.sql", "15_prestations.sql", "16_suivi.sql", "17_associations.sql", "18_cartographie.sql",
)


def export_sql(destination, *, srid=EPSG_2154.srid, profile=GEMAPI):
    payload = profile_sql(profile, srid).encode("utf-8")
    destination = Path(destination).absolute()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(payload)
    return destination


def build(destination, demo=False, *, srid=EPSG_2154.srid, profile=GEMAPI):
    if profile == GEMAPI:
        files = tuple(MODEL.parent / "demo/sql" / name for name in DEMO_FILES) if demo else ()
        return build_database(destination, srid=srid, fixtures=files)
    if profile != SEAH or demo:
        raise ValueError("Profil inconnu ou démonstration hors profil GEMAPI")
    srid = qualified_business_crs(srid).srid
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        schema = export_sql(Path(temp) / "installation.sql", srid=srid, profile=profile)
        path = Path(temp) / "seah.sqlite"
        with closing(connect(path, create=True)) as db:
            install_schema(db, srid, schema=schema)
            # Même horodatage reproductible des métadonnées que le constructeur complet.
            db.execute("UPDATE spatialite_history SET timestamp='2026-01-01T00:00:00.000Z'")
            db.execute("VACUUM")
            if identify(db) != (profile, srid):
                raise ValueError("Identité du catalogue installé incorrecte")
            if db.execute("PRAGMA foreign_key_check").fetchall() or db.execute(
                    "PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("Échec du contrôle d’intégrité de la base construite")
        if os.name == "nt":
            path.rename(destination)
        else:
            os.link(path, destination)
    return destination


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--profil", choices=APPLICATIONS, default=GEMAPI)
    cli.add_argument("--srid", type=argparse_business_crs, default=EPSG_2154, help="SCR de stockage (défaut EPSG:2154)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--sql", action="store_true")
    args = cli.parse_args()
    if args.demo and args.profil != GEMAPI:
        cli.error("--demo nécessite --profil gemapi")
    options = dict(srid=args.srid, profile=args.profil)
    print(export_sql(args.destination, **options) if args.sql else build(args.destination, args.demo, **options))
