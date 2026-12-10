"""Recette du ZIP installé dans QGIS Desktop sur deux projets jetables."""
import argparse
from contextlib import closing
from pathlib import Path
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import traceback
from zipfile import ZipFile, ZIP_DEFLATED



def exercise(iface, output, demo, blank):
    from qgis.PyQt.QtCore import QEvent, QPoint, Qt, QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from qgis.core import Qgis, QgsProject, QgsSettings
    from qgis.gui import QgsGui, QgsMapLayerActionContext, QgsMapMouseEvent
    from qgis.utils import plugins
    from gemapi_qgis.record import TARGETS
    from gemapi_qgis.linked_objects import SUPPORTS
    from gemapi_qgis.linked_objects import linked_record
    from gemapi_qgis.report_data import build_report_query, prepare_rows
    from gemapi_qgis.spatialite import connect, transaction

    project = QgsProject.instance()
    canvas = iface.mapCanvas()
    plugin = plugins["gemapi_qgis"]
    QgsSettings().setValue("gemapi_qgis/local_author", "Recette C5")
    assert str(plugin.session.connection().path) == str(demo / "montagny.sqlite")
    plugin_file = Path(sys.modules["gemapi_qgis"].__file__).resolve()
    assert "profiles" in plugin_file.parts
    shapes = {"point": [(120, 120)], "line": [(120, 120), (150, 100), (160, 115)],
              "polygon": [(120, 120), (150, 100), (160, 125)]}
    layer_names = {
        "parties_physiques": "Parties physiques", "structures_constitutives": "Structures constitutives",
        "ouvrages_hydrauliques": "Ouvrages hydrauliques", "ouvrages_particuliers": "Ouvrages particuliers",
        "equipements_mesure": "Équipements de mesure", "cheminements": "Cheminements", "vegetation": "Végétation",
    }

    def geom_clicks(form, shape, shift=0, append=False, invalid=False):
        form.kind.setCurrentIndex(form.kind.findData(shape))
        (form.append if append else form.draw).click()
        tool = canvas.mapTool()
        assert tool is form.capture.tool and not form.isVisible()
        points = [(110, 110), (150, 150), (110, 150), (150, 110)] if invalid else shapes[shape]
        for x, y in points:
            tool.canvasReleaseEvent(QgsMapMouseEvent(canvas, QEvent.MouseButtonRelease, QPoint(x+shift, y),
                                                     Qt.LeftButton, Qt.LeftButton))
        if shape != "point":
            tool.canvasReleaseEvent(QgsMapMouseEvent(canvas, QEvent.MouseButtonRelease, QPoint(140, 120), Qt.RightButton))
        assert form.capture is None and form.isVisible()

    def create(table, parent, shape, multi=True):
        plugin.linked_actions[0].trigger()
        form = plugin.linked_dialog
        assert form and form.uid is None
        form.family.setCurrentIndex(form.family.findData(table))
        form.name.setText(f"Recette {layer_names[table]}")
        form.comment.setPlainText("Saisie de contrôle dans QGIS Desktop")
        form.start.setText("2026-03-01")
        form.end.setText("2026-09-30")
        form.valid.setChecked(True)
        form.classification.setCurrentIndex(1)
        choose_parent(form, parent)
        for field in form.extra_widgets.values():
            if hasattr(field, "setCurrentIndex"):
                field.setCurrentIndex(1)
            else:
                field.setText("2020")
        if table == "parties_physiques":
            form.draw_axis.click()
            tool = form.capture.tool
            for point in ((110, 110), (140, 120)):
                tool.canvasReleaseEvent(QgsMapMouseEvent(canvas, QEvent.MouseButtonRelease, QPoint(*point),
                                                         Qt.LeftButton, Qt.LeftButton))
            tool.canvasReleaseEvent(QgsMapMouseEvent(canvas, QEvent.MouseButtonRelease, QPoint(140, 120), Qt.RightButton))
            assert form.axis and form.axis_changed
        if table == "vegetation":
            geom_clicks(form, "polygon", invalid=True)
            assert form.geometry is None and form.status.text()
        geom_clicks(form, shape)
        if multi:
            geom_clicks(form, shape, 85, append=True)
            assert form.geometry.isMultipart()
        assert form.remove is None
        return form

    def choose_parent(form, kind):
        form.parent_kind.setCurrentIndex(form.parent_kind.findData(kind))
        assert form.parent_object.count() >= 2, kind
        form.parent_object.setCurrentIndex(1)
        return form.parent_object.currentData()

    def submit(form):
        form.buttons.button(form.buttons.Save).click()
        assert plugin.linked_dialog is None, form.status.text()
        return form.uid

    def open_form(table, uid, suffix, selected=False):
        layer, = project.mapLayersByName(f"{layer_names[table]} ({suffix})")
        feature = next(f for f in layer.getFeatures() if f["id"] == uid)
        assert layer.readOnly()
        if selected:
            iface.setActiveLayer(layer)
            layer.selectByIds([feature.id()])
            plugin.linked_actions[1].trigger()
        else:
            context = QgsMapLayerActionContext()
            actions = QgsGui.mapLayerActionRegistry().mapLayerActions(layer, Qgis.MapLayerActionTarget.SingleFeature, context)
            assert plugin.linked_feature in actions
            plugin.linked_feature.triggerForFeature(layer, feature, context)
        form = plugin.linked_dialog
        assert form and form.uid == uid
        return form

    def screenshot(form, name):
        QApplication.processEvents()
        assert form.grab().save(str(output / (name + ".png")))

    def confirm_delete(form):
        def confirm():
            box = QApplication.activeModalWidget()
            assert isinstance(box, QMessageBox)
            box.button(QMessageBox.Yes).click()
        QTimer.singleShot(0, confirm)
        form.remove.click()

    def count(table, uid, dim):
        layer, = project.mapLayersByName(f"{layer_names[table]} ({dim})")
        return sum(f["id"] == uid for f in layer.getFeatures())

    def secteurs_et_suivi(reader):
        from qgis.core import QgsDataSourceUri, QgsGeometry
        from gemapi_qgis import secteurs, suivi
        from uuid import uuid4

        def layer(table):
            return next(l for l in project.mapLayers().values()
                        if l.providerType() == "spatialite" and QgsDataSourceUri(l.source()).table() == table)

        digue, = reader.execute("SELECT id FROM digues WHERE geom IS NOT NULL AND "
                                "id IN (SELECT digue_id FROM troncons_virtuels) ORDER BY id LIMIT 1").fetchone()
        anchor = layer("digues")
        dlg = secteurs.ouvrir(iface, anchor.id(), digue)
        assert dlg is not None
        original, existing = dlg.original
        assert original[3] and existing
        ids = [row[0] for row in existing]
        dlg.change_trace(bytes(QgsGeometry.fromWkt("LINESTRING(800000 6450000,805000 6450000)").asWkb()))
        for i in range(len(existing)):
            dlg.table.item(i, 0).setText(str(i * 500))
            dlg.table.item(i, 1).setText(str(i * 500 + 400))
        dlg.save()
        assert "revalidation" in dlg.status.text()
        dlg.confirm.setChecked(True)
        dlg.save()
        revised, bounds = secteurs.read_sectors(reader, digue)
        assert revised[3] != original[3] and ids == [row[0] for row in bounds]
        assert bounds[0][1:3] == (0,400)
        dlg = secteurs.ouvrir(iface, anchor.id(), digue)
        dlg.add_row(str(uuid4()), 100, 200)
        dlg.save()
        assert dlg.isVisible() and dlg.status.text() and secteurs.read_sectors(reader, digue)[1] == bounds
        dlg.reject()

        uid = reader.execute("SELECT id FROM ouvrages_particuliers ORDER BY id LIMIT 1").fetchone()[0]
        def fill(table, subject, operation, label, values):
            anchor = layer(table)
            assert any('"'+operation+'"' in action.command() for action in anchor.actions().actions()), operation
            dialog = suivi.ouvrir(iface, anchor.id(), subject, operation)
            assert dialog is not None
            dialog.fields["designation"].setText(label)
            for name, value in values.items():
                w = dialog.fields[name]
                if hasattr(w, 'setCurrentIndex'):
                    w.setCurrentIndex(1)
                else:
                    w.setText(value)
            dialog.save()
            assert not dialog.isVisible(), dialog.message.text()
            return reader.execute(f"SELECT id FROM {dialog.table} WHERE designation=?", (label,)).fetchone()[0]
        anomaly = fill("ouvrages_particuliers",uid,"signaler","Désordre de recette C5",{})
        visit = fill("desordres",anomaly,"visiter","Inspection de recette C5",{})
        direct = fill("ouvrages_particuliers",uid,"visiter","Visite directe C5",{})
        assert reader.execute("SELECT desordre_id,ouvrage_particulier_id FROM observations WHERE id=?", (visit,)).fetchone() == (anomaly,None)
        assert reader.execute("SELECT desordre_id,ouvrage_particulier_id FROM observations WHERE id=?", (direct,)).fetchone() == (None,uid)
        target = demo / "photos" / "copie-recette.jpg"
        shutil.copyfile(demo / "photos" / "photo_1x1.jpg", target)
        photo = fill("observations",visit,"photographier","Image de recette C5",{"storage_key":"photos/"+target.name})
        assert fill("photos",photo,"éditer","Image vérifiée C5",{"commentaire":"Révision"}) == photo
        assert reader.execute("SELECT observation_id,version,commentaire FROM photos WHERE id=?", (photo,)).fetchone() == (visit,2,"Révision")
        photo_form = suivi.ouvrir(iface, layer("photos").id(), photo, "éditer")
        QTimer.singleShot(0, lambda: QApplication.activeModalWidget().button(QMessageBox.Yes).click())
        photo_form.remove()
        assert reader.execute("SELECT id FROM photos WHERE id=?", (photo,)).fetchone() is None
        target.unlink()
        print("Tracé indépendant et secteurs revérifiés ; désordre, visite directe, suivi et photo révisée relus", flush=True)

    with closing(connect(demo / "montagny.sqlite", "Lecteur indépendant")) as reader:
        secteurs_et_suivi(reader)
        # Garde un sélecteur déjà ouvert pour contrôler également l’invalidation à chaud.
        plugin.show_creation()
        selector = plugin.creation
        selector.hide()
        scenarios = (
            ("parties_physiques", "line", "digues", "ah_sections"),
            ("structures_constitutives", "line", "ah_sections", "ah_stockage"),
            ("ouvrages_hydrauliques", "polygon", "ah_stockage", "digues"),
            ("ouvrages_particuliers", "point", "sites_terrestres", "digues"),
            ("equipements_mesure", "point", "digues", "ah_ouvrage"),
            ("cheminements", "line", "ah_ouvrage", "ah_stockage"),
            ("vegetation", "polygon", "ah_sections", "sites_terrestres"),
        )
        invalid_accepted = []
        class InvalidAccepted(Exception):
            pass
        for table, shape, parent, replacement in scenarios:
            form = create(table, parent, shape)
            screenshot(form, table + "-creation")
            uid = submit(form)
            row = linked_record(reader, table, uid)
            assert row["revision"] == (row["date_modification"] if table == "ouvrages_hydrauliques" else 1)
            assert row["modifie_par"] == "Recette C5"
            assert row["valid"] and row["date_debut"] == "2026-03-01" and row[TARGETS[parent].fk]
            assert any(uid in ids for family, ids, *_ in selector.objects if family == table)
            dim = {"point": "points", "line": "lignes", "polygon": "polygones"}[shape]
            assert count(table, uid, dim) == count(table, uid, "catalogue") == 1
            form = open_form(table, uid, dim)
            new_parent = choose_parent(form, replacement)
            form.name.setText(row["designation"] + " révisé")
            screenshot(form, table + "-edition")
            assert submit(form) == uid
            updated = linked_record(reader, table, uid)
            assert updated["revision"] == (updated["date_modification"] if table == "ouvrages_hydrauliques" else 2)
            assert updated["wkb"] == row["wkb"]
            assert updated[TARGETS[replacement].fk] == new_parent and updated[TARGETS[parent].fk] is None
            assert updated["date_modification"] > row["date_modification"]
            if table == "parties_physiques":
                assert row["axis_wkb"] and updated["axis_wkb"] == row["axis_wkb"]
            assert set(SUPPORTS[table]) >= {parent, replacement}
            try:
                with transaction(reader):
                    reader.execute(f"UPDATE {table} SET geometry=GeomFromText(?,2154) WHERE id=?",
                                   ("POLYGON((0 0,10 10,10 0,0 10,0 0))", uid))
                    raise InvalidAccepted()
            except InvalidAccepted:
                invalid_accepted.append(table)
            except sqlite3.IntegrityError:
                pass
            assert linked_record(reader, table, uid)["revision"] == updated["revision"]
            assert any(uid in ids and "révisé" in label for family, ids, label, *_ in selector.objects if family == table)

            form = open_form(table, uid, "catalogue", selected=True)
            next_shape = {"point": "line", "line": "polygon", "polygon": "point"}[shape]
            geom_clicks(form, next_shape, 35)
            submit(form)
            new_revision = linked_record(reader, table, uid)["revision"]
            assert new_revision > updated["revision"]
            assert count(table, uid, dim) == 0
            next_dim = {"point": "points", "line": "lignes", "polygon": "polygones"}[next_shape]
            assert count(table, uid, next_dim) == 1

            fk = TARGETS[table].fk
            target_columns = [target.fk for target in TARGETS.values()]
            selected = reader.execute(f"SELECT id,{','.join(target_columns)} FROM prestations "
                                      "WHERE origine_mesures='Prestation' ORDER BY id LIMIT 1").fetchone()
            prestation, previous = selected[0], selected[1:]
            assignments = ",".join(key+"=?" for key in target_columns)
            with transaction(reader):
                reader.execute(f"UPDATE prestations SET {assignments} WHERE id=?",
                               tuple(uid if key == fk else None for key in target_columns) + (prestation,))
            record = next(r for r in prepare_rows(reader.execute(build_report_query({})).fetchall()) if r["id"] == prestation)
            assert updated["designation"] in record["objects"], record["objects"]
            assert any(p["id"] == new_parent for p in record["parents"])
            form = open_form(table, uid, next_dim)
            confirm_delete(form)
            assert plugin.linked_dialog is form and "Suppression refusée" in form.status.text()
            assert linked_record(reader, table, uid)["revision"] == new_revision
            with transaction(reader):
                reader.execute(f"UPDATE prestations SET {assignments} WHERE id=?", (*previous, prestation))
                reader.execute(f"UPDATE {table} SET commentaire='Édition concurrente' WHERE id=?", (uid,))
            form.save()
            assert plugin.linked_dialog is form and "changé" in form.status.text()
            form.reject()
            form = open_form(table, uid, "catalogue", selected=True)
            confirm_delete(form)
            assert plugin.linked_dialog is None
            assert reader.execute(f"SELECT count(*) FROM {table} WHERE id=?", (uid,)).fetchone() == (0,)
            assert count(table, uid, next_dim) == count(table, uid, "catalogue") == 0
            assert all(uid not in ids for family, ids, *_ in selector.objects if family == table)
            # Garder des exemples multiparties dans le projet remis pour la recette humaine.
            submit(create(table, parent, shape))
            print(table, "CRUD, multipartie, redessin, concurrence et FK vérifiés", flush=True)
        assert not invalid_accepted, f"Polygone auto-intersecté accepté dans {invalid_accepted}"
        assert reader.execute("PRAGMA foreign_key_check").fetchall() == []
        assert reader.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert reader.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
    selector.shutdown()
    canvas.stopRendering()
    project.clear()
    assert project.read(str(blank / "prestations_demo.qgz"))
    with closing(connect(blank / "montagny.sqlite", "Préparation du parent")) as independent:
        for table in ("ouvrages_particuliers", "equipements_mesure"):
            form = plugin.create_linked()
            form.family.setCurrentIndex(form.family.findData(table))
            assert form.parent_kind.currentData() is None
            if table == "equipements_mesure":
                form.classification.setCurrentIndex(1)
            uid = submit(form)
            row = linked_record(independent, table, uid)
            assert row["wkb"] is None and not any(row[TARGETS[kind].fk] for kind in SUPPORTS[table])
        form = plugin.create_linked()
        form.family.setCurrentIndex(form.family.findData("parties_physiques"))
        form.classification.setCurrentIndex(1)
        assert form.parent_object.count() == 1
        form.save()
        assert plugin.linked_dialog is form and "parent" in form.status.text()
        form.reject()
        with transaction(independent):
            independent.execute("INSERT INTO sites_terrestres(designation,geom) VALUES('Premier site',"
                                "GeomFromText('MULTIPOLYGON(((830000 6500000,830500 6500000,"
                                "830500 6500500,830000 6500000)))',2154))")
        for table, shape in (("ouvrages_particuliers", "point"), ("cheminements", "line"), ("vegetation", "polygon")):
            form = create(table, "sites_terrestres", shape, multi=False)
            uid = submit(form)
            assert linked_record(independent, table, uid)["version"] == 1
    print("Premiers objets sur site terrestre en base vierge vérifiés", flush=True)


def run(iface, output, demo, blank, result):
    from qgis.PyQt.QtCore import QTimer, QCoreApplication
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from qgis.core import QgsProject
    try:
        exercise(iface, output, demo, blank)
        result.write_text("OK")
    except Exception:
        result.write_text(traceback.format_exc())
    finally:
        QgsProject.instance().setDirty(False)
        # Parcours de sortie de Desktop avec confirmation des seules couches jetables.
        timer = QTimer(iface.mainWindow())
        def confirm_temporary_layers():
            box = QApplication.activeModalWidget()
            if isinstance(box, QMessageBox) and box.windowTitle() == QCoreApplication.translate("QgisApp", "Close Project"):
                if box.standardButtons() == (QMessageBox.Yes | QMessageBox.Cancel):
                    box.button(QMessageBox.Yes).click()
        timer.timeout.connect(confirm_temporary_layers)
        timer.start(100)
        QTimer.singleShot(0, iface.actionExit().trigger)


def inside(repository):
    from linux_desktop import named_temporary_files
    named_temporary_files()
    assert not Path(repository).exists()
    work = Path("/recette")
    demo, blank = work / "Montagny", work / "Vierge"
    profiles = work / "profiles"
    profile = profiles / "profiles/default"
    with ZipFile(next(demo.glob("gemapi-qgis-*.zip"))) as archive:
        archive.extractall(profile / "python/plugins")
    (profile / "QGIS").mkdir()
    (profile / "QGIS/QGIS3.ini").write_text("[PythonPlugins]\ngemapi_qgis=true\n[locale]\noverrideFlag=true\nuserLocale=fr_FR\n")
    result = work / "result"
    entry = work / "recette.py"
    entry.write_text("import sys\nfrom pathlib import Path\nfrom qgis.utils import iface\n"
                     "from qgis.PyQt.QtCore import QTimer\n"
                     "sys.path.insert(0,'/recette')\nfrom test_linked_desktop import run\n"
                     "QTimer.singleShot(0, lambda: run(iface, Path('/recette/captures'), Path('/recette/Montagny'), "
                     "Path('/recette/Vierge'), Path('/recette/result')))\n")
    subprocess.run(["qgis", "--nologo", "--noversioncheck", "--profiles-path", str(profiles),
                    "--project", str(demo / "prestations_demo.qgz"), "--code", str(entry)],
                   cwd=work, timeout=1800, check=True)
    if not result.exists() or result.read_text() != "OK":
        raise RuntimeError(result.read_text() if result.exists() else "Aucun résultat Desktop")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("sortie", type=Path)
    args = parser.parse_args()
    output = args.sortie.resolve()
    output.mkdir(parents=True, exist_ok=True)
    repository = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repository))
    from model.generer import build
    from test_project_autonomy import sandbox_desktop
    with tempfile.TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        for directory in ("home", "captures", "Vierge", "Vierge/photos"):
            (work / directory).mkdir()
        demo, blank = work / "Montagny", work / "Vierge"
        shutil.copytree(args.distribution, demo)
        build(blank / "montagny.sqlite")
        shutil.copyfile(demo / "prestations_demo.qgz", blank / "prestations_demo.qgz")
        for name in ("test_linked_desktop.py", "linux_desktop.py"):
            shutil.copyfile(Path(__file__).with_name(name), work / name)
        sandbox_desktop(work, Path(__file__).name, repository)
        for capture in (work / "captures").iterdir():
            shutil.copyfile(capture, output / capture.name)
        with ZipFile(output / "Projet-recette-C5.zip", "w", ZIP_DEFLATED) as archive:
            for path in sorted(demo.rglob("*")):
                if path.is_file() and path.suffix != ".zip":
                    assert not path.name.endswith(("-shm", "-wal", "-journal"))
                    archive.write(path, "Montagny/" + path.relative_to(demo).as_posix())
        print("Projet de recette et captures des sept familles produits.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--inside"]:
        inside(sys.argv[2])
    else:
        main()
