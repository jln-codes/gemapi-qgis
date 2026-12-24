"""Non-régression du SIGSEGV des éditeurs natifs sur les vues de désordres."""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QComboBox, QAction, QWidget, QMessageBox, QPushButton
from qgis.core import QgsSettings, QgsVectorLayer, QgsFeature, QgsRectangle, QgsDataSourceUri
from qgis.gui import QgsAttributeForm, QgsDualView, QgsAttributeDialog
from qualifier_formulaires_02 import (QTimer, close, errors, grab, iface, monitor, out,
                                      project, report, select, settle, step, utils)
def feature_for(table, uid):
    from gemapi_qgis.form_relations import request_equal
    for layer in project.mapLayers().values():
        if QgsDataSourceUri(layer.source()).table() == table:
            feature = next(layer.getFeatures(request_equal('id', uid)), None)
            if feature is not None:
                return layer, feature
    raise AssertionError((table, uid))


def tracked(form):
    return utils.plugins['gemapi_qgis']._forms_presentation.forms[sip.unwrapinstance(form)]


def seed(root):
    from gemapi_qgis.spatialite import connect, transaction
    with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif LIMIT 1').fetchone()
        source = next(ref for ref, in db.execute('SELECT storage_key FROM photos')
                      if ref and (root / ref).is_file())
    with closing(connect(root / 'montagny.sqlite', actor)) as db, transaction(db):
        dike, x, y = db.execute('SELECT id,ST_X(ST_StartPoint(geom)),ST_Y(ST_StartPoint(geom)) FROM digues LIMIT 1').fetchone()
        secondary, = db.execute('SELECT id FROM reseaux_equipements LIMIT 1').fetchone()
        cases = []
        for dimension, fk, parent, geometry in (
            ('points', 'digue_id', dike, f'MULTIPOINT({x+100} {y+100})'),
            ('lignes', 'digue_id', dike, None),
            ('polygones', 'reseau_equipement_id', secondary,
             f'MULTIPOLYGON((({x+200} {y+200},{x+240} {y+200},{x+240} {y+240},{x+200} {y+200})))'),
        ):
            columns = f'{fk},designation,date_debut'
            parameters = [parent, f'Recette {dimension}', '2026-01-01']
            values = '?,?,?'
            if geometry:
                columns += f',geom_{dimension}'
                values += ',GeomFromText(?,2154)'
                parameters.append(geometry)
            uid, = db.execute(f'INSERT INTO desordres({columns}) VALUES({values}) RETURNING id', parameters).fetchone()
            observation, = db.execute("INSERT INTO observations(desordre_id,date_observation,commentaire) VALUES(?,'2026-01-02','Visite de recette') RETURNING id", (uid,)).fetchone()
            path = f'photos/recette-crash-{dimension}.jpg'
            shutil.copyfile(root / source, root / path)
            photo, = db.execute('INSERT INTO photos(observation_id,storage_key) VALUES(?,?) RETURNING id', (observation,path)).fetchone()
            cases.append((dimension, uid, parent, photo))
        return actor, cases


def wait():
    QTest.qWait(250)
    settle()


def inspect_form(form, parent, photo):
    from gemapi_qgis.patrimony_forms import ParentSelector
    selector = form.findChild(ParentSelector)
    assert selector is not None
    assert selector.parent_object.currentData() == parent, selector.parent_object.currentData()
    assert not selector.isEnabled()
    controller = tracked(form)._gemapi_details
    assert controller.family == 'desordres'
    assert select(controller.tabs, 'Historique')
    wait()
    assert 'Visite de recette' in controller.history_page.toPlainText()
    assert select(controller.tabs, 'Photographies')
    wait()
    assert controller.page.total == 1 and controller.page.rows[0][0] == photo
    return controller


def move_observation(root, uid, photo, parent):
    """Exercer le parcours signalé depuis la galerie native jusqu’au clic et à l’écriture."""
    from unittest.mock import patch
    from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsExpression, QgsPointXY
    from gemapi_qgis.feature_details import observation_rows
    from gemapi_qgis.photo_gallery import records
    from gemapi_qgis.spatialite import connect, transaction, installed_srid
    from gemapi_qgis.surveillance import active_editors
    from gemapi_qgis.surveillance_data import read_record

    database = root / 'montagny.sqlite'
    with closing(connect(database, readonly=True)) as reader:
        actor, = reader.execute('SELECT id FROM techniciens WHERE actif LIMIT 1').fetchone()
        original_photo = read_record(reader, 'photos', photo)
        oid = original_photo['observation_id']
        target, x, y = reader.execute('SELECT id,ST_X(ST_PointOnSurface(geometry)),ST_Y(ST_PointOnSurface(geometry)) '
                                      'FROM vegetation WHERE geometry IS NOT NULL LIMIT 1').fetchone()
        srid = installed_srid(reader)
    media = root / original_photo['storage_key']
    image = sha256(media.read_bytes()).hexdigest()
    with closing(connect(database, actor)) as db, transaction(db):
        db.execute("UPDATE observations SET urgence_id='RefUrgence:4' WHERE id=?", (oid,))
    with closing(connect(database, readonly=True)) as db:
        before = read_record(db, 'observations', oid)

    def cartographic_urgency():
        layer, feature = feature_for('qgis_desordres_effectifs_points', uid)
        manager = layer.styleManager()
        previous = manager.currentStyle()
        assert previous == 'Par urgence' or manager.setCurrentStyle('Par urgence')
        try:
            context = layer.createExpressionContext()
            context.setFeature(feature)
            expression = QgsExpression(layer.renderer().classAttribute())
            value = expression.evaluate(context)
            assert not expression.hasEvalError(), expression.evalErrorString()
            return value
        finally:
            if previous != 'Par urgence':
                manager.setCurrentStyle(previous)

    assert cartographic_urgency() == 'RefUrgence:4'

    def open_from_gallery():
        native = iface.getFeatureForm(*feature_for('qgis_desordres_effectifs_points', uid))
        native.show()
        wait()
        gallery = inspect_form(native.attributeForm(), parent, photo).page
        assert f'observations/{oid}' in gallery.browser.toHtml()
        gallery.browser.anchorClicked.emit(QUrl(f'observations/{oid}'))
        wait()
        dialog, = gallery.dialogs
        form = dialog.attributeForm()
        assert form.feature()['id'] == oid
        button = form.findChild(QPushButton, 'gemapi_edit_in_extension')
        assert button and button.isVisible() and button.isEnabled()
        button.click()
        wait()
        editor, = active_editors()
        assert editor.uid == oid and editor.parent_selector.value() == ('desordres', uid)
        return native, dialog, editor

    native, observation_dialog, editor = open_from_gallery()
    canvas = iface.mapCanvas()
    point = QgsCoordinateTransform(QgsCoordinateReferenceSystem.fromEpsgId(srid),
                                   canvas.mapSettings().destinationCrs(), project).transform(QgsPointXY(x, y))
    # La référence se trouve au centre du canevas et le clic est réellement émis par QTest.
    canvas.setExtent(QgsRectangle(point.x()-30, point.y()-30, point.x()+30, point.y()+30))
    editor.pick_parent.click()
    wait()
    QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
    wait()
    choice = editor.map_choice
    assert choice is not None
    assert not choice.choose.isEnabled(), 'Un candidat a été présélectionné.'
    target_item = next((choice.list.item(i) for i in range(choice.list.count())
                        if choice.list.item(i).data(Qt.UserRole) == ('vegetation', target)), None)
    assert target_item, choice.message.text()
    grab(choice, 'rattachement-candidats-carte')
    choice.list.setCurrentItem(target_item)
    choice.choose.click()
    wait()
    assert editor.parent_selector.value() == ('vegetation', target)
    assert 'Indéfini' in editor.attachment_note.text()
    grab(editor, 'rattachement-urgence-indefinie')
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Cancel) as confirmation:
        editor.save()
        assert confirmation.called and 'Indéfini' in confirmation.call_args.args[2]
    with closing(connect(database, readonly=True)) as db:
        assert read_record(db, 'observations', oid) == before
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        editor.save()
    assert editor.committed, editor.message.text()
    wait()
    with closing(connect(database, readonly=True)) as db:
        moved = read_record(db, 'observations', oid)
        for field in ('id', 'geometry', 'geom_points', 'geom_lignes', 'geom_polygones',
                      'cree_le', 'cree_par', 'date_observation', 'commentaire', 'designation', 'suite_apporter_id', 'valid'):
            assert moved[field] == before[field], field
        assert moved['urgence_id'] == 'RefUrgence:99' and moved['desordre_id'] is None
        assert moved['vegetation_id'] == target and moved['version'] > before['version'] and moved['modifie_par'] == actor
        assert read_record(db, 'photos', photo) == original_photo
        assert not observation_rows(db, uid) and not records(db, 'desordres', uid, 0)[0]
        assert photo in {row[0] for row in records(db, 'vegetation', target, 0, 'observations')[1]}
    assert cartographic_urgency() == 'sans-observation'
    close(editor)
    close(observation_dialog)
    close(native)

    from gemapi_qgis.surveillance import open_editor
    layer, _ = feature_for('observations', oid)
    editor = open_editor(iface, layer, 'observations', uid=oid)
    editor.parent_selector.set_parent(('desordres', uid))
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        close(editor)
    with closing(connect(database, readonly=True)) as db:
        assert read_record(db, 'observations', oid) == moved
    editor = open_editor(iface, layer, 'observations', uid=oid)
    editor.parent_selector.set_parent(('desordres', uid))
    urgency = editor.attributes.fields['urgence_id']
    urgency.setCurrentIndex(urgency.findData('RefUrgence:4'))
    editor.save()
    assert editor.committed, editor.message.text()
    close(editor)
    with closing(connect(database, readonly=True)) as db:
        assert observation_rows(db, uid)[0][0] == oid
        assert records(db, 'desordres', uid, 0)[1][0][0] == photo
        returned = read_record(db, 'observations', oid)
        assert returned['desordre_id'] == uid and returned['urgence_id'] == 'RefUrgence:4'
        assert returned['geometry'] == before['geometry'] and returned['vegetation_id'] is None
        assert read_record(db, 'photos', photo) == original_photo
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert cartographic_urgency() == 'RefUrgence:4'
    assert sha256(media.read_bytes()).hexdigest() == image
    report['observation_desordre_vegetation'] = True


def window_lifecycle(root, photo):
    from sqlite3 import ProgrammingError
    from unittest.mock import patch
    from gemapi_qgis.spatialite import connect
    from gemapi_qgis.surveillance import active_editors, open_photo_editor

    tool = utils.plugins['gemapi_qgis']
    tool.show_dialog()
    draft = tool.start_surveillance('observations')
    draft.attributes.fields['designation'].setText('Saisie fictive à conserver')
    snapshot = draft.state()
    tool.action.trigger()
    wait()
    assert not draft.isVisible() and draft in active_editors()
    tool.action.trigger()
    wait()
    assert draft.isVisible() and draft.state() == snapshot
    canvas = iface.mapCanvas()
    pan = canvas.mapTool()
    draft.pick_parent.click()
    wait()
    assert not draft.isVisible() and draft.map_tool is canvas.mapTool()
    QTest.keyClick(canvas.viewport(), Qt.Key_Escape)
    wait()
    assert draft.isVisible() and draft.map_tool is None and canvas.mapTool() is pan
    draft.pick_parent.click()
    with patch('gemapi_qgis.surveillance_widgets.candidate_query', return_value='SELECT fonction_fictive_absente()'):
        QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
        wait()
    assert draft.map_choice is not None and 'indisponible' in draft.map_choice.message.text()
    draft.map_choice.reject()
    wait()
    assert draft.map_choice is None and draft.isVisible() and draft.state() == snapshot

    tool.show_management()
    assert tool.manage.isVisible() and not draft.isVisible()
    assert tool.start_surveillance('desordres') is None
    assert draft.isVisible() and draft.state() == snapshot
    grab(draft, 'cycle-brouillon-premier-plan')
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.No) as confirmation:
        draft.reject()
        assert confirmation.called and draft.isVisible()
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        draft.reject()
    wait()
    assert draft not in active_editors()

    step('Prestations, rapports et nouvelle fiche après enregistrement')
    database = root / 'montagny.sqlite'
    with closing(connect(database, readonly=True)) as reader:
        ids = [row[0] for row in reader.execute('SELECT id FROM prestations ORDER BY id LIMIT 2')]
        dike, = reader.execute('SELECT id FROM digues ORDER BY id LIMIT 1').fetchone()
    first = tool.open_prestation(ids[0])
    with patch.object(QMessageBox, 'question', side_effect=AssertionError('Confirmation inattendue')):
        second = tool.open_prestation(ids[1])
    assert second is not first and second.current_prestation_id == ids[1]
    second.intituleEdit.setText('Brouillon de prestation fictif')
    tool.show_report()
    assert tool.report.isVisible() and not second.isVisible()
    try:
        tool.open_prestation(ids[0])
    except ValueError:
        assert second.isVisible() and second.intituleEdit.text() == 'Brouillon de prestation fictif'
    else:
        raise AssertionError('La prestation en brouillon a été remplacée.')
    from gemapi_qgis.surveillance import open_editor
    anchor, _ = feature_for('digues', dike)
    disorder = open_editor(iface, anchor, 'desordres', parent=('digues', dike))
    disorder.attributes.fields['designation'].setText('Désordre fictif enregistré')
    disorder.save()
    assert disorder.committed
    observation = tool.start_surveillance('observations')
    assert observation and observation is not disorder
    observation.attributes.fields['designation'].setText('Observation fictive à récupérer')
    photo_layer, _ = feature_for('photos', photo)
    photo_draft = open_photo_editor(iface, photo_layer, photo)
    photo_draft.attributes.fields['designation'].setText('Photo fictive à récupérer')
    assistant = None
    if hasattr(tool, 'show_assistant'):
        tool.show_assistant()
        assistant = tool.assistant
        assistant.input.setPlainText('Brouillon IA fictif à récupérer')

    step('Fermeture de projet avec brouillons de suivi, de photo et de prestation')
    previous_session = tool.session
    wait()
    project.setDirty(False)
    project.clear()
    wait()
    assert not tool.creation and not tool.manage and not tool.report and not active_editors()
    assert second.isVisible() and not second.saveButton.isVisible()
    assert observation.retired and photo_draft.retired and observation.isVisible() and photo_draft.isVisible()
    grab(observation, 'cycle-brouillon-recupere')
    for editor in (observation, photo_draft):
        try:
            editor.db.execute('SELECT 1')
        except ProgrammingError:
            pass
        else:
            raise AssertionError('Une connexion de brouillon est restée ouverte.')
    try:
        previous_session.connection()
    except ValueError as error:
        assert 'fermée' in str(error)
    else:
        raise AssertionError('La session du projet précédent reste accessible.')
    if assistant is not None:
        assert assistant.retired and assistant.isVisible() and not assistant.open_button.isEnabled()
        assert assistant.input.toPlainText() == 'Brouillon IA fictif à récupérer'
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        for window in (second, observation, photo_draft, assistant):
            if window is not None:
                window.reject()
    wait()
    assert project.read(str(root / 'prestations_demo.qgz'))
    wait()
    tool.show_dialog()
    for _ in range(2):
        clean = tool.start_surveillance('observations')
        with patch.object(QMessageBox, 'question', side_effect=AssertionError('Confirmation inattendue')):
            clean.reject()
        wait()
    step('Destruction directe et désactivation de l’extension')
    destroyed = tool.start_surveillance('observations')
    connection = destroyed.db
    destroyed.hide()
    destroyed.deleteLater()
    wait()
    assert not active_editors()
    try:
        connection.execute('SELECT 1')
    except ProgrammingError:
        pass
    else:
        raise AssertionError('La destruction directe de la fenêtre a laissé sa connexion ouverte.')
    reopened = tool.start_surveillance('observations')
    reopened.attributes.fields['designation'].setText('Saisie avant désactivation')
    assert utils.unloadPlugin('gemapi_qgis')
    wait()
    assert reopened.retired and reopened.isVisible() and not active_editors()
    assert utils.loadPlugin('gemapi_qgis') and utils.startPlugin('gemapi_qgis')
    wait()
    from gemapi_qgis.surveillance import active_editors
    tool = utils.plugins['gemapi_qgis']
    tool.show_dialog()
    clean = tool.start_surveillance('observations')
    assert clean and not clean.retired
    clean.reject()
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
        reopened.reject()
    wait()
    project.setDirty(False)
    project.clear()
    wait()
    assert not active_editors()
    report['cycle_fenetres'] = True


def run():
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.patrimony_forms import ParentWrapper
    try:
        root = out / 'Montagny de recette'
        qgz = root / 'prestations_demo.qgz'
        initial = sha256(qgz.read_bytes()).hexdigest()
        actor, cases = seed(root)
        QgsSettings().setValue('/Map/identifyAutoFeatureForm', True)
        QgsSettings().setValue('/Map/identifyMode', 'ActiveLayer')
        assert project.read(str(qgz))
        set_local_author(root / 'montagny.sqlite', actor)
        wait()
        canvas = iface.mapCanvas()
        for dimension, uid, parent, photo in cases:
            step(dimension)
            layer, feature = feature_for('qgis_desordres_effectifs_' + dimension, uid)
            assert layer.readOnly()
            iface.setActiveLayer(layer)
            layer.selectByIds([feature.id()])
            wait()
            assert layer.selectedFeatureIds() == [feature.id()]
            project.layerTreeRoot().findLayer(layer.id()).setItemVisibilityCheckedParentRecursive(True)
            # Locate a point on the feature rather than using the bounding box centre.
            location = feature.geometry().pointOnSurface().asPoint()
            from qgis.core import QgsCoordinateTransform
            location = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(), project).transform(location)
            canvas.setExtent(QgsRectangle(location.x()-10, location.y()-10, location.x()+10, location.y()+10))
            layer.removeSelection()
            iface.actionSelect().trigger()
            wait()
            QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
            wait()
            assert layer.selectedFeatureIds() == [feature.id()]
            iface.actionIdentify().trigger()
            wait()
            for action in iface.mainWindow().findChildren(QAction, 'mActionAutoFeatureForm'):
                if not action.isChecked():
                    action.trigger()
            for combo in iface.mainWindow().findChildren(QComboBox, 'cmbIdentifyMode'):
                combo.setCurrentIndex(0)
            QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
            wait()
            dialogs = [w for w in QApplication.topLevelWidgets()
                       if w.inherits('QgsAttributeDialog') and w.isVisible()]
            assert len(dialogs) == 1, dialogs
            dialog = sip.cast(dialogs[0], QgsAttributeDialog)
            assert dialog.attributeForm().feature()['id'] == uid
            inspect_form(dialog.attributeForm(), parent, photo)
            grab(dialog, 'carte-' + dimension)
            close(dialog)
            table = iface.showAttributeTable(layer)
            wait()
            dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
            dual.setView(QgsDualView.AttributeEditor)
            dual.setCurrentEditSelection([feature.id()])
            wait()
            form = next(sip.cast(w, QgsAttributeForm) for w in dual.findChildren(QWidget)
                        if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
            inspect_form(form, parent, photo)
            if dimension == 'points':
                other = next(f for f in layer.getFeatures() if f.id() != feature.id())
                dual.setCurrentEditSelection([other.id()])
                wait()
                dual.setCurrentEditSelection([feature.id()])
                wait()
                inspect_form(form, parent, photo)
            table.close()
            settle()
            for name in ('desordres', 'qgis_desordres_effectifs_' + dimension):
                dialog = iface.getFeatureForm(*feature_for(name, uid))
                dialog.show()
                wait()
                inspect_form(dialog.attributeForm(), parent, photo)
                close(dialog)
            report.setdefault('dimensions', []).append(dimension)
        step('Observation : galerie, clic cartographique, urgence, rattachement et retour')
        _, uid, parent, photo = cases[0]
        move_observation(root, uid, photo, parent)
        for family in ('digues', 'qgis_prestations_fiches', 'reseaux_equipements', 'ouvrages_particuliers'):
            layer = next(l for l in project.mapLayers().values()
                         if l.providerType() == 'spatialite' and
                         QgsDataSourceUri(l.source()).table() == family
                         and l.featureCount() > 0)
            dialog = iface.getFeatureForm(layer, next(layer.getFeatures()))
            dialog.show()
            wait()
            close(dialog)
        unknown = QgsVectorLayer('None?field=parent:string', 'Inconnu', 'memory')
        wrapper = ParentWrapper(unknown, 0, None, iface.mainWindow())
        label = wrapper.widget()
        assert label and not label.isEnabled() and 'indisponible' in label.text()
        assert not wrapper.valid()
        feature = QgsFeature(unknown.fields())
        feature['parent'] = 'conservé'
        wrapper.setFeature(feature)
        assert wrapper.value() == 'conservé'
        step('Cycle des fenêtres, sauvegarde, abandon et changement de projet')
        window_lifecycle(root, photo)
        assert not errors and not report['demandes_python'], (errors, report)
        assert sha256(qgz.read_bytes()).hexdigest() == initial
        report.update(qgz_sha256=initial, repli=True, temoins=True)
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False))
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + repr(errors))
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
