"""Parcours automatisé du dialogue PDF dans QGIS Desktop Linux."""

from contextlib import closing
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from unittest.mock import patch

if "GEMAPI_FORM02" not in os.environ:
    launcher = Path(__file__).with_name("qualifier_formulaires_02.py")
    raise SystemExit(subprocess.call([sys.executable, str(launcher), *sys.argv[1:],
                                     "--script", str(Path(__file__).resolve())]))
os.environ["GEMAPI_FORM03"] = "1"
sys.path.insert(0, str(Path(os.environ["GEMAPI_TEST_SCRIPT"]).parent))

from qualifier_formulaires_02 import (QApplication, QMessageBox, QgsDataSourceUri, QgsFeatureRequest,
    QTimer, Qt, close, errors, grab, iface, layer_for, monitor, out, project, report, settle, step, utils)
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QPushButton
from qgis.core import QgsApplication
from gemapi_qgis.report_dialog import _complete_pdf
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance_report_data import count
from qualifier_rapports_01b_data import enrich, identity, reference_media


def wait(predicate, timeout=60):
    limit = time.monotonic() + timeout
    while not predicate() and time.monotonic() < limit:
        settle()
        QTest.qWait(20)
    assert predicate(), (errors, "Délai de qualification dépassé")


def open_native(table, uid):
    layer = layer_for(table)
    feature = next(layer.getFeatures(QgsFeatureRequest().setFilterExpression(f"\"id\"='{uid}'")))
    dialog = iface.getFeatureForm(layer, feature)
    dialog.resize(1040, 715)
    dialog.show()
    form = dialog.attributeForm()
    settle()
    assert form.findChild(QPushButton, "gemapi_surveillance_report") is None
    if table in ("ouvrages_hydrauliques", "parties_physiques"):
        wait(lambda: form.findChild(QPushButton, "gemapi_transfer") is not None, 5)
    return dialog


def export(dialog, path, *, open_pdf=False, force_failure=False):
    with patch("gemapi_qgis.report_dialog.QFileDialog.getSaveFileName", return_value=(str(path), "")):
        dialog.exportButton.click()
    assert dialog._busy
    if force_failure:
        dialog._report_kind = "qualification_invalid"
    timer = QTimer()
    seen = []

    def dismiss():
        popup = QApplication.activeModalWidget()
        if isinstance(popup, QMessageBox):
            seen.append(popup.windowTitle())
            for button in popup.buttons():
                if open_pdf and button.text() == "Ouvrir le PDF":
                    button.click()
                    return
            popup.close()

    timer.timeout.connect(dismiss)
    timer.start(50)
    try:
        # L'application de recette enregistre l'action d'ouverture, puis Poppler lit le document publié.
        with patch("gemapi_qgis.report_dialog.QDesktopServices.openUrl", return_value=True) as opening:
            wait(lambda: not dialog._busy, 180)
            if open_pdf:
                assert opening.call_args.args[0].toLocalFile() == str(path)
    finally:
        timer.stop()
    assert not list(path.parent.glob("*.part-*.pdf"))
    if force_failure:
        assert not path.exists() and "Échec de génération" in seen, seen
    else:
        assert _complete_pdf(path), (dialog.statusLabel.text(), dialog._worker_error,
                                     dialog._worker_stderr, seen)
        subprocess.run(["pdfinfo", str(path)], stdout=subprocess.DEVNULL, check=True)
    return seen


def run():
    try:
        root = out / "Montagny de recette"
        path = root / "montagny.sqlite"
        fixture = enrich(path, reference_media(root))
        step("Montagny et Terrain")
        assert QgsApplication.instance().maxConcurrentConnectionsPerPool() == 4
        assert project.read(str(root / "prestations_demo.qgz"))
        plugin = utils.plugins["gemapi_qgis"]
        plugin.show_dialog()
        settle()
        assert utils.pluginMetadata("gemapi_qgis", "version") == os.getenv("GEMAPI_TEST_DESKTOP", "0.9.66")
        assert Path(utils.plugins["gemapi_qgis"].terrain.context()[0]) == path
        assert plugin.home.reportButton.isVisible()
        assert plugin.home.reportButton.parent() == plugin.home
        assert not plugin.home.findChildren(QPushButton, "surveillanceReportButton")
        grab(plugin.home, "accueil-rapports")
        step("Accès Surveillance depuis l’accueil")
        plugin.home.reportButton.click()
        dialog = plugin.report
        dialog.familyCombo.setCurrentIndex(dialog.familyCombo.findData("surveillance"))
        wait(lambda: dialog.match_count is not None)
        assert dialog.match_count == count(path, {}) and dialog.photoModeCombo.isVisible()
        assert dialog.photoModeCombo.currentData() == 2
        dialog.photoModeCombo.setCurrentIndex(dialog.photoModeCombo.findData("custom"))
        dialog.photoCountSpin.setValue(4)
        assert dialog.photoCountSpin.isVisible()
        grab(dialog, "choix-photos-desordres")
        dialog.reportKindCombo.setCurrentIndex(dialog.reportKindCombo.findData("synthetic"))
        dialog.group1Combo.setCurrentIndex(dialog.group1Combo.findData("communes"))
        dialog.group2Combo.setCurrentIndex(dialog.group2Combo.findData("states"))
        wait(lambda: dialog.match_count is not None)
        assert not dialog.photoModeCombo.isVisible() and not dialog.photoCountSpin.isVisible()
        assert dialog.includeMapsCheck.isVisible()
        dialog.includeMapsCheck.setChecked(False)
        assert not dialog.mapBackgroundCombo.isEnabled()
        dialog.includeMapsCheck.setChecked(True)
        assert dialog.mapBackgroundCombo.isEnabled()
        # Le banc d'interface contrôle les cartes et leurs groupes sans dépendre
        # du débit du service IGN ; les rendus IGN sont qualifiés séparément.
        dialog.mapBackgroundCombo.setCurrentIndex(dialog.mapBackgroundCombo.findData("sans"))
        wait(lambda: dialog.match_count is not None)
        grab(dialog, "registre-selection")
        export(dialog, out / "registre-interface.pdf", open_pdf=True)
        content = subprocess.check_output(["pdftotext", str(out / "registre-interface.pdf"), "-"], text=True)
        assert "Sans fond cartographique" in content
        dialog.reject()
        settle()

        step("Vérifier l’absence des accès redondants")
        component = "ouvrages_hydrauliques" if fixture["secondary"][0] == "ouvrage_hydraulique_id" else "parties_physiques"
        for table, uid in (("desordres", identity("multiline")), ("digues", fixture["secondary_digue"]),
                           (component, fixture["secondary"][1])):
            native = open_native(table, uid)
            grab(native, "formulaire-" + table)
            close(native)
        plugin.show_dialog()
        plugin.home.reportButton.click()
        dialog = plugin.report
        dialog.familyCombo.setCurrentIndex(dialog.familyCombo.findData("surveillance"))
        wait(lambda: dialog.match_count is not None)
        dialog.mapBackgroundCombo.setCurrentIndex(dialog.mapBackgroundCombo.findData("sans"))
        picker = dialog.pickers["disorders"]
        item = next(picker.list.item(i) for i in range(picker.list.count())
                    if picker.list.item(i).data(Qt.UserRole) == identity("polygon"))
        item.setCheckState(Qt.Checked)
        wait(lambda: dialog.match_count == 1)
        assert dialog.exportButton.isEnabled(), dialog.statusLabel.text()
        step("Génération détaillée depuis l’accès commun")
        export(dialog, out / "fiche-desordre-interface.pdf")
        step("Annulation d’une génération")
        target = out / "annule.pdf"
        target.write_bytes(b"destination preexistante")
        with patch("gemapi_qgis.report_dialog.QFileDialog.getSaveFileName", return_value=(str(target), "")), \
                patch("gemapi_qgis.report_dialog.QMessageBox.question", return_value=QMessageBox.Yes):
            dialog.exportButton.click()
        assert dialog._busy, dialog.statusLabel.text()
        wait(lambda: dialog._process is not None or not dialog._busy)
        assert dialog._process is not None, dialog.statusLabel.text()
        assert any(b.text() == "Annuler la génération" for b in dialog._progress.findChildren(QPushButton))
        next(b for b in dialog._progress.findChildren(QPushButton)
             if b.text() == "Annuler la génération").click()
        assert not dialog._busy and dialog._temporary is None
        assert target.read_bytes() == b"destination preexistante"
        assert not list(out.glob("*.part-*.pdf"))
        assert "annulée" in dialog.statusLabel.text()
        export(dialog, out / "echec-interface.pdf", force_failure=True)
        assert not dialog.scopeLabel.isVisible()

        step("Basculer vers Prestations et générer un PDF")
        dialog.familyCombo.setCurrentIndex(dialog.familyCombo.findData("prestations"))
        wait(lambda: dialog.match_count is not None)
        assert dialog.match_count == 100
        assert dialog.photoModeCombo.isVisible() and dialog.photoModeCombo.currentData() == 2
        assert dialog.associationListCheck.isVisible() and not dialog.associationListCheck.isChecked()
        grab(dialog, "choix-photos-prestations")
        dialog.mapBackgroundCombo.setCurrentIndex(dialog.mapBackgroundCombo.findData("sans"))
        with closing(connect(path, readonly=True)) as db:
            kind, = db.execute("""SELECT type_prestation_id FROM prestations GROUP BY type_prestation_id
                                  ORDER BY count(*),type_prestation_id LIMIT 1""").fetchone()
        picker = dialog.pickers["types"]
        item = next(picker.list.item(i) for i in range(picker.list.count())
                    if picker.list.item(i).data(Qt.UserRole) == kind)
        item.setCheckState(Qt.Checked)
        dialog.associationListCheck.setChecked(True)
        wait(lambda: dialog.match_count is not None)
        export(dialog, out / "fiche-prestation-interface.pdf")
        dialog.reportKindCombo.setCurrentIndex(dialog.reportKindCombo.findData("synthetic"))
        assert not dialog.associationListCheck.isVisible()
        wait(lambda: dialog.match_count is not None)
        assert 0 < dialog.match_count < 100
        export(dialog, out / "prestations-interface.pdf")
        dialog.reject()
        settle()
        assert not errors, errors
        assert not report["demandes_python"], report["demandes_python"]
        report.update(pool=4, terrain=True, lecture_pdf=True, annulation=True, echec=True)
        (out / "resultat.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    except Exception:
        (out / "echec.txt").write_text(traceback.format_exc() + repr(errors))
    finally:
        project.setDirty(False)
        project.clear()
        settle()
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
