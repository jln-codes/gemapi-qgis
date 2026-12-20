"""Recette des vues de prestations et des rattachements dans QGIS Desktop."""
import os
import sys
from pathlib import Path

if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable, str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:], '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))

from contextlib import closing
import json
import traceback
from unittest.mock import patch
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtWidgets import QComboBox, QGroupBox, QInputDialog, QPushButton, QScrollArea
from qualifier_formulaires_02 import (Qgis, QgsSettings, QTimer, QLabel, close, errors, grab, iface,
                                     layer_for, monitor, out, project, report, select, settle, step, tabs_of, utils)

from gemapi_qgis.form_catalog import PRESTATION_VIEWS
from gemapi_qgis.form_layout import PRESTATION_NOTICE
from gemapi_qgis.form_relations import request_equal
from gemapi_qgis.linked_objects import SUPPORTS
from gemapi_qgis.patrimoine import parent
from gemapi_qgis.record import TARGETS
from gemapi_qgis.spatialite import connect, transaction


def feature_for(layer, key):
    return next(layer.getFeatures(request_equal('id', key)))


def open_form(layer, feature):
    dialog = iface.getFeatureForm(layer, feature)
    dialog.show()
    settle()
    dialog.resize(940, 720)
    settle()
    return dialog


def prestations(db):
    plugin = utils.plugins['gemapi_qgis']
    paths = {key for key, in db.execute('SELECT storage_key FROM photos')}
    for table in PRESTATION_VIEWS:
        step(table)
        layer = layer_for(table)
        assert layer.readOnly() and not layer.startEditing()
        items = sorted(layer.getFeatures(), key=lambda row: (
            -sum(row[key] in paths for key in ('photo_1', 'photo_2')), str(row['id'])))
        dialog = open_form(layer, items[0])
        form = dialog.attributeForm()
        tracked = plugin._forms_presentation.forms[sip.unwrapinstance(form)]
        details = tracked._gemapi_details
        tabs = tabs_of(form)
        assert [tabs.tabText(i) for i in range(tabs.count())] == [
            'Fiche', 'Photographies', 'Géométrie et mesures', 'Traçabilité']
        current=tuple(map(int,utils.pluginMetadata('gemapi_qgis','version').split('.')))
        if current >= (0,9,14):
            assert details.banner is not None and details.banner.isVisibleTo(form)
            assert 'lecture seule' in details.banner.label.text().casefold()
            assert 'module Prestations' in details.banner.label.text()
            assert not any(w.text()==PRESTATION_NOTICE and w.isVisibleTo(form) for w in form.findChildren(QLabel))
        else:
            assert len([w for w in form.findChildren(QLabel) if w.text() == PRESTATION_NOTICE and w.isVisibleTo(form)]) == 1
        assert not any(w.title() == 'Rattachement' and w.isVisibleTo(form) for w in form.findChildren(QGroupBox))
        family, uid = parent(db, ('prestations', items[0]['id']))
        if current >= (0,9,13):
            from gemapi_qgis.feature_details import designation
            assert designation(db,(family,uid)) in details.browser.toPlainText()
            assert 'href=' not in details.browser.toHtml()
        else:
            assert f'{family}/{uid}' in details.browser.toHtml()
        assert items[0]['type_prestation'] == db.execute(
            'SELECT type_prestation FROM prestations_fiches WHERE id=?', (items[0]['id'],)).fetchone()[0]
        assert not details.page.rows
        grab(dialog, table.replace('qgis_', ''))
        assert select(tabs, 'Photographies')
        assert len(details.page.rows) == 2
        assert 'gemapi-thumbnail:' in details.page.browser.toHtml()
        if table == 'qgis_prestations_fiches':
            grab(dialog, 'prestations_photographies')
            index = next(i for i, record in enumerate(details.page.rows) if record[4] in paths)
            details.page.navigate(QUrl(f'image/{index}'))
            settle()
            viewer = next(iter(details.page.dialogs))
            assert viewer.objectName() == 'gemapi_photo_viewer'
            close(viewer)
        assert select(tabs, 'Géométrie et mesures')
        assert select(tabs, 'Traçabilité')
        form.setFeature(items[1])
        settle()
        assert form.feature()['id'] == items[1]['id']
        close(dialog)
    report['prestations'] = list(PRESTATION_VIEWS)


def reparent(database, db):
    plugin = utils.plugins['gemapi_qgis']
    layer = layer_for('parties_physiques')
    candidates = [f for f in layer.getFeatures() if parent(db, ('parties_physiques', f['id']))[0] == 'digues']
    feature = candidates[0]
    uid = feature['id']
    current = parent(db, ('parties_physiques', uid))
    dialog = open_form(layer, feature)
    button = dialog.findChild(QPushButton, 'gemapi_transfer')
    assert button.isVisibleTo(dialog)
    button.click()
    settle()
    transfer = plugin.reparent_dialog
    assert transfer.current == current
    assert not any(w.text().startswith(('Redessiner', 'Supprimer', 'Ajouter une partie', 'Enregistrer'))
                   for w in transfer.findChildren(QPushButton))
    transfer.family.setCurrentIndex(transfer.family.findData('digues'))
    transfer.target.setCurrentIndex(transfer.target.findData(current[1]))
    assert not transfer.confirm.isEnabled()
    transfer.family.setCurrentIndex(transfer.family.findData('ah_sections'))
    transfer.target.setCurrentIndex(1)
    assert transfer.confirm.isEnabled()
    assert parent(db, ('parties_physiques', uid)) == current
    proposed = transfer.proposed()
    grab(transfer, 'transfert-partie-physique')
    scroll = transfer.findChild(QScrollArea).verticalScrollBar()
    scroll.setValue(scroll.maximum())
    grab(transfer, 'caracteristiques-transfert')
    close(transfer)
    assert parent(db, ('parties_physiques', uid)) == current
    button.click()
    settle()
    transfer = plugin.reparent_dialog
    transfer.family.setCurrentIndex(transfer.family.findData(proposed[0]))
    transfer.target.setCurrentIndex(transfer.target.findData(proposed[1]))
    transfer.confirm.click()
    settle()
    assert parent(db, ('parties_physiques', uid)) == proposed
    assert feature_for(layer, uid)['ah_section_id'] == proposed[1]
    close(dialog)
    assert layer.startEditing()
    dialog = open_form(layer, feature_for(layer, uid))
    form = dialog.attributeForm()
    assert not form.findChild(QComboBox, 'gemapi_parent_family').isEnabled()
    form.changeAttribute('designation', 'Modification native temporaire')
    assert form.save()
    close(dialog)
    assert layer.rollBack()
    assert parent(db, ('parties_physiques', uid)) == proposed

    report['transfert_confirme'] = True


def intervention(db):
    from qgis.PyQt.QtCore import QDate
    plugin = utils.plugins['gemapi_qgis']
    plugin.show_creation()
    form = plugin.creation
    assert form is not None
    family = 'cours_eau'
    uid, label = db.execute('SELECT id,designation FROM cours_eau ORDER BY id LIMIT 1').fetchone()
    form._add_selection(family, (uid,), label)
    form._update_position_state()
    for combo in (form.typeCombo, form.statutCombo, form.technicienCombo, form.prestataireCombo):
        combo.setCurrentIndex(1)
    for date in (form.debutDate, form.finDate):
        date.setDate(QDate.currentDate())
    form.intituleEdit.setText('Inspection de recette 905')
    for combo, key in ((form.coteCombo, 'RefCote:2'), (form.riveCombo, 'RefRive:1'),
                       (form.positionCombo, 'RefPosition:6')):
        combo.setCurrentIndex(combo.findData(key))
        assert combo.currentData() == key
    assert form.riveCombo.isVisibleTo(form)
    form._update_save_state()
    form.formScroll.ensureWidgetVisible(form.coteCombo)
    settle()
    grab(form, 'prestation-localisation')
    form.saveButton.click()
    assert form._save_completed, form.statusLabel.text()
    key = form.saved_prestation_id
    sql = 'SELECT designation,cote_id,position_id,rive_id FROM prestations WHERE id=?'
    assert db.execute(sql, (key,)).fetchone() == ('Inspection de recette 905','RefCote:2','RefPosition:6','RefRive:1')
    form = plugin.open_prestation(key)
    form.intituleEdit.setText('Inspection confirmée')
    form.saveButton.click()
    assert db.execute(sql, (key,)).fetchone()[0] == 'Inspection confirmée', form.statusLabel.text()
    close(form)
    report['creation_modification_prestation'] = True


def run():
    try:
        report['extension'] = utils.pluginMetadata('gemapi_qgis', 'version')
        assert report['extension'] in ('0.9.12','0.9.13','0.9.14','0.9.15')
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded', Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        assert project.read(str(out / 'Montagny de recette' / 'prestations_demo.qgz'))
        database = Path(project.fileName()).parent / 'montagny.sqlite'
        with closing(connect(database, 'Relecture indépendante', readonly=True)) as db:
            prestations(db)
            reparent(database, db)
            intervention(db)
        assert not errors, errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + '\n' + str(errors), encoding='utf-8')
    finally:
        from qgis.PyQt.QtWidgets import QApplication, QDialog
        for layer in project.mapLayers().values():
            if layer.isEditable():layer.rollBack()
        for dialog in QApplication.topLevelWidgets():
            if isinstance(dialog,QDialog) and dialog.isVisible():
                if hasattr(dialog,'_confirm_abandon'):
                    with patch.object(dialog,'_confirm_abandon',return_value=True):dialog.reject()
                else:dialog.reject()
        project.setDirty(False)
        QTimer.singleShot(500,iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
