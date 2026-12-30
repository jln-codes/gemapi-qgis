"""Parcours photographiques communs dans QGIS Desktop à partir du ZIP installé."""
import json
import os
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch
import traceback

if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([
        sys.executable, str(Path(__file__).with_name('qualifier_formulaires_02.py')),
        *sys.argv[1:], '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from contextlib import closing
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QDate, QTimer
from qgis.core import Qgis, QgsApplication, QgsSettings
from qualifier_formulaires_02 import (errors, grab, iface, layer_for, monitor, out, project, report,
                                     select, settle, step, tabs_of, utils)
from gemapi_qgis.photo_records import load_photos
from gemapi_qgis.spatialite import connect


def prestation(plugin, db, root, images):
    step('prestation')
    plugin.show_creation()
    form = plugin.creation
    uid, label = db.execute('SELECT id,designation FROM ah_stockage ORDER BY id LIMIT 1').fetchone()
    form._add_selection('ah_stockage', (uid,), label)
    for combo in (form.typeCombo, form.statutCombo, form.technicienCombo, form.prestataireCombo):
        combo.setCurrentIndex(1)
    for widget in (form.debutDate, form.finDate):
        widget.setDate(QDate.currentDate())
    form.intituleEdit.setText('Qualification photographique')
    form.photos.add_files((images[0], images[0], images[1]))
    form.photos.editor.fields['commentaire'].setPlainText('Commentaire de la troisième prise')
    form._update_save_state()
    settle()
    scrollbar = form.formScroll.verticalScrollBar()
    scrollbar.setValue(scrollbar.maximum())
    settle()
    grab(form, 'prestation-photographies')
    form.saveButton.click()
    assert form._save_completed, form.statusLabel.text()
    uid = form.saved_prestation_id
    stored = load_photos(db, 'prestations', uid)
    assert len(stored) == 3 and any(row['commentaire'] == 'Commentaire de la troisième prise' for row in stored)
    files = [root / photo['storage_key'] for photo in stored]
    assert len(set(files)) == 3 and all(path.stat().st_nlink == 1 for path in files)
    assert len({path.read_bytes() for path in files}) == 2
    form = plugin.open_prestation(uid)
    assert form is not None
    form.photos.list.setCurrentRow(1)
    form.photos.editor.fields['designation'].setText('Désignation photographique actualisée')
    form.photos.editor.fields['date_photo'].enabled.setChecked(True)
    form.photos.editor.fields['date_photo'].calendar.setDate(QDate(2099, 1, 1))
    form.photos.list.setCurrentRow(2)
    form.photos.remove.click()
    form.saveButton.click()
    assert form._save_completed, form.statusLabel.text()
    moved = load_photos(db, 'prestations', uid)
    assert [row['id'] for row in moved] == [stored[1]['id'], stored[0]['id']]
    assert moved[0]['designation'] == 'Désignation photographique actualisée'
    if db.actor:
        assert db.execute('SELECT cree_par,modifie_par FROM photos WHERE id=?', (moved[0]['id'],)).fetchone() == (db.actor, db.actor)
    assert (root / stored[2]['storage_key']).is_file()
    return uid, moved


def galleries(plugin, db, uid, stored):
    step('galeries')
    from gemapi_qgis.form_catalog import PRESTATION_VIEWS
    from gemapi_qgis.form_relations import request_equal
    passed = []
    for family in PRESTATION_VIEWS:
        layer = layer_for(family)
        assert layer.readOnly()
        feature = next(layer.getFeatures(request_equal('id', uid)), None)
        photos = stored
        if feature is None:
            # Contrôler aussi les variantes ponctuelle et linéaire de Montagny.
            with_photos = {key for key, in db.execute(
                "SELECT prestation_id FROM photos WHERE prestation_id IS NOT NULL AND storage_key NOT LIKE '%absente-test-pdf-%'")}
            feature = next(row for row in layer.getFeatures() if row['id'] in with_photos)
            photos = load_photos(db, 'prestations', feature['id'])
        window = iface.getFeatureForm(layer, feature)
        window.show()
        settle()
        form = plugin._forms_presentation.forms[sip.unwrapinstance(window.attributeForm())]
        gallery = form._gemapi_details.page
        assert not gallery.rows
        assert select(tabs_of(form), 'Photographies')
        settle()
        assert [row[0] for row in gallery.rows] == [photo['id'] for photo in photos]
        gallery.view_image(next(row for row in gallery.rows if row[4] and 'absente-test-pdf-' not in row[4]))
        settle()
        assert gallery.dialogs
        for viewer in tuple(gallery.dialogs):
            viewer.reject()
        if not passed:
            grab(window, 'galerie-prestation')
        window.reject()
        settle()
        passed.append(family)
    assert len(passed) == 4, passed
    return passed


def observation(plugin, db, images):
    step('observation')
    editor = plugin.start_surveillance('observations')
    parent = db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0]
    editor.parent_selector.set_parent(('digues', parent))
    editor.photos.add_files((images[0], images[0]))
    editor.tabs.setCurrentIndex(editor.photos_index)
    grab(editor, 'observation-photographies')
    editor.save()
    assert editor.committed, editor.message.text()
    files = [out / 'Montagny de recette' / photo['storage_key']
             for photo in load_photos(db, 'observations', editor.uid)]
    assert len(set(files)) == 2 and files[0].read_bytes() == files[1].read_bytes()
    assert not files[0].samefile(files[1])
    uid = editor.uid
    editor.reject()
    settle()
    from gemapi_qgis.form_relations import request_equal
    layer = layer_for('observations')
    feature = next(layer.getFeatures(request_equal('id', uid)))
    window = iface.getFeatureForm(layer, feature)
    window.show()
    settle()
    form = plugin._forms_presentation.forms[sip.unwrapinstance(window.attributeForm())]
    assert select(tabs_of(form), 'Photographies')
    settle()
    gallery = form._gemapi_details.page
    assert [row[4] for row in gallery.rows] == [path.relative_to(out / 'Montagny de recette').as_posix()
                                                  for path in files]
    gallery.view_image(gallery.rows[0])
    settle()
    assert gallery.dialogs
    for viewer in tuple(gallery.dialogs):
        viewer.reject()
    window.reject()
    settle()


def relocated_demo(root, reference):
    from gemapi_qgis.photo_paths import resolve_photo
    from gemapi_qgis.project_context import current
    original = (root / reference).read_bytes()
    project.setDirty(False)
    project.clear()
    settle()
    moved = out / 'Projet déplacé'
    root.rename(moved)
    assert project.read(str(moved / 'prestations_demo.qgz'))
    settle()
    assert current(project).path == moved / 'montagny.sqlite'
    photo = resolve_photo(reference)
    assert photo == moved / reference and photo.read_bytes() == original
    report['projet_deplace'] = True


def gallery_volume(dbpath, db, uid, version, reference):
    from gemapi_qgis.photo_gallery import Gallery
    from gemapi_qgis.spatialite import transaction
    with closing(connect(dbpath, db.actor or 'Volume fictif 907')) as writer, transaction(writer):
        writer.executemany('INSERT INTO photos(prestation_id,storage_key) VALUES (?,?)',
                           ((uid, reference if version == '0.9.17' else None) for number in range(3, 2501)))
    gallery = Gallery(iface.mainWindow(), 'prestations')
    gallery.resize(720, 550)
    measurements = []
    for offset in (0, 1200, 2496):
        gallery.offset = offset
        start = perf_counter()
        gallery.load(db, uid)
        measurements.append(round((perf_counter() - start) * 1000, 1))
        assert gallery.total == 2500 and len(gallery.rows) == min(12, 2500 - offset)
    gallery.deleteLater()
    report['pagination_volume'] = {'references': 2500, 'offsets': [0, 1200, 2496],
                                   'chargement_et_rendu_ms': measurements}


def identities(plugin, root):
    from qgis.PyQt.QtWidgets import QInputDialog
    from qgis.core import QgsVectorLayerUtils
    from gemapi_qgis.session_data import local_author
    from gemapi_qgis.form_relations import request_equal

    original = root / 'montagny.sqlite'
    blank = out / 'Projet vierge'
    blank.mkdir()
    new_path = blank / 'vierge.sqlite'
    from gemapi_qgis.database_builder import build_database
    from gemapi_qgis.project_template import generate
    build_database(new_path)
    new_project = blank / 'vierge.qgz'
    generate(new_project, new_path)
    assert project.read(str(new_project))
    settle()
    assert local_author(new_path) is None
    with patch.object(QInputDialog, 'getText', side_effect=[('Dupont', True), ('Alice', True)]):
        plugin.set_author()
    selection = local_author(new_path)
    with closing(connect(new_path, readonly=True)) as reader:
        assert reader.execute('SELECT id,nom,prenom,cree_par,modifie_par FROM techniciens').fetchone() == (
            selection, 'Dupont', 'Alice', None, None)
    assert project.read(str(root / 'prestations_demo.qgz'))
    settle()
    assert local_author(original) is None
    with closing(connect(original, readonly=True)) as reader:
        rows = reader.execute(
            "SELECT id, prenom || ' ' || nom FROM techniciens ORDER BY nom, prenom, id"
        ).fetchall()
    first, first_name = rows[0]
    second, second_name = rows[1]
    with patch.object(QInputDialog, 'getItem', return_value=(first_name, True)):
        plugin.set_author()
    assert local_author(original) == first and local_author(new_path) == selection
    assert first_name in plugin.author_action.text()
    layer = layer_for('milieux_naturels')
    base = next(layer.getFeatures())
    assert layer.startEditing()
    with patch.object(QInputDialog, 'getItem') as ask:
        plugin.set_author()
        assert not ask.called and local_author(original) == first
    draft = QgsVectorLayerUtils.createFeature(layer, base.geometry(),
        {layer.fields().indexFromName('designation'): 'Site de qualification de l’identité'})
    uid = draft['id']
    assert layer.addFeature(draft), layer.commitErrors()
    assert layer.commitChanges(), layer.commitErrors()
    settle()
    with closing(connect(original, readonly=True)) as reader:
        created = reader.execute('SELECT cree_le,cree_par,modifie_par FROM milieux_naturels WHERE id=?', (uid,)).fetchone()
        assert created[1:] == (first, first), created
    with patch.object(QInputDialog, 'getItem', return_value=(second_name, True)):
        plugin.set_author()
    assert local_author(original) == second
    feature = next(layer.getFeatures(request_equal('id', uid)))
    assert layer.startEditing()
    idx = layer.fields().indexFromName('designation')
    assert layer.changeAttributeValue(feature.id(), idx, 'Site de qualification modifié')
    assert layer.commitChanges(), layer.commitErrors()
    settle()
    with closing(connect(original, readonly=True)) as reader:
        observed = reader.execute('SELECT cree_le,cree_par,modifie_par FROM milieux_naturels WHERE id=?', (uid,)).fetchone()
        assert observed == (created[0], first, second), observed
    feature = next(layer.getFeatures(request_equal('id', uid)))
    window = iface.getFeatureForm(layer, feature)
    window.show()
    settle()
    assert select(tabs_of(window.attributeForm()), 'Traçabilité')
    settle()
    from qgis.PyQt.QtWidgets import QComboBox
    names = {widget.currentText() for widget in window.findChildren(QComboBox)}
    assert {first_name, second_name} <= names, names
    grab(window, 'traçabilite-noms')
    window.reject()
    settle()
    report.update(technicien_initial=True, memoire_par_base=True, creation_native=True,
                  modification_native=True, auteur_gele_pendant_edition=True, affiche_noms=True)
    return second


def run():
    try:
        root = out / 'Montagny de recette'
        assert project.read(str(root / 'prestations_demo.qgz'))
        plugin = utils.plugins['gemapi_qgis']
        version = utils.pluginMetadata('gemapi_qgis', 'version')
        assert version == os.environ['GEMAPI_TEST_DESKTOP']
        actor = identities(plugin, root)
        assert QgsApplication.instance().maxConcurrentConnectionsPerPool() == 4
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded', Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        assert all(project.relationManager().relation(key).isValid()
                   for key in ('photos__prestation_id', 'photos__observation_id'))
        assert not layer_for('photos').isSpatial() and layer_for('photos').readOnly()
        images = [str(file) for file in sorted((root / 'photos').glob('*.jpg'))]
        with closing(connect(root / 'montagny.sqlite', actor, readonly=True)) as db:
            uid, stored = prestation(plugin, db, root, images)
            report['galeries'] = galleries(plugin, db, uid, stored)
            observation(plugin, db, images)
            gallery_volume(root / 'montagny.sqlite', db, uid, version, stored[0]['storage_key'])
            assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        relocated_demo(root, stored[0]['storage_key'])
        report.update(prestation=True, observation=True, revision_metadata=True, chronologie=True, suppression_logique=True)
        assert not errors and not report['demandes_python'], (errors, report['demandes_python'])
        (out / 'resultat.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    except Exception:
        (out / 'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors), encoding='utf-8')
        os._exit(1)
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
