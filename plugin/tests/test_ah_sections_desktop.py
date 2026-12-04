"""Recette QGIS Desktop sur le ZIP installé et une copie de Montagny."""

import os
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
DESKTOP_TIMEOUT = int(os.environ.get("GEMAPI_DESKTOP_TIMEOUT", "100"))


def run_desktop(iface, output):
    from qgis.core import QgsApplication, QgsGeometry, QgsProject, QgsVectorLayerUtils
    from qgis.gui import QgsRelationReferenceWidget
    from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from gemapi_app import classFactory
    from gemapi_app.spatialite import connect

    faulthandler.enable()
    faulthandler.dump_traceback_later(max(30, DESKTOP_TIMEOUT // 3), repeat=True)
    plugin = None
    project = QgsProject.instance()

    def close_window(window):
        window.close()
        window.deleteLater()
        QCoreApplication.sendPostedEvents(window, QEvent.DeferredDelete)

    try:
        assert len(project.mapLayers()) == 34 and len(project.relationManager().relations()) == 71
        iface.mapCanvas().setRenderFlag(False)
        plugin = classFactory(iface)
        plugin.initGui()
        assert Path(sys.modules["gemapi_app"].__file__).is_relative_to(output.parent / "plugins")
        systems = project.mapLayersByName("Systèmes d’endiguement")[0]
        works = project.mapLayersByName("ah_ouvrage")[0]
        ah = project.mapLayersByName("ah")[0]
        for name in ("ah_sections_carte", "ah_ouvrage", "prestations-points", "prestations_fiches"):
            layer = project.mapLayersByName(name)[0]
            print("Formulaire natif", name, flush=True)
            dialog = iface.getFeatureForm(layer, next(layer.getFeatures()))
            assert dialog is not None and dialog.attributeForm() is not None
            close_window(dialog)

        print("Ouverture de la table attributaire", flush=True)
        iface.setActiveLayer(systems)
        table = iface.showAttributeTable(systems)
        assert table is not None
        print("Bascule en édition", flush=True)
        iface.actionToggleEditing().trigger()
        assert systems.isEditable() and works.isEditable()
        original = next(systems.getFeatures())
        print("Formulaire éditable", flush=True)
        dialog = iface.getFeatureForm(systems, original)
        form = dialog.attributeForm()
        form.changeAttribute("commentaire", "Modifié par le formulaire natif")
        assert form.save()
        close_window(dialog)
        native = iface.getFeatureForm(works, next(works.getFeatures()))
        relation_widgets = native.findChildren(QgsRelationReferenceWidget)
        assert relation_widgets, "Widgets de rattachement AH"
        close_window(native)
        parent = next(ah.getFeatures())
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
        output.write_text("PASS\n", encoding="utf-8")
    except Exception:
        output.write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        if plugin is not None:
            plugin.unload()
        faulthandler.cancel_dump_traceback_later()
        project.setDirty(False)
        QTimer.singleShot(0, iface.actionExit().trigger)


def main():
    sys.path.insert(0, str(ROOT / "plugin/tools"))
    from build_plugin import validate_archive, validate_plugin, write_archive

    with TemporaryDirectory(prefix="qgis-desktop-", dir=ROOT / "audits") as folder:
        root = Path(folder)
        demo = root / "Montagny déplacé"
        shutil.copytree(ROOT / "demo", demo, ignore=shutil.ignore_patterns("sql", "gpkg", "data"))
        archive = write_archive(validate_plugin(), root / "gemapi-app.zip")
        validate_archive(archive)
        with ZipFile(archive) as plugin:
            plugin.extractall(root / "plugins")
        result = root / "résultat.txt"
        entry = root / "qualification.py"
        entry.write_text(
            "import sys\n"
            f"sys.path[:0] = [{str(root / 'plugins')!r}, {str(Path(__file__).parent)!r}]\n"
            "from pathlib import Path\n"
            "from qgis.PyQt.QtCore import QTimer\n"
            "from qgis.utils import iface\n"
            "from test_ah_sections_desktop import run_desktop\n"
            f"QTimer.singleShot(0, lambda: run_desktop(iface, Path({str(result)!r})))\n", encoding="utf-8")
        process = subprocess.run(
            ["qgis", "--nologo", "--noversioncheck", "--noplugins", "--profiles-path", str(root / "profiles"),
             "--project", str(demo / "prestations_demo.qgz"), "--code", str(entry)],
            cwd=root, timeout=DESKTOP_TIMEOUT)
        details = result.read_text(encoding="utf-8") if result.is_file() else "Résultat Desktop absent"
        if process.returncode or details != "PASS\n":
            raise RuntimeError(f"QGIS Desktop ({process.returncode})\n{details}")
        print("QGIS Desktop : ZIP, formulaire, table, widgets et enregistrement natif vérifiés.")


if __name__ == "__main__":
    main()
