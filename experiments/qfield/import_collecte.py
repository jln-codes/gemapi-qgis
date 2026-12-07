"""Intégrer un relevé QField dans une nouvelle démo 902, projet terrain fermé."""
import argparse
from contextlib import closing
from datetime import datetime
import filecmp
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from plugin.gemapi_qgis.record import FIELDS, TARGETS, validate
from plugin.gemapi_qgis.spatialite import connect, installed_srid, transaction

LAYERS = {"collecte_points": ("POINT", "MULTIPOINT"),
          "collecte_lignes": ("LINESTRING", "MULTILINESTRING"),
          "collecte_polygones": ("POLYGON", "MULTIPOLYGON")}


def copy_photo(value, project, dest):
    """Conserver les photos QField avec un chemin lisible par le rapport Desktop."""
    if not value:
        return None
    relative = PurePosixPath(value)
    if relative.is_absolute() or PureWindowsPath(value).drive or "\\" in value or ".." in relative.parts:
        raise ValueError(f"Chemin de photo hors projet : {value}")
    source = (project / relative).resolve()
    if not source.is_relative_to(project) or not source.is_file():
        raise ValueError(f"Photo absente ou hors projet : {value}")
    stored = relative if relative.parts[0] == "photos" else Path("photos") / relative
    if re.fullmatch(r"photos/absente-test-pdf-[0-9a-f-]{36}-[12]\.jpg", stored.as_posix()):
        raise ValueError(f"Nom réservé au scénario PDF de Montagny : {stored}")
    target = dest / stored
    if target.exists() and not filecmp.cmp(source, target, shallow=False):
        raise ValueError(f"Deux photos différentes utilisent {stored}")
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copyfile(source, target)
    return stored.as_posix()


def records(db, table, srid):
    metadata = db.execute("SELECT column_name, geometry_type_name, srs_id FROM gpkg_geometry_columns "
                          "WHERE table_name=?", (table,)).fetchone()
    if metadata is None or tuple(metadata) != ("geom", LAYERS[table][1], srid):
        raise ValueError(f"Couche {table} inattendue ou SCR différent de EPSG:{srid}")
    return db.execute(
        f"SELECT fid,id,famille,parent_id,capture_le,{','.join(FIELDS)}, "
        "AsBinary(GeomFromGPB(geom)) AS wkb, GeometryType(GeomFromGPB(geom)) AS kind, "
        f"ST_SRID(GeomFromGPB(geom)) AS srid FROM {table} ORDER BY fid")


def insert(db, row, table, srid, project, dest):
    identifier = str(UUID(row["id"]))
    captured = row["capture_le"]
    if not captured or datetime.fromisoformat(captured).utcoffset() is None:
        raise ValueError("Instant de capture avec fuseau requis")
    if row["wkb"] is None or row["kind"] not in LAYERS[table] or row["srid"] != srid:
        raise ValueError("Géométrie manquante, de type ou de SCR incorrect")
    fields = {name: "" if row[name] is None else str(row[name]) for name in FIELDS}
    if row["famille"] not in ("cours_eau", "digues", "ah_ouvrage", "ah_sections"):
        # Ces champs conditionnels peuvent avoir gardé un choix de la famille précédente.
        fields.update(position="Indéfini", rive="Indéfinie")
    fields, ((family, parent),) = validate(fields, [(row["famille"], row["parent_id"])])
    if not db.execute(f"SELECT 1 FROM {family} WHERE id=?", (parent,)).fetchone():
        raise ValueError(f"Objet absent de la famille {family} : {parent}")
    for name in ("photo_1", "photo_2"):
        fields[name] = copy_photo(fields[name], project, dest)
    # insert_prestation attribue un nouvel UUID et date au bureau. La variante terrain
    # conserve l'UUID, l'heure de capture et les coordonnées binaires de l'appareil.
    columns = ("id", TARGETS[family].fk, *FIELDS, "origine_mesures", "capture_le")
    params = (identifier, parent, *(fields[key] or None for key in FIELDS), "Prestation", captured)
    db.execute(f"INSERT INTO prestations ({','.join(columns)},geom) "
               f"VALUES ({','.join('?' for _ in columns)},GeomFromWKB(?,?))", (*params, row["wkb"], srid))
    return identifier


def integrate(project, destination, actor):
    """Publier un dossier neuf seulement après validation du lot et relecture indépendante."""
    project = Path(project).resolve()
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(f"Le dossier de sortie doit être neuf : {destination}")
    if destination.is_relative_to(project):
        raise ValueError("Choisir un dossier de sortie extérieur au projet terrain")
    source = project / "collecte.gpkg"
    if not source.is_file():
        raise FileNotFoundError(source)

    ids = []
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        dest = Path(temp) / "montagny"
        dest.mkdir()
        original = ROOT / "dist"
        database = dest / "montagny.sqlite"
        shutil.copyfile(original / database.name, database)
        shutil.copytree(original / "photos", dest / "photos")
        for filename in ("prestations_demo.qgz", "LICENSE", "NOTICE", "SOURCES.md"):
            shutil.copyfile(original / filename, dest / filename)
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as mobile, closing(connect(database, actor)) as db:
            mobile.enable_load_extension(True)
            try:
                mobile.load_extension("mod_spatialite")
            finally:
                mobile.enable_load_extension(False)
            mobile.row_factory = sqlite3.Row
            mobile.execute("BEGIN")
            original_count, = db.execute("SELECT COUNT(*) FROM prestations").fetchone()
            srid = installed_srid(db)
            with transaction(db):
                for table in LAYERS:
                    for row in records(mobile, table, srid):
                        try:
                            ids.append(insert(db, row, table, srid, project, dest))
                        except (ValueError, sqlite3.Error, TypeError) as exc:
                            raise ValueError(f"{table} / fiche {row['fid']} : {exc}") from exc
        with closing(connect(database, "Vérification", readonly=True)) as reader:
            if (reader.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                    or reader.execute("PRAGMA foreign_key_check").fetchall()
                    or reader.execute("SELECT COUNT(*) FROM _ecriture").fetchone() != (0,)
                    or reader.execute("SELECT COUNT(*) FROM prestations").fetchone() != (original_count + len(ids),)):
                raise ValueError("Échec du contrôle d’intégrité après réouverture")
            for identifier in ids:
                valid = reader.execute(
                    "SELECT ST_IsValid(p.geom)=1 AND ST_IsEmpty(p.geom)=0 AND ST_SRID(p.geom)=? AND "
                    "(p.nombre_points,p.longueur_m,p.surface_m2,p.type_geometrie,p.type_geometrie_postgis) "
                    "IS (m.nombre_points,m.longueur_m,m.surface_m2,m.type_geometrie,m.type_geometrie_postgis) "
                    "FROM prestations p JOIN _mesures m ON m.id=p.id WHERE p.id=?", (srid, identifier)).fetchone()
                if valid != (1,):
                    raise ValueError(f"Échec du contrôle des mesures : {identifier}")
        dest.rename(destination)
    return ids


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projet", type=Path, help="Dossier contenant collecte.gpkg et les photographies terrain")
    parser.add_argument("sortie", type=Path, help="Nouveau dossier destiné à la copie Montagny intégrée")
    parser.add_argument("--auteur", required=True, help="Auteur de la transaction d’intégration")
    args = parser.parse_args()
    ids = integrate(args.projet, args.sortie, args.auteur)
    print(f"{len(ids)} prestation(s) intégrée(s) dans {args.sortie / 'montagny.sqlite'}")
