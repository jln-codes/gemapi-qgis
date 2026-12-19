"""Construire et ouvrir les dix couples vierges sur un dossier de recette neuf."""
import argparse
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sqlite3
from xml.etree import ElementTree as ET

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject
from model.generer import build, export_sql, SCHEMA
from plugin.tools.projet_qgis import GROUPS, ROOT, archive, canonical, generate, layers
from plugin.gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
from plugin.gemapi_qgis.spatialite import connect, installed_srid, transaction


def check_presentation(project_path, database):
    """Comparer la configuration métier et chaque URI à celles du gabarit livré."""
    source = ROOT / "demo/projet"
    expected = ET.parse(source / "montagny.qgs.in").getroot()
    from plugin.gemapi_qgis.project_template import complete_template
    complete_template(expected)
    package = archive(project_path)
    actual = package["root"]
    for entry, content in package["members"]:
        if entry.filename.endswith("_styles.db"):
            assert content == (source / "styles.db").read_bytes()
    def normalize(value, name):
        if not value.startswith("dbname="):
            return value
        uri = QgsDataSourceUri(value)
        assert uri.database() == name
        uri.setDatabase("GEMAPI")
        return uri.uri(False)

    for root, name in ((expected, "@BASE_RELATIVE@"), (actual, "./" + database.name)):
        for node in root.iter():
            if node.text:
                node.text = normalize(node.text, name)
            for key, value in node.attrib.items():
                node.set(key, normalize(value, name))
    for tag in ("transaction", "relations", "layer-tree-group"):
        assert expected.find(tag) is not None
        assert canonical(expected.find(tag)) == canonical(actual.find(tag)), tag
    originals, targets = layers(expected), layers(actual)
    assert originals.keys() == targets.keys()
    tags = ["datasource", "provider", "layername", *(tag for group in GROUPS.values() for tag in group)]
    for identifier, original in originals.items():
        target = targets[identifier]
        assert original.get("readOnly") == target.get("readOnly")
        for tag in tags:
            assert canonical(original.find(tag)) == canonical(target.find(tag)), (identifier, tag)


def qualify(directory):
    refs = re.findall(r"^INSERT INTO (\w+) ", SCHEMA.read_text(), re.M)
    refs = sorted(set(refs) - {"views_geometry_columns"})
    assert len(refs) == 21
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as tmp:
        path = Path(tmp) / "invalide.sqlite"
        for options in ({"srid": 4326}, {"srid": 3950, "demo": True}):
            try:
                build(path, **options)
            except ValueError:
                assert not path.exists()
            else:
                raise AssertionError(f"Construction inattendue avec {options}")
        sql = export_sql(Path(tmp) / "CC50.sql", srid="EPSG:3950").read_text()
        with closing(sqlite3.connect(":memory:")) as db:
            db.enable_load_extension(True)
            db.load_extension("mod_spatialite")
            db.enable_load_extension(False)
            db.executescript(sql)
            assert db.execute("SELECT DISTINCT srid FROM geometry_columns").fetchall() == [(3950,)]
    baseline = None
    for srid in QUALIFIED_BUSINESS_CRS:
        folder = directory / str(srid)
        folder.mkdir(parents=True)
        (folder / "photos").mkdir()
        path = build(folder / "Patrimoine local.sqlite", srid=srid)
        with closing(connect(path, "Recette")) as db:
            assert installed_srid(db) == srid
            assert db.execute("SELECT srid,lower(auth_name),auth_srid FROM spatial_ref_sys").fetchall() == [(srid,"epsg",srid)]
            geometry = db.execute("SELECT f_table_name,f_geometry_column,geometry_type,coord_dimension,spatial_index_enabled "
                                  "FROM geometry_columns ORDER BY 1,2").fetchall()
            assert len(geometry) == 23
            for table, field, _, dimension, indexed in geometry:
                assert dimension == 2 and not db.execute(f'SELECT 1 FROM "{table}" LIMIT 1').fetchone()
                if indexed:
                    assert db.execute("SELECT CheckSpatialIndex(?,?)",(table,field)).fetchone() == (1,)
            assert sum(g[-1] for g in geometry) == 18
            views = db.execute("SELECT * FROM views_geometry_columns ORDER BY view_name").fetchall()
            assert len(views) == 30 and all(v[-1] for v in views)
            reference_rows = {t: db.execute(f'SELECT * FROM "{t}" ORDER BY 1').fetchall() for t in refs}
            catalogue = db.execute("SELECT type,name FROM sqlite_schema ORDER BY type,name").fetchall()
            state = (geometry, views, reference_rows, catalogue)
            if baseline is None:
                baseline = state
            assert state == baseline
            try:
                with transaction(db):
                    db.execute("INSERT INTO milieux_naturels(date_debut,nom,geom) VALUES('2024-01-01','Test',GeomFromText(?,?))",
                               ("MULTIPOLYGON(((0 0,1 0,0 1,0 0)))", 3950 if srid == 2154 else 2154))
            except sqlite3.IntegrityError:
                pass
            else:
                raise AssertionError("Mauvais SRID accepté")
            assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
        project = folder / "Territoire.qgz"
        generate(project,path)
        check_presentation(project,path)
        qgs = QgsProject.instance()
        assert qgs.read(str(project.resolve())) and qgs.crs().authid() == f"EPSG:{srid}"
        assert len(qgs.mapLayers()) == 80 and all(l.isValid() for l in qgs.mapLayers().values())
        for layer in qgs.mapLayers().values():
            if layer.providerType() == "spatialite" and QgsDataSourceUri(layer.source()).geometryColumn():
                assert layer.crs().postgisSrid() == srid, layer.name()
        assert len(qgs.relationManager().relations()) == 179 and all(r.isValid() for r in qgs.relationManager().relations().values())
        assert qgs.viewSettings().defaultViewExtent().crs() == qgs.crs()
        qgs.clear()
        print(f"EPSG:{srid} · {len(refs)} référentiels · 23 géométries · 18 index · 30 vues · 80 couches · 179 relations · intégrité OK",flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dossier", type=Path)
    args = cli.parse_args()
    app = QgsApplication([], False)
    app.initQgis()
    qualify(args.dossier)
