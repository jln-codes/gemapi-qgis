"""Recette Linux du service installé, dans QGIS Desktop sans réseau ni montage du dépôt."""
import argparse
from contextlib import closing
import hashlib
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import traceback
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

SANDBOX = Path("/recette")
SCENARIOS = (2154, 3946, 3950)


def expect(error, function, *args):
    try:
        function(*args)
    except error:
        return
    raise AssertionError(f"{function.__name__} aurait dû lever {error}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()


def check_failures(directory, source):
    from gemapi_qgis import project_service as service
    sentinel = directory / "existant"
    sentinel.mkdir()
    original = sentinel / "personnel"
    original.write_text("à préserver")
    for name in ("", "..", "sous/projet", "nul", "x.", "a\\b"):
        expect(ValueError, service.create_project, name, directory)
    expect(ValueError, service.create_project, "SCR", directory, 4326)
    expect(FileExistsError, service.create_project, "existant", directory)
    expect(NotADirectoryError, service.create_project, "Fichier", original)
    expect(FileNotFoundError, service.create_project, "Absent", directory / "inexistant")
    publish = service._publish_folder

    def collision(staged, destination):
        destination.mkdir()  # Un autre processus publie même un dossier vide.
        publish(staged, destination)

    with patch.object(service, "_publish_folder", collision):
        expect(FileExistsError, service.create_project, "collision", directory)
    assert (directory / "collision").is_dir()
    with patch.object(service, "_validate_pair", side_effect=KeyboardInterrupt):
        expect(KeyboardInterrupt, service.create_project, "interrompu", directory)
    assert not (directory / "interrompu").exists() and not list(directory.glob(".gemapi-*"))
    from gemapi_qgis.spatialite import connect, transaction
    build = service.build_database

    def unexpected_data(*args, **kwargs):
        path = build(*args, **kwargs)
        with closing(connect(path, "Essai de validation")) as db, transaction(db):
            db.execute("INSERT INTO systemes(libelle) VALUES('Objet imprévu')")
        return path

    with patch.object(service, "build_database", unexpected_data):
        expect(ValueError, service.create_project, "non vierge", directory)
    assert not (directory / "non vierge").exists() and not list(directory.glob(".gemapi-*"))
    assert original.read_text() == "à préserver"

    unrelated = directory / "étrangère.sqlite"
    with closing(sqlite3.connect(unrelated)) as db:
        db.execute("CREATE TABLE exemple(id)")
    assert service.inspect_source(unrelated).kind == "foreign"
    original_800 = SANDBOX / "reference-800.sqlite"
    before = digest(original_800)
    legacy = service.inspect_source(original_800)
    assert legacy.kind == "incompatible" and "Ancien modèle GEMAPI 800" in legacy.reason
    expect(ValueError, service.create_associated_project, original_800)
    expect(ValueError, connect, original_800, "Recette d’écriture refusée")
    assert digest(original_800) == before
    invalid = directory / "incompatible.sqlite"
    shutil.copyfile(source, invalid)
    with closing(sqlite3.connect(invalid)) as db:
        db.execute("PRAGMA user_version=799")
    assert service.inspect_source(invalid).kind == "incompatible"
    with closing(sqlite3.connect(invalid)) as db:
        db.execute("PRAGMA user_version=800")
    legacy = service.inspect_source(invalid)
    assert legacy.kind == "incompatible" and "Ancien modèle GEMAPI 800" in legacy.reason
    expect(ValueError, service.create_associated_project, invalid)
    with closing(sqlite3.connect(invalid)) as db:
        db.execute("PRAGMA user_version=900")
        db.execute("DROP TRIGGER auteur_techniciens_UPDATE")
    assert service.inspect_source(invalid).kind == "incompatible"
    expect(ValueError, service.create_associated_project, invalid)

    orphan = directory / "Base indépendante.sqlite"
    shutil.copyfile(source, orphan)
    before = digest(orphan)
    assert service.inspect_source(orphan).projects == ()
    occupied = orphan.with_suffix(".qgz")
    occupied.write_bytes(b"fichier personnel")
    expect(FileExistsError, service.create_associated_project, orphan)
    assert occupied.read_bytes() == b"fichier personnel"
    associated = service.create_associated_project(orphan, directory / "Projet associé.qgz")
    assert service.inspect_source(associated).databases == (orphan,)
    assert service.inspect_source(orphan).projects == (associated,)
    other = directory / "Autre vue.qgz"
    shutil.copyfile(associated, other)
    assert set(service.inspect_source(orphan).projects) == {other, associated}
    expect(FileExistsError, service.create_associated_project, orphan)
    assert digest(orphan) == before
    separate = directory / "Projets séparés"
    separate.mkdir()
    second_db = directory / "Autre base.sqlite"
    shutil.copyfile(source, second_db)
    expect(ValueError, service.create_associated_project, second_db, separate / "Territoire.qgz")
    assert not list(separate.iterdir())


def construction():
    from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsProject
    from gemapi_qgis import project_service as service
    from gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
    from gemapi_qgis.spatialite import connect

    root = SANDBOX / "Vierges"
    root.mkdir()
    current = QgsProject.instance()
    assert not current.fileName()
    selection = SANDBOX / "catalogue"
    srids = (int(selection.read_text()),) if selection.exists() else QUALIFIED_BUSINESS_CRS
    for srid in srids:
        name = f"Rivière d'été {srid}"
        qgz = service.create_project(name, root, srid)
        database = qgz.with_suffix(".sqlite")
        assert not current.fileName()
        assert {p.name for p in qgz.parent.iterdir()} == {qgz.name, database.name, "photos"}
        assert not list((qgz.parent / "photos").iterdir())
        selection = service.inspect_source(database)
        assert (selection.kind, selection.srid, selection.projects) == ("database", srid, (qgz,))
        assert service.inspect_source(qgz).databases == (database,)
        project = QgsProject()
        assert project.read(str(qgz)) and project.crs().postgisSrid() == srid
        geographic = QgsCoordinateReferenceSystem("EPSG:4326")
        domain = QgsCoordinateTransform(geographic, project.crs(), project).transformBoundingBox(project.crs().bounds())
        assert project.viewSettings().defaultViewExtent().toString(3) == domain.toString(3)
        from check_project_900 import check_project
        check_project(project)
        project.clear()
        with closing(connect(database, "Recette indépendante", readonly=True)) as db:
            assert db.execute("PRAGMA user_version").fetchone() == (900,)
            assert db.execute("SELECT DISTINCT srid FROM geometry_columns").fetchall() == [(srid,)]
            indexed = db.execute("SELECT f_table_name,f_geometry_column FROM geometry_columns WHERE spatial_index_enabled=1").fetchall()
            assert len(indexed) == 18
            for table, field in indexed:
                index = f"idx_{table}_{field}"
                assert db.execute("SELECT 1 FROM sqlite_schema WHERE name=? AND type='table'", (index,)).fetchone()
            assert db.execute("SELECT count(*) FROM types_prestations").fetchone()[0] > 0
            assert all(db.execute(f'SELECT count(*) FROM "{table}"').fetchone() == (0,) for table in
                       ("cours_eau", "sites_terrestres", "prestations", "ah", "digues", "photos", "observations"))
        print(f"EPSG:{srid} : base vierge, couches et relations 08B valides", flush=True)
    errors = SANDBOX / "Erreurs"
    errors.mkdir()
    check_failures(errors, database)


def first_writes(iface, folder, srid):
    from qgis.core import QgsDataSourceUri, QgsGeometry, QgsProject, QgsVectorLayerUtils
    from qgis.utils import plugins
    from gemapi_qgis.browser_connection import register_project_databases
    from gemapi_qgis.spatialite import connect
    from test_storage_crs_desktop import WITNESSES, exercise
    from gemapi_qgis import project_service as service

    qgs = QgsProject.instance()
    assert Path(qgs.fileName()).parent == folder and qgs.crs().postgisSrid() == srid
    dbpath = Path(qgs.fileName()).with_suffix(".sqlite")
    assert plugins["gemapi_qgis"].session.connection().path == dbpath
    names = register_project_databases(qgs)
    assert len(names) == 1 and register_project_databases(qgs) == names
    x, y, _ = WITNESSES[srid]

    def native(table, attrs, wkt=None):
        layer = next(v for v in qgs.mapLayers().values() if v.providerType() == "spatialite" and
                     QgsDataSourceUri(v.source()).table() == table)
        assert layer.startEditing()
        feature = QgsVectorLayerUtils.createFeature(layer, QgsGeometry.fromWkt(wkt) if wkt else QgsGeometry(),
                          {layer.fields().indexOf(field): value for field, value in attrs.items()})
        assert layer.addFeature(feature) and layer.commitChanges(), layer.commitErrors()

    with closing(connect(dbpath, "Recette indépendante", readonly=True)) as reader:
        native("cours_eau", {"nom": "Premier axe", "source": "Synthétique", "direction": 1},
               f"MULTILINESTRING(({x} {y},{x+1000} {y}))")
        assert reader.execute("SELECT direction, ST_SRID(geom), ST_Length(geom) FROM cours_eau").fetchone() == (1, srid, 1000)
        for table in ("ah", "prestataires", "techniciens"):
            native(table, {"nom": "Témoin"})
        native("systemes", {"libelle": "Système témoin"})
        parent, = reader.execute("SELECT id FROM ah").fetchone()
        native("ah_stockage", {"nom": "Premier stockage", "ah_id": parent},
               f"POLYGON(({x+200} {y-50},{x+500} {y-50},{x+500} {y+50},{x+200} {y+50},{x+200} {y-50}))")
        assert reader.execute("SELECT ah_id,ST_Area(geom) FROM ah_stockage").fetchone() == (parent, 30000)
    exercise(iface, folder, srid, database_name=dbpath.name)
    # Construire un QGZ pour une base désormais renseignée et vérifier son emprise.
    orphan_dir = SANDBOX / f"Base seule {srid}"
    orphan_dir.mkdir()
    orphan = orphan_dir / dbpath.name
    with closing(sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True)) as reader:
        with closing(sqlite3.connect(orphan)) as copy:
            reader.backup(copy)
    before = digest(orphan)
    associated = service.create_associated_project(orphan)
    assert digest(orphan) == before
    checked = QgsProject()
    assert checked.read(str(associated))
    extent = checked.viewSettings().defaultViewExtent()
    assert extent.xMinimum() <= x and extent.xMaximum() >= x + 1000 and extent.width() < 2000
    assert checked.crs().postgisSrid() == srid
    checked.clear()
    print(f"EPSG:{srid} : projet déplacé, explorateur, premières écritures et base seule vérifiés", flush=True)


def run(iface, srid, repository):
    from qgis.PyQt.QtCore import QTimer
    from qgis.core import QgsProject
    from qgis.utils import plugins
    from gemapi_qgis.project_resources import resource_path
    try:
        assert not Path(repository).exists()
        assert not Path("/proc/net/route").read_text().splitlines()[1:]  # aucune route IPv4
        assert "gemapi_qgis" in plugins
        assert resource_path("schema.sql").is_relative_to(SANDBOX / "profil")
        if srid:
            first_writes(iface, Path(QgsProject.instance().fileName()).parent, srid)
        else:
            construction()
        (SANDBOX / f"resultat-{srid}").write_text("OK")
    except BaseException:
        (SANDBOX / f"resultat-{srid}").write_text(traceback.format_exc())
    finally:
        iface.mapCanvas().stopRendering()
        QgsProject.instance().setDirty(False)
        QTimer.singleShot(0, iface.actionExit().trigger)


def check_abrupt_exit(plugins_dir, parent):
    """Couper le processus juste avant publication, sans dérouler les finally Python."""
    parent.mkdir()
    witness = parent / "personnel"
    witness.write_text("à préserver")
    code = """
import os, sys
from qgis.core import QgsApplication
sys.path.insert(0, sys.argv[1])
from gemapi_qgis import project_service as service
app = QgsApplication([], False)
app.initQgis()
service._publish_folder = lambda staged, destination: os._exit(37)
service.create_project("Inachevé", sys.argv[2])
"""
    process = subprocess.run([sys.executable, "-I", "-c", code, str(plugins_dir), str(parent)], check=False)
    assert process.returncode == 37 and not (parent / "Inachevé").exists()
    orphan, = parent.glob(".gemapi-*")
    assert (orphan / "Inachevé/Inachevé.qgz").is_file() and witness.read_text() == "à préserver"


def inside(repository):
    from linux_desktop import named_temporary_files
    named_temporary_files()
    profiles = SANDBOX / "profil"
    profile = profiles / "profiles/default"
    with ZipFile(SANDBOX / "extension.zip") as archive:
        archive.extractall(profile / "python/plugins")
    (profile / "QGIS").mkdir()
    (profile / "QGIS/QGIS3.ini").write_text("[PythonPlugins]\ngemapi_qgis=true\n")
    check_abrupt_exit(profile / "python/plugins", SANDBOX / "Arrêt brutal")
    scenarios = (0,) if (SANDBOX / "catalogue").exists() else (0, *SCENARIOS)
    requested = SANDBOX / "parcours"
    if requested.exists():
        srid = int(requested.read_text())
        scenarios = (srid,)
        code = ("from qgis.core import QgsApplication; import sys; "
                "q=QgsApplication([],False); q.setPrefixPath('/usr',True); q.initQgis(); "
                "sys.path.insert(0,sys.argv[1]); from gemapi_qgis.project_service import create_project; "
                "create_project(sys.argv[2],sys.argv[3],int(sys.argv[4]))")
        (SANDBOX / "Vierges").mkdir()
        subprocess.run([sys.executable, "-c", code, str(profile / "python/plugins"), f"Rivière d'été {srid}",
                        str(SANDBOX / "Vierges"), str(srid)], check=True)
    for srid in scenarios:
        entry = SANDBOX / "entree.py"
        entry.write_text("import sys\nfrom qgis.utils import iface\nfrom qgis.PyQt.QtCore import QTimer\n"
                         "sys.path.insert(0,'/recette')\nfrom test_project_autonomy import run\n"
                         f"QTimer.singleShot(0,lambda:run(iface,{srid},{repository!r}))\n")
        args = ["qgis", "--profiles-path", str(profiles), "--nologo", "--noversioncheck", "--code", str(entry)]
        if srid:
            name = f"Rivière d'été {srid}"
            moved = SANDBOX / "Dossier déplacé" / str(srid)
            shutil.copytree(SANDBOX / "Vierges" / name, moved)
            args.extend(["--project", str(moved / (name + ".qgz"))])
        result = SANDBOX / f"resultat-{srid}"
        try:
            with subprocess.Popen(args) as desktop:
                try:
                    desktop.wait(timeout=1200 if srid == 0 else 600)
                except subprocess.TimeoutExpired:
                    subprocess.run(["xwininfo", "-root", "-tree"], check=False)
                    desktop.kill()
                    raise
                if desktop.returncode:
                    raise RuntimeError(f"QGIS a quitté avec le code {desktop.returncode}")
        finally:
            if result.is_file() and result.read_text() != "OK":
                raise RuntimeError(result.read_text())
        assert result.read_text() == "OK"
    with ZipFile(SANDBOX / "Projets-vierges-900.zip", "x", ZIP_DEFLATED) as archive:
        for path in sorted((SANDBOX / "Vierges").rglob("*")):
            if path.is_file() or path.name == "photos":
                assert not path.name.endswith(("-journal", "-wal", "-shm"))
                archive.write(path, path.relative_to(SANDBOX / "Vierges"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("destination", type=Path)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--parcours", type=int, choices=SCENARIOS, help="Rejouer les écritures sur un seul SCR")
    selection.add_argument("--catalogue", type=int, help="Rejouer la construction et le contrôle de catalogue sur un SCR")
    args = parser.parse_args()
    work = args.destination.resolve()
    work.mkdir(parents=True)
    if args.parcours:
        (work / "parcours").write_text(str(args.parcours))
    if args.catalogue:
        (work / "catalogue").write_text(str(args.catalogue))
    (work / "home").mkdir()
    tests = Path(__file__).resolve().parent
    for name in ("test_project_autonomy.py", "test_storage_crs_desktop.py", "check_project_900.py", "linux_desktop.py"):
        shutil.copyfile(tests / name, work / name)
    shutil.copyfile(args.zip, work / "extension.zip")
    copy_reference_800(work, tests.parents[1])
    sandbox_desktop(work, Path(__file__).name, tests.parents[1])


def copy_reference_800(work, repository):
    reference = work / "reference-800.sqlite"
    with reference.open("xb") as target:
        subprocess.run(["git", "show", "d66cabe:dist/montagny.sqlite"], stdout=target,
                       cwd=repository, check=True)
    assert digest(reference).hex() == "d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e"


def sandbox_desktop(work, script, repository):
    subprocess.run(["bwrap", "--unshare-net", "--unshare-pid", "--die-with-parent", "--new-session",
                    "--ro-bind", "/usr", "/usr", "--ro-bind", "/etc", "/etc",
                    "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
                    "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--dir", "/run",
                    "--bind", str(work), "/recette", "--chdir", "/recette", "--clearenv",
                    "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/recette/home",
                    "--setenv", "LANG", "C.UTF-8", "--setenv", "QT_QUICK_BACKEND", "software",
                    "--setenv", "OPENBLAS_NUM_THREADS", "1", "--setenv", "OMP_NUM_THREADS", "1",
                    "xvfb-run", "-a", "/usr/bin/python3", f"/recette/{script}",
                    "--inside", str(repository)], check=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--inside"]:
        inside(sys.argv[2])
    else:
        main()
