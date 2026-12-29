#!/usr/bin/env python3
"""Validate and build the installable gemapi-qgis QGIS plugin archive."""

from __future__ import annotations

import argparse
import os
import lzma
import tarfile
from io import BytesIO
import shutil
import subprocess
import sqlite3
import sys
from contextlib import closing
from hashlib import file_digest, sha256
from tempfile import TemporaryDirectory
import configparser
import ast
import py_compile
import runpy
import re
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_STORED, ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo


PROJECT_DIR = Path(__file__).resolve().parents[1]
PLUGIN_DIR = PROJECT_DIR / "gemapi_qgis"
DIST_DIR = PROJECT_DIR.parent / "dist" / "gemapi"
PACKAGE_NAME = "gemapi_qgis"
ARCHIVE_NAME = "gemapi-qgis"
REQUIRED_FILES = {"__init__.py", "plugin.py", "creation.py", "management.py", "filter_picker.py", "type_picker.py", "digitize.py", "record.py", "hydro_groups.py", "watercourse_labels.py", "patrimony_spatial.py", "report_data.py", "report_dialog.py", "report_worker.py", "report_pdf.py", "report_synthetic_portrait.py", "pdf_runtime.py", "photo_paths.py", "report_maps.py", "window_geometry.py", "perf.py", "session_data.py", "form.ui", "home.ui", "create.ui", "report.ui", "icons/icon.png", "icons/icon.svg", "assets/votre_logo.webp", "metadata.txt", "help.md", "LICENSE", "COPYING"}
REQUIRED_FILES.update(('permissions.py', 'prestation_focus.py'))
REQUIRED_FILES.update(('sqlite_uri.py', 'report_orientation.py', 'report_composition.py'))
# BEGIN GEMAPI
REQUIRED_FILES.update(('assistant.py', 'assistant_dialog.py', 'voice.py'))
# END GEMAPI
REQUIRED_FILES.update(('form_layout.py', 'patrimony_forms.py', 'admin_dashboard.py', 'form_catalog.py', 'form_relations.py'))
REQUIRED_FILES.add('patrimoine.py')
REQUIRED_FILES.add('report_scope.py')
REQUIRED_FILES.update(('surveillance.py', 'surveillance_data.py', 'surveillance_widgets.py', 'surveillance_media.py'))
REQUIRED_FILES.update(('feature_details.py', 'photo_gallery.py'))
REQUIRED_FILES.update(('photo_records.py', 'associations.py', 'association_picker.py'))
REQUIRED_FILES.update(('reparent_dialog.py', 'reclassification.py', 'reorganization.py', 'patrimony_picker.py'))
REQUIRED_FILES.update(('lifecycle.py', 'lifecycle_dialog.py'))
TERRAIN_MODULES = (
    "__init__", "association_store", "association_transfer", "data", "desktop", "disorder_names",
    "heritage", "heritage_store", "heritage_transfer", "observation_shapes", "package", "permanent", "preparation",
    "operations", "projections", "project", "rasters", "scope", "transfer",
)
REQUIRED_FILES.update(f"terrain/{name}.py" for name in TERRAIN_MODULES)
REQUIRED_FILES.update(("terrain/prestations_terrain.qml", "terrain/README.md"))
ARCHIVE_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ALLOWED_IMPORTS = {"pathlib", "plugin", "creation", "management", "filter_picker", "type_picker", "digitize", "record", "hydro_groups", "watercourse_labels", "patrimony_spatial", "report_data", "report_dialog", "report_worker", "report_pdf", "pdf_runtime", "gemapi_qgis", "qgis", "osgeo", "datetime", "decimal", "uuid", "math", "textwrap", "os", "photo_paths", "report_maps", "window_geometry", "json", "urllib", "shutil", "sys", "tempfile", "collections", "dataclasses", "unicodedata", "traceback", "perf", "hashlib", "contextlib", "contextvars", "functools", "time", "session_data", }
REPORT_EXPORTS = {"filter_option_queries", "build_management_query", "build_report_query", "prepare_rows", "grouped_entries", "measure_lines", "report_warnings"}
ALLOWED_IMPORTS.update(('permissions', 'prestation_focus', 're', 'io'))
# BEGIN GEMAPI
ALLOWED_IMPORTS.update(('assistant', 'assistant_dialog', 'voice', 'difflib', 'array', 'wave'))
# END GEMAPI
REQUIRED_FILES.update(("suivi.py", "report_analytics.py", "secteurs.py", "crs.py", "linked_objects.py", "browser_connection.py", "spatialite.py", "spatialite_operations.py", "native_edit.py", "table_creation.py"))
ALLOWED_IMPORTS.update(("suivi", "html", "report_analytics", "secteurs", "crs", "__future__", "types", "argparse", "linked_objects", "browser_connection", "copy", "getpass", "native_edit", "table_creation", "sqlite3", "spatialite", "spatialite_operations"))
ALLOWED_IMPORTS.update(('base64', 'binascii'))
ALLOWED_IMPORTS.update(('form_layout', 'patrimony_forms', 'admin_dashboard', 'form_catalog', 'form_relations', 'weakref'))
ALLOWED_IMPORTS.add('patrimoine')
ALLOWED_IMPORTS.update(('sqlite_uri', 'report_orientation', 'report_composition'))
ALLOWED_IMPORTS.add('report_scope')
ALLOWED_IMPORTS.update(('surveillance', 'surveillance_data', 'surveillance_widgets', 'surveillance_media'))
ALLOWED_IMPORTS.update(('feature_details', 'photo_gallery'))
ALLOWED_IMPORTS.update(('photo_records', 'associations', 'association_picker'))
REQUIRED_FILES.update(('report_logo.py', 'date_display.py', 'measure_display.py'))
ALLOWED_IMPORTS.update(('reparent_dialog', 'reclassification', 'reorganization', 'patrimony_picker', 'itertools', 'report_logo', 'date_display', 'measure_display'))
ALLOWED_IMPORTS.update(('lifecycle', 'lifecycle_dialog'))
REPORT_SURVEILLANCE = ("report_disorders", "surveillance_report_data")
REQUIRED_FILES.update(f"{name}.py" for name in REPORT_SURVEILLANCE)
ALLOWED_IMPORTS.update(REPORT_SURVEILLANCE)
ALLOWED_IMPORTS.update(TERRAIN_MODULES)
ALLOWED_IMPORTS.add("terrain")



EXTERNAL_FILES = {
    "resources/" + name: PROJECT_DIR.parent / path
    for name, path in runpy.run_path(str(PLUGIN_DIR / "project_resources.py"))["SOURCES"].items()
}
REQUIRED_FILES.update(("constructeur.md", "project_resources.py", "project_template.py", "cartography.py", "project_service.py", "database_builder.py"))
REQUIRED_FILES.update(EXTERNAL_FILES)
ALLOWED_IMPORTS.update(("project_resources", "project_template", "cartography", "database_builder", "xml", "zipfile", "ctypes", "errno"))


DEMO_STORAGE = runpy.run_path(str(PLUGIN_DIR / "demo_storage.py"))
DEMO_MEMBER = "resources/" + DEMO_STORAGE["REFERENCE_NAME"]
PHOTO_MANIFEST = PROJECT_DIR.parent / "demo/data" / DEMO_STORAGE["PHOTO_MANIFEST"]
PHOTO_SOURCES = PROJECT_DIR.parent / "demo/photos"
REQUIRED_FILES.update(("native_layouts.py", "domains.py", "project_maintenance.py"))
ALLOWED_IMPORTS.update(("native_layouts", "domains", "project_maintenance"))
REQUIRED_FILES.update(("project_context.py", "project_open.py", "demo_storage.py", "demo_lifetime.py", DEMO_MEMBER))
ALLOWED_IMPORTS.update(("project_service", "project_context", "project_open", "demo_lifetime",
                        "demo_storage", "subprocess", "fcntl", "signal", "stat", "lzma", "tarfile"))


def canonical_demo_tar(directory):
    data = BytesIO()
    photos = DEMO_STORAGE["photo_manifest"](PHOTO_MANIFEST.read_bytes())
    if set(photos) != photo_names(directory / "montagny.sqlite"):
        raise ValueError("Le manifeste photographique diffère de la base Montagny.")
    originals = set(photos.values())
    if originals != {path.name for path in PHOTO_SOURCES.glob("*.jpg")}:
        raise ValueError("La bibliothèque photographique diffère du manifeste Montagny.")
    if sum((PHOTO_SOURCES / name).stat().st_size for name in originals) > 8_000_000:
        raise ValueError("La bibliothèque des originaux JPEG dépasse le plafond global de 8 Mo.")
    sources = {f"{DEMO_STORAGE['PHOTO_SOURCES']}/{name}": PHOTO_SOURCES / name
               for name in set(photos.values())}
    for reference, name in photos.items():
        if (directory / reference).read_bytes() != (PHOTO_SOURCES / name).read_bytes():
            raise ValueError(f"Copie de démonstration altérée : {reference}")
    files = {**sources, PHOTO_MANIFEST.name: PHOTO_MANIFEST,
             **{name: directory / name for name in DEMO_STORAGE["DEMO_FILES"]}}
    with tarfile.open(fileobj=data, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, source in sorted(files.items()):
            if source.is_symlink():
                raise ValueError(f"Source extérieure à la démonstration : {name}")
            entry = tarfile.TarInfo(name)
            entry.size = source.stat().st_size
            with source.open("rb") as stream:
                archive.addfile(entry, stream)
    return data.getvalue()


def demo_payload(directory):
    if directory is not None and directory.is_file():
        # Réutiliser uniquement la démo, jamais le code du ZIP de référence.
        try:
            with ZipFile(directory) as archive:
                payload = archive.read(f"{PACKAGE_NAME}/{DEMO_MEMBER}")
        except (BadZipFile, KeyError) as exc:
            raise ValueError("ZIP de référence invalide ou d'une autre édition.") from exc
        verify_demo(payload)
        return payload
    if directory is None:
        with TemporaryDirectory() as temp:
            build_demo(Path(temp))
            return demo_payload(Path(temp))
    data = canonical_demo_tar(directory)
    payload = lzma.compress(data, format=lzma.FORMAT_XZ, preset=6)
    try:
        verify_demo(payload)
    except ValueError:
        print(f"TAR Montagny · {len(data)} octets · SHA-256 {sha256(data).hexdigest()}", flush=True)
        for name in DEMO_STORAGE["DEMO_FILES"]:
            print(f"{name} · SHA-256 {sha256((directory / name).read_bytes()).hexdigest()}", flush=True)
        if evidence := os.environ.get("GEMAPI_CONSTRUCTION_PROOFS"):
            target = Path(evidence).resolve()
            if "audits" in target.parts and target.is_dir():
                shutil.copyfile(directory / "prestations_demo.qgz", target / "construction-reference.qgz")
        raise
    return payload


def verify_demo(payload):
    DEMO_STORAGE["verified_tar"](payload)


def package_source(name):
    return EXTERNAL_FILES.get(name, PLUGIN_DIR / name)


def validate_python(source: Path) -> None:
    py_compile.compile(str(source), doraise=True)
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    imports = {
        alias.name.split(".", 1)[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    imports.update(
        (node.module or "").split(".", 1)[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    )
    unexpected = sorted(name for name in imports if name and name not in ALLOWED_IMPORTS)
    if unexpected:
        raise SystemExit(f"Imports non autorisés dans {source.name} : {', '.join(unexpected)}")


def validate_plugin() -> str:
    missing = sorted(name for name in REQUIRED_FILES - {DEMO_MEMBER} if not package_source(name).is_file())
    if missing:
        raise SystemExit(f"Fichiers requis absents : {', '.join(missing)}")

    metadata = configparser.ConfigParser(interpolation=None)
    metadata.read(PLUGIN_DIR / "metadata.txt", encoding="utf-8")
    if not metadata.has_section("general"):
        raise SystemExit("metadata.txt ne contient pas la section [general]")

    required_keys = {"name", "qgisMinimumVersion", "version", "author", "description", "about"}
    missing_keys = sorted(key for key in required_keys if not metadata.has_option("general", key))
    if missing_keys:
        raise SystemExit(f"Métadonnées requises absentes : {', '.join(missing_keys)}")

    version = metadata.get("general", "version").strip()
    if metadata.get("general", "name") != "gemapi-qgis":
        raise SystemExit("Nom QGIS attendu : gemapi-qgis")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise SystemExit(f"Numéro de version invalide : {version}")
    if metadata.get("general", "icon", fallback="") != "icons/icon.png":
        raise SystemExit("Icône QGIS absente des métadonnées")

    for source in sorted(PLUGIN_DIR.rglob("*.py")):
        if source.relative_to(PLUGIN_DIR).as_posix() not in REQUIRED_FILES:
            raise SystemExit(f"Module de l’extension absent du manifeste du ZIP : {source.name}")
        validate_python(source)

    report_tree = ast.parse((PLUGIN_DIR / "report_data.py").read_text(encoding="utf-8"))
    exports = {node.name for node in report_tree.body if isinstance(node, ast.FunctionDef)}
    missing_exports = sorted(REPORT_EXPORTS - exports)
    if missing_exports:
        raise SystemExit(f"Fonctions de rapport absentes : {', '.join(missing_exports)}")

    for form in ("form.ui", "home.ui", "create.ui", "report.ui"):
        ElementTree.parse(PLUGIN_DIR / form)

    return version


def write_archive(version: str, output: Path | None = None, *, demo=None) -> Path:
    output = output or DIST_DIR / f"{ARCHIVE_NAME}-{version}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    reference = demo_payload(demo)
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(REQUIRED_FILES):
            member = PurePosixPath(PACKAGE_NAME, name).as_posix()
            info = ZipInfo(member, date_time=ARCHIVE_TIMESTAMP)
            info.create_system = 3
            info.compress_type = ZIP_STORED if name == DEMO_MEMBER else ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, reference if name == DEMO_MEMBER else package_source(name).read_bytes(), compresslevel=9)
    return output


def validate_archive(output: Path) -> None:
    """Check the ZIP that will actually be installed, not just the source tree."""
    checker = runpy.run_path(str(PROJECT_DIR.parent / "scripts/check_public_content.py"))
    checker["inspect"](str(output), output.read_bytes())
    if checker["errors"]:
        raise ValueError("\n".join(checker["errors"]))
    with ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise SystemExit("Le ZIP du plugin est corrompu")
        expected = {f"{PACKAGE_NAME}/{name}": package_source(name) for name in REQUIRED_FILES}
        if set(archive.namelist()) != set(expected):
            raise SystemExit("Le ZIP ne correspond pas au manifeste du plugin")
        for member, source in expected.items():
            if member == f"{PACKAGE_NAME}/{DEMO_MEMBER}":
                verify_demo(archive.read(member))
            elif archive.read(member) != source.read_bytes():
                raise SystemExit(f"Contenu du ZIP différent des sources : {member}")


ROOT = PROJECT_DIR.parent
if not __package__:
    sys.path.insert(0, str(ROOT))
from plugin.gemapi_qgis.spatialite import VERSION as MODEL
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri


def edition_environment(target):
    """Garder PyQGIS, retirer les chemins de sources de l'édition parente."""
    paths = [str(target.resolve())]
    for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep):
        if entry and not Path(entry).resolve().is_relative_to(ROOT.resolve()):
            paths.append(entry)
    return {**os.environ, "PYTHONPATH": os.pathsep.join(paths)}


def mobile_names():
    return (f'montagny-terrain-{MODEL}.zip', f'montagny-terrain-{MODEL}-selectif.zip')


def demo_selection(db):
    """Emporter les désordres liés, une fiche mixte complète et une partielle."""
    from gemapi_qgis.terrain.scope import Selection

    ouvrage, = db.execute("""
        SELECT d.ah_ouvrage_id FROM prestations_objets a
        JOIN desordres d ON d.id=a.desordre_id WHERE d.ah_ouvrage_id IS NOT NULL
        ORDER BY a.id LIMIT 1
    """).fetchone()
    objects = [('ah_ouvrage', ouvrage)]
    for index, (uid, family, principal) in enumerate(db.execute("""
            SELECT prestation_id, patrimoine_famille, patrimoine_id FROM v_prestations_objets WHERE famille<>'desordres'
            GROUP BY prestation_id, patrimoine_famille, patrimoine_id
            HAVING count(*) > 1 ORDER BY count(*) DESC, prestation_id LIMIT 2
    """)):
        objects.append((family, principal))
        children = db.execute("""SELECT famille, objet_id FROM v_prestations_objets
                                 WHERE prestation_id=? AND famille<>'desordres' ORDER BY famille, objet_id""", (uid,)).fetchall()
        objects.extend(children if index == 0 else children[:1])
    return Selection(objects=tuple(objects), descendants=False)


def demo_zips(destination, desktop, work):
    sys.path.insert(0, str(ROOT / 'plugin'))
    from qgis.core import QgsApplication
    from gemapi_qgis.terrain.package import archive, prepare
    from gemapi_qgis.spatialite import connect

    app = QgsApplication([], False)
    app.initQgis()
    with TemporaryDirectory(dir=work) as temporary:
        temp = Path(temporary)
        demo = temp / 'bureau'
        extract_demo(desktop, demo)
        source = demo / 'montagny.sqlite'
        with closing(connect(source, readonly=True)) as db:
            actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom, prenom, id').fetchone()
            selective = demo_selection(db)
        paths = []
        selections = (('', None), ('-selectif', selective))
        for (suffix, selection), name in zip(selections, mobile_names()):
            terrain, _ = prepare(source, demo, temp / f'terrain{suffix}', actor, selection=selection)
            for resource in (ROOT / 'LICENSE', ROOT / 'NOTICE', ROOT / 'demo/data/SOURCES.md'):
                (terrain / resource.name).write_bytes(resource.read_bytes())
            target = destination / name
            archive(terrain, target)
            paths.append(target)
    return paths


def build_qualification_missions(desktop, destination):
    """Créer les deux missions de test hors du lot distribuable."""
    validate_archive(desktop)
    destination.mkdir(parents=True)
    demo_zips(destination, desktop, destination.parent)
    check_files(destination, set(mobile_names()))
    subprocess.run([sys.executable, str(ROOT / "scripts/check_public_content.py"), str(destination)],
                   check=True, cwd=ROOT)
    if ARCHIVE_NAME == "seah-suivi-qgis":
        from plugin.tools.seah import inspect_member
        for member in destination.iterdir():
            inspect_member(member.name, member.read_bytes())


NOTICES = {"LISEZ-MOI.md": PLUGIN_DIR / "terrain/README.md", "LICENSE": ROOT / "LICENSE",
           "NOTICE": ROOT / "NOTICE", "SOURCES.md": ROOT / "demo/data/SOURCES.md"}


def photo_names(database):
    with closing(sqlite3.connect(sqlite_uri(database.resolve()), uri=True)) as db:
        names = {path for uid, path in db.execute("SELECT prestation_id,storage_key FROM photos")
                 if path and (uid is None or path not in {f"photos/absente-test-pdf-{uid}-{n}.jpg" for n in (1, 2)})}
    if any(not re.fullmatch(r"photos/[a-zA-Z0-9_-]+[.]jpg", name) for name in names):
        raise ValueError("Référence photo extérieure à la démonstration")
    return names


REPORT = "QUALIFICATION.md"
CHECKSUMS = f"manifeste-{MODEL}.sha256"
REVISION = re.compile(r"[0-9a-f]{40}")


def distribution_payload(version):
    return {*NOTICES, f"{ARCHIVE_NAME}-{version}.zip"}


def manifest(version):
    return {*distribution_payload(version), CHECKSUMS}


def checksum_manifest(directory, version, revision=None):
    if revision is not None and not REVISION.fullmatch(revision):
        raise ValueError("Indiquez le SHA Git complet de la source qualifiée.")
    lines = [f"# GEMAPI | SQLite {MODEL} | Extension {version} | format 16", f"# Source {revision or '-'}"]
    payload = sorted(distribution_payload(version))
    # Le rapport est ajouté en dernier, après les contrôles du lot initial.
    if (directory / REPORT).is_file():
        payload.append(REPORT)
    for name in payload:
        with (directory / name).open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        lines.append(f"{digest}  {name}")
    return ("\n".join(lines) + "\n").encode("ascii")


def verify_manifest(directory, version, *, revision=None):
    check_files(directory, manifest(version) | ({REPORT} if (directory / REPORT).is_file() else set()))
    contents = (directory / CHECKSUMS).read_bytes()
    lines = contents.splitlines()
    if len(lines) < 2:
        raise ValueError("Manifeste incomplet.")
    recorded = re.fullmatch(rb"# Source (-|[0-9a-f]{40})", lines[1])
    if not recorded:
        raise ValueError("Révision absente ou invalide dans le manifeste.")
    source = recorded[1].decode("ascii")
    if revision is not None and source != revision:
        raise ValueError("Le manifeste correspond à une autre révision.")
    if contents != checksum_manifest(directory, version, None if source == "-" else source):
        raise ValueError("Le manifeste SHA-256 ne correspond pas à la distribution.")


def check_files(directory, expected):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Dossier de distribution invalide · {directory}")
    paths = list(directory.rglob("*"))
    if any(p.is_symlink() for p in paths):
        raise ValueError(f"Lien symbolique dans {directory}")
    if any(not p.is_file() for p in paths):
        raise ValueError(f"Entrée de distribution non ordinaire · {directory}")
    found = {p.relative_to(directory).as_posix() for p in paths}
    if found != expected:
        raise ValueError(f"Distribution incomplète ou fichiers supplémentaires : {sorted(found ^ expected)}")


def extract_demo(archive, destination):
    """Extraire la référence et matérialiser ses photographies dans un dossier neuf."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(destination)
    with ZipFile(archive) as package, TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "Montagny"
        stage.mkdir()
        DEMO_STORAGE["extract_payload"](package.read(f"{PACKAGE_NAME}/{DEMO_MEMBER}"), stage)
        stage.rename(destination)


def build_demo(stage):
    sys.path.insert(0, str(ROOT))
    from plugin.tools.projet_qgis import generate
    from model.generer import build

    for script in ("generer_territoires.py", "generer_cours_eau.py", "generer_patrimoine.py"):
        subprocess.run([sys.executable, str(ROOT / "demo/data" / script), "--verifier"], check=True)
    build(stage / "montagny.sqlite", demo=True)
    generate(stage / "prestations_demo.qgz")
    photos = DEMO_STORAGE["photo_manifest"](PHOTO_MANIFEST.read_bytes())
    DEMO_STORAGE["materialize_photos"](stage, photos, lambda name: (PHOTO_SOURCES / name).open("rb"))


def build_distribution(destination, version, *, reference=None, revision=None):
    if MODEL != 925:
        raise ValueError("Le format terrain 16 exige le modèle 925.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent, prefix=".montagny-construction-") as temp:
        demo = reference
        if demo is None:
            demo = Path(temp) / "Montagny"
            demo.mkdir()
            build_demo(demo)
        stage = Path(temp) / "distribution"
        stage.mkdir()
        for name, source in NOTICES.items():
            shutil.copyfile(source, stage / name)
        plugin = write_archive(version, stage / f"{ARCHIVE_NAME}-{version}.zip", demo=demo)
        validate_archive(plugin)
        (stage / CHECKSUMS).write_bytes(checksum_manifest(stage, version, revision))
        expected = manifest(version)
        verify_manifest(stage, version, revision=revision)
        subprocess.run([sys.executable, str(ROOT / "scripts/check_public_content.py"), str(stage)],
                       check=True, cwd=ROOT)
        if ARCHIVE_NAME == "seah-suivi-qgis":
            from plugin.tools.seah import inspect_member
            for member in stage.iterdir():
                inspect_member(member.name, member.read_bytes())
        if destination.exists():
            if any(destination.iterdir()):
                check_files(destination, expected)
                if all((destination / name).read_bytes() == (stage / name).read_bytes()
                       for name in expected):
                    return
                raise FileExistsError("Qualifiez le nouveau lot dans un dossier neuf sous audits/.")
            previous = Path(temp) / "previous"
            destination.rename(previous)
            try:
                stage.rename(destination)
            except OSError:
                previous.rename(destination)
                raise
        else:
            stage.rename(destination)


def bundle(directory, output, version):
    if output.resolve().is_relative_to(directory.resolve()):
        raise ValueError("Choisir une archive en dehors de la distribution")
    expected = manifest(version)
    if (directory / REPORT).is_file():
        expected.add(REPORT)
    verify_manifest(directory, version)
    validate_archive(directory / f"{ARCHIVE_NAME}-{version}.zip")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        work = Path(temp)
        demo = work / "Montagny"
        extract_demo(directory / f"{ARCHIVE_NAME}-{version}.zip", demo)
        entries = {name: directory / name for name in expected}
        entries.update((p.relative_to(demo).as_posix(), p) for p in demo.rglob("*") if p.is_file())
        path = work / "montagny.zip"
        with ZipFile(path, "w") as archive:
            for name, source in sorted(entries.items()):
                info = ZipInfo(f"Montagny/{name}", date_time=ARCHIVE_TIMESTAMP)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, source.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
        subprocess.run([sys.executable, str(ROOT / "scripts/check_public_content.py"), str(path)], check=True)
        path.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--distribution", type=Path, help="Construire le ZIP installable, les notices et le manifeste dans le dossier indiqué")
    mode.add_argument("--missions-qualification", type=Path, help="Créer les deux missions de qualification depuis le ZIP installable")
    mode.add_argument("--archiver", type=Path, help="Archiver une distribution déjà construite")
    mode.add_argument("--demo", type=Path, help="Construire la démonstration autonome dans un dossier neuf")
    mode.add_argument("--extraire", type=Path, help="Extraire la démonstration embarquée dans un ZIP")
    parser.add_argument("--reference-demo", type=Path,
                        help="Réutiliser une démo vérifiée (dossier ou ZIP installable de la même édition)")
    parser.add_argument("--revision", help="SHA Git complet à inscrire au manifeste de la distribution")
    parser.add_argument("--sortie", type=Path, help="Chemin de sortie de l’extraction, de l’archive ou des missions de qualification")
    parser.add_argument("--edition", choices=("gemapi", "seah-suivi"), default="gemapi")
    parser.add_argument("--sources", type=Path, help="Conserver les sources de qualification sous audits/")
    args = parser.parse_args()
    if args.edition == "seah-suivi":
        from plugin.tools.seah import compose
        (ROOT / "audits").mkdir(exist_ok=True)
        if args.sources and args.sources.exists():
            parser.error("--sources nécessite un dossier neuf")
        with TemporaryDirectory(dir=ROOT / "audits") as work:
            target = args.sources or Path(work) / "sources"
            compose(target.resolve())
            command = [sys.executable, str(target.resolve() / "plugin/tools/build_plugin.py")]
            for flag in ("distribution", "archiver", "demo", "extraire", "reference_demo", "missions_qualification", "sortie"):
                path = getattr(args, flag)
                if path:
                    command.extend(["--" + flag.replace("_", "-"), str(path.resolve())])
            if args.revision:
                command.extend(["--revision", args.revision])
            if not any((args.distribution, args.archiver, args.demo, args.extraire, args.reference_demo, args.missions_qualification)):
                parser.error("Indiquer une sortie pour SEAH-Suivi")
            subprocess.run(command, cwd=target, check=True,
                           env=edition_environment(target))
        return
    if args.revision and (not args.distribution or not REVISION.fullmatch(args.revision)):
        parser.error("--revision accompagne --distribution et attend un SHA Git complet")
    version = validate_plugin()
    if args.reference_demo and (args.demo or args.extraire or args.archiver or args.missions_qualification):
        parser.error("--reference-demo accompagne uniquement le ZIP Desktop ou --distribution")
    if args.reference_demo and not args.distribution:
        output = write_archive(version, args.sortie, demo=args.reference_demo.resolve())
        validate_archive(output)
        print(output)
    elif args.extraire:
        if not args.sortie:
            parser.error("--extraire nécessite --sortie")
        extract_demo(args.extraire, args.sortie)
        print(args.sortie)
    elif args.missions_qualification:
        if not args.sortie:
            parser.error("--missions-qualification nécessite --sortie (dossier neuf sous audits/)")
        build_qualification_missions(args.missions_qualification.resolve(), args.sortie.resolve())
        print(args.sortie.resolve())
    elif args.archiver:
        if not args.sortie:
            parser.error("--archiver nécessite --sortie")
        bundle(args.archiver, args.sortie, version)
        print(args.sortie)
    elif args.sortie:
        parser.error("--sortie accompagne --extraire, --archiver, --reference-demo ou --missions-qualification")
    elif args.demo:
        args.demo.mkdir(parents=True)
        build_demo(args.demo)
        print(args.demo)
    elif args.distribution:
        build_distribution(args.distribution.resolve(), version, reference=args.reference_demo,
                           revision=args.revision)
        print(args.distribution.resolve())
    else:
        output = write_archive(version)
        validate_archive(output)
        print(output)


if __name__ == "__main__":
    main()
