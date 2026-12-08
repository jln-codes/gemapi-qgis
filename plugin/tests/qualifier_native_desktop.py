"""Entrée --code de QGIS Desktop sur une copie de recette en EPSG:3950."""
import os
from pathlib import Path
import traceback
from io import BytesIO
import tarfile

def launch():
    import argparse
    import subprocess
    import sys
    from zipfile import ZipFile

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("sortie", type=Path, help="Nouveau dossier de recette")
    parser.add_argument("--qgis", default="qgis", help="Exécutable QGIS Desktop")
    args = parser.parse_args()
    output = args.sortie.resolve()
    output.mkdir(parents=True, exist_ok=False)
    profiles = output / "profiles"
    profile = profiles / "profiles/default"
    modules = profile / "python/plugins"
    with ZipFile(args.zip) as package:
        package.extractall(modules)
    (profile / "QGIS").mkdir()
    (profile / "QGIS/QGIS3.ini").write_text(
        "[PythonPlugins]\ngemapi_qgis=true\n[locale]\noverrideFlag=true\nuserLocale=fr_FR\n"
        "[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n")
    env = os.environ.copy()
    if os.name != "nt":
        env.pop("PYTHONPATH", None)
    prepare = ("from qgis.core import QgsApplication; from pathlib import Path; import sys; "
               "a=QgsApplication([],False);a.initQgis();sys.path.insert(0,sys.argv[1]); "
               "from gemapi_qgis.project_service import create_project; "
               "create_project('Recette',Path.cwd(),3950)")
    subprocess.run([sys.executable, "-c", prepare, str(modules)], cwd=output,
                   env={**env, "QT_QPA_PLATFORM": "offscreen"}, check=True)
    env["GEMAPI_NATIVE_RECETTE"] = str(output)
    subprocess.run([args.qgis, "--nologo", "--noversioncheck", "--profiles-path", str(profiles),
                    "--project", str(output / "Recette/Recette.qgz"), "--code", str(Path(__file__).resolve())],
                   cwd=output, env=env, check=True, timeout=900)
    if (output / "echec.txt").exists():
        raise RuntimeError((output / "echec.txt").read_text())
    assert (output / "resultat.txt").read_text() == "OK\n"


if __name__ == "__main__" and "GEMAPI_NATIVE_RECETTE" not in os.environ:
    launch()
    raise SystemExit(0)


from osgeo import osr
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QMetaObject, QPoint, Qt, QTimer, QObject, QEvent
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QDialogButtonBox, QWidget, QMessageBox
from qgis.core import QgsApplication, QgsCoordinateReferenceSystem, QgsProject, QgsRectangle, QgsSettings, Qgis
from qgis.gui import QgsAttributeForm, QgsRelationEditorWidget
from qgis.utils import iface

output = Path(os.environ["GEMAPI_NATIVE_RECETTE"])
project = QgsProject.instance()
canvas = iface.mapCanvas()
state = {}
authorization_requests=[]


def finish(error=None):
    import json
    mode=QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)
    (output/'securite-python.json').write_text(json.dumps({'politique':'Demander','demandes':len(authorization_requests),'preautorisation':False}),encoding='utf-8')
    if authorization_requests or mode!=Qgis.PythonEmbeddedMode.Ask:
        error=(error or '')+'\nDemande Python détectée ou politique modifiée.'
    if error:
        (output / "echec.txt").write_text(error)
    else:
        (output / "resultat.txt").write_text("OK\n")
    for layer in project.mapLayers().values():
        if hasattr(layer, "isEditable") and layer.isEditable():
            layer.rollBack()
    # The harness owns its forms; QGIS owns project/map-tool teardown.
    # Clearing the project while its capture tool and forms still reference
    # layers bypasses the normal Desktop shutdown order.
    canvas.stopRendering()
    iface.actionPan().trigger()
    state.clear()
    project.setDirty(False)
    tasks = QgsApplication.taskManager()
    (output / "taches-fermeture.txt").write_text(
        "\n".join(task.description() for task in tasks.activeTasks()), encoding="utf-8")
    tasks.cancelAll()
    state["shutdown_attempts"] = 0
    wait_for_shutdown()


def wait_for_shutdown():
    if QgsApplication.taskManager().countActiveTasks():
        state["shutdown_attempts"] += 1
        if state["shutdown_attempts"] < 120:
            QTimer.singleShot(500, wait_for_shutdown)
            return
        (output / "echec.txt").write_text("Tâches QGIS encore actives après annulation (60 s).")
        return
    # Return from the Python callback before QGIS handles its close event.
    QMetaObject.invokeMethod(iface.mainWindow(), "close", Qt.QueuedConnection)


def attempt(callback):
    try:
        callback()
    except Exception:
        finish(traceback.format_exc())


def verify():
    from gemapi_qgis.spatialite import connect
    layer = state["layer"]
    assert layer.commitChanges(), layer.commitErrors()
    db = connect(Path(project.fileName()).with_suffix(".sqlite"), "Contrôle", readonly=True)
    try:
        row = db.execute("SELECT ST_SRID(geometry),ST_X(geometry),ST_Y(geometry),modifie_par "
                         "FROM ouvrages_particuliers WHERE designation='Témoin Desktop'").fetchone()
        assert row and row[0] == 3950 and row[3], row
        x, y = state["expected"]
        assert abs(row[1] - x) < .02 and abs(row[2] - y) < .02, (row, x, y)
        assert not db.execute("SELECT 1 FROM _ecriture").fetchone()
        (output / "coordonnees.txt").write_text(f"EPSG:3950 {row[1:3]}\nRéférence PROJ {x,y}\n")
    finally:
        db.close()
    state["witness_saved"] = True
    visit, = project.mapLayersByName("Observations")
    photo, = project.mapLayersByName("Photos des observations")
    from gemapi_qgis import demo_storage
    archive = Path(demo_storage.__file__).with_name("resources") / demo_storage.REFERENCE_NAME
    key = "photos/photo_4x3.jpg"
    with tarfile.open(fileobj=BytesIO(demo_storage.verified_tar(archive.read_bytes()))) as demo:
        (Path(project.fileName()).parent / key).write_bytes(demo.extractfile(key).read())
    state.update(visit=visit, photo=photo, photo_key=key)
    assert layer.startEditing()
    add_child(layer, visit)


def add_child(parent, child):
    parent_form = iface.getFeatureForm(parent, next(parent.getFeatures()))
    state["parent_form"] = parent_form
    parent_form.show()
    QApplication.processEvents()
    editors = [sip.cast(w, QgsRelationEditorWidget) for w in parent_form.findChildren(QWidget)
               if w.inherits("QgsRelationEditorWidget")]
    editor, = [w for w in editors if w.relation().referencingLayer() == child]
    state["attempts"] = 0
    state["target"] = child
    QTimer.singleShot(300, lambda: attempt(accept_form))
    editor.addFeature()


def after_child():
    parent = state.pop("parent_form")
    parent.reject()
    parent.deleteLater()
    if state["target"] == state["visit"]:
        add_child(state["visit"], state["photo"])
        return
    from gemapi_qgis.spatialite import connect
    layer = state["layer"]
    assert layer.commitChanges(), layer.commitErrors()
    db = connect(Path(project.fileName()).with_suffix(".sqlite"), "Contrôle", readonly=True)
    try:
        row = db.execute("SELECT p.storage_key FROM photos p JOIN observations o ON o.id=p.observation_id "
                         "JOIN ouvrages_particuliers a ON a.id=o.ouvrage_particulier_id "
                         "WHERE a.designation='Témoin Desktop' AND o.designation='Visite Desktop'").fetchone()
        assert row == (state["photo_key"],), row
    finally:
        db.close()
    finish()


def accept_form():
    dialog = next((w for w in QApplication.topLevelWidgets()
                   if w.isVisible() and w is not state.get("parent_form")
                   and state.get("target", state["layer"]).name() in w.windowTitle()), None)
    if dialog is None:
        if state["attempts"] >= 40:
            iface.mainWindow().grab().save(str(output / "ecran-echec.png"))
            titles = [w.windowTitle() for w in QApplication.topLevelWidgets() if w.isVisible()]
            raise RuntimeError(f"Formulaire absent. Fenêtres visibles {titles}, outil {canvas.mapTool().toolName()}")
        state["attempts"] += 1
        QTimer.singleShot(250, lambda: attempt(accept_form))
        return
    widgets = [dialog, *dialog.findChildren(QWidget)]
    form = next((sip.cast(w, QgsAttributeForm) for w in widgets if w.inherits("QgsAttributeForm")), None)
    assert form is not None, [(w.metaObject().className(), w.objectName()) for w in widgets][:50]
    if state.get("target") is None:
        form.changeAttribute("designation", "Témoin Desktop")
        # QGIS names the registered editor widget after its primary field.
        from gemapi_qgis.patrimony_forms import ParentSelector
        selector = form.findChild(ParentSelector)
        assert selector is not None, 'Sélecteur patrimonial absent du formulaire natif'
        selector.family.setCurrentIndex(selector.family.findData('autonomous'))
        name = "ouvrage"
    elif state["target"] == state["visit"]:
        form.changeAttribute("designation", "Visite Desktop")
        name = "visite"
    else:
        form.changeAttribute("storage_key", state["photo_key"])
        name = "photo"
    dialog.grab().save(str(output / f"formulaire-{name}.png"))
    buttons = next((w for w in dialog.findChildren(QDialogButtonBox)
                    if w.isVisible() and w.button(QDialogButtonBox.Ok)), None)
    assert buttons, "Bouton du formulaire"
    ok = buttons.button(QDialogButtonBox.Ok)
    if not ok.isEnabled():
        from qgis.PyQt.QtWidgets import QLabel
        details = [(w.text(), w.toolTip()) for w in dialog.findChildren(QLabel) if w.toolTip()]
        raise RuntimeError(f"Saisie refusée par le formulaire {details}")
    ok.click()
    QTimer.singleShot(500, lambda: attempt(after_child if state.get("witness_saved") else verify))


def click():
    pos = QPoint(canvas.width() // 2, canvas.height() // 2)
    point = canvas.getCoordinateTransform().toMapCoordinates(pos.x(), pos.y())
    src, dst = osr.SpatialReference(), osr.SpatialReference()
    src.ImportFromEPSG(4326)
    dst.ImportFromEPSG(3950)
    for crs in (src, dst):
        crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    state["expected"] = osr.CoordinateTransformation(src, dst).TransformPoint(point.x(), point.y())[:2]
    QTimer.singleShot(400, lambda: attempt(accept_form))
    QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, pos)


def start():
    from qgis.utils import plugins
    import gemapi_qgis
    assert "profiles" in Path(gemapi_qgis.__file__).parts and "gemapi_qgis" in plugins
    assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
    layer, = project.mapLayersByName("Ouvrages particuliers (points)")
    state.update(layer=layer, attempts=0)
    project.layerTreeRoot().findLayer(layer.id()).setItemVisibilityCheckedParentRecursive(True)
    iface.setActiveLayer(layer)
    crs = QgsCoordinateReferenceSystem("EPSG:4326")
    project.setCrs(crs)
    canvas.setDestinationCrs(crs)
    canvas.setExtent(QgsRectangle(2.69, 49.99, 2.71, 50.01))
    canvas.refresh()
    iface.actionToggleEditing().trigger()
    assert layer.isEditable()
    assert iface.actionAddFeature().isEnabled()
    iface.actionAddFeature().trigger()
    QTimer.singleShot(800, lambda: attempt(click))


class AuthorizationMonitor(QObject):
    def eventFilter(self,watched,event):
        if event.type()==QEvent.Show and isinstance(watched,QMessageBox) and 'python' in (watched.windowTitle()+' '+watched.text()).lower():
            authorization_requests.append(watched.text())
            QTimer.singleShot(0,watched.reject)
        return False
authorization_monitor=AuthorizationMonitor()
QApplication.instance().installEventFilter(authorization_monitor)
QTimer.singleShot(1000, lambda: attempt(start))
