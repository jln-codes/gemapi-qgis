"""Installer et éprouver les deux extensions dans un même QGIS Desktop."""
from contextlib import closing
from configparser import ConfigParser
from hashlib import sha256
from io import BytesIO
from importlib import import_module
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import time
import traceback
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

EDITIONS = ("gemapi", "seah-suivi")
DESKTOP = {"gemapi": "gemapi_qgis", "seah-suivi": "seah_suivi_qgis"}
LOGOS = {"gemapi": (143, 67, 0xFF22478A), "seah-suivi": (79, 113, 0xFF1F743F)}


def installer(lots, edition):
    desktop, = (lots / edition).glob(f"{edition}-qgis-*.zip")
    return desktop


def launch(lots, output, existing=None):
    command = ["qgis", "--nologo", "--noversioncheck", "--code", str(Path(__file__).resolve())]
    if not os.environ.get("DISPLAY"):
        command[:0] = ["xvfb-run", "-a"]
    versions = set()
    for edition in EDITIONS:
        with ZipFile(installer(lots, edition)) as archive:
            metadata = ConfigParser(interpolation=None)
            metadata.read_string(archive.read(DESKTOP[edition] + "/metadata.txt").decode("utf-8"))
            versions.add(metadata["general"]["version"])
    version, = versions
    for first in EDITIONS:
        work = output / (first + "-en-premier")
        profile = work / "profils/profiles/default/QGIS"
        profile.mkdir(parents=True)
        (profile / "QGIS3.ini").write_text(
            "[locale]\noverrideFlag=true\nuserLocale=fr_FR\n"
            "[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n"
        )
        temp = work / "tmp"
        temp.mkdir()
        # The installed modules must be the only copies that can satisfy their imports.
        env = dict(os.environ, GEMAPI_COEXISTENCE=str(work), GEMAPI_COEXISTENCE_LOTS=str(lots),
                   GEMAPI_COEXISTENCE_FIRST=first, GEMAPI_TEST_DESKTOP=version,
                   TMPDIR=str(temp), QT_QPA_PLATFORM="offscreen")
        env.pop("PYTHONPATH", None)
        if existing:
            env["GEMAPI_COEXISTENCE_EXISTING"] = str(existing)
        for phase in ("installation", "redemarrage"):
            with (work / f"{phase}.log").open("xb") as log:
                subprocess.run([*command, "--profiles-path", str(work / "profils")],
                               env=dict(env, GEMAPI_COEXISTENCE_PHASE=phase), cwd=work,
                               stdout=log, stderr=subprocess.STDOUT, timeout=1200, check=True)
            assert (work / ("resultat.json" if phase == "redemarrage" else "installation.json")).is_file()


def qualify():
    from osgeo import ogr
    from pyplugin_installer import instance
    from qgis import utils
    from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsProject, QgsSettings,
                           QgsVectorLayer, QgsVectorLayerUtils)
    from qgis.gui import QgsAttributeEditorContext, QgsGui, QgsMessageBarItem
    from qgis.PyQt import sip
    from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer
    from qgis.PyQt.QtGui import QImage
    from qgis.PyQt.QtWidgets import QApplication, QCheckBox, QFileDialog, QMessageBox, QToolBar
    from qgis.utils import iface

    output = Path(os.environ["GEMAPI_COEXISTENCE"])
    lots = Path(os.environ["GEMAPI_COEXISTENCE_LOTS"])
    first = os.environ["GEMAPI_COEXISTENCE_FIRST"]
    order = (first, next(edition for edition in EDITIONS if edition != first))
    restarting = os.environ["GEMAPI_COEXISTENCE_PHASE"] == "redemarrage"
    evidence = {"qgis": Qgis.QGIS_VERSION, "ordre": order, "etapes": []}
    forbidden_messages = []
    unexpected = []
    async_errors = []
    project = QgsProject.instance()
    plug_dir = Path(QgsApplication.qgisSettingsDirPath()) / "python/plugins"

    def note(message):
        evidence["etapes"].append(message)
        with (output / "etapes.txt").open("a") as log:
            print(message, file=log)

    def settle(ready=lambda: True, timeout=8):
        limit = time.monotonic() + timeout
        while True:
            QApplication.processEvents()
            QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
            if ready():
                return
            assert time.monotonic() < limit, evidence["etapes"]
            time.sleep(0.02)

    def module(edition, suffix):
        return import_module(DESKTOP[edition] + "." + suffix)

    def check_installation(edition):
        key = DESKTOP[edition]
        assert utils.isPluginLoaded(key), key
        assert utils.pluginMetadata(key, "version") == os.environ["GEMAPI_TEST_DESKTOP"]
        assert utils.pluginMetadata(key, "name") == f"{edition}-qgis"
        tool = utils.plugins[key]
        for name in (key, key + ".terrain.desktop"):
            assert Path(sys.modules[name].__file__).resolve().is_relative_to(plug_dir / key), name
        assert iface.mainWindow().findChildren(QToolBar, key + "_toolbar") == [tool.toolbar]
        assert tool.toolbar.actions() == [tool.action] and not tool.action.icon().isNull()
        assert [a.text() for a in tool.terrain_actions] == [
            "Préparer un projet terrain…", "Réintégrer une collecte…"]
        menu, = [a.menu() for a in iface.pluginMenu().actions()
                 if a.menu() and tool.author_action in a.menu().actions()]
        assert menu.title().replace("&", "") == f"{edition}-qgis"
        assert set(menu.actions()) == {tool.author_action, tool.browser_action,
                                       tool.logo_action, tool.regeneration_action,
                                       tool.recreation_action, *tool.terrain_actions}
        assert tool.regeneration_action.text() == "Régénérer le projet maître…"
        assert tool.recreation_action.text() == "Créer un projet depuis une base existante…"
        assert all(a.icon().isNull() for a in menu.actions())
        assert all(a.icon().isNull() and a.objectName().startswith(key + "_") for a in tool.terrain_actions)
        return tool

    def install(edition):
        path = installer(lots, edition)
        assert instance().installFromZipFile(str(path)), path
        return check_installation(edition)

    def reject_other_edition(package, path):
        try:
            with package.open_return(path):
                raise AssertionError(path)
        except ValueError as error:
            assert "Édition de mission incompatible" in str(error), error

    def read(qgz):
        project.setDirty(False)
        assert iface.newProject(False)
        assert project.read(str(qgz)), qgz
        invalid = [layer.name() for layer in project.mapLayers().values() if not layer.isValid()]
        assert not invalid, invalid
        # The Desktop context is refreshed after the project signal burst.
        settle(lambda: all(tool.context is not None for key in DESKTOP.values()
                           if (tool := utils.plugins.get(key))))

    def check_context(expected):
        if expected is not None:
            settle(lambda: bool(project.layoutManager().printLayouts()))
            assert all(layout.customProperty("patrimoine/layout/edition") in (None, "", expected)
                       for layout in project.layoutManager().printLayouts())
            assert any(layout.customProperty("patrimoine/layout/edition") == expected
                       for layout in project.layoutManager().printLayouts())
        else:
            assert not project.layoutManager().printLayouts()
        for edition in EDITIONS:
            desktop = utils.plugins.get(DESKTOP[edition])
            if not desktop:
                continue
            active = edition == expected
            assert desktop.author_action.isEnabled() == active, (edition, expected, desktop.context)
            assert desktop.logo_action.isEnabled() == active
            assert desktop.regeneration_action.isEnabled() == active
            assert desktop.recreation_action.isEnabled()
            assert desktop.browser_action.isEnabled() == active, (edition, expected, desktop.context)
            assert bool(desktop.native_editing._callbacks) == active
            assert bool(desktop._forms_presentation._operational) == active
            assert all(action.isEnabled() == active for action in desktop.terrain_actions)
            desktop.show_dialog()
            assert desktop.home.newBaseButton.isVisible() == (not active)
            assert desktop.home.openBaseButton.isVisible() == (not active)
            desktop.home.hide()

    def ordinary():
        project.setDirty(False)
        assert iface.newProject(False)
        # Le cycle de fermeture remet d'abord context à None, puis le
        # rafraîchissement différé recalcule les états des commandes.
        settle(lambda: all(tool.context is not None and tool.context.path is None
                           for key in DESKTOP.values() if (tool := utils.plugins.get(key))))
        check_context(None)
        # Reuse a métier-looking table name on an unrelated QGIS layer.
        project.addMapLayer(QgsVectorLayer("Point?crs=epsg:2154&field=id:string", "observations", "memory"))
        settle(lambda: all(tool.context is not None for key in DESKTOP.values()
                           if (tool := utils.plugins.get(key))))
        check_context(None)
        registry = QgsGui.editorWidgetRegistry().factories()
        assert registry["GemapiFeatureForm"].callback(next(iter(project.mapLayers().values()))) is None
        project.setDirty(False)

    def layer_for(table):
        return next(layer for layer in project.mapLayers().values()
                    if QgsDataSourceUri(layer.source()).table() == table)

    def open_demo(edition, qgz, *, old=False):
        read(qgz)
        check_context(edition)
        layer = layer_for("vegetation")
        registry = QgsGui.editorWidgetRegistry().factories()
        assert registry["GemapiPatrimonyParent"].callback(layer).__module__ == DESKTOP[edition] + ".patrimony_forms"
        commands = [action.command() for candidate in project.mapLayers().values()
                    if isinstance(candidate, QgsVectorLayer) for action in candidate.actions().actions()
                    if "dispatch_map_edit" in action.command() or ".secteurs import ouvrir" in action.command()]
        expected = "gemapi_qgis" if old else DESKTOP[edition]
        assert len(commands) == 5 and all("from " + expected + "." in command for command in commands), commands
        return layer

    def form_and_trace(edition, path, layer):
        actor_api = module(edition, "session_data")
        form_api = module(edition, "patrimony_forms")
        db_api = module(edition, "spatialite")
        with closing(db_api.connect(path, readonly=True)) as db:
            actor, = db.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
            actor_api.set_local_author(path, actor)
            assert layer.startEditing()
            feature = next(layer.getFeatures())
            uid = feature["id"]
            original = db.execute("SELECT invasive,version FROM vegetation WHERE id=?", (uid,)).fetchone()
            dialog = iface.getFeatureForm(layer, feature)
            dialog.show()
            settle()
            selector = dialog.findChild(form_api.ParentSelector)
            assert selector is not None and selector.isEnabled()
            dialog.close()
            dialog.deleteLater()
            settle()
            assert layer.changeAttributeValue(feature.id(), layer.fields().indexOf("invasive"), 1 - original[0])
            assert layer.commitChanges(), layer.commitErrors()
            saved = db.execute("SELECT invasive,version,modifie_par FROM vegetation WHERE id=?", (uid,)).fetchone()
            assert saved == (1 - original[0], original[1] + 1, actor), saved
            photos = db.execute("SELECT storage_key FROM photos WHERE storage_key IS NOT NULL")
            assert any((path.parent / photo).is_file() for photo, in photos)
            assert sum(1 for path in path.parent.rglob("*.jpg")) == 123
            # Le commit précédent programme un rafraîchissement cartographique
            # différé. Attendre sa fin avant de démarrer la session suivante.
            desktop = utils.plugins[DESKTOP[edition]]
            settle(lambda: not desktop.layouts_timer.isActive() and
                   not desktop._layout_changes and not desktop._layouts_pending)
            # Une intention de visite ne doit rien valider à la place du technicien.
            digue = layer_for('digues')
            assert digue.startEditing()
            sample = next(digue.getFeatures())
            fresh = str(uuid4())
            attributes = {i: sample[i] for i, field in enumerate(digue.fields())
                          if field.name() not in ('id', 'designation', 'cree_le', 'cree_par', 'modifie_par',
                                                  'date_modification', 'version', 'valid', 'date_validation', 'valide_par')
                          and not field.name().startswith('geom')}
            attributes[digue.fields().indexOf('id')] = fresh
            attributes[digue.fields().indexOf('designation')] = 'Digue de recette annulée'
            draft = QgsVectorLayerUtils.createFeature(digue, sample.geometry(), attributes)
            dialog = iface.getFeatureForm(digue, draft)
            dialog.setMode(QgsAttributeEditorContext.AddFeatureMode)
            dialog.show()
            settle()
            form = dialog.attributeForm()
            choice = form.findChild(QCheckBox, 'gemapi_observation_after_create')
            assert choice is not None and choice.isVisible()
            choice.setChecked(True)
            assert form.save()
            presentation = utils.plugins[DESKTOP[edition]]._forms_presentation
            assert (digue.id(), fresh) in presentation._observations
            assert digue.isEditable() and presentation._observation_dialog is None
            assert not db.execute('SELECT 1 FROM digues WHERE id=?', (fresh,)).fetchone()
            dialog.close()
            dialog.deleteLater()
            assert digue.rollBack()
            settle(lambda: not presentation._observations)
            assert presentation._observation_dialog is None
            assert not db.execute('SELECT 1 FROM digues WHERE id=?', (fresh,)).fetchone()
        return actor

    def ergonomics(edition, path, actor):
        from qgis.PyQt.QtWidgets import QFrame
        native = module(edition, "native_edit")
        sectors = module(edition, "secteurs")
        patrimony = module(edition, "patrimoine")
        catalog = module(edition, "surveillance_data")
        features = module(edition, "feature_details")
        database = module(edition, "spatialite")
        tool = utils.plugins[DESKTOP[edition]]
        expected = "Cette opération est gérée par l’extension. Terminez la session d’édition QGIS avant de poursuivre."
        assert native.EDIT_SESSION_MESSAGE == expected
        # QGIS peut dédupliquer un avertissement encore présent dans la barre.
        iface.messageBar().clearWidgets()
        settle(lambda: not tool.layouts_timer.isActive() and
               not tool._layout_changes and not tool._layouts_pending)
        digue = layer_for("digues")
        feature = next(digue.getFeatures())
        with closing(database.connect(path, readonly=True)) as db:
            original, = db.execute("SELECT commentaire FROM digues WHERE id=?", (feature["id"],)).fetchone()
            assert digue.startEditing()
            index = digue.fields().indexOf("commentaire")
            assert digue.changeAttributeValue(feature.id(), index, "Modification de recette en attente")
            assert sectors.ouvrir(iface, digue.id(), feature["id"]) is None
            assert iface.messageBar().currentItem().text() == expected, (
                edition, module(edition, "project_context").current(project), tool.context,
                iface.messageBar().currentItem().text())
            assert forbidden_messages.pop() == expected
            iface.messageBar().clearWidgets()
            assert tool.start_surveillance("desordres") is None
            assert iface.messageBar().currentItem().text() == expected
            assert forbidden_messages.pop() == expected
            iface.messageBar().clearWidgets()
            assert digue.isEditable() and digue.isModified()
            assert digue.getFeature(feature.id())["commentaire"] == "Modification de recette en attente"
            assert db.execute("SELECT commentaire FROM digues WHERE id=?", (feature["id"],)).fetchone() == (original,)
            assert digue.rollBack()
            settle()
            dialog = sectors.ouvrir(iface, digue.id(), feature["id"])
            assert dialog is not None
            dialog.reject()
            settle()
            before, = db.execute("SELECT count(*) FROM desordres").fetchone()
            form = tool.start_surveillance("desordres")
            assert form is not None
            settle()
            form.resize(1100, 800)
            settle()
            selector = form.parent_selector
            assert selector.context.frameShape() == QFrame.NoFrame
            assert selector.context.toPlainText().startswith("Filiation patrimoniale")
            for family in catalog.PARENTS:
                uid, = db.execute(f"SELECT id FROM {family} ORDER BY id LIMIT 1").fetchone()
                parent = (family, uid)
                selector.set_parent(parent)
                settle()
                chain = [row[:2] for row in reversed(patrimony.ancetres(db, parent))] + [parent]
                blocks = selector.context.toPlainText().splitlines()
                assert len(blocks) == len(chain) + 1, blocks
                assert selector.value() == parent
                for item, line in zip(chain, blocks[1:]):
                    assert features.designation(db, item) in line, (item, line)
                assert selector.context.document().size().height() <= selector.context.viewport().height() + 1
                if family in ("digues", "ah_ouvrage", "reseaux_equipements", "milieux_naturels"):
                    assert form.grab().save(str(output / f"filiation-{edition}-{family}.png"))
            dike_name = "Digue de recette des Aulnes entre la passerelle et le moulin"
            assert len(dike_name) == 60
            network_id, = db.execute("SELECT id FROM reseaux_equipements ORDER BY id LIMIT 1").fetchone()
            # Le patrimoine secondaire permet de conserver un témoin qui occupe plusieurs lignes.
            network_name = "Réseau de recette · " + " ".join(["désignation patrimoniale détaillée"] * 12)
            for family, uid, name in (("digues", feature["id"], dike_name),
                                      ("reseaux_equipements", network_id, network_name)):
                saved_name, = db.execute(f"SELECT designation FROM {family} WHERE id=?", (uid,)).fetchone()
                with closing(database.connect(path, actor)) as writer, database.transaction(writer):
                    writer.execute(f"UPDATE {family} SET designation=? WHERE id=?", (name, uid))
                selector.set_parent((family, uid))
                settle()
                assert name in selector.context.toPlainText()
                assert selector.context.document().size().height() <= selector.context.viewport().height() + 1
                assert form.grab().save(str(output / f"filiation-{edition}-{family}-longue.png"))
                with closing(database.connect(path, actor)) as writer, database.transaction(writer):
                    writer.execute(f"UPDATE {family} SET designation=? WHERE id=?", (saved_name, uid))
            with patch.object(QMessageBox, "question", return_value=QMessageBox.Yes):
                form.reject()
            settle()
            assert db.execute("SELECT count(*) FROM desordres").fetchone() == (before,)
            form = tool.start_surveillance("desordres")
            assert form is not None
            parent = ("digues", feature["id"])
            form.parent_selector.set_parent(parent)
            form.attributes.fields["designation"].setText("Signalement fictif ergonomie 01")
            form.save()
            assert form.committed, form.message.text()
            assert patrimony.parent(db, ("desordres", form.uid)) == parent
            form.reject()
            settle()
            assert db.execute("SELECT count(*) FROM desordres").fetchone() == (before + 1,)
            settle(lambda: not tool.layouts_timer.isActive() and
                   not tool._layout_changes and not tool._layouts_pending)
        evidence.setdefault("ergonomie", {})[edition] = {"message": expected, "filiations": list(catalog.PARENTS),
                                                        "signalement": True, "annulation": True}

    def check_gallery(edition, path):
        db_api = module(edition, "spatialite")
        with closing(db_api.connect(path, readonly=True)) as db:
            visit, reference = next((uid, ref) for uid, ref in db.execute(
                "SELECT observation_id,storage_key FROM photos WHERE observation_id IS NOT NULL "
                "AND storage_key IS NOT NULL") if (path.parent / ref).is_file())
        layer = layer_for("observations")
        request = module(edition, "form_relations").request_equal("id", visit)
        dialog = iface.getFeatureForm(layer, next(layer.getFeatures(request)))
        dialog.show()
        from qgis.PyQt import sip
        forms = utils.plugins[DESKTOP[edition]]._forms_presentation.forms
        key = sip.unwrapinstance(dialog.attributeForm())
        settle(lambda: key in forms and hasattr(forms[key], '_gemapi_details'))
        details = forms[key]._gemapi_details
        assert type(details.page).__module__ == DESKTOP[edition] + ".photo_gallery"
        assert not details.page.rows
        details.tabs.setCurrentWidget(details.page)
        settle(lambda: details.page.total > 0)
        assert details.page.resolve(reference) == (path.parent / reference).resolve()
        assert any(row[4] and details.page.resolve(row[4]) is not None for row in details.page.rows)
        dialog.close()
        dialog.deleteLater()
        settle()

    def logo(edition, *, verify_only=False):
        logo_api = module(edition, "report_logo")
        target = logo_api.profile_logo()
        png = output / (edition + ".png")
        if not verify_only:
            assert utils.plugins[DESKTOP[edition]].logo_action.isEnabled()
            width, height, color = LOGOS[edition]
            image = QImage(width, height, QImage.Format_RGB32)
            image.fill(color)
            assert image.save(str(png))
            with patch.object(QFileDialog, "getOpenFileName", return_value=(str(png), "")):
                utils.plugins[DESKTOP[edition]].logo_action.trigger()
        assert target.read_bytes() == png.read_bytes()
        assert target.parent.name == edition and target.is_relative_to(Path(QgsApplication.qgisSettingsDirPath()))
        return sha256(target.read_bytes()).hexdigest()

    def pdf(edition):
        tool = utils.plugins[DESKTOP[edition]]
        tool.show_report(family="prestations")
        dialog = tool.report
        dialog.reportKindCombo.setCurrentIndex(dialog.reportKindCombo.findData("synthetic"))
        dialog.mapBackgroundCombo.setCurrentIndex(dialog.mapBackgroundCombo.findData("sans"))
        selected, = dialog.connection.executeSql(
            "SELECT type_prestation_id FROM prestations GROUP BY type_prestation_id ORDER BY count(*),type_prestation_id LIMIT 1"
        )[0]
        query = module(edition, "report_data").filter_option_queries()["types"]
        dialog.pickers["types"].fill(dialog.connection.executeSql(query), (selected,))
        dialog._invalidate()
        settle(lambda: dialog.exportButton.isEnabled() and dialog.match_count is not None)
        assert dialog.match_count < 10, dialog.match_count
        path = output / (edition + ".pdf")
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
            dialog.exportButton.click()
        assert dialog._busy
        settle(lambda: not dialog._busy, 120)
        assert path.is_file(), dialog.statusLabel.text()
        width, height, _color = LOGOS[edition]
        images = subprocess.check_output(["pdfimages", "-list", str(path)], text=True)
        found = [line.split() for line in images.splitlines()[2:]]
        assert any(row[3:5] == [str(width), str(height)] for row in found), images
        dialog.close()
        settle()

    def mission(edition, actor, other_paths):
        desktop = utils.plugins[DESKTOP[edition]]
        source, root, anchor = desktop.terrain.context()
        prepare, collect = desktop.terrain_actions
        dialog = module(edition, "terrain.preparation").DepartureDialog
        with patch.object(dialog, "exec", return_value=0) as cancel:
            prepare.trigger()
            cancel.assert_called_once()
        with patch.object(QMessageBox, "exec", return_value=QMessageBox.Cancel) as cancel:
            collect.trigger()
            cancel.assert_called_once()
        package = module(edition, "terrain.package")
        transfer = module(edition, "terrain.transfer")
        data = module(edition, "terrain.data")
        selection = module(edition, "terrain.scope").Selection
        db = module(edition, "spatialite")
        native = module(edition, "native_edit")
        paths = []
        for selective in (False, True):
            with closing(db.connect(source, readonly=True)) as reader:
                objects = reader.execute("SELECT id FROM digues ORDER BY id LIMIT 1").fetchone()
            scope = selection(objects=(("digues", objects[0]),)) if selective else None
            title = "Mission sélective" if selective else "Mission complète"
            path = package.prepare_mission(source, root, actor, title, selection=scope)
            paths.append(path)
            with package.open_return(path) as returned:
                receipt = package.locate_receipt(root, returned)
                store = ogr.Open(str(returned / data.STORE), 1)
                layer = store.GetLayerByName("collecte_prestations")
                record = layer.GetNextFeature()
                uid = record.GetField("id")
                record.SetField("description", title)
                assert layer.SetFeature(record) == 0
                del record, layer, store
                plan = transfer.preview(source, root, returned, receipt)
                assert not plan.errors and not plan.conflicts and len(plan.steps) == 1, plan.summary()
                transfer.integrate(source, root, returned, receipt, actor, plan,
                                   ensure_saved=lambda: native.ensure_saved(anchor))
                replay = transfer.preview(source, root, returned, receipt)
                assert not (replay.errors or replay.conflicts or replay.steps), replay.summary()
            with closing(db.connect(source, readonly=True)) as reader:
                assert reader.execute("SELECT description FROM prestations WHERE id=?", (uid,)).fetchone() == (title,)
        for path in other_paths:
            reject_other_edition(package, path)
        return paths

    def app_message(widget):
        if widget.inherits("QgsMessageBarItem"):
            item = sip.cast(widget, QgsMessageBarItem)
            if item.level() in (Qgis.Warning, Qgis.Critical):
                message = item.text()
                if ("L'installation de la police Open Sans a échoué" in message
                        or "La police “Arial” n'est pas disponible dans le système" in message):
                    fonts = evidence.setdefault("avertissements_polices", [])
                    if message not in fonts:
                        fonts.append(message)
                else:
                    forbidden_messages.append(message)

    def close_dialogs():
        modal = QApplication.activeModalWidget()
        if isinstance(modal, QMessageBox) and modal.windowTitle() == "Rapport généré":
            modal.accept()
        elif modal is not None:
            unexpected.append(modal.windowTitle())
            modal.reject()

    def run():
        iface.mapCanvas().freeze(True)
        iface.messageBar().widgetAdded.connect(app_message)
        QgsApplication.messageLog().messageReceived[str, str, Qgis.MessageLevel].connect(
            lambda message, tag, level: print(tag, message, flush=True)
            if level in (Qgis.Warning, Qgis.Critical) else None)
        sys.excepthook = lambda *error: async_errors.append("".join(traceback.format_exception(*error)))
        timer = QTimer(iface.mainWindow())
        timer.timeout.connect(close_dialogs)
        timer.start(50)
        phase = "redémarrage" if restarting else "installation"
        try:
            note(phase)
            paths = {edition: output / edition / "prestations_demo.qgz" for edition in EDITIONS}
            if restarting:
                prior = json.loads((output / "installation.json").read_text())
                evidence["installation"] = prior
                for edition in order:
                    check_installation(edition)
                    assert logo(edition, verify_only=True) == prior["logos"][edition]
                    open_demo(edition, paths[edition])
                ordinary()
            else:
                evidence["archives"] = {}
                for edition in order:
                    install(edition)
                    note("ZIP installé " + edition)
                    evidence["archives"][edition] = sha256(installer(lots, edition).read_bytes()).hexdigest()
                    paths[edition].parent.mkdir()
                    module(edition, "demo_storage").extract_reference(paths[edition].parent)
                ordinary()
                evidence["logos"] = {}
                returns = {}
                for edition in order:
                    note("Démo, formulaire, écriture native et rapport " + edition)
                    layer = open_demo(edition, paths[edition])
                    evidence["logos"][edition] = logo(edition)
                    note("Formulaire et traçabilité " + edition)
                    actor = form_and_trace(edition, paths[edition].with_name("montagny.sqlite"), layer)
                    note("Ergonomie du signalement et des protections " + edition)
                    ergonomics(edition, paths[edition].with_name("montagny.sqlite"), actor)
                    note("Galerie et chemins photographiques " + edition)
                    check_gallery(edition, paths[edition].with_name("montagny.sqlite"))
                    note("Processus PDF " + edition)
                    pdf(edition)
                    note("Missions complète, sélective et rejeu " + edition)
                    returns[edition] = mission(edition, actor, [p for lot in returns.values() for p in lot])
                assert len(set(evidence["logos"].values())) == 2
                package = module(first, "terrain.package")
                for path in returns[order[-1]]:
                    reject_other_edition(package, path)
                note("Refus croisés des quatre missions")
                if existing := os.environ.get("GEMAPI_COEXISTENCE_EXISTING"):
                    for edition in order:
                        folder = output / ("existant-" + edition)
                        folder.mkdir()
                        prior_zip = installer(Path(existing), edition)
                        with ZipFile(prior_zip) as archive:
                            member, = [name for name in archive.namelist() if name.endswith("/montagny.tar.xz")]
                            with tarfile.open(fileobj=BytesIO(archive.read(member)), mode="r:xz") as tar:
                                for name in ("prestations_demo.qgz", "montagny.sqlite"):
                                    (folder / name).write_bytes(tar.extractfile(name).read())
                        prior_qgz = folder / "prestations_demo.qgz"
                        before = sha256(prior_qgz.read_bytes()).hexdigest()
                        open_demo(edition, prior_qgz, old=True)
                        assert sha256(prior_qgz.read_bytes()).hexdigest() == before
                        note("Ouverture du QGZ 0.9.40 " + edition + " · SHA-256 " + before)
                ordinary()
                for edition in order:
                    other, = (key for key in EDITIONS if key != edition)
                    other_tool = check_installation(other)
                    open_demo(other, paths[other])
                    install(edition)
                    assert check_installation(other) is other_tool
                    check_context(other)
                    note("Réinstallation indépendante " + edition)
                    key = DESKTOP[edition]
                    instance().uninstallPlugin(key, quiet=True)
                    settle()
                    assert not utils.isPluginLoaded(key) and not (plug_dir / key).exists(), key
                    assert not any(a.menu() and a.menu().title().replace("&", "") == f"{edition}-qgis"
                                   for a in iface.pluginMenu().actions())
                    assert iface.mainWindow().findChild(QToolBar, DESKTOP[edition] + "_toolbar") is None
                    assert check_installation(other) is other_tool
                    check_context(other)
                    note("Désinstallation indépendante " + edition)
                    QgsSettings().remove("/PythonPlugins/" + key)
                    install(edition)
                    assert logo(edition, verify_only=True) == evidence["logos"][edition]
                ordinary()
            assert not async_errors, async_errors
            assert not forbidden_messages, forbidden_messages
            assert not unexpected, unexpected
            project.setDirty(False)
            (output / ("resultat.json" if restarting else "installation.json")).write_text(
                json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")
            timer.stop()
            iface.actionExit().trigger()
        except Exception:
            (output / "echec.txt").write_text(traceback.format_exc()
                + "\n" + repr(forbidden_messages) + "\n" + repr(unexpected) + "\n" + "\n".join(async_errors))
            os._exit(1)

    QTimer.singleShot(100, run)


if "GEMAPI_COEXISTENCE" in os.environ:
    qualify()
elif __name__ == "__main__":
    launch(*(Path(item).resolve() for item in sys.argv[1:]))
