"""Recette QGIS Desktop sur le ZIP installé et une copie de Montagny."""

import argparse
import os
import time
from contextlib import closing
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import traceback
import faulthandler
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def first_feature(layer):
    features = layer.getFeatures()
    try:
        return next(features)
    finally:
        features.close()


def run_desktop(iface, output, distributed=False, form_layers=(), forms_only=False, transactions_only=False):
    from qgis.core import QgsApplication, QgsGeometry, QgsProject, QgsVectorLayerUtils
    from qgis.gui import QgsRelationReferenceWidget
    from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox

    faulthandler.enable()
    faulthandler.dump_traceback_later(max(30, int(os.environ["GEMAPI_DESKTOP_TIMEOUT"]) // 3), repeat=True)
    plugin = None
    project = QgsProject.instance()

    def close_window(window):
        window.close()
        window.deleteLater()
        QCoreApplication.sendPostedEvents(window, QEvent.DeferredDelete)

    def finish(details):
        output.write_text(details, encoding="utf-8")
        if details != "PASS\n":
            print(details, flush=True)
        if plugin is not None and not distributed:
            plugin.unload()
        faulthandler.cancel_dump_traceback_later()
        project.setDirty(False)
        # QGIS classe les fichiers du répertoire temporaire de recette comme
        # des couches temporaires et demande confirmation à la fermeture.
        close_prompt = QTimer(iface.mainWindow())

        def confirm_temporary_layers():
            dialog = QApplication.activeModalWidget()
            if not isinstance(dialog, QMessageBox):
                return
            title = QCoreApplication.translate("QgisApp", "Close Project")
            if dialog.windowTitle() == title and dialog.standardButtons() == (QMessageBox.Yes | QMessageBox.Cancel):
                close_prompt.stop()
                print("Fermeture de la copie temporaire", dialog.text(), flush=True)
                dialog.button(QMessageBox.Yes).click()

        close_prompt.timeout.connect(confirm_temporary_layers)
        close_prompt.start(150)
        QTimer.singleShot(0, iface.actionExit().trigger)

    try:
        from xml.etree import ElementTree
        with ZipFile(project.fileName()) as archive:
            xml = ElementTree.fromstring(archive.read(next(n for n in archive.namelist() if n.endswith(".qgs"))))
        assert set(project.mapLayers()) == {l.findtext("id") for l in xml.findall("projectlayers/maplayer")}
        assert set(project.relationManager().relations()) == {r.get("id") for r in xml.findall("relations/relation")}
        iface.mapCanvas().setRenderFlag(False)
        if os.environ.get("GEMAPI_BROWSER_NATIVE_ONLY"):
            from qgis.utils import plugins
            from qualifier_explorateur import exercise
            assert "gemapi_qgis" not in plugins and "gemapi_qgis" not in sys.modules
            exercise(iface, None, Path(os.environ["GEMAPI_BROWSER_CAPTURES"]))
            finish("PASS\n")
            return
        from gemapi_qgis import classFactory
        from gemapi_qgis.spatialite import connect
        if distributed:
            from qgis.utils import plugins
            plugin = plugins["gemapi_qgis"]
            print("Connexions par pool", QgsApplication.instance().maxConcurrentConnectionsPerPool(), flush=True)
            installed = Path(QgsApplication.qgisSettingsDirPath()) / "python/plugins"
        else:
            plugin = classFactory(iface)
            plugin.initGui()
            installed = output.parent / "plugins"
        assert Path(sys.modules["gemapi_qgis"].__file__).resolve().is_relative_to(installed.resolve())
        if os.environ.get("GEMAPI_BROWSER_CAPTURES"):
            from qualifier_explorateur import exercise
            exercise(iface, plugin, Path(os.environ["GEMAPI_BROWSER_CAPTURES"]))
            finish("PASS\n")
            return
        if forms_only:
            QTimer.singleShot(0, lambda: qualify_forms(iface, finish, form_layers))
            return
        systems = project.mapLayersByName("Systèmes d’endiguement")[0]
        works = project.mapLayersByName("Ouvrages AH")[0]
        ah = project.mapLayersByName("Aménagements hydrauliques")[0]
        for name in ("Cours d’eau AH", "Ouvrages AH", "prestations-points", "Prestations (fiches)"):
            layer = project.mapLayersByName(name)[0]
            print("Formulaire natif", name, flush=True)
            dialog = iface.getFeatureForm(layer, first_feature(layer))
            assert dialog is not None and dialog.attributeForm() is not None
            close_window(dialog)

        print("Ouverture de la table attributaire", flush=True)
        iface.setActiveLayer(systems)
        table = iface.showAttributeTable(systems)
        assert table is not None
        print("Bascule en édition", flush=True)
        iface.actionToggleEditing().trigger()
        assert systems.isEditable() and works.isEditable()
        original = first_feature(systems)
        print("Formulaire éditable", flush=True)
        dialog = iface.getFeatureForm(systems, original)
        form = dialog.attributeForm()
        form.changeAttribute("commentaire", "Modifié par le formulaire natif")
        assert form.save()
        close_window(dialog)
        native = iface.getFeatureForm(works, first_feature(works))
        relation_widgets = native.findChildren(QgsRelationReferenceWidget)
        assert relation_widgets, "Widgets de rattachement AH"
        close_window(native)
        parent = first_feature(ah)
        work = QgsVectorLayerUtils.createFeature(works, QgsGeometry.fromWkt("LINESTRING(833455 6508420,833465 6508430)"),
                                        {works.fields().indexOf("ah_id"): parent["id"],
                                         works.fields().indexOf("nom"): "Ouvrage natif Desktop"})
        assert works.addFeature(work)
        print("Enregistrement natif", flush=True)
        iface.actionSaveActiveLayerEdits().trigger()
        QgsApplication.processEvents()
        db = connect(output.parent / "Montagny déplacé" / "montagny.sqlite", "Vérificateur", readonly=True)
        try:
            assert db.execute("SELECT commentaire,modifie_par FROM systemes WHERE id=?",
                              (original["id"],)).fetchone() == (
                "Modifié par le formulaire natif", plugin.session.connection().actor)
            assert db.execute("SELECT ah_id FROM ah_ouvrage WHERE id=?", (work["id"],)).fetchone() == (parent["id"],)
            assert db.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
        finally:
            db.close()
        close_window(table)
        assert systems.isEditable()
        assert systems.changeAttributeValue(original.id(), systems.fields().indexOf("commentaire"), "À annuler")
        discarded = []
        poll = QTimer()

        def discard_pending():
            dialog = QApplication.activeModalWidget()
            if isinstance(dialog, QMessageBox):
                button = dialog.button(QMessageBox.Discard)
                if button is not None:
                    poll.stop()
                    discarded.append(True)
                    print("Dialogue d’arrêt d’édition : abandon confirmé", flush=True)
                    button.click()

        print("Annulation de la dernière modification", flush=True)
        poll.timeout.connect(discard_pending)
        poll.start(100)
        try:
            iface.actionToggleEditing().trigger()
        finally:
            poll.stop()
        assert discarded and not systems.isEditable()
        with closing(connect(output.parent / "Montagny déplacé" / "montagny.sqlite", "Vérificateur",
                             readonly=True)) as db:
            assert db.execute("SELECT commentaire FROM systemes WHERE id=?", (original["id"],)).fetchone() == (
                "Modifié par le formulaire natif",)
        if distributed:
            qualify_distribution(iface, output.parent / "Montagny déplacé")
            if transactions_only:
                finish("PASS\n")
                return
            QTimer.singleShot(0, lambda: qualify_forms(iface, finish, form_layers))
        else:
            finish("PASS\n")
    except Exception:
        finish(traceback.format_exc())


def qualify_montagny_references(iface, project, reader):
    """Exercer les dialogues sur la copie déplacée de la distribution."""
    from qgis.core import QgsGeometry
    from qgis.PyQt.QtWidgets import QDialog, QDialogButtonBox
    from gemapi_qgis.digues import DigueDialog
    from gemapi_qgis.ah_sections import ReferenceDialog

    def snapshots():
        queries = (("ah_sections", "geom_cours_eau_signature"), ("digues_reperes", "geom_riviere_signature"))
        return {table: reader.execute(f"SELECT id,debut_fraction,fin_fraction,{signature},AsBinary(geom_reference) "
                                      f"FROM {table} ORDER BY id").fetchall() for table,signature in queries}

    initial = snapshots()
    anchor, = project.mapLayersByName("Digues")
    rejected, = reader.execute("SELECT id FROM cours_eau WHERE ST_NumGeometries(geom)>1 LIMIT 1").fetchone()
    for ref, digue, course, bank in reader.execute("SELECT id,digue_id,riviere_id,rive FROM digues_reperes").fetchall():
        dialog = DigueDialog(iface, anchor, digue)
        dialog.show()
        assert dialog.bank.currentData() == bank
        dialog.course.setCurrentIndex(dialog.course.findData(rejected))
        dialog.preview()
        assert dialog.signature is None and not dialog.buttons.button(QDialogButtonBox.Save).isEnabled()
        dialog.course.setCurrentIndex(dialog.course.findData(course))
        dialog.preview()
        assert dialog.signature and dialog.band, dialog.status.text()
        dialog.save()
        assert dialog.result() == QDialog.Accepted, dialog.status.text()
        assert reader.execute("SELECT revision_validation FROM digues_reperes WHERE id=?", (ref,)).fetchone() == (2,)

    anchor, = project.mapLayersByName("Aménagements hydrauliques")
    sections = reader.execute("SELECT id,ah_id,cours_eau_id,debut_fraction,fin_fraction,revision_validation "
                              "FROM ah_sections").fetchall()
    for ref, parent, course, start, end, revision in sections:
        dialog = ReferenceDialog(iface, anchor, parent, course, "", start, end, reference=ref, revision=revision)
        dialog.show()
        dialog.preview()
        assert dialog.preview_layer and dialog.signature, dialog.status.text()
        dialog.save()
        assert dialog.result() == QDialog.Accepted, dialog.status.text()
        assert reader.execute("SELECT revision_validation FROM ah_sections WHERE id=?", (ref,)).fetchone() == (revision+1,)

    assert snapshots() == initial, "Fractions, signatures ou clichés modifiés par la revalidation QGIS"

    for wkb, in reader.execute("SELECT AsBinary(geometry_reperage) FROM parties_physiques WHERE geometry_reperage IS NOT NULL"):
        axis = QgsGeometry()
        axis.fromWkb(wkb)
        for station in (10, axis.length()-10):
            assert abs(axis.lineLocatePoint(axis.interpolate(station))-station) < 0.001
    print("QGIS : cinq repères, cinq sections, support anastomosé refusé et axes de parties bornés.", flush=True)


def verify_browser(iface, project, demo):
    from qgis.core import QgsDataSourceUri, QgsDirectoryItem, QgsMimeDataUtils
    from qgis.PyQt.QtTest import QTest

    model = iface.browserModel()
    assert Path(project.homePath()).resolve() == demo
    roots = [model.index(i, 0) for i in range(model.rowCount())]
    assert any(isinstance(model.dataItem(idx), QgsDirectoryItem)
               and Path(model.dataItem(idx).dirPath()).resolve() == demo for idx in roots)

    def children(parent):
        if model.canFetchMore(parent):
            model.fetchMore(parent)
        for _ in range(100):
            if model.rowCount(parent):
                break
            QTest.qWait(50)
        return {model.index(i, 0, parent).data(): model.index(i, 0, parent)
                for i in range(model.rowCount(parent))}

    root = model.findPath("spatialite:")
    assert root.isValid()
    connection, = [idx for name, idx in children(root).items() if name.startswith("GEMAPI")]
    tables = children(connection)
    assert {"observations", "photos", "communes"} <= tables.keys()
    entry, = QgsMimeDataUtils.decodeUriList(model.mimeData([tables["observations"]]))
    layer = iface.addVectorLayer(entry.uri, "Observations (explorateur)", entry.providerKey)
    assert layer.isValid() and layer.featureCount() == 161
    assert Path(QgsDataSourceUri(layer.source()).database()).resolve() == demo / "montagny.sqlite"
    project.removeMapLayer(layer.id())
    print(f"Explorateur natif : dossier déplacé, {len(tables)} entrées et ajout des 161 observations.", flush=True)


def qualify_distribution(iface, demo):
    from qgis.core import Qgis, QgsDataSourceUri, QgsFeatureRequest, QgsProject, QgsVectorLayer, QgsVectorLayerUtils
    from qgis.gui import QgsMessageBarItem
    from qgis.PyQt import sip
    from qgis.PyQt.QtCore import QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from gemapi_qgis.photo_paths import resolve_photo
    from gemapi_qgis.spatialite import connect

    project = QgsProject.instance()
    digues, = project.mapLayersByName("Digues")
    systems, = project.mapLayersByName("Systèmes d’endiguement")
    parent = first_feature(systems)
    path = demo / "montagny.sqlite"
    verify_browser(iface, project, demo)
    with closing(connect(path, "Contrôle", readonly=True)) as reader:
        vectors = [layer for layer in project.mapLayers().values() if isinstance(layer, QgsVectorLayer)]
        assert vectors and all(layer.isValid() for layer in vectors)
        assert all(relation.isValid() for relation in project.relationManager().relations().values())
        views = {name for name, in reader.execute("SELECT view_name FROM views_geometry_columns WHERE read_only=1")}
        assert {f"qgis_{t}_{dim}" for t in ("parties_physiques","structures_constitutives","ouvrages_hydrauliques",
                    "ouvrages_particuliers","equipements_mesure","cheminements","vegetation")
                for dim in ("points","lignes","polygones")} <= views
        for layer in vectors:
            uri = QgsDataSourceUri(layer.source())
            if layer.providerType() == "virtual":
                from gemapi_qgis.cartography import sector_database
                assert Path(sector_database(layer.source())).resolve() == path
                assert layer.readOnly() and not layer.startEditing()
                continue
            assert layer.providerType() == "spatialite" and Path(uri.database()).resolve() == path
            if uri.table() in views:
                assert layer.readOnly() and not layer.startEditing(), layer.name()
        missing = set()
        for uid, a, b in reader.execute("SELECT id, photo_1, photo_2 FROM prestations"):
            for slot, key in enumerate((a,b), 1):
                if not key:
                    continue
                if key == f"photos/absente-test-pdf-{uid}-{slot}.jpg":
                    assert resolve_photo(key) is None
                    missing.add(uid)
                else:
                    assert resolve_photo(key) == demo / key and (demo / key).is_file()
        assert len(missing) == 20
        for key, in reader.execute("SELECT storage_key FROM photos WHERE storage_key IS NOT NULL"):
            assert resolve_photo(key) == demo / key and (demo / key).is_file()
        qualify_montagny_references(iface, project, reader)
        bar = iface.messageBar()
        alerts = []

        def observe(widget):
            item = sip.cast(widget, QgsMessageBarItem)
            alerts.append((item.level(), item.title(), item.text()))

        def close_error():
            box = QApplication.activeModalWidget()
            if isinstance(box, QMessageBox) and box.standardButtons() == QMessageBox.Ok:
                print("Dialogue QGIS", box.windowTitle(), box.text(), flush=True)
                box.accept()

        bar.widgetAdded.connect(observe)
        timer = QTimer()
        timer.timeout.connect(close_error)
        timer.start(100)
        try:
            iface.setActiveLayer(digues)
            assert digues.startEditing()
            errors = []
            tx = digues.dataProvider().transaction()
            group = project.transactionGroup(digues.providerType(), tx.connectionString())
            group.commitError.connect(errors.append)
            for abandon in (False, True):
                bar.clearWidgets()
                errors.clear()
                invalid = QgsVectorLayerUtils.createFeature(digues, attributes={
                    digues.fields().indexOf("nom"): "Digue de recette sans tracé",
                    digues.fields().indexOf("systeme_endiguement_id"): parent["id"],
                })
                assert digues.addFeature(invalid)
                # Une digue sans repère est licite en 08B. Un secteur sur une digue
                # sans tracé doit, lui, être refusé à la clôture du groupe natif.
                ok, error = digues.dataProvider().transaction().executeSql(
                    f"INSERT INTO troncons_virtuels(digue_id,debut_m) VALUES('{invalid['id']}',0)")
                assert ok, error
                alerts.clear()
                iface.actionSaveActiveLayerEdits().trigger()
                QApplication.processEvents()
                print("Messages après refus", alerts, flush=True)
                assert len(errors) == 1, errors
                visible = bar.currentItem()
                assert visible is not None and visible.isVisible()
                print("Message affiché", visible.title(), visible.text(), flush=True)
                assert visible.title() == "gemapi-qgis" and visible.level() == Qgis.Critical
                assert "groupe refusé" in visible.text() and errors[0].strip() in visible.text()
                assert any(level == Qgis.Critical and title == "gemapi-qgis" and "groupe refusé" in text
                           for level, title, text in alerts)
                assert not any(level == Qgis.Success for level, title, text in alerts), alerts
                assert digues.isEditable() and systems.isEditable()
                assert reader.execute("SELECT count(*) FROM digues WHERE id=?", (invalid["id"],)).fetchone() == (0,)
                pending = list(digues.getFeatures(QgsFeatureRequest().setFilterFid(invalid.id())))
                print("Digue refusée encore visible dans le tampon", bool(pending), flush=True)
                if abandon:
                    assert digues.rollBack()
                    assert not digues.isEditable()
                else:
                    if pending:
                        ok, error = digues.dataProvider().transaction().executeSql(
                            f"DELETE FROM troncons_virtuels WHERE digue_id='{invalid['id']}'")
                        assert ok, error
                        assert pending[0]["id"] == invalid["id"] and digues.deleteFeature(invalid.id())
                    assert systems.changeAttributeValue(parent.id(), systems.fields().indexOf("commentaire"), "Réessai DIST")
                    iface.actionSaveActiveLayerEdits().trigger()
                stored = reader.execute("SELECT commentaire,modifie_par FROM systemes WHERE id=?", (parent["id"],)).fetchone()
                assert stored == ("Réessai DIST", reader.execute("SELECT modifie_par FROM ah_ouvrage WHERE nom=?",
                                                                 ("Ouvrage natif Desktop",)).fetchone()[0]), stored
                assert reader.execute("SELECT count(*) FROM digues WHERE id=?", (invalid["id"],)).fetchone() == (0,)
                assert reader.execute("PRAGMA foreign_key_check").fetchall() == []
                assert reader.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
        finally:
            timer.stop()
            bar.widgetAdded.disconnect(observe)
            if digues.isEditable():
                digues.rollBack()


def qualify_forms(iface, finish, form_layers):
    """Séparer les ouvertures et fermetures par de vrais retours à la boucle Desktop."""
    from qgis.core import QgsProject
    from qgis.PyQt.QtCore import Qt, QTimer

    start = time.monotonic()
    layers = form_layers or ("ah_ouvrage", "prestations-points", "Prestations (fiches)")
    names = [layers[index % len(layers)] for index in range(36)]
    forms = iter(enumerate(names, 1))

    def close_form(form):
        try:
            assert form.isVisible()
            assert form.close()
        except Exception:
            finish(traceback.format_exc())

    def next_form():
        try:
            item = next(forms, None)
            if item is None:
                print(f"{len(names)} formulaires ouverts et fermés en {time.monotonic()-start:.1f} s", flush=True)
                finish("PASS\n")
                return
            index, name = item
            print(f"Formulaire {index}/{len(names)} {name}", flush=True)
            layer, = QgsProject.instance().mapLayersByName(name)
            feature = first_feature(layer)
            form = iface.getFeatureForm(layer, feature)
            assert form.attributeForm()
            form.setAttribute(Qt.WA_DeleteOnClose)
            form.destroyed.connect(lambda: QTimer.singleShot(200, next_form))
            form.open()
            QTimer.singleShot(1700, lambda: close_form(form))
        except Exception:
            finish(traceback.format_exc())

    next_form()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distribution", type=Path, help="Recetter une copie du dossier de distribution")
    parser.add_argument("--formulaires", nargs="+", help="Couches à alterner pour les 36 ouvertures")
    scenarios = parser.add_mutually_exclusive_group()
    scenarios.add_argument("--transactions-seules", action="store_true", help="Terminer après le réessai et l’abandon")
    scenarios.add_argument("--formulaires-seuls", action="store_true", help="Mesurer les formulaires avant toute édition")
    parser.add_argument("--connexions", type=int, help="Tester une taille de pool explicite sur le seul profil jetable")
    parser.add_argument("--captures-explorateur", type=Path, help="Tester le panneau visible et capturer ses widgets")
    parser.add_argument("--sans-extension", action="store_true", help="Ouvrir les QGZ seuls dans un profil vierge")
    args = parser.parse_args()
    if args.sans_extension and not (args.distribution and args.captures_explorateur):
        parser.error("--sans-extension nécessite --distribution et --captures-explorateur")
    distribution = args.distribution

    with TemporaryDirectory(prefix="qgis-desktop-", dir=None if distribution else ROOT / "audits") as folder:
        root = Path(folder)
        demo = root / "Montagny déplacé"
        if distribution:
            profile = root / "profiles/profiles/default"
            plugins = profile / "python/plugins"
            if not args.sans_extension:
                installable, = distribution.glob("gemapi-qgis-*.zip")
                with ZipFile(installable) as archive:
                    archive.extractall(plugins)
            shutil.copytree(distribution, demo)
            (profile / "QGIS").mkdir(parents=True)
            settings = "[locale]\noverrideFlag=true\nuserLocale=fr_FR\n"
            if not args.sans_extension:
                settings += "[PythonPlugins]\ngemapi_qgis=true\n"
            if args.captures_explorateur:
                # Recette locale : les relectures du QGZ ne doivent pas attendre le fond OSM.
                settings += "[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n"
            if args.connexions:
                settings += f"[core]\nconnection-pool-maximum-concurrent-connections={args.connexions}\n"
            (profile / "QGIS/QGIS3.ini").write_text(settings, encoding="utf-8")
        else:
            sys.path.insert(0, str(ROOT / "plugin/tools"))
            from build_plugin import validate_archive, validate_plugin, write_archive
            from plugin.tools.demo_reference import demo_directory
            shutil.copytree(demo_directory(), demo)
            archive = write_archive(validate_plugin(), root / "gemapi-qgis.zip")
            validate_archive(archive)
            with ZipFile(archive) as package:
                package.extractall(root / "plugins")
        shutil.copyfile(__file__, root / "qualification_desktop.py")
        shutil.copyfile(Path(__file__).with_name("qualifier_explorateur.py"), root / "qualifier_explorateur.py")
        result = root / "résultat.txt"
        entry = root / "qualification.py"
        module_paths = [str(root)] if distribution else [str(root), str(root / "plugins")]
        entry.write_text(
            "import sys\n"
            f"sys.path[:0] = {module_paths!r}\n"
            "from pathlib import Path\n"
            "from qgis.PyQt.QtCore import QTimer\n"
            "from qgis.utils import iface\n"
            "from qualification_desktop import run_desktop\n"
            f"QTimer.singleShot(0, lambda: run_desktop(iface, Path({str(result)!r}), {bool(distribution)!r}, {args.formulaires!r}, {args.formulaires_seuls!r}, {args.transactions_seules!r}))\n", encoding="utf-8")
        environment = os.environ.copy()
        if args.captures_explorateur:
            environment["GEMAPI_BROWSER_CAPTURES"] = str(args.captures_explorateur.resolve())
        if args.sans_extension:
            environment["GEMAPI_BROWSER_NATIVE_ONLY"] = "1"
        timeout = int(environment.setdefault("GEMAPI_DESKTOP_TIMEOUT", "1600" if distribution else "100"))
        for key in ("PYTHONPATH", "QGIS_CUSTOM_CONFIG_PATH", "QGIS_PLUGINPATH",
                    "GEMAPI_QGIS_PHOTOS_DIR", "GEMAPI_QGIS_PROJECT_FILE"):
            environment.pop(key, None)
        process = subprocess.run(
            ["qgis", "--nologo", "--noversioncheck", *([] if distribution and not args.sans_extension else ["--noplugins"]), "--profiles-path", str(root / "profiles"),
             "--project", str(demo / "prestations_demo.qgz"), "--code", str(entry)],
            cwd=root, env=environment, timeout=timeout)
        details = result.read_text(encoding="utf-8") if result.is_file() else "Résultat Desktop absent"
        if process.returncode or details != "PASS\n":
            raise RuntimeError(f"QGIS Desktop ({process.returncode})\n{details}")
        if args.captures_explorateur:
            mode = "sans extension" if args.sans_extension else "avec extension"
            print(f"QGIS Desktop {mode} : connexion visible, double-clics et captures vérifiés.")
        else:
            print("QGIS Desktop : ZIP, formulaire, table, widgets et enregistrement natif vérifiés.")


if __name__ == "__main__":
    main()
