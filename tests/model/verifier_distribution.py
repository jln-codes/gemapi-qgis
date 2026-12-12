"""Contrôler le dossier distribuable et ses index spatiaux sur une copie jetable."""
import argparse
import configparser
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import lzma
import shutil
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sqlite3
import tarfile
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from qualifier_sqlite04 import compare_fixture
from plugin.tools.build_plugin import (DEMO_MEMBER, DEMO_STORAGE, NOTICES, PHOTO_MANIFEST, check_files,
                                      extract_demo, manifest, validate_archive, validate_plugin)
from plugin.gemapi_qgis.spatialite import VERSION, connect, transaction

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


def verify(distribution, folder, reference):
    version = validate_plugin()
    check_files(distribution, manifest(version))
    plugin = distribution / f"gemapi-qgis-{version}.zip"
    validate_archive(plugin)
    with ZipFile(plugin) as package:
        check_content(package)
        metadata = configparser.ConfigParser(interpolation=None)
        metadata.read_string(package.read("gemapi_qgis/metadata.txt").decode("utf-8"))
        assert metadata["general"]["qgisMinimumVersion"] == "3.44"
        assert metadata["general"]["version"] == version
        payload = package.read("gemapi_qgis/" + DEMO_MEMBER)
    with tarfile.open(fileobj=BytesIO(lzma.decompress(payload))) as archive:
        names = archive.getnames()
        media = [name for name in names if name.endswith('.jpg')]
        assert len(names) == 8 and len(media) == 5
        mapping = DEMO_STORAGE["photo_manifest"](archive.extractfile(PHOTO_MANIFEST.name).read())
        assert all(archive.extractfile(name).read() == (ROOT / 'demo/photos' / Path(name).name).read_bytes()
                   for name in media)
    demo = folder / "Montagny"
    extract_demo(plugin, demo)
    with ZipFile(demo / "prestations_demo.qgz") as project:
        check_content(project)
        xml = ElementTree.fromstring(project.read("prestations_demo.qgs"))
    layers = xml.findall("./projectlayers/maplayer")
    vectors = [layer for layer in layers if layer.findtext("provider") == "spatialite"]
    template = ElementTree.parse(ROOT / "demo/projet/montagny.qgs.in")
    assert {layer.findtext("id") for layer in layers} == {layer.findtext("id") for layer in template.findall("./projectlayers/maplayer")}
    assert {r.get("id") for r in xml.findall("relations/relation")} == {r.get("id") for r in template.findall("relations/relation")}
    for table in ("contour_administratif", "bassin_hydrographique"):
        layer = next(layer for layer in layers if layer.findtext("id") == f"montagny_{table}")
        assert layer.find("fieldConfiguration/field[@name='nom']") is not None
        assert layer.find("aliases/alias[@field='nom']") is not None
        note = layer.find("attributeEditorForm/attributeEditorTextElement[@name='Note :']")
        assert note is not None and note.text == "Un seul multipolygone autorisé."
        assert layer.find("attributeEditorForm/attributeEditorField[@name='nom']") is not None
        assert [f.get('name') for f in layer.findall('attributeEditorForm/attributeEditorField')] == [
            'nom', 'surface_km2_numerique']
        assert layer.find("attributetableconfig/columns/column[@name='surface_km2_numerique']").get("hidden") == "0"
        tree_layer = xml.find(f".//layer-tree-layer[@id='montagny_{table}']")
        assert tree_layer is not None and tree_layer.get("checked") == "Qt::Checked"
        assert layer.find("attributetableconfig/columns/column[@name='nom']") is not None
    assert all(layer.findtext("datasource").startswith("dbname='./montagny.sqlite' ") for layer in vectors)
    other, = [layer for layer in layers if layer not in vectors]
    assert other.findtext("provider") == "wms" and "https://tile.openstreetmap.org/" in other.findtext("datasource")
    for element in xml.iter():
        for value in (element.text or "", *element.attrib.values()):
            assert not re.match(r"^(?:file:|/[^/]|[a-zA-Z]:[\\/]|\\\\)", value.strip()), element.tag

    db_path = demo / "montagny.sqlite"
    if reference:
        compare_fixture(db_path, reference)
    with closing(connect(db_path, "Distribution", readonly=True)) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        catalogue = db.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema "
                               "WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        payload = "".join("\t".join("" if value is None else str(value) for value in row) + "\n"
                          for row in catalogue).encode("utf-8")
        expected = (ROOT / "model/catalogue.sha256").read_text(encoding="ascii").split()[0]
        assert sha256(payload).hexdigest() == expected, "Signature du catalogue installé"
        for table in ("contour_administratif", "bassin_hydrographique"):
            fields = {row[1]: row for row in db.execute(f"PRAGMA table_xinfo({table})")}
            column = fields["nom"]
            assert column[2] == "TEXT" and column[3] == 0 and column[4] is None
            assert db.execute(f"SELECT COUNT(*) FROM {table} WHERE nom IS NOT NULL").fetchone() == (0,)
            assert fields["surface_km2"][6] == 2
            assert db.execute(f"SELECT surface_km2=ST_Area(geom)/1000000.0 FROM {table}").fetchall() == [(1,)]
        assert db.execute("PRAGMA user_version").fetchone() == (VERSION,)
        sections = {row[1]: row for row in db.execute('PRAGMA table_xinfo(ah_sections)')}
        assert sections['longueur_m'][6] == 2
        assert db.execute('SELECT count(*) FROM ah_sections WHERE longueur_m IS NOT ST_Length(geom_reference)').fetchone() == (0,)
        assert db.execute("SELECT categorie, count(*) FROM ah GROUP BY categorie ORDER BY categorie").fetchall() == [
            ("RC", 2), ("ZEC", 3)]
        storage = {row[1]: row for row in db.execute("PRAGMA table_xinfo(ah_stockage)")}
        assert "categorie" not in storage and all(storage[f"surface_{u}"][6] == 2 for u in ("m2", "ha", "km2"))
        assert db.execute("SELECT COUNT(*) FROM ah_stockage WHERE surface_ha IS NOT ST_Area(geom)/10000.0").fetchone() == (0,)
        urgency = next(row for row in db.execute("PRAGMA table_info(observations)") if row[1] == "urgence_id")
        assert urgency[3:5] == (1, "'RefUrgence:99'")
        assert db.execute("SELECT COUNT(*) FROM prestations__ah").fetchone() == (36,)
        assert db.execute("SELECT CheckSpatialMetaData()").fetchone() == (3,)
        originals = {p.name: p for p in (ROOT / "demo/photos").glob("photo_*.jpg")}
        assert len(originals) == 5
        assert db.execute("SELECT count(*), count(DISTINCT storage_key) FROM photos").fetchone() == (110, 110)
        counts = db.execute("""SELECT n,COUNT(*) FROM (
            SELECT COUNT(p.id) n FROM observations o LEFT JOIN photos p ON p.observation_id=o.id
            GROUP BY o.id) GROUP BY n ORDER BY n""").fetchall()
        assert counts == [(0, 158), (1, 1), (2, 2)]
        missing, present = {}, set()
        for photo, uid, slot, path in db.execute("SELECT id,prestation_id,ordre,storage_key FROM photos"):
            if path not in mapping:
                assert path == f"photos/absente-test-pdf-{uid}-{slot}.jpg"
                assert not (demo / path).exists() and uid not in missing
                missing[uid] = slot
            else:
                assert path == f"photos/{photo}.jpg"
                present.add(path)
        assert list(missing.values()).count(1) == list(missing.values()).count(2) == 10
        assert len(present) == 90 and present == set(mapping)
        for name, source in NOTICES.items():
            assert (distribution / name).read_bytes() == source.read_bytes(), name
        assert {file.relative_to(demo).as_posix() for file in (demo / "photos").iterdir()} == present
        files = [demo / path for path in present]
        assert len({path.stat().st_ino for path in files}) == 90
        for path, name in mapping.items():
            file = demo / path
            assert not file.is_symlink() and file.stat().st_nlink == 1
            assert file.read_bytes() == originals[name].read_bytes(), path
        assert db.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
        views = dict(db.execute("SELECT view_name,read_only FROM views_geometry_columns"))
        assert views and all(views.values())
        for name in views:
            assert db.execute("SELECT 1 FROM sqlite_schema WHERE name=? AND type='view'", (name,)).fetchone()
        geometry = db.execute("SELECT f_table_name,f_geometry_column,srid,coord_dimension,spatial_index_enabled FROM geometry_columns").fetchall()
        assert len(geometry) == 31 and sum(row[4] for row in geometry) == 26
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
    # Vérifier les permissions et la saisie des libellés sur une copie jetable.
    named_path = folder / "nom-test.sqlite"
    shutil.copyfile(db_path, named_path)
    with closing(sqlite3.connect(named_path)) as raw:
        raw.enable_load_extension(True)
        raw.load_extension("mod_spatialite")
        raw.enable_load_extension(False)
        try:
            raw.execute("UPDATE contour_administratif SET nom='refusé'")
        except sqlite3.DatabaseError:
            raw.rollback()
        else:
            raise AssertionError("Modification sans contexte GEMAPI acceptée")
    names = {"contour_administratif": "Contour de recette",
             "bassin_hydrographique": "Bassin de recette"}
    with closing(connect(named_path, readonly=True)) as db:
        actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
    with closing(connect(named_path, actor)) as db:
        with transaction(db):
            for table, name in names.items():
                db.execute(f"UPDATE {table} SET nom=?", (name,))
    with closing(connect(named_path, readonly=True)) as db:
        for table, name in names.items():
            assert db.execute(f"SELECT nom FROM {table}").fetchone() == (name,)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    print(f"Modèle {VERSION}, {len(geometry)} colonnes géométriques, {sum(row[4] for row in geometry)} index spatiaux, "
          f"{len(views)} vues spatiales en lecture seule, {len(media)} JPEG sources, "
          f"{len(present)} JPEG matérialisés, {len(vectors)} couches locales.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("--reference", type=Path, help="Base témoin pour les tables de la démonstration et le catalogue")
    args = parser.parse_args()
    with TemporaryDirectory(dir=ROOT / "audits") as folder:
        verify(args.distribution, Path(folder), args.reference)
