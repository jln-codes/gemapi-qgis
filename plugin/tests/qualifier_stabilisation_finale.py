"""Tester les redémarrages et les projets avec les ZIP du candidat installé."""

from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import monotonic
import traceback
from unittest.mock import patch

if "GEMAPI_FORM02" not in os.environ:
    launcher = Path(__file__).with_name("qualifier_formulaires_02.py")
    raise SystemExit(subprocess.call([sys.executable, str(launcher), *sys.argv[1:],
                                     "--script", str(Path(__file__).resolve())]))
os.environ["GEMAPI_FORM03"] = "1"
sys.path.insert(0, str(Path(os.environ["GEMAPI_TEST_SCRIPT"]).parent))

from qualifier_formulaires_02 import iface, out, project, report, settle, step, utils, errors, monitor
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QToolBar
from qgis.core import Qgis, QgsApplication, QgsSettings
from gemapi_qgis.spatialite import connect


def restart(remaining):
    desktop, terrain = "gemapi_qgis", "gemapi_qfield"
    assert utils.isPluginLoaded(desktop) and utils.isPluginLoaded(terrain)
    first, second = (terrain, desktop) if remaining == desktop else (desktop, terrain)
    assert utils.unloadPlugin(first)
    settle()
    assert utils.isPluginLoaded(second)
    toolbar, = iface.mainWindow().findChildren(QToolBar, "gemapi_qgis_toolbar")
    assert len(toolbar.actions()) == 1
    assert utils.loadPlugin(first) and utils.startPlugin(first)
    settle()
    toolbar, = iface.mainWindow().findChildren(QToolBar, "gemapi_qgis_toolbar")
    assert len(toolbar.actions()) == 2


def run():
    try:
        assert QgsApplication.instance().maxConcurrentConnectionsPerPool() == 4
        assert QgsSettings().enumValue("qgis/enablePythonEmbedded", Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        assert utils.pluginMetadata("gemapi_qgis", "version") == "0.9.25"
        assert utils.pluginMetadata("gemapi_qfield", "version") == "0.4.1"

        if os.environ.get("GEMAPI_TEST_REPLACEMENT") == "1":
            step("Remplacement de GEMAPI Terrain sans duplication des commandes")
            assert utils.isPluginLoaded("gemapi_terrain")
            assert not utils.plugins["gemapi_qfield"].actions
            toolbar, = iface.mainWindow().findChildren(QToolBar, "gemapi_qgis_toolbar")
            assert len(toolbar.actions()) == 2
            assert utils.unloadPlugin("gemapi_terrain")
            QgsSettings().setValue("PythonPlugins/gemapi_terrain", False)
            shutil.rmtree(out / "profiles/profiles/default/python/plugins/gemapi_terrain")
            assert utils.unloadPlugin("gemapi_qfield")
            assert utils.loadPlugin("gemapi_qfield") and utils.startPlugin("gemapi_qfield")
            settle()
            assert len(utils.plugins["gemapi_qfield"].actions) == 2
            assert len(toolbar.actions()) == 2

        step("Activation, désactivation et rechargement dans les deux ordres")
        restart("gemapi_qgis")
        restart("gemapi_qfield")
        desktop = utils.plugins["gemapi_qgis"]
        desktop.show_dialog()
        settle()
        from gemapi_qgis.project_service import create_project
        from gemapi_qgis.session_data import local_author, set_local_author
        from gemapi_qgis.spatialite import create_technician
        from gemapi_qgis.photo_paths import resolve_photo

        step("Création et ouverture d’une base vierge")
        personal = out / "Projets fictifs"
        personal.mkdir()
        with patch("gemapi_qgis.project_open.NewProjectDialog.exec", return_value=True), \
                patch("gemapi_qgis.project_open.NewProjectDialog.build",
                      side_effect=lambda: create_project("Parcelle fictive", personal)):
            desktop._start_project("new")
        settle()
        qgz = Path(project.fileName())
        assert qgz.is_file() and qgz.stem == "Parcelle fictive"
        base, = qgz.parent.glob("*.sqlite")
        with closing(connect(base)) as db:
            actor = create_technician(db, "Qualification", "Agent fictif")
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
        set_local_author(base, actor)
        assert local_author(base) == actor

        step("Ouverture d’un projet déplacé et résolution photo")
        moved = out / "Démonstration déplacée"
        shutil.move(out / "Montagny de recette", moved)
        existing = moved / "prestations_demo.qgz"
        project.setDirty(False)
        with patch("gemapi_qgis.project_open.choose_project", return_value=existing):
            desktop._start_project("open")
        settle()
        assert Path(project.fileName()) == existing
        with closing(connect(moved / "montagny.sqlite", readonly=True)) as db:
            reference, = db.execute("SELECT storage_key FROM photos WHERE storage_key "
                                    "NOT LIKE '%absente-test-pdf-%' LIMIT 1").fetchone()
        photo = resolve_photo(reference)
        assert photo.is_file() and photo.is_relative_to(moved)
        assert local_author(moved / "montagny.sqlite") is None
        assert local_author(base) == actor

        step("Démonstration temporaire puis fermeture normale")
        project.setDirty(False)
        demo = desktop.demo.prepare()
        assert iface.addProject(str(demo))
        desktop.demo.finish(demo)
        settle()
        assert demo.parent != moved and demo.exists()
        assert len(list((demo.parent / "photos").glob("*.jpg"))) == 90
        project.setDirty(False)
        assert iface.newProject(False)
        deadline = monotonic() + 45
        while demo.parent.exists() and monotonic() < deadline:
            QTest.qWait(100)
        assert not demo.parent.exists(), "Le nettoyage asynchrone de la démonstration n’a pas abouti."
        assert not errors and not report["demandes_python"], errors
        report.update(rechargements=2, pool=4, nouveau_projet=True,
                      projet_deplace=True, demo_nettoyee=True)
        (out / "resultat.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    except Exception:
        (out / "echec.txt").write_text(traceback.format_exc() + repr(errors))
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
