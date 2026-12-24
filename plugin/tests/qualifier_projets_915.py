"""Création et réouverture des dix projets vierges dans QGIS Desktop."""
import json
import os
from pathlib import Path
import traceback
from unittest.mock import Mock, patch
from urllib.parse import quote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QApplication, QDialog, QFileDialog
from qgis.core import Qgis, QgsApplication, QgsProject
from qgis.utils import iface

out = Path(os.environ["GEMAPI_FORM02"])
project = QgsProject.instance()
bad_layers = []


def reject_unexpected_dialog():
    widget = QApplication.activeModalWidget()
    if isinstance(widget, QDialog):
        bad_layers.append(widget.windowTitle())
        widget.reject()


def check_layers(srid, path, ids=None):
    assert Path(project.fileName()) == path
    assert project.crs().authid() == f"EPSG:{srid}"
    layers = project.mapLayers()
    from gemapi_qgis.project_template import IGN_BACKGROUND_IDS
    from gemapi_qgis.spatialite import EDITION
    expected = 74 if EDITION == "gemapi" else 71
    assert len(layers) == expected + 1 + len(IGN_BACKGROUND_IDS)
    assert IGN_BACKGROUND_IDS <= layers.keys()
    assert not bad_layers, bad_layers
    invalid = [(layer.name(), layer.error().summary()) for layer in layers.values()
               if not layer.isValid()]
    assert not invalid, (srid, invalid)
    local = [layer for layer in layers.values() if layer.providerType() in ("spatialite", "virtual")]
    assert len(local) == expected
    for layer in local:
        if layer.isSpatial():
            assert layer.crs().authid() == f"EPSG:{srid}", layer.name()
    assert ids is None or ids == set(layers)
    return set(layers)


def check_open_refusal(path, open_in_qgis):
    names = {"Digues", "prestations-lignes", "prestations-polygones",
             "prestations-points", "Contour administratif", "Tronçons"}
    bad_project = path.with_name("Six sources manquantes.qgz")
    with ZipFile(path) as old, ZipFile(bad_project, "w") as new:
        for entry in old.infolist():
            content = old.read(entry)
            if entry.filename.endswith(".qgs"):
                root = ET.fromstring(content)
                changed = set()
                for layer in root.findall("projectlayers/maplayer"):
                    name = layer.findtext("layername")
                    if name in names:
                        source = layer.find("datasource")
                        filename = path.with_suffix(".sqlite").name
                        if layer.findtext("provider") == "virtual":
                            filename = quote(filename)
                        assert filename in source.text, name
                        source.text = source.text.replace(filename, "fichier-inexistant.sqlite")
                        changed.add(name)
                assert changed == names
                content = ET.tostring(root, encoding="utf-8")
            new.writestr(entry, content)
    interface = Mock()
    try:
        open_in_qgis(interface, bad_project)
    except ValueError as error:
        assert set(str(error).partition(" : ")[2].split(", ")) == names, error
    else:
        raise AssertionError("Une source SpatiaLite manquante a été acceptée.")
    interface.newProject.assert_not_called()
    interface.addProject.assert_not_called()
    assert Path(project.fileName()) == path


def exercise():
    from gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
    from gemapi_qgis.project_open import NewProjectDialog, choose_project, open_in_qgis

    result = []
    assert len(QUALIFIED_BUSINESS_CRS) == 10
    selection = os.environ.get("GEMAPI_RECETTE_SCR")
    srids = QUALIFIED_BUSINESS_CRS if not selection else tuple(map(int, selection.split()))
    assert srids and len(set(srids)) == len(srids) and set(srids).issubset(QUALIFIED_BUSINESS_CRS)
    for srid in srids:
        dialog = NewProjectDialog(iface.mainWindow())
        dialog.project_name.setText(f"Projet vierge {srid}")
        dialog.folder.setText(str(out))
        dialog.crs.setCurrentIndex(dialog.crs.findData(srid))
        assert dialog.createButton.isEnabled()
        path = dialog.build()
        dialog.deleteLater()
        assert open_in_qgis(iface, path)
        ids = check_layers(srid, path)
        digue = next(layer for layer in project.mapLayers().values()
                     if layer.name() == "Digues")
        config = digue.editFormConfig()
        sheet = next(tab for tab in config.tabs() if tab.name() == "Fiche")
        # Le groupe contient les dates et la longueur calculée de la digue.
        tracking = next(group for group in sheet.children() if group.name() == "Caractéristiques")
        assert [f.name() for f in tracking.children()] == ["date_debut", "date_fin", "longueur_m_numerique"]
        assert [digue.attributeAlias(digue.fields().indexOf(f.name())) for f in tracking.children()] == [
            "Début du suivi *", "Fin du suivi", "Longueur géométrique (m)"]
        assert config.readOnly(digue.fields().indexOf("longueur_m_numerique"))
        start = digue.fields().indexOf("date_debut")
        assert digue.defaultValueDefinition(start).expression() == "format_date(now(), 'yyyy-MM-dd')"
        assert not digue.defaultValueDefinition(start).applyOnUpdate()
        assert not digue.editorWidgetSetup(start).config()["allow_null"]
        assert all(field.name() != "identifiant_externe"
                   for group in sheet.children() for field in group.children())
        assert digue.fields().indexOf("identifiant_externe") == -1
        project.setDirty(False)
        assert iface.newProject(True)
        assert not project.mapLayers()
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path.with_suffix(".sqlite")), "")):
            assert choose_project(iface.mainWindow()) == path
        assert open_in_qgis(iface, path)
        check_layers(srid, path, ids)
        if srid == 3950:
            check_open_refusal(path, open_in_qgis)
        result.append({"epsg": srid, "couches": len(ids), "ouverture": True, "réouverture": True})
        print(result[-1], flush=True)
        project.setDirty(False)
        assert iface.newProject(True)
    return result


def run():
    try:
        iface.mapCanvas().freeze(True)
        results = exercise()
        (out / "resultat.json").write_text(json.dumps(
            {"qgis": Qgis.QGIS_VERSION, "projets": results}, ensure_ascii=False, indent=2))
    except Exception:
        (out / "echec.txt").write_text(traceback.format_exc())
        traceback.print_exc()
    finally:
        project.setDirty(False)
        QgsApplication.exit(0 if (out / "resultat.json").exists() else 1)


timer = QTimer()
timer.timeout.connect(reject_unexpected_dialog)
timer.start(100)
QTimer.singleShot(500, run)
