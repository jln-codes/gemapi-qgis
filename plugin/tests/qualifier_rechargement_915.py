"""Parcours automatisé dans QGIS Desktop via son installateur ZIP."""
import gc
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback
from unittest.mock import patch
import weakref

from qgis import utils
from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer
from qgis.PyQt.QtWidgets import QApplication, QDialog, QFileDialog
from qgis.core import Qgis, QgsApplication, QgsProject

key = "gemapi_qgis"
iface = utils.iface
out = Path(os.environ["GEMAPI_FORM02"])
candidate = Path(os.environ["GEMAPI_UPDATE_ZIP"])
scenario = os.environ["GEMAPI_UPDATE_SCENARIO"]
project = QgsProject.instance()
messages = []
unexpected = []
version_before = os.environ.get("GEMAPI_UPDATE_BEFORE", "0.9.32")
version_after = os.environ.get("GEMAPI_UPDATE_AFTER", "0.9.33")
report = {"versions": [version_before, version_after], "qgis": Qgis.QGIS_VERSION, "pid": os.getpid(), "scenario": scenario,
          "sha256_avant": os.environ["GEMAPI_FORM02_ZIP"],
          "sha256_apres": sha256(candidate.read_bytes()).hexdigest(), "etapes": []}


def log(message, tag, level):
    if level in (Qgis.Warning, Qgis.Critical):
        messages.append({"canal": tag, "niveau": int(level), "message": message})


def reject_unexpected():
    dialog = QApplication.activeModalWidget()
    if isinstance(dialog, QDialog):
        unexpected.append(dialog.windowTitle())
        dialog.reject()


def settle():
    QApplication.processEvents()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    QApplication.processEvents()


def inspect(label, path):
    layers = project.mapLayers()
    invalid = {layer.name(): layer.error().summary() for layer in layers.values() if not layer.isValid()}
    local = [layer for layer in layers.values() if layer.providerType() == "spatialite"]
    wrong_crs = [layer.name() for layer in local
                 if layer.isSpatial() and layer.crs().authid() != "EPSG:3950"]
    report["etapes"].append(dict(etape=label, fichier=project.fileName(), couches=len(layers),
                                spatialite=len(local), invalides=invalid, mauvais_scr=wrong_crs))
    assert Path(project.fileName()) == path, (path, project.fileName())
    assert project.crs().authid() == "EPSG:3950"
    from gemapi_qgis.spatialite import EDITION
    expected_local = 64 if EDITION == "gemapi" else 61
    assert len(layers) == expected_local + 1 and len(local) == expected_local and not invalid and not wrong_crs, report["etapes"][-1]
    return set(layers)


def create(name):
    from gemapi_qgis.project_open import NewProjectDialog
    def fill(dialog):
        dialog.project_name.setText(name)
        dialog.folder.setText(str(out))
        dialog.crs.setCurrentIndex(dialog.crs.findData(3950))
        assert dialog.createButton.isEnabled()
        return QDialog.Accepted
    with patch.object(NewProjectDialog, "exec", fill):
        plugin = utils.plugins[key]
        plugin.show_dialog()
        plugin.home.newBaseButton.click()
    return out / name / (name + ".qgz")


def reopen(path, label, expected):
    project.setDirty(False)
    assert iface.newProject(True)
    assert not project.mapLayers()
    with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path.with_suffix(".sqlite")), "")):
        plugin = utils.plugins[key]
        plugin.show_dialog()
        plugin.home.openBaseButton.click()
    assert inspect(label, path) == expected


def run():
    try:
        from pyplugin_installer import instance
        print("Début du parcours", scenario, flush=True)
        iface.mapCanvas().freeze(True)
        assert utils.pluginMetadata(key, "version") == version_before
        assert utils.isPluginLoaded(key)
        if scenario == "projet-ouvert":
            prior = create("Projet avant mise à jour")
            original_ids = inspect("création avant mise à jour", prior)
            reopen(prior, "réouverture avant mise à jour", original_ids)
        else:
            assert not project.mapLayers()

        old_plugin = weakref.ref(utils.plugins[key])
        old_modules = {name: weakref.ref(module) for name, module in sys.modules.copy().items()
                       if name == key or name.startswith(key + ".")}
        before_terrain = os.environ.get("GEMAPI_UPDATE_TERRAIN_BEFORE")
        if before_terrain:
            assert utils.isPluginLoaded("gemapi_qfield")
            assert utils.pluginMetadata("gemapi_qfield", "version") == before_terrain
        print("Installation du ZIP dans le même processus", os.getpid(), flush=True)
        assert instance().installFromZipFile(str(candidate))
        print("Installation terminée", flush=True)
        if terrain := os.environ.get("GEMAPI_UPDATE_TERRAIN"):
            assert instance().installFromZipFile(terrain)
            assert utils.isPluginLoaded("gemapi_qfield")
            report["version_qfield"] = utils.pluginMetadata("gemapi_qfield", "version")
        settle()
        gc.collect()
        report["ancienne_instance_vivante"] = old_plugin() is not None
        if previous := old_plugin():
            report["ancienne_instance_en_dechargement"] = previous._unloading
            report["ancien_panneau_libere"] = previous.home is None
            report["ancien_minuteur_libere"] = previous.browser_timer is None
            report["anciens_referents_python"] = sorted({
                type(ref).__name__ for ref in gc.get_referrers(previous)
            })
        report["anciens_modules_encore_charges"] = [
            name for name, ref in old_modules.items() if ref() is not None and sys.modules.get(name) is ref()]
        assert utils.isPluginLoaded(key)
        assert utils.plugins[key] is not old_plugin()
        assert utils.pluginMetadata(key, "version") == version_after
        from gemapi_qgis.project_open import NewProjectDialog
        assert hasattr(NewProjectDialog, "validate_destination")
        if scenario == "projet-ouvert":
            assert inspect("projet conservé pendant la mise à jour", prior) == original_ids
        print("Création après mise à jour", flush=True)
        path = create("Projet après mise à jour")
        ids = inspect("création après mise à jour", path)
        reopen(path, "réouverture après mise à jour", ids)
        project.setDirty(False)
        assert iface.newProject(True)
        settle()
        assert not project.mapLayers()
        assert not unexpected, unexpected
        assert not [m for m in messages if "Traceback" in m["message"]], messages
        report["reussi"] = True
    except Exception:
        (out / "echec.txt").write_text(traceback.format_exc())
        traceback.print_exc()
    finally:
        report.update(messages=messages, dialogues_inattendus=unexpected)
        target = "resultat.json" if report.get("reussi") else "progression.json"
        (out / target).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        project.setDirty(False)
        timer.stop()
        QgsApplication.messageLog().messageReceived[str, str, Qgis.MessageLevel].disconnect(log)
        if report.get("reussi"):
            iface.actionExit().trigger()
        else:
            QCoreApplication.exit(1)


QgsApplication.messageLog().messageReceived[str, str, Qgis.MessageLevel].connect(log)
timer = QTimer(iface.mainWindow())
timer.timeout.connect(reject_unexpected)
timer.start(100)
QTimer.singleShot(1000, run)
