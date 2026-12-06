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

ROOT = Path(__file__).resolve().parents[2]


def exercise(iface, output, demo, blank):
    from qgis.PyQt.QtCore import QEvent, QPoint, Qt, QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from qgis.core import Qgis, QgsProject, QgsSettings
    from qgis.gui import QgsGui, QgsMapLayerActionContext, QgsMapMouseEvent
    from qgis.utils import plugins
    from gemapi_app.record import TARGETS
    from gemapi_app.linked_objects import linked_record
    from gemapi_app.report_data import build_report_query, prepare_rows
    from gemapi_app.spatialite import connect, transaction

    project = QgsProject.instance()
    canvas = iface.mapCanvas()
    plugin = plugins["gemapi_app"]
    QgsSettings().setValue("gemapi_app/local_author", "Recette INIT-03")
    assert str(plugin.session.connection().path) == str(demo / "montagny.sqlite")
    plugin_file = Path(sys.modules["gemapi_app"].__file__).resolve()
    assert "profiles" in plugin_file.parts
    shapes = {"point": [(120, 120)], "line": [(120, 120), (150, 100), (160, 115)],
              "polygon": [(120, 120), (150, 100), (160, 125)]}
    layer_names = {"mobilier": "Mobilier", "cheminements": "Cheminements", "vegetation": "Végétation"}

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

    with closing(connect(demo / "montagny.sqlite", "Lecteur indépendant")) as reader:
        # Garde un sélecteur déjà ouvert pour contrôler également l’invalidation à chaud.
        plugin.show_creation()
        selector = plugin.creation
        selector.hide()
        for table, shape, parent, replacement in (("mobilier", "point", "sites_terrestres", "troncons"),
                                                  ("cheminements", "line", "ah_ouvrage", "ah_stockage"),
                                                  ("vegetation", "polygon", "ah_sections", "sites_terrestres")):
            form = create(table, parent, shape)
            screenshot(form, table + "-creation")
            uid = submit(form)
            row = linked_record(reader, table, uid)
            assert row["version"] == 1 and row["modifie_par"] == "Recette INIT-03"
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
            assert updated["version"] == 2 and updated["wkb"] == row["wkb"]
            assert updated[TARGETS[replacement].fk] == new_parent and updated[TARGETS[parent].fk] is None
            assert updated["date_modification"] > row["date_modification"]
            try:
                with transaction(reader):
                    reader.execute(f"UPDATE {table} SET geometry=GeomFromText(?,2154) WHERE id=?",
                                   ("POLYGON((0 0,10 10,10 0,0 10,0 0))", uid))
            except sqlite3.IntegrityError:
                pass
            else:
                raise AssertionError("Géométrie auto-intersectée acceptée")
            assert linked_record(reader, table, uid)["version"] == 2
            assert any(uid in ids and "révisé" in label for family, ids, label, *_ in selector.objects if family == table)

            form = open_form(table, uid, "catalogue", selected=True)
            next_shape = {"point": "line", "line": "polygon", "polygon": "point"}[shape]
            geom_clicks(form, next_shape, 35)
            submit(form)
            assert linked_record(reader, table, uid)["version"] == 3
            assert count(table, uid, dim) == 0
            next_dim = {"point": "points", "line": "lignes", "polygon": "polygones"}[next_shape]
            assert count(table, uid, next_dim) == 1

            fk = TARGETS[table].fk
            prestation, previous = reader.execute(f"SELECT id,{fk} FROM prestations WHERE {fk} IS NOT NULL LIMIT 1").fetchone()
            with transaction(reader):
                reader.execute(f"UPDATE prestations SET {fk}=? WHERE id=?", (uid, prestation))
            record = next(r for r in prepare_rows(reader.execute(build_report_query({})).fetchall()) if r["id"] == prestation)
            assert updated["designation"] in record["objects"], record["objects"]
            assert any(p["id"] == new_parent for p in record["parents"])
            form = open_form(table, uid, next_dim)
            confirm_delete(form)
            assert plugin.linked_dialog is form and "Suppression refusée" in form.status.text()
            assert linked_record(reader, table, uid)["version"] == 3
            with transaction(reader):
                reader.execute(f"UPDATE prestations SET {fk}=? WHERE id=?", (previous, prestation))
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
            # Garder trois exemples multiparties dans le projet remis pour la recette humaine.
            submit(create(table, parent, shape))
            print(table, "CRUD, multipartie, redessin, concurrence et FK vérifiés", flush=True)
        assert reader.execute("PRAGMA foreign_key_check").fetchall() == []
        assert reader.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert reader.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
    selector.shutdown()
    canvas.stopRendering()
    project.clear()
    assert project.read(str(blank / "prestations_demo.qgz"))
    with closing(connect(blank / "montagny.sqlite", "Préparation du parent")) as independent:
        form = plugin.create_linked()
        assert form.parent_object.count() == 1
        form.save()
        assert plugin.linked_dialog is form and "parent" in form.status.text()
        form.reject()
        with transaction(independent):
            independent.execute("INSERT INTO sites_terrestres(nom,geom) VALUES('Premier site',"
                                "GeomFromText('MULTIPOLYGON(((830000 6500000,830500 6500000,"
                                "830500 6500500,830000 6500000)))',2154))")
        for table, shape in zip(layer_names, shapes):
            form = create(table, "sites_terrestres", shape, multi=False)
            uid = submit(form)
            assert linked_record(independent, table, uid)["version"] == 1
    print("Premiers objets des trois familles sur modèle vierge avec premier parent vérifiés", flush=True)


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("sortie", type=Path)
    args = parser.parse_args()
    output = args.sortie.resolve()
    output.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT))
    from model.generer import build
    with tempfile.TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        demo, blank = work / "Montagny", work / "Vierge"
        shutil.copytree(args.distribution, demo)
        blank.mkdir()
        (blank / "photos").mkdir()
        build(blank / "montagny.sqlite")
        shutil.copyfile(demo / "prestations_demo.qgz", blank / "prestations_demo.qgz")
        profiles = work / "profiles"
        profile = profiles / "profiles/default"
        with ZipFile(next(demo.glob("gemapi-app-*.zip"))) as archive:
            archive.extractall(profile / "python/plugins")
        (profile / "QGIS").mkdir()
        (profile / "QGIS/QGIS3.ini").write_text("[PythonPlugins]\ngemapi_app=true\n[locale]\noverrideFlag=true\nuserLocale=fr_FR\n"
                                                 "[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n")
        result = work / "result"
        entry = work / "recette.py"
        entry.write_text("import sys\nfrom pathlib import Path\nfrom qgis.utils import iface\n"
                         "from qgis.PyQt.QtCore import QTimer\n" +
                         f"sys.path.insert(0,{str(Path(__file__).resolve().parent)!r})\n"
                         "from test_linked_desktop import run\n" +
                         f"QTimer.singleShot(0, lambda: run(iface, {', '.join('Path('+repr(str(p))+')' for p in (output,demo,blank,result))}))\n")
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        subprocess.run(["qgis", "--nologo", "--noversioncheck", "--profiles-path", str(profiles),
                        "--project", str(demo / "prestations_demo.qgz"), "--code", str(entry)],
                       env=env, cwd=work, timeout=360, check=True)
        if not result.exists() or result.read_text() != "OK":
            raise RuntimeError(result.read_text() if result.exists() else "Aucun résultat Desktop")
        with ZipFile(output / "Projet-recette-INIT-03.zip", "w", ZIP_DEFLATED) as archive:
            for path in sorted(demo.rglob("*")):
                if path.is_file():
                    assert not path.name.endswith(("-shm", "-wal", "-journal"))
                    archive.write(path, "Montagny/" + path.relative_to(demo).as_posix())
        print("Projet de recette et six captures produits.")


if __name__ == "__main__":
    main()
