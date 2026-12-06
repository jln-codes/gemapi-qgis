"""Contrôler les deux archives DIST-01 sur une extraction jetable."""
import argparse
import configparser
from contextlib import closing
from io import BytesIO
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sqlite3
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from qualifier_sqlite04 import compare_fixture
from plugin.tools.build_plugin import validate_archive
from plugin.gemapi_app.spatialite import connect

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = re.compile(rb"(?:/home/|/Users/|/mnt/[a-z]/|/tmp/|[A-Za-z]:[\\/]Users[\\/]|"
                     rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
                     rb"(?:postgres(?:ql)?://)[^\s/@]+:[^\s/@]+@|"
                     rb"(?:MISTRAL_API_KEY|password)\s*=\s*[\"']?[A-Za-z0-9_-]{16,})", re.I)


def check_content(package):
    names = package.namelist()
    assert len(names) == len(set(names)) and package.testzip() is None
    for name in names:
        assert not PureWindowsPath(name).drive and not name.startswith(("/", "\\")) and ".." not in PurePosixPath(name).parts
        assert not PRIVATE.search(package.read(name)), f"Chemin privé ou valeur sensible dans {name}"


def verify(distribution, folder):
    plugin = distribution / "gemapi-app-0.8.11.zip"
    validate_archive(plugin)
    with ZipFile(plugin) as package:
        check_content(package)
        metadata = configparser.ConfigParser(interpolation=None)
        metadata.read_string(package.read("gemapi_app/metadata.txt").decode("utf-8"))
        assert metadata["general"]["qgisMinimumVersion"] == "3.44"
        assert metadata["general"]["version"] == "0.8.11"
    with ZipFile(distribution / "montagny-spatialite-v0.8.0.zip") as package:
        check_content(package)
        with ZipFile(BytesIO(package.read("Montagny/prestations_demo.qgz"))) as project:
            check_content(project)
            xml = ElementTree.fromstring(project.read("prestations_demo.qgs"))
        layers = xml.findall("./projectlayers/maplayer")
        vectors = [layer for layer in layers if layer.findtext("provider") == "spatialite"]
        assert len(layers) == 36 and len(vectors) == 35
        assert all(layer.findtext("datasource").startswith("dbname='./montagny.sqlite' ") for layer in vectors)
        other, = [layer for layer in layers if layer not in vectors]
        assert other.findtext("provider") == "wms" and "https://tile.openstreetmap.org/" in other.findtext("datasource")
        for element in xml.iter():
            for value in (element.text or "", *element.attrib.values()):
                assert not re.match(r"^(?:file:|/[^/]|[a-zA-Z]:[\\/]|\\\\)", value.strip()), element.tag

        package.extractall(folder)
        demo = folder / "Montagny"
        db_path = demo / "montagny.sqlite"
        compare_fixture(db_path, ROOT / "demo/montagny.sqlite")
        with closing(connect(db_path, "Distribution", readonly=True)) as db:
            assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
            assert db.execute("SELECT CheckSpatialMetaData()").fetchone() == (3,)
            photos = {row[0] for row in db.execute("SELECT storage_key FROM photos UNION "
                                                  "SELECT photo_1 FROM prestations UNION SELECT photo_2 FROM prestations") if row[0]}
            assert len(photos) == 220
            assert db.execute("SELECT count(*) FROM photos").fetchone() == (215,)
            sources = {"LIRE-MOI.txt": ROOT / "demo/LIRE-MOI.txt", "implantations.qgz": ROOT / "demo/implantations.qgz",
                       "prestations_demo.qgz": ROOT / "demo/prestations_demo.qgz", "SOURCES.md": ROOT / "demo/data/SOURCES.md",
                       "NOTICE": ROOT / "NOTICE", "LICENSE": ROOT / "LICENSE"}
            assert all(re.fullmatch(r"photos/[A-Za-z0-9_-]+[.]jpg", name) for name in photos)
            sources.update({name: ROOT / "demo" / name for name in photos})
            assert set(package.namelist()) == {"Montagny/" + name for name in (*sources, "montagny.sqlite")}
            for name, source in sources.items():
                assert package.read("Montagny/" + name) == source.read_bytes(), name
            assert db.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
            assert db.execute("SELECT count(*) FROM views_geometry_columns WHERE read_only=1").fetchone() == (14,)
            with closing(connect(ROOT / "demo/montagny.sqlite", "Témoin", readonly=True)) as reference:
                for table in ("geometry_columns", "views_geometry_columns", "spatial_ref_sys"):
                    query = f"SELECT * FROM {table} ORDER BY 1, 2"
                    assert db.execute(query).fetchall() == reference.execute(query).fetchall(), table
            geometry = db.execute("SELECT f_table_name,f_geometry_column,srid,coord_dimension,spatial_index_enabled FROM geometry_columns").fetchall()
            assert len(geometry) == 22
            for table, field, srid, dimension, _ in geometry:
                assert srid == 2154 and dimension == 2
                assert not db.execute(f'SELECT 1 FROM "{table}" WHERE "{field}" IS NOT NULL AND '
                                      f'(ST_SRID("{field}")<>2154 OR ST_IsValid("{field}")<>1) LIMIT 1').fetchone(), (table, field)
        # CheckSpatialIndex utilise une table temporaire de travail sur la copie extraite.
        with closing(sqlite3.connect(db_path)) as db:
            db.enable_load_extension(True)
            db.load_extension("mod_spatialite")
            db.enable_load_extension(False)
            for table, field, _, _, indexed in geometry:
                if indexed:
                    assert db.execute("SELECT CheckSpatialIndex(?,?)", (table, field)).fetchone() == (1,), (table, field)
        print(f"48 tables, {len(geometry)} colonnes géométriques, {sum(row[4] for row in geometry)} index spatiaux, "
              f"14 vues spatiales en lecture seule, {len(photos)} JPEG, {len(vectors)} couches locales.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(dir=ROOT / "audits") as folder:
        verify(args.distribution, Path(folder))
