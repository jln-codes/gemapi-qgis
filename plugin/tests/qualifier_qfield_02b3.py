"""Parcours réels des copies Montagny et des fiches photo dans QGIS Desktop."""
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sys
import traceback
from unittest.mock import patch

if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([
        sys.executable, str(Path(__file__).with_name('qualifier_formulaires_02.py')),
        *sys.argv[1:], '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qgis.PyQt.QtCore import QDate, QTimer, QUrl
from qgis.PyQt import sip
from qgis.PyQt.QtWidgets import QApplication, QDialog, QFileDialog, QInputDialog, QMessageBox, QTabWidget
from qgis.core import Qgis, QgsApplication, QgsSettings
from qualifier_formulaires_02 import errors, grab, iface, layer_for, monitor, out, project, report, select, settle, step, utils
from gemapi_qgis.form_relations import request_equal
from gemapi_qgis.photo_gallery import SinglePhoto
from gemapi_qgis.session_data import local_author, set_local_author
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qfield.package import locate_receipt, open_return, prepare_mission
from gemapi_qfield.permanent import MARKER, copy_demo, existing_demo
from gemapi_qfield.transfer import preview


def select_choice(label):
    for box in QApplication.topLevelWidgets():
        if isinstance(box, QMessageBox) and box.isVisible():
            if box.windowTitle() == 'Copie permanente de Montagny':
                if label.startswith('Utiliser'):
                    assert box.defaultButton().text() == label
                    grab(box, 'choix-montagny')
                next(button for button in box.buttons() if button.text() == label).click()
            elif 'couches temporaires' in box.text().casefold():
                box.button(QMessageBox.Yes).click()


def open_temporary(desktop):
    original = desktop.demo.prepare()
    assert iface.addProject(str(original))
    desktop.demo.finish(original)
    if project.isDirty():
        assert project.write()
    return original


def copies(desktop, terrain):
    step('création, réutilisation et remplacement')
    original = open_temporary(desktop)
    source = original.parent / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        author, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom LIMIT 1').fetchone()
        uid, = db.execute('SELECT id FROM sites_terrestres ORDER BY id LIMIT 1').fetchone()
    set_local_author(source, author)
    with closing(connect(source, author)) as db, transaction(db):
        db.execute("UPDATE sites_terrestres SET designation='Site fictif modifié avant copie' WHERE id=?", (uid,))
    destination = out / 'Montagny permanent'
    project_path, saved = copy_demo(source, original, destination)
    assert not saved and existing_demo(destination).project == project_path
    database = destination / 'montagny.sqlite'
    with closing(connect(database, readonly=True)) as db:
        assert db.execute('SELECT designation FROM sites_terrestres WHERE id=?', (uid,)).fetchone() == (
            'Site fictif modifié avant copie',)
    assert len(list((destination / 'photos').glob('*.jpg'))) == 90
    (destination / MARKER).unlink()
    mission = prepare_mission(database, destination, author, 'Mission à préserver')
    before = mission.read_bytes()
    receipt_before = (mission.parent / 'reception.json').read_bytes()
    with closing(connect(database, author)) as db, transaction(db):
        db.execute("UPDATE sites_terrestres SET designation='Site de la copie précédente' WHERE id=?", (uid,))
    set_local_author(database, author)
    for rejected, expect in ((original.parent / 'nouveau', 'temporaires'), (out / 'profiles', 'existe déjà')):
        try:
            existing_demo(rejected)
        except ValueError as exc:
            assert expect in str(exc)
        else:
            raise AssertionError('Destination non sûre acceptée.')
    link = out / 'Lien vers Montagny'
    link.symlink_to(destination, target_is_directory=True)
    try:
        existing_demo(link)
    except ValueError as exc:
        assert 'lien symbolique' in str(exc)
    else:
        raise AssertionError('Lien accepté.')
    link.unlink()
    timer = QTimer()
    current = ['Utiliser le projet existant']
    timer.timeout.connect(lambda: select_choice(current[0]))
    timer.start(140)
    try:
        with patch.object(QFileDialog, 'getExistingDirectory', return_value=str(out)), \
                patch.object(QInputDialog, 'getText', return_value=(destination.name, True)), \
                patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
            assert terrain.make_permanent(source)
        assert not original.parent.exists(), 'La démonstration temporaire doit être nettoyée.'
        assert Path(project.fileName()) == project_path and local_author(database) == author
        assert mission.read_bytes() == before
        with closing(connect(database, readonly=True)) as db:
            assert db.execute('SELECT designation FROM sites_terrestres WHERE id=?', (uid,)).fetchone() == (
                'Site de la copie précédente',)
        original = open_temporary(desktop)
        source = original.parent / 'montagny.sqlite'
        set_local_author(source, author)
        current[0] = 'Remplacer par une nouvelle démonstration'
        # Le dialogue de confirmation doit mentionner les retours déjà en circulation.
        def confirm(parent, title, description, *args):
            if title.startswith('Confirmer'):
                assert 'bordereaux' in description
                return QMessageBox.Cancel if current[1] else QMessageBox.Yes
            return QMessageBox.Yes
        current.append(True)
        with patch.object(QFileDialog, 'getExistingDirectory', return_value=str(out)), \
                patch.object(QInputDialog, 'getText', return_value=(destination.name, True)), \
                patch.object(QMessageBox, 'question', side_effect=confirm), \
                patch.object(QMessageBox, 'information') as saved:
            assert not terrain.make_permanent(source)
            assert Path(project.fileName()) == original and mission.read_bytes() == before
            current[1] = False
            assert terrain.make_permanent(source)
        backups = list(out.glob(destination.name + '-sauvegarde-*'))
        assert len(backups) == 1
        previous = backups[0] / destination.name
        assert str(previous) in saved.call_args.args[-1]
        assert local_author(previous / database.name) == author
        assert existing_demo(previous).project.is_file()
        preserved = previous / mission.relative_to(destination)
        assert preserved.read_bytes() == before
        with open_return(preserved) as returned:
            receipt = locate_receipt(previous, returned)
            assert receipt.read_bytes() == receipt_before
            assert not preview(previous / database.name, previous, returned, receipt).errors
        with closing(connect(database, readonly=True)) as db:
            assert db.execute('SELECT designation FROM sites_terrestres WHERE id=?', (uid,)).fetchone()[0] != (
                'Site de la copie précédente')
        assert not (destination/'terrain').exists()
    finally:
        timer.stop()
    report.update(copie=True, réutilisation=True, annulation=True, sauvegarde_avec_mission=True)
    return database


def forms(desktop, database):
    step('dates métier et fiches individuelles')
    today = QDate.currentDate()
    desktop.show_creation()
    editor = desktop.creation
    assert (editor.debutDate.date(), editor.finDate.date()) == (today, today)
    assert editor.technicienCombo.currentData() == local_author(database)
    old = today.addDays(-5)
    editor.debutDate.setDate(old)
    editor.photos.add_files([str(next((database.parent / 'photos').glob('*.jpg')))])
    assert editor.photos.editor.fields['date_photo'].value()
    assert editor.debutDate.date() == old
    desktop._dispose_creation()
    for family, field in (('desordres', 'date_debut'), ('observations', 'date_observation')):
        editor = desktop.start_surveillance(family)
        assert editor.attributes.fields[field].value() == today.toString('yyyy-MM-dd')
        if family == 'desordres':
            assert editor.attributes.fields['date_fin'].value() is None
        editor.reject()
        settle()
    with closing(connect(database, readonly=True)) as db:
        ids = {field: db.execute(f'SELECT id,{field}_id FROM photos WHERE {field}_id IS NOT NULL AND '
                                 "storage_key NOT LIKE '%absente-test-pdf-%' ORDER BY id LIMIT 1").fetchone()
               for field in ('prestation', 'observation')}
        missing = db.execute("SELECT id,prestation_id FROM photos WHERE storage_key LIKE '%absente-test-pdf-%' LIMIT 1").fetchone()
    for field, (uid, parent) in (*ids.items(), ('manquante', missing)):
        layer = layer_for('observations' if field == 'observation' else 'qgis_prestations_fiches')
        feature = next(layer.getFeatures(request_equal('id', parent)))
        parent_window = iface.getFeatureForm(layer, feature)
        parent_window.show()
        settle()
        parent_form = desktop._forms_presentation.forms[sip.unwrapinstance(parent_window.attributeForm())]
        assert select(parent_form.findChild(QTabWidget), 'Photographies')
        gallery = parent_form._gemapi_details.page
        assert 'Ouvrir la fiche photographique' in gallery.browser.toHtml()
        gallery.navigate(QUrl('photos/' + uid))
        settle()
        window, = gallery.dialogs
        form = desktop._forms_presentation.forms[sip.unwrapinstance(window.attributeForm())]
        page = form._gemapi_details.page
        assert isinstance(page, SinglePhoto)
        assert not page.record, 'Décodage anticipé à l’ouverture.'
        tabs = form.findChild(QTabWidget)
        assert select(tabs, 'Photographie')
        assert isinstance(page, SinglePhoto) and not page.findChildren(QTabWidget)
        assert page.zoom.isEnabled() == (field != 'manquante')
        if field == 'manquante':
            assert 'indisponible' in page.preview.text()
        else:
            module = 'Prestations' if field == 'prestation' else 'Suivi du patrimoine'
            assert 'module ' + module in form._gemapi_details.banner.label.text()
            assert page.preview.pixmap().width() > 0
            grab(window, 'photo-' + field)
            page.zoom.click()
            settle()
            viewer = page.findChild(QDialog, 'gemapi_photo_viewer')
            assert viewer is not None
            viewer.reject()
        window.reject()
        parent_window.reject()
        settle()
    report.update(dates_desktop=True, bandeaux_photographiques=True, visionneuse_individuelle=True)


def run():
    try:
        assert QgsApplication.instance().maxConcurrentConnectionsPerPool() == 4
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded', Qgis.PythonEmbeddedMode.Ask) == Qgis.PythonEmbeddedMode.Ask
        assert utils.pluginMetadata('gemapi_qgis', 'version') == os.getenv('GEMAPI_TEST_DESKTOP', '0.9.20')
        assert utils.pluginMetadata('gemapi_qfield', 'version') == os.getenv('GEMAPI_TEST_TERRAIN', '0.1.3')
        desktop = utils.plugins['gemapi_qgis']
        database = copies(desktop, utils.plugins['gemapi_qfield'])
        forms(desktop, database)
        assert not errors and not report['demandes_python'], (errors, report['demandes_python'])
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    except BaseException:
        (out/'echec.txt').write_text(traceback.format_exc() + '\n' + str(errors))
        os._exit(1)
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1200, run)
