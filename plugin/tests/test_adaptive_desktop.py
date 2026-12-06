"""Recette INIT-06. Lancer avec le ZIP et un dossier neuf, sous Linux."""
from contextlib import closing
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time
import traceback
import unicodedata
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path("/recette")
START = ["Créer une base", "Ouvrir une base", "Ouvrir la démo", "Aide"]
BUSINESS = ["Créer une prestation", "Gérer les prestations", "Éditer un rapport", "Assistant IA", "Aide"]


def wait(check, timeout=90):
    from qgis.PyQt.QtTest import QTest
    deadline = time.monotonic() + timeout
    while not check():
        if time.monotonic() > deadline:
            raise AssertionError(f"Délai dépassé : {check}")
        QTest.qWait(120)


def profile(name):
    profiles = ROOT / name
    path = profiles / "profiles/default"
    with ZipFile(ROOT / "extension.zip") as z:
        z.extractall(path / "python/plugins")
    settings = path / "QGIS/QGIS3.ini"
    settings.parent.mkdir()
    settings.write_text("[PythonPlugins]\ngemapi_app=true\n")
    return profiles


def launch(role, repository, project=None):
    entry = ROOT / (role + ".py")
    entry.write_text("import sys\nsys.path.insert(0,'/recette')\n"
                     "from qgis.PyQt.QtCore import QTimer\nfrom test_adaptive_desktop import run\n"
                     f"QTimer.singleShot(100,lambda:run({role!r},{repository!r}))\n")
    cmd = ["qgis", "--profiles-path", str(profile(role + "-profil")), "--nologo", "--noversioncheck",
           "--code", str(entry)]
    if project:
        cmd.extend(["--project", str(project)])
    return subprocess.Popen(cmd)


def panel(plugin, expected):
    from qgis.PyQt.QtWidgets import QPushButton
    plugin.show_dialog()
    def visible():
        return [b.text() for b in plugin.home.findChildren(QPushButton) if b.isVisible()]
    wait(lambda: visible() == expected, 10)


def open_native(iface, project):
    from qgis.core import QgsProject
    QgsProject.instance().setDirty(False)
    assert iface.newProject(True)
    if project:
        assert iface.addProject(str(project))


def main_test(iface, repository):
    from qgis.PyQt.QtCore import QTimer
    from qgis.PyQt.QtGui import QImage
    from qgis.PyQt.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox
    from qgis.core import QgsDataSourceUri, QgsProject, QgsVectorLayer
    from qgis.utils import plugins, unloadPlugin, loadPlugin, startPlugin
    from gemapi_app import demo_storage, project_open
    from gemapi_app.photo_paths import resolve_photo
    from gemapi_app.report_data import build_report_query, prepare_rows
    from gemapi_app.report_pdf import export_detailed_report
    from gemapi_app.spatialite import connect, transaction

    plugin = plugins["gemapi_app"]
    project = QgsProject.instance()
    panel(plugin, START)
    assert plugin.home.grab().save(str(ROOT / "accueil-demarrage.png"))
    ordinary = ROOT / "Projet personnel.qgz"
    points = ROOT / "Notes.geojson"
    points.write_text('{"type":"FeatureCollection","features":[{"type":"Feature","properties":{},"geometry":{"type":"Point","coordinates":[2,46]}}]}')
    project.addMapLayer(QgsVectorLayer(str(points), "Notes personnelles", "ogr"))
    assert project.write(str(ordinary)), project.error()
    panel(plugin, START)
    directory = ROOT / "Territoires créés"
    directory.mkdir()
    created = []
    project.setDirty(False)
    for srid in (2154, 3946, 3950):
        name = f"Rivière d’été {srid}"
        def fill():
            form = QApplication.activeModalWidget()
            assert isinstance(form, project_open.NewProjectDialog)
            form.project_name.setText(name)
            form.folder.setText(str(directory))
            form.crs.setCurrentIndex(form.crs.findData(srid))
            form.accept()
        QTimer.singleShot(100, fill)
        print(f"Création du projet {srid}", flush=True)
        plugin.home.newBaseButton.click()
        path = directory / name / (name + ".qgz")
        assert Path(project.fileName()) == path, iface.messageBar().currentItem().text()
        assert project.crs().postgisSrid() == srid
        assert len(project.mapLayers()) == 36 and all(v.isValid() for v in project.mapLayers().values())
        assert len(project.relationManager().relations()) == 71 and all(r.isValid() for r in project.relationManager().relations().values())
        panel(plugin, BUSINESS)
        created.append(path)
        open_native(iface, ordinary)
        panel(plugin, START)
    QTimer.singleShot(100, fill)
    plugin.home.newBaseButton.click()
    assert Path(project.fileName()) == ordinary
    print("Création par le panneau en 2154, 3946 et 3950, 36 couches et 71 relations. Collision préservée.", flush=True)

    def select(path):
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path), "")):
            plugin.home.openBaseButton.click()
    bad = ROOT / "étrangère.sqlite"
    with closing(sqlite3.connect(bad)) as db:
        db.execute("CREATE TABLE prestations(id)")
    select(bad)
    assert Path(project.fileName()) == ordinary
    incompatible = ROOT / "incompatible.sqlite"
    shutil.copyfile(created[0].with_suffix(".sqlite"), incompatible)
    with closing(sqlite3.connect(incompatible)) as db:
        db.execute("drop trigger auteur_techniciens_UPDATE")
    select(incompatible)
    assert Path(project.fileName()) == ordinary

    def add_db(db):
        uri = QgsDataSourceUri()
        uri.setDatabase(str(db))
        uri.setDataSource("", "prestations", "", "", "id")
        layer = QgsVectorLayer(uri.uri(False), db.stem, "spatialite")
        project.addMapLayer(layer)
        return layer
    invalid = add_db(incompatible)
    panel(plugin, START)
    assert plugin.home.contextLabel.text()
    project.removeMapLayer(invalid)
    # Disparition réelle d’un fichier après son identification, puis réapparition.
    movable = ROOT / "Indisponible.sqlite"
    shutil.copyfile(created[0].with_suffix(".sqlite"), movable)
    unavailable = add_db(movable)
    panel(plugin, BUSINESS)
    moved = movable.with_suffix(".déplacée")
    movable.rename(moved)
    wait(lambda: plugin.context is not None and plugin.context.path is None)
    panel(plugin, START)
    assert "indisponible" in plugin.home.contextLabel.text()
    moved.rename(movable)
    wait(lambda: plugin.context and plugin.context.path == movable)
    project.removeMapLayer(unavailable)
    layer = add_db(created[0].with_suffix(".sqlite"))
    panel(plugin, BUSINESS)
    old = plugin.session
    plugin.show_creation()
    form = plugin.creation
    assert form is not None
    form._begin_capture("point")
    assert form._capture is not None
    other = add_db(created[1].with_suffix(".sqlite"))
    wait(lambda: plugin.creation is None)
    assert form._capture is None
    panel(plugin, START)
    assert "Plusieurs" in plugin.home.contextLabel.text()
    try:
        old.connection()
    except ValueError:
        pass
    else:
        raise AssertionError("Session périmée réutilisée")
    project.removeMapLayer(other)
    panel(plugin, BUSINESS)
    project.removeMapLayer(layer)
    panel(plugin, START)

    # Annulation de la vraie boîte QGIS de modifications en cours.
    project.setDirty(True)
    cancelled = []
    def cancel_native():
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget, QMessageBox) and widget.isVisible() and widget.button(QMessageBox.Cancel):
                cancelled.append(True)
                widget.button(QMessageBox.Cancel).click()
                return
        QTimer.singleShot(80, cancel_native)
    QApplication.instance().setProperty("recette_annulation", True)
    QTimer.singleShot(80, cancel_native)
    plugin.home.demoButton.click()
    QApplication.instance().setProperty("recette_annulation", False)
    assert cancelled and Path(project.fileName()) == ordinary and project.isDirty()
    wait(lambda: not list(demo_storage.root_path().glob("montagny-*.owner")))
    project.setDirty(False)

    orphan = ROOT / "Base seule.sqlite"
    shutil.copyfile(created[1].with_suffix(".sqlite"), orphan)
    with patch.object(QMessageBox, "question", return_value=QMessageBox.Yes):
        select(orphan)
    assert Path(project.fileName()) == orphan.with_suffix(".qgz")
    open_native(iface, ordinary)
    panel(plugin, START)
    alternate = orphan.with_name("Projet associé bis.qgz")
    shutil.copyfile(orphan.with_suffix(".qgz"), alternate)
    with patch.object(QInputDialog, "getItem", return_value=(alternate.name, True)):
        select(orphan)
    assert Path(project.fileName()) == alternate
    open_native(iface, ordinary)
    panel(plugin, START)
    select(created[2].with_suffix(".sqlite"))
    assert Path(project.fileName()) == created[2]
    open_native(iface, ordinary)
    panel(plugin, START)
    QApplication.instance().setProperty("recette_lecture_seule", True)
    orphan.chmod(0o444)
    try:
        select(alternate)
        panel(plugin, BUSINESS)
        assert plugin.session.connection().readonly and not plugin.home.createButton.isEnabled()
        plugin.show_management()
        assert plugin.manage.isVisible()
        invalid_views = [v.name() for v in project.mapLayers().values() if not v.isValid()]
        print("Lecture seule : consultation disponible ; couches invalides :", invalid_views, flush=True)
    finally:
        orphan.chmod(0o644)
        QApplication.instance().setProperty("recette_lecture_seule", False)
    open_native(iface, ordinary)
    panel(plugin, START)
    print("Contexte, annulation native, projets associés, base seule et lectures vérifiés.", flush=True)

    reference = Path(demo_storage.__file__).with_name("resources") / demo_storage.REFERENCE_NAME
    before = hashlib.sha256(reference.read_bytes()).hexdigest()
    plugin.home.demoButton.click()
    panel(plugin, BUSINESS)
    first = Path(project.fileName())
    assert first.is_relative_to(demo_storage.root_path())
    assert iface.messageBar().currentItem().text() == "Démonstration temporaire : vos modifications ne seront pas conservées après fermeture du projet."
    assert plugin.home.grab().save(str(ROOT / "accueil-metier.png"))
    dbpath = first.parent / "montagny.sqlite"
    jpg = next((first.parent / "photos").glob("*.jpg"))
    assert len(list((first.parent / "photos").glob("*.jpg"))) == 5
    assert not QImage(str(resolve_photo("photos/" + jpg.name))).isNull()
    with closing(connect(dbpath, "Recette INIT-06")) as db, transaction(db):
        key, initial = db.execute("SELECT id,commentaire FROM systemes LIMIT 1").fetchone()
        db.execute("UPDATE systemes SET commentaire='Essai temporaire' WHERE id=?", (key,))
    with closing(connect(dbpath, "Relecture", readonly=True)) as db:
        assert db.execute("SELECT commentaire FROM systemes WHERE id=?", (key,)).fetchone()[0] == "Essai temporaire"
        records = prepare_rows(db.execute(build_report_query({}, True)).fetchall())
    bg = QgsVectorLayer("Point?crs=EPSG:2154", "Fond local", "memory")
    export_detailed_report(records[:1], ROOT / "Fiche.pdf", export_dpi=120, _shared_basemap=bg)
    assert (ROOT / "Fiche.pdf").stat().st_size > 5000

    # L'autre QGIS ouvre d’abord exactement le même QGZ.
    peer = launch("peer", repository, first)
    wait(lambda: (ROOT / "peer-ready").exists(), 180)
    assert unloadPlugin("gemapi_app")
    assert first.is_file()
    assert loadPlugin("gemapi_app") and startPlugin("gemapi_app")
    plugin = plugins["gemapi_app"]
    panel(plugin, BUSINESS)
    saved_as = ROOT / "Démo enregistrée ailleurs.qgz"
    assert project.write(str(saved_as)), project.error()
    plugin.demo.refresh()
    assert first.parent in plugin.demo.leases
    assert resolve_photo("photos/" + jpg.name) == jpg
    open_native(iface, ordinary)
    panel(plugin, START)
    plugin.home.demoButton.click()
    second = Path(project.fileName())
    assert second != first and first.exists()
    with closing(connect(second.parent / "montagny.sqlite", "Relecture", readonly=True)) as db:
        assert db.execute("SELECT commentaire FROM systemes WHERE id=?", (key,)).fetchone()[0] == initial
    child = subprocess.Popen([sys.executable if Path(sys.executable).name.startswith("python") else "/usr/bin/python3",
                              "-c", "import sqlite3,sys,time; from pathlib import Path; "
                              "db=sqlite3.connect(sys.argv[1]); db.execute('select * from systemes').fetchone(); "
                              "photo=open(sys.argv[2],'rb'); Path('/recette/reader').touch(); time.sleep(600)",
                              str(dbpath), str(jpg)])
    try:
        wait(lambda: (ROOT / "reader").exists())
        (ROOT / "peer-switch").touch()
        wait(lambda: (ROOT / "peer-demo").exists(), 120)
        abandoned = Path((ROOT / "peer-demo").read_text())
        assert first.exists() and second.exists() and abandoned.exists()
        assert peer.poll() is None
        peer.kill()
        peer.wait(20)
        wait(lambda: not abandoned.parent.exists(), 120)
        assert first.exists() and jpg.exists() and second.exists()
    finally:
        child.terminate()
        child.wait(10)
    wait(lambda: not first.parent.exists(), 150)
    assert second.exists() and hashlib.sha256(reference.read_bytes()).hexdigest() == before
    (ROOT / "sortie-demo").write_text(str(second))
    print("Démonstration indépendante, photo, PDF, rechargement, Enregistrer sous, lecteur externe et crash du pair vérifiés.", flush=True)


def check_photo_reports(database):
    """Relire les textes et dimensions des images sur chaque page réellement exportée."""
    from qgis.PyQt.QtGui import QImageReader
    from gemapi_app.report_data import build_report_query, prepare_rows
    from gemapi_app.report_pdf import export_detailed_report

    records = prepare_rows(database.execute(build_report_query({}, True)).fetchall())
    def images(record):
        return [record.get("photo_1") or "", record.get("photo_2") or ""]
    missing = [r for r in records if any(v.startswith("photos/absente-test-pdf-") for v in images(r))]
    assert len(records) == 100 and len(missing) == 20
    chosen = list(missing)
    def present(record):
        return {v for v in images(record) if v.startswith("photos/photo_")}
    represented = set().union(*(present(r) for r in chosen))
    for record in records:
        if present(record) - represented:
            chosen.append(record)
            represented.update(present(record))
    assert len(represented) == 5
    dimensions = {}
    for reference in represented:
        size = QImageReader(str(database.path.parent / reference)).size()
        assert size.isValid()
        dimensions[reference] = (size.width(), size.height())
    dest = ROOT / "Rapport-photos.pdf"
    assert export_detailed_report(chosen, dest, export_dpi=120) == len(chosen)
    pages = subprocess.check_output(["pdftotext", "-layout", str(dest), "-"]).decode().split("\f")
    lines = subprocess.check_output(["pdfimages", "-list", str(dest)]).decode().splitlines()[2:]
    assert len(pages) == len(chosen) + 1 and not pages[-1].strip()
    for number, (record, page) in enumerate(zip(chosen, pages), 1):
        missing_here = [v for v in images(record) if v.startswith("photos/absente-test-pdf-")]
        assert page.count("Photographie indisponible") == len(missing_here), record["id"]
        text = "".join(unicodedata.normalize("NFKC", page).split())
        for reference in missing_here:
            assert Path(reference).name in text, record["id"]
        rendered = {(int(parts[3]), int(parts[4])) for line in lines if (parts := line.split())
                    and int(parts[0]) == number and parts[2] == "image"}
        assert {dimensions[v] for v in present(record)} <= rendered, (record["id"], rendered)
    print(f"PDF de {len(chosen)} pages, cinq formats et vingt références introuvables vérifiés page par page.", flush=True)


def demo_forms(iface):
    from qgis.PyQt.QtWidgets import QMessageBox
    from qgis.core import QgsProject
    from qgis.utils import plugins
    from gemapi_app.spatialite import connect

    plugin = plugins["gemapi_app"]
    panel(plugin, START)
    plugin.home.demoButton.click()
    panel(plugin, BUSINESS)
    current = QgsProject.instance()
    database = Path(current.fileName()).parent / "montagny.sqlite"
    with closing(connect(database, "Recette indépendante", readonly=True)) as reader:
        check_photo_reports(reader)
        furniture, title = reader.execute("SELECT id,designation FROM mobilier LIMIT 1").fetchone()
        prestation, = reader.execute("SELECT id FROM prestations WHERE photo_1 LIKE 'photos/photo_%' LIMIT 1").fetchone()
        linked = plugin.open_linked("mobilier", furniture)
        linked.name.setText(title + " · essai")
        linked.save()
        assert reader.execute("SELECT designation FROM mobilier WHERE id=?", (furniture,)).fetchone() == (title + " · essai",)
        form = plugin.open_prestation(prestation, origin="map")
        preview = form.photo1Preview.pixmap()
        assert preview and not preview.isNull()
        form.reject()
    plugin.show_creation()
    draft = plugin.creation
    draft.descriptionEdit.setPlainText("Saisie à conserver")
    old_session = draft.session
    open_native(iface, None)
    panel(plugin, START)
    assert draft in plugin._retired_forms and draft.isVisible()
    assert draft.saveButton.isHidden() and draft.descriptionEdit.toPlainText() == "Saisie à conserver"
    try:
        old_session.connection()
    except ValueError:
        pass
    else:
        raise AssertionError("Session de la fiche en consultation réactivée")
    with patch.object(QMessageBox, "question", return_value=QMessageBox.No):
        draft.reject()
    assert draft.isVisible()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.Yes):
        draft.reject()
    assert draft not in plugin._retired_forms
    print("Mobilier édité depuis la fiche et relu indépendamment, photo affichée, saisie périmée conservée et abandon annulable.", flush=True)


def run(role, repository):
    from qgis.PyQt.QtCore import QTimer
    from qgis.core import QgsProject
    from qgis.utils import iface, plugins
    from qgis.PyQt.QtWidgets import QApplication, QAbstractButton, QMessageBox
    previous_modal = []
    def trace_dialog():
        dialog = QApplication.activeModalWidget()
        if dialog and previous_modal != [dialog.windowTitle()]:
            previous_modal[:] = [dialog.windowTitle()]
            print("Dialogue QGIS :", dialog.windowTitle(), getattr(dialog, "text", lambda: "")(),
                  [b.text() for b in dialog.findChildren(QAbstractButton)], flush=True)
        if isinstance(dialog, QMessageBox) and dialog.button(QMessageBox.Discard) and not QApplication.instance().property("recette_annulation"):
            dialog.button(QMessageBox.Discard).click()
        elif isinstance(dialog, QMessageBox) and "temporary layers" in dialog.text():
            for button in dialog.buttons():
                if dialog.buttonRole(button) in (QMessageBox.AcceptRole, QMessageBox.YesRole, QMessageBox.DestructiveRole):
                    button.click()
                    break
        elif dialog and QApplication.instance().property("recette_lecture_seule"):
            for button in dialog.findChildren(QAbstractButton):
                if button.text().replace("&", "") in ("Keep Unavailable Layers", "Keep unavailable layers"):
                    button.click()
                    break
        if not dialog:
            previous_modal.clear()
    timer = QTimer(iface.mainWindow())
    timer.timeout.connect(trace_dialog)
    timer.start(500)
    iface.mainWindow()._recette_monitor = timer
    try:
        assert not Path(repository).exists() and len(Path("/proc/net/route").read_text().splitlines()) == 1
        assert str(ROOT) in sys.modules["gemapi_app"].__file__
        if role == "peer":
            plugin = plugins["gemapi_app"]
            panel(plugin, BUSINESS)
            plugin.demo.refresh()
            assert plugin.demo.leases
            (ROOT / "peer-ready").touch()
            wait(lambda: (ROOT / "peer-switch").exists(), 300)
            open_native(iface, None)
            panel(plugin, START)
            plugin.home.demoButton.click()
            (ROOT / "peer-demo").write_text(QgsProject.instance().fileName())
            # Laisser le pilote tuer cette instance pendant l’utilisation de sa copie.
            return
        if role == "fiches":
            demo_forms(iface)
            (ROOT / "fiches-ok").touch()
        else:
            if role == "sortie":
                plugin = plugins["gemapi_app"]
                panel(plugin, START)
                plugin.home.demoButton.click()
                panel(plugin, BUSINESS)
                (ROOT / "sortie-demo").write_text(QgsProject.instance().fileName())
            else:
                main_test(iface, repository)
            (ROOT / "ok").touch()
    except BaseException:
        (ROOT / (role + "-erreur")).write_text(traceback.format_exc())
        print(traceback.format_exc(), flush=True)
        os._exit(1)  # Terminer uniquement cette instance de recette en échec.
    QgsProject.instance().setDirty(False)
    QTimer.singleShot(0, iface.actionExit().trigger)


def named_temporary_files():
    # Certains noyaux refusent linkat(/proc/self/fd/N) pour un inode O_TMPFILE
    # dans le namespace Bubblewrap. Qt prend son chemin mkstemp si le système
    # annonce dès openat que les fichiers anonymes sont indisponibles.
    import ctypes as c
    import errno
    from qgis.PyQt.QtCore import QTemporaryFile
    probe = QTemporaryFile()
    if probe.open() and probe.fileName():
        return
    class Argument(c.Structure):
        _fields_ = [("arg", c.c_uint), ("op", c.c_uint), ("mask", c.c_uint64), ("value", c.c_uint64)]
    lib = c.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(lib.seccomp_init(0x7fff0000))  # SCMP_ACT_ALLOW
    bit = os.O_TMPFILE & ~os.O_DIRECTORY
    try:
        for name, argument in ((b"openat", 2), (b"open", 1)):
            syscall = lib.seccomp_syscall_resolve_name(name)
            if syscall >= 0:
                assert lib.seccomp_rule_add_array(ctx, 0x50000 | errno.EOPNOTSUPP, syscall, 1,
                                                  c.byref(Argument(argument, 7, bit, bit))) == 0
        assert lib.seccomp_load(ctx) == 0
    finally:
        lib.seccomp_release(ctx)
    probe = QTemporaryFile()
    assert probe.open() and probe.fileName()


def test_open_files():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=ROOT) as folder:
        with ZipFile(ROOT / "extension.zip") as archive:
            archive.extractall(folder)
        sys.path.insert(0, folder)
        from gemapi_app import demo_storage as store
        root = store.private_root()
        neighbour = root / "montagny-voisin"
        neighbour.mkdir()
        (neighbour / "personnel").write_text("à préserver")
        for name in ("montagny.sqlite", "prestations_demo.qgz", "photo"):
            copy, lease = store.prepare()
            lease.unlock()
            file = next((copy / "photos").glob("*.jpg")) if name == "photo" else copy / name
            reader = (sqlite3.connect(file) if name.endswith(".sqlite") else file.open("rb"))
            with closing(reader):
                if isinstance(reader, sqlite3.Connection):
                    reader.execute("SELECT COUNT(*) FROM prestations").fetchone()
                subprocess.run([sys.executable, store.__file__], check=True)
                assert len(list((copy / "photos").glob("*.jpg"))) == 5
                assert (copy / "prestations_demo.qgz").exists() and (copy / "montagny.sqlite").exists()
            subprocess.run([sys.executable, store.__file__], check=True)
            assert not copy.exists()
        assert (neighbour / "personnel").read_text() == "à préserver"
        print("QGZ, connexion SQLite et JPEG tenus séparément : copie entière conservée puis supprimée.", flush=True)


def inside(repository):
    named_temporary_files()
    if (ROOT / "fiches-seules").exists():
        desktop = launch("fiches", repository)
        try:
            assert desktop.wait(400) == 0 and (ROOT / "fiches-ok").exists()
        finally:
            if desktop.poll() is None:
                desktop.kill()
        return
    if (ROOT / "sortie-seule").exists():
        desktop = launch("sortie", repository)
    else:
        test_open_files()
        desktop = launch("pilote", repository)
    try:
        desktop.wait(1100)
        assert desktop.returncode == 0 and (ROOT / "ok").exists()
        last = Path((ROOT / "sortie-demo").read_text())
        deadline = time.monotonic() + 110
        while last.parent.exists() and time.monotonic() < deadline:
            time.sleep(1)
        assert not last.parent.exists(), "Copie encore présente après la sortie de QGIS."
        (ROOT / "nettoyage-sortie-ok").touch()
        print("Dernière copie supprimée après la sortie normale de QGIS.", flush=True)
    finally:
        if desktop.poll() is None:
            desktop.kill()


if __name__ == "__main__":
    if sys.argv[1] == "--inside":
        inside(sys.argv[2])
    else:
        from test_project_autonomy import sandbox_desktop
        archive, work = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
        work.mkdir(parents=True)
        (work / "home").mkdir()
        if sys.argv[3:] == ["--fiches"]:
            (work / "fiches-seules").touch()
        elif sys.argv[3:] == ["--sortie"]:
            (work / "sortie-seule").touch()
        shutil.copyfile(archive, work / "extension.zip")
        shutil.copyfile(__file__, work / Path(__file__).name)
        sandbox_desktop(work, Path(__file__).name, Path(__file__).resolve().parents[2])
