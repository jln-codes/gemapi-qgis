"""Entrée --code du lanceur qualifier_formulaires_02.py pour QGIS Desktop 3.44."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import traceback

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qgis.core import QgsApplication
from qgis.PyQt.QtCore import QMetaObject, Qt
from qgis.PyQt.QtWidgets import QApplication, QMessageBox
from qualifier_formulaires_02 import (Qgis, QTimer, errors, grab, iface, layer_for, monitor,
                                      out, project, report, settle, sip, step, utils)


def run():
    try:
        from gemapi_qgis import plugin
        from gemapi_qgis.form_relations import request_equal
        from gemapi_qgis.session_data import set_local_author
        from gemapi_qgis.spatialite import connect
        assert 34400 <= Qgis.QGIS_VERSION_INT < 34500
        assert Path(plugin.__file__).resolve().is_relative_to((out/'profiles').resolve())
        step('Projet')
        folder = out/'Montagny de recette'
        assert project.read(str(folder/'prestations_demo.qgz'))
        settle()
        tool = utils.plugins['gemapi_qgis']

        def native(dialog):
            dialog.show()
            settle()
            form = dialog.attributeForm()
            return tool._forms_presentation.forms.get(sip.unwrapinstance(form), form)

        with closing(connect(folder/'montagny.sqlite', readonly=True)) as db:
            report['moteurs'] = db.execute('SELECT sqlite_version(),spatialite_version(),geos_version()').fetchone()
            actor, = db.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
            set_local_author(db.path, actor)
            uid, key = db.execute("""SELECT prestation_id,objet_id FROM v_prestations_objets
                                     WHERE famille='equipements_mesure' LIMIT 1""").fetchone()
            step('Fiche mixte')
            tool.open_prestation(uid)
            settle()
            form = tool.creation
            assert ('equipements_mesure', key) in form.sources.selected
            form.open_source('equipements_mesure', key)
            dialog, = form._dialogs
            source = native(dialog)
            details = source._gemapi_details
            details.tabs.setCurrentWidget(details.associated)
            settle()
            assert uid in details.associated.toHtml()
            grab(dialog, 'prestations-du-composant')
            dialog.reject()
            step('Correction')
            query = 'SELECT geom,capture_le,nombre_points,longueur_m,surface_m2 FROM prestations WHERE id=?'
            before = db.execute(query, (uid,)).fetchone()
            form.descriptionEdit.setPlainText('Correction fictive Desktop 913')
            form.saveButton.click()
            settle()
            assert form._save_completed, form.statusLabel.text()
            assert db.execute(query, (uid,)).fetchone() == before
            step('Création depuis la fiche équipement')
            layer = layer_for('equipements_mesure')
            feature = next(layer.getFeatures(request_equal('id', key)))
            dialog = iface.getFeatureForm(layer, feature)
            relations = native(dialog)._gemapi_relations
            relations.tabs.setCurrentWidget(relations)
            relations.family.setCurrentIndex(relations.family.findData('prestations'))
            relations.create.click()
            settle()
            form = tool.creation
            assert form._associations() == [('equipements_mesure', key)]
            dialog.reject()
            for combo in (form.typeCombo, form.prestataireCombo, form.statutCombo, form.technicienCombo):
                if not combo.currentData():
                    combo.setCurrentIndex(1)
            form.intituleEdit.setText("Recette fictive Desktop 913")
            form.saveButton.click()
            settle()
            assert form._save_completed, form.statusLabel.text()
            assert db.execute("SELECT equipement_mesure_id FROM prestations WHERE id=?",
                              (form.saved_prestation_id,)).fetchone() == (key,)
            assert not db.execute("SELECT * FROM _ecriture").fetchall()
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert not errors, errors
        assert not report['demandes_python']
        report['ecritures'] = 2
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False), encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + str(errors), encoding='utf-8')
    finally:
        iface.mapCanvas().stopRendering()
        iface.actionPan().trigger()
        QgsApplication.taskManager().cancelAll()
        QTimer.singleShot(500, finish)


def finish():
    if QgsApplication.taskManager().countActiveTasks():
        QTimer.singleShot(500, finish)
        return
    project.setDirty(False)
    timer.setProperty("fin_recette", True)
    step("Fermeture de Desktop")
    QMetaObject.invokeMethod(iface.mainWindow(), "close", Qt.QueuedConnection)


def check_dialogs():
    monitor()
    widget = QApplication.activeModalWidget()
    if widget and not widget.property("gemapi_logged"):
        widget.setProperty("gemapi_logged", True)
        step(widget.windowTitle())
        # Le profil et le projet appartiennent au lanceur. Ne répondre qu'à
        # la confirmation finale du projet de recette, jamais en cours de saisie.
        if (timer.property("fin_recette") and isinstance(widget, QMessageBox)
                and widget.windowTitle() == "Fermer le projet"
                and Path(project.fileName()).resolve().is_relative_to(out.resolve())):
            if "couches temporaires" in widget.text():
                widget.button(QMessageBox.Yes).click()


timer = QTimer(iface.mainWindow())
timer.timeout.connect(check_dialogs)
timer.start(100)
QTimer.singleShot(1000, run)
