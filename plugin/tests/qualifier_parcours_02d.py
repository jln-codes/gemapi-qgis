"""Recette Desktop comparative du panneau et de la sélection patrimoniale."""
import json
import os
from pathlib import Path
import sys
import traceback

if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([
        sys.executable, str(Path(__file__).with_name('qualifier_formulaires_02.py')),
        *sys.argv[1:], '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qualifier_formulaires_02 import (QTimer, errors, grab, iface, monitor, out, project, report,
                                     settle, utils, step, layer_for)
from contextlib import closing
from unittest.mock import patch
from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QDialogButtonBox, QMessageBox, QPushButton, QToolButton
from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsPointXY,
                       Qgis, QgsSettings)
from qgis.gui import QgsMapToolPan
from gemapi_qgis.spatialite import connect


def canvas_point(db, family, column):
    uid, x, y = db.execute(
        f'SELECT id,ST_X(ST_PointOnSurface({column})),ST_Y(ST_PointOnSurface({column})) '
        f'FROM {family} ORDER BY id LIMIT 1').fetchone()
    canvas = iface.mapCanvas()
    transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:2154'),
                                       canvas.mapSettings().destinationCrs(), project)
    canvas.setCenter(transform.transform(QgsPointXY(x, y)))
    canvas.zoomScale(10000)
    settle()
    return uid, canvas.viewport().rect().center()


def prestations(plugin, db):
    step('prestations')
    uid, pixel = canvas_point(db, 'digues', 'geom')
    canvas = iface.mapCanvas()
    pan = QgsMapToolPan(canvas)
    canvas.setMapTool(pan)
    plugin.show_creation()
    form = plugin.creation
    before = form._snapshot()
    form.mapSelectButton.click()
    QTest.mouseClick(canvas.viewport(), Qt.LeftButton, pos=pixel)
    settle()
    assert form.isVisible() and form.nearbyOnly.isChecked()
    candidates = sorted((family, list(ids)) for family, ids, *_ in (
        form.objectList.item(i).data(Qt.UserRole) for i in range(form.objectList.count())))
    assert ('digues', [uid]) in candidates and len(candidates) > 1
    assert form._snapshot() == before
    QTest.keyClick(canvas, Qt.Key_Escape)
    assert canvas.mapTool() is pan and form._map_tool is None
    report['candidats_prestations'] = candidates
    form.reject()
    settle()


def fits(dialog, button=None):
    settle()
    assert dialog.isVisible()
    available = dialog.screen().availableGeometry()
    assert dialog.height() <= available.height(), (dialog.height(), available.height())
    if button is not None:
        assert button.isVisibleTo(dialog)
        assert dialog.rect().contains(button.mapTo(dialog, button.rect().bottomRight()))
    return dialog.height()


def surveillance(plugin, db, full):
    step('surveillance')
    from gemapi_qgis.surveillance import PhotoDialog
    from gemapi_qgis.surveillance_data import PARENTS
    canvas = iface.mapCanvas()
    pan = QgsMapToolPan(canvas)
    canvas.setMapTool(pan)
    uid, pixel = canvas_point(db, 'digues', 'geom')
    form = plugin.start_surveillance('desordres')
    save_button = form.buttons.button(QDialogButtonBox.Save)
    heights = {'signalement': fits(form, save_button)}
    form.tabs.setCurrentIndex(1)
    heights['geometrie'] = fits(form, save_button)
    form.initial.setChecked(True)
    form.tabs.setCurrentIndex(form.photos_index)
    heights['photographies'] = fits(form, save_button)
    form.initial.setChecked(False)
    form.tabs.setCurrentIndex(0)
    if full:
        form.attributes.fields['designation'].setText('Brouillon de signalement 02D')
        before = form.state()
        form.pick_parent.click()
        QTest.keyClick(canvas, Qt.Key_Escape)
        assert form.state() == before and canvas.mapTool() is pan and form.isVisible()
        form.pick_parent.click()
        replacement = QgsMapToolPan(canvas)
        canvas.setMapTool(replacement)
        assert form.state() == before and canvas.mapTool() is replacement and form.isVisible()
        form.pick_parent.click()
        QTest.mouseClick(canvas.viewport(), Qt.LeftButton, pos=pixel)
        settle()
        choice = form.map_choice
        assert choice and canvas.mapTool() is replacement
        assert not choice.choose.isEnabled()
        rows = [choice.list.item(i).data(Qt.UserRole) for i in range(choice.list.count())]
        assert len(rows) > 1 and ('digues', uid) in rows
        assert {family for family, _ in rows} <= set(PARENTS)
        assert form.state() == before
        heights['candidats'] = fits(choice, choice.choose)
        grab(choice, 'candidats-signalement')
        choice.reject()
        assert form.state() == before and form.map_choice is None
        form.pick_parent.click()
        QTest.mouseClick(canvas.viewport(), Qt.LeftButton, pos=pixel)
        choice = form.map_choice
        choice.list.setCurrentRow(rows.index(('digues', uid)))
        choice.choose.click()
        assert form.parent_selector.value() == ('digues', uid)
        assert form.geometry is None
        assert form.attributes.fields['designation'].text() == 'Brouillon de signalement 02D'
        # Fermer la fiche pendant le clic temporaire rend la main au canevas.
        form.pick_parent.click()
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        form.reject()
    settle()
    if full:
        assert canvas.mapTool() is replacement
    uid, pixel = canvas_point(db, 'desordres', 'geometry')
    obs = plugin.start_surveillance('observations')
    heights['observation'] = fits(obs, obs.buttons.button(QDialogButtonBox.Save))
    if full:
        # Page historique actualisée à la confirmation d'un parent désordre.
        count = db.execute('SELECT count(*) FROM observations WHERE desordre_id=?', (uid,)).fetchone()[0]
        obs.pick_parent.click()
        QTest.mouseClick(canvas.viewport(), Qt.LeftButton, pos=pixel)
        choice = obs.map_choice
        rows = [choice.list.item(i).data(Qt.UserRole) for i in range(choice.list.count())]
        assert ('desordres', uid) in rows
        choice.list.setCurrentRow(rows.index(('desordres', uid)))
        choice.choose.click()
        assert obs.parent_selector.value() == ('desordres', uid)
        obs.attributes.fields['designation'].setText('Observation de recette cartographique')
        obs.save()
        settle()
        assert obs.committed, obs.message.text()
        assert db.execute('SELECT count(*) FROM observations WHERE desordre_id=?', (uid,)).fetchone()[0] == count + 1
        obs.tabs.setCurrentIndex(obs.history_index)
        assert 'Observation de recette cartographique' in obs.history_browser.toPlainText()
    obs.reject()
    settle()
    home = plugin.show_surveillance()
    heights['gestion'] = fits(home)
    assert [home.family.itemText(i) for i in range(home.family.count())] == ['Désordres', 'Observations']
    assert not {'Signaler un désordre', 'Consigner une observation', 'Depuis la sélection sur la carte…'} & {
        button.text() for button in home.findChildren(QPushButton)}
    if full:
        grab(home, 'gestion-surveillance')
    key, = db.execute('SELECT id FROM photos LIMIT 1').fetchone()
    photo = PhotoDialog(iface, home.anchor, key)
    photo.show()
    heights['correction_photo'] = fits(photo, photo.buttons.button(QDialogButtonBox.Save))
    photo.reject()
    home.reject()
    settle()
    report['dialogues_px'] = heights


def transfer(plugin, db):
    step('transfert')
    from gemapi_qgis.form_relations import request_equal
    uid, = db.execute('SELECT id FROM parties_physiques LIMIT 1').fetchone()
    layer = layer_for('parties_physiques')
    feature = next(layer.getFeatures(request_equal('id', uid)))
    window = iface.getFeatureForm(layer, feature)
    window.show()
    settle()
    form = plugin._forms_presentation.forms[sip.unwrapinstance(window.attributeForm())]
    assert not [button for button in form.findChildren(QToolButton) if 'Actualiser' in button.accessibleName()]
    form._gemapi_details.transfer.click()
    dialog = plugin.reparent_dialog
    assert dialog is not None
    fits(dialog, dialog.confirm)
    fits(dialog, dialog.family)
    fits(dialog, dialog.target)
    assert not any(b.text() == 'Localiser sur la carte' for b in dialog.findChildren(QPushButton))
    grab(dialog, 'transfert-initial')
    before = dialog.current
    for family in range(1, dialog.family.count()):
        dialog.family.setCurrentIndex(family)
        for target in range(1, dialog.target.count()):
            dialog.target.setCurrentIndex(target)
            if dialog.confirm.isEnabled():
                proposed = dialog.proposed()
                break
        else:
            continue
        break
    else:
        raise AssertionError('Aucune autre cible')
    dialog.confirm.click()
    settle()
    from gemapi_qgis.patrimoine import parent
    assert before != proposed and parent(db, ('parties_physiques', uid)) == proposed
    from gemapi_qgis.feature_details import designation
    assert designation(db, proposed) in form._gemapi_details.browser.toPlainText()
    window.reject()
    settle()
    assert layer.startEditing()
    feature = next(layer.getFeatures(request_equal('id', uid)))
    draft = iface.getFeatureForm(layer, feature)
    draft.show()
    settle()
    form = plugin._forms_presentation.forms[sip.unwrapinstance(draft.attributeForm())]
    original = feature['designation']
    form.changeAttribute('designation', 'Brouillon natif 02D')
    plugin._refresh_saved_forms(db.path)
    settle()
    assert form.save()
    assert layer.getFeature(feature.id())['designation'] == 'Brouillon natif 02D'
    assert layer.rollBack()
    assert db.execute('SELECT designation FROM parties_physiques WHERE id=?', (uid,)).fetchone() == (original,)
    draft.reject()
    report['transfert_relance_contexte'] = True
    report['brouillon_natif_conserve'] = True



def run():
    try:
        assert project.read(str(out / 'Montagny de recette' / 'prestations_demo.qgz'))
        plugin = utils.plugins['gemapi_qgis']
        plugin.show_dialog()
        settle()
        panel = plugin.home
        assert panel.prestationsGroup.isVisible() and panel.surveillanceGroup.isVisible()
        grab(panel, 'panneau')
        report['panneau_px'] = [panel.width(), panel.height()]
        report['connexions_par_pool'] = QgsApplication.instance().maxConcurrentConnectionsPerPool()
        assert report['connexions_par_pool'] == 4
        expect = os.environ.get('GEMAPI_02D_SCREEN')
        report['ecran_disponible_px'] = panel.screen().availableGeometry().height()
        if expect:
            assert report['ecran_disponible_px'] == int(expect), report['ecran_disponible_px']
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded', Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        version = utils.pluginMetadata('gemapi_qgis', 'version')
        dbpath = out / 'Montagny de recette' / 'montagny.sqlite'
        with closing(connect(dbpath, 'Contrôle indépendant', readonly=True)) as db:
            if expect in (None, '740'):
                prestations(plugin, db)
            if version in ('0.9.16', '0.9.17'):
                surveillance(plugin, db, expect in (None, '740'))
                if expect in (None, '740'):
                    transfer(plugin, db)
            assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert not errors and not report['demandes_python'], (errors, report['demandes_python'])
        (out / 'resultat.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    except Exception:
        (out / 'echec.txt').write_text(traceback.format_exc(), encoding='utf-8')
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
