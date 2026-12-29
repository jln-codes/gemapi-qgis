"""Parcours graphiques des galeries natives, sur une copie fictive de Montagny."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import traceback
from time import perf_counter
from unittest.mock import patch

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))

from qgis.PyQt import sip
from qgis.PyQt.QtCore import QDate, QUrl
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QHBoxLayout, QPushButton, QTabWidget, QToolButton, QWidget
from qgis.core import QgsDataSourceUri
from qgis.gui import QgsAttributeForm, QgsDualView, QgsGui
from qualifier_formulaires_02 import (QTimer, close, errors, grab, iface, monitor, out,
                                      project, report, select, settle, step, utils)


def seed(root):
    from gemapi_qgis.form_catalog import FORM_SUPPORTS, FORM_TARGETS
    from gemapi_qgis.spatialite import connect, transaction
    path = root / 'montagny.sqlite'
    with closing(connect(path, readonly=True)) as reader:
        actor, = reader.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
        references = [ref for ref, in reader.execute("SELECT storage_key FROM photos WHERE storage_key IS NOT NULL")
                      if (root / ref).is_file()]
    references = iter(references)
    (root / 'photos/illisible-recette.jpg').write_text('Image fictive illisible')
    with closing(connect(path, actor)) as db, transaction(db):
        db.execute('DELETE FROM photos')
        dike, = db.execute("SELECT id FROM digues WHERE designation='Digue des Saules'").fetchone()
        empty, unvisited = [row[0] for row in db.execute(
            "SELECT id FROM digues WHERE id<>? AND NOT EXISTS(SELECT 1 FROM observations WHERE digue_id=digues.id) "
            "ORDER BY id LIMIT 2", (dike,))]
        parents = {}
        for family in FORM_SUPPORTS['observations']:
            fk = FORM_TARGETS[family].fk
            if family == 'digues':
                uid = dike
            elif family in ('reseaux_equipements', 'desordres'):
                uid, = db.execute(f'SELECT id FROM {family} WHERE digue_id=? LIMIT 1', (dike,)).fetchone()
            else:
                uid, = db.execute(f'SELECT id FROM {family} ORDER BY id LIMIT 1').fetchone()
            visit, = db.execute(f"INSERT INTO observations({fk},date_observation) "
                                "VALUES(?,'2026-12-18') RETURNING id", (uid,)).fetchone()
            photo, = db.execute("INSERT INTO photos(observation_id,designation,commentaire,storage_key) "
                                "VALUES(?,'Prise sans date','Détail fictif',?) RETURNING id",
                                (visit, next(references))).fetchone()
            parents[family] = (uid, visit, photo)
        _, visit, photo = parents['digues']
        # La première page mêle des photos datées, sans date, absentes et illisibles.
        for date, ref in [('2026-12-17', next(references)), ('2026-12-16', next(references)),
                          ('2026-12-15', 'photos/absente-recette.jpg'),
                          ('2026-12-14', 'photos/illisible-recette.jpg')]:
            db.execute("INSERT INTO photos(observation_id,date_photo,designation,storage_key) "
                       "VALUES(?,?,'Prise de recette',?)", (visit, date, ref))
        db.executemany("INSERT INTO photos(observation_id,date_photo) VALUES(?,'2020-01-01')",
                       ((visit,) for _ in range(540)))
        disorder = parents['desordres'][0]
        for i in range(1, 27):
            key, = db.execute("INSERT INTO observations(desordre_id,date_observation) VALUES(?,?) RETURNING id",
                              (disorder, f'2025-11-{i:02}')).fetchone()
            db.execute("INSERT INTO photos(observation_id,designation) VALUES(?,'Photo de désordre')", (key,))
        prestation, = db.execute("SELECT id FROM prestations WHERE digue_id=? LIMIT 1", (dike,)).fetchone()
        db.execute("INSERT INTO photos(prestation_id,storage_key) VALUES(?,?)", (prestation, next(references)))
        db.execute("INSERT INTO observations(digue_id,date_observation) VALUES(?,'2026-01-01')", (empty,))
    return actor, parents, empty, unvisited, prestation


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


def gallery(form, total):
    controller = tracked(form)._gemapi_details
    page = controller.page
    assert isinstance(page.rows, list)
    assert not page.rows and page.total == 0
    assert select(controller.tabs, 'Photographies')
    assert page.total == total and len(page.rows) == min(total, 12), (page.total, total)
    return controller, page


def large_origin_picker(root, tool, actor, parents):
    from gemapi_qgis.spatialite import connect, transaction

    with closing(connect(root / 'montagny.sqlite', actor)) as db, transaction(db):
        kind, category, label = db.execute(
            "SELECT id,categorie_id,libelle FROM types_desordre WHERE code='IND'").fetchone()
        db.executemany('UPDATE digues SET designation=? WHERE id=?',
                       zip(('Digue témoin du Levant', 'Digue témoin du Couchant'), parents))
        db.executemany("""INSERT INTO desordres(digue_id,designation,date_debut,categorie_desordre_id,type_desordre_id)
                          VALUES(?,?,'2026-01-01',?,?)""",
                       ((parent, f'Témoin-{num}', category if num % 2 else None, kind if num % 2 else None)
                        for parent in parents for num in range(1, 202)))
        child, = db.execute("SELECT id FROM desordres WHERE digue_id=? AND designation='Témoin-100'",
                            (parents[0],)).fetchone()
        parent_name, = db.execute('SELECT designation FROM digues WHERE id=?', (parents[0],)).fetchone()
    editor = tool.reorganize()
    editor.family.setCurrentIndex(editor.family.findData('desordres'))
    options = editor.object
    options.search.setText('temoin-')
    options.filter()
    assert options.count() == 103 and options.maxVisibleItems() == 12
    assert [options.itemText(i).split(' · ')[0] for i in (1, 2, 3, 10, 19, 20, 21)] == [
        'Témoin-1', 'Témoin-1', 'Témoin-2', 'Témoin-5', 'Témoin-10', 'Témoin-10', 'Témoin-11']
    assert options.itemText(1) != options.itemText(2)
    options.search.setText(f'Témoin-100 {label} {parent_name}')
    options.filter()
    assert options.count() == 2 and options.itemData(1) == child
    options.setCurrentIndex(1)
    options.search.setText('Sans résultat')
    options.filter()
    assert options.currentData() == child
    close(editor)


def contextual_photo_edit(photo):
    from gemapi_qgis.surveillance import PhotoDialog, active_editors

    layer, feature = feature_for('photos', photo)
    child = iface.getFeatureForm(layer, feature)
    child.show()
    settle()
    modifier = child.findChild(QPushButton, 'gemapi_edit_in_extension')
    assert modifier and modifier.isEnabled() and modifier.isVisible() and layer.readOnly()
    identity = tuple(feature[key] for key in ('id', 'storage_key', 'observation_id', 'prestation_id'))
    modifier.click()
    settle()
    editor, = [window for window in active_editors() if isinstance(window, PhotoDialog)]
    assert editor.uid == photo
    editor.attributes.fields['commentaire'].setPlainText('Correction depuis la fiche native')
    editor.save()
    settle()
    saved = child.attributeForm().feature()
    assert saved['commentaire'] == 'Correction depuis la fiche native'
    assert tuple(saved[key] for key in ('id', 'storage_key', 'observation_id', 'prestation_id')) == identity
    close(child)


def contextual_creations(root, tool, parent, disorder):
    from qualifier_formulaires_02 import layer_for
    from gemapi_qgis.spatialite import connect
    from gemapi_qgis.surveillance import active_editors

    layer, feature = feature_for('digues', parent)
    dialog = iface.getFeatureForm(layer, feature)
    dialog.resize(640, 480)
    dialog.show()
    settle()
    form = tracked(dialog.attributeForm())
    assert select(form._gemapi_relations.tabs, 'Relations')
    panel = form._gemapi_relations
    assert 'directement rattaché' in panel.count.text()
    for family in ('prestations', 'desordres', 'observations'):
        panel.family.setCurrentIndex(panel.family.findData(family))
        assert panel.create.isEnabled(), panel.create.toolTip()
        if family == 'observations':
            other = layer_for('cours_eau')
            assert other.startEditing()
            QTest.qWait(420)
            assert 'Terminez la session' in panel.create.toolTip() and not panel.create.isEnabled()
            assert other.rollBack()
            QTest.qWait(420)
        panel.create.click()
        settle()
        assert not dialog.isVisible()
        if family == 'prestations':
            assert tool.creation is not None and tool.creation._associations() == [('digues', parent)]
            tool.creation.reject()
        else:
            editor = next(editor for editor in active_editors() if editor.isVisible() and editor.table == family)
            assert editor.parent_selector.value() == ('digues', parent)
            editor.reject()
        settle()
        assert dialog.isVisible()
    close(dialog)

    layer, feature = feature_for('desordres', disorder)
    dialog = iface.getFeatureForm(layer, feature)
    dialog.show()
    settle()
    form = tracked(dialog.attributeForm())
    assert select(form._gemapi_details.tabs, 'Historique')
    button = form.findChild(QPushButton, 'gemapi_add_observation')
    assert button.isEnabled(), button.toolTip()
    button.click()
    settle()
    editor = next(editor for editor in active_editors() if editor.isVisible() and editor.table == 'observations')
    assert editor.parent_selector.value() == ('desordres', disorder)
    label = 'Observation contextuelle de recette'
    editor.attributes.fields['designation'].setText(label)
    editor.attributes.fields['date_observation'].calendar.setDate(QDate(2030, 1, 1))
    editor.save()
    QTest.qWait(250)
    settle()
    assert dialog.isVisible()
    with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
        assert db.execute('SELECT desordre_id FROM observations WHERE designation=?', (label,)).fetchone() == (disorder,)
    history_text = form._gemapi_details.history_page.toPlainText()
    assert label in history_text, history_text[:800]
    close(dialog)

    for table, families, modal in (
            ('systemes', ('digues',), False),
            ('ah', ('ah_sections', 'ah_ouvrage', 'ah_stockage'), True)):
        layer = layer_for(table)
        dialog = iface.getFeatureForm(layer, next(layer.getFeatures()))
        dialog.resize(640, 480)
        dialog.setModal(modal)
        dialog.show()
        settle()
        form = tracked(dialog.attributeForm())
        panel = form._gemapi_relations
        assert select(panel.tabs, 'Relations')
        for family in families:
            panel.family.setCurrentIndex(panel.family.findData(family))
            panel.create.click()
            assert panel.capture is not None and not dialog.isVisible() and iface.mainWindow().isVisible()
            panel.capture.cancel()
            settle()
            assert panel.capture is None and dialog.isVisible()
        close(dialog)


def saules_archive(root):
    from gemapi_qgis.lifecycle_dialog import Confirmation
    from gemapi_qgis.spatialite import connect
    database = root / 'montagny.sqlite'
    with closing(connect(database, readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
        parent, = db.execute("SELECT id FROM digues WHERE designation='Digue des Saules'").fetchone()
        assert db.execute('SELECT count(*) FROM desordres WHERE digue_id=?', (parent,)).fetchone() == (5,)
    with closing(connect(database, actor)) as db:
        preview = Confirmation(iface.mainWindow(), db, 'archive', (('digues', parent),), lambda: None)
        preview.date.setText('2030-01-01')
        assert preview.plan is not None, preview.status.text()
        assert sum(key[0] == 'desordres' for key, _, _ in preview.plan.changes) == 1
        groups = [preview.details.topLevelItem(i) for i in range(preview.details.topLevelItemCount())]
        archived = next(group for group in groups if group.text(0) == 'Déjà archivés, inchangés')
        assert any(archived.child(i).text(0) == 'Désordres (6)' for i in range(archived.childCount()))
        preview.reject()
        preview.deleteLater()


def run():
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.spatialite import connect, transaction
    from gemapi_qgis import photo_gallery
    try:
        root = out / 'Montagny de recette'
        saules_archive(root)
        step('Préparer les références fictives')
        actor, parents, empty, unvisited, prestation = seed(root)
        assert project.read(str(root / 'prestations_demo.qgz'))
        settle()
        set_local_author(root / 'montagny.sqlite', actor)
        tool = utils.plugins['gemapi_qgis']
        QTest.qWait(200)
        settle()
        assert tool.context and tool.context.path == root / 'montagny.sqlite', tool.context
        report['desktop'] = utils.pluginMetadata('gemapi_qgis', 'version')
        for family, (uid, observation, photo) in parents.items():
            step(f'Galerie {family}')
            layer, feature = feature_for(family, uid)
            with patch.object(photo_gallery, 'thumbnail', wraps=photo_gallery.thumbnail) as reads:
                start = perf_counter()
                dialog = iface.getFeatureForm(layer, feature)
                dialog.show()
                QTest.qWait(120)
                settle()
                assert reads.call_count == 0, family
                report.setdefault('ouverture_ms', {})[family] = round(1000 * (perf_counter()-start), 1)
            form = dialog.attributeForm()
            assert hasattr(tracked(form), '_gemapi_details'), {
                'table': family, 'tabs': [[tab.tabText(i) for i in range(tab.count())] for tab in form.findChildren(QTabWidget)],
                'registre': repr(QgsGui.editorWidgetRegistry().factories()['GemapiFeatureForm'].callback(layer)),
                'formulaire_suivi': sip.unwrapinstance(form) in tool._forms_presentation.forms,
                'modele': str(tool.context)}
            expected = 545 if family == 'digues' else 27 if family == 'desordres' else 1
            controller, page = gallery(form, expected)
            assert page.rows[0][0] == photo
            assert 'Observation ·' in page.browser.toPlainText()
            assert page.rows[0][2] is None
            assert 'Observation · 18/12/2026' in page.browser.toPlainText()
            assert 'Détail fictif' in page.browser.toPlainText()
            if family == 'digues':
                assert all(row[5] == observation for row in page.rows)
                assert '17/12/2026' in page.browser.toPlainText()
                assert 'Photographie indisponible' in page.browser.toPlainText()
                assert 'Fichier image illisible' in page.browser.toPlainText()
                for width in (560, 1120):
                    dialog.resize(width, 700)
                    QTest.qWait(170)
                    settle()
                    grab(dialog, f'digue-{width}')
                page.navigate(QUrl('image/0'))
                settle()
                viewer = next(w for w in page.dialogs if w.objectName() == 'gemapi_photo_viewer')
                grab(viewer, 'visionneuse')
                close(viewer)
                page.navigate(QUrl('observations/' + observation))
                settle()
                child = next(w for w in page.dialogs if w.objectName() == 'gemapi_context_dialog')
                assert str(child.attributeForm().feature()['id']) == observation
                close(child)
                page.navigate(QUrl('photos/' + photo))
                settle()
                child = next(w for w in page.dialogs if w.objectName() == 'gemapi_context_dialog')
                single = tracked(child.attributeForm())._gemapi_details
                assert select(single.tabs, 'Photographie')
                assert single.page.zoom.isEnabled()
                grab(child, 'photo-individuelle')
                single.page.zoom.click()
                settle()
                enlarged = next(w for w in single.page.findChildren(QWidget) if w.objectName() == 'gemapi_photo_viewer')
                grab(enlarged, 'photo-individuelle-agrandie')
                close(enlarged)
                close(child)
                for offset in (12, 240, 540):
                    previous_document = page.browser.document()
                    page.navigate(QUrl(f'page/{offset}'))
                    settle()
                    assert sip.isdeleted(previous_document)
                    assert page.offset == offset and len(page.rows) == min(545-offset, 12)
                page.navigate(QUrl('page/0'))
                with closing(connect(root / 'montagny.sqlite', actor)) as writer, transaction(writer):
                    writer.execute("UPDATE photos SET commentaire='Commentaire actualisé' WHERE id=?", (photo,))
                tool._refresh_saved_forms(root / 'montagny.sqlite')
                settle()
                assert 'Commentaire actualisé' in page.browser.toPlainText()
                # Les autres catégories gardent leurs propres propriétaires.
                page.choice.setCurrentIndex(page.choice.findData('desordres'))
                settle()
                assert page.total >= 27 and 'Ouvrir le désordre' in page.browser.toPlainText()
                disorder_id = page.rows[0][7]
                page.navigate(QUrl('desordres/' + disorder_id))
                settle()
                child = next(w for w in page.dialogs if w.objectName() == 'gemapi_context_dialog')
                assert str(child.attributeForm().feature()['id']) == disorder_id
                close(child)
                assert page.choice.currentData() == 'desordres'
                grab(dialog, 'digue-photos-desordres')
                page.choice.setCurrentIndex(page.choice.findData('prestations'))
                settle()
                assert page.total == 1 and page.rows[0][6] == prestation
                page.navigate(QUrl('prestations/' + prestation))
                settle()
                child = next(w for w in page.dialogs if w.objectName() == 'gemapi_context_dialog')
                assert str(child.attributeForm().feature()['id']) == prestation
                close(child)
                grab(dialog, 'digue-photos-prestations')
                page.choice.setCurrentIndex(page.choice.findData('observations'))
                settle()
                page.navigate(QUrl('page/24'))
                form.setFeature(feature_for('digues', empty)[1])
                settle()
                assert page.offset == 0 and page.total == 0
                assert 'Aucune photographie' in page.browser.toPlainText()
                grab(dialog, 'galerie-vide')
                form.setFeature(feature_for('digues', unvisited)[1])
                settle()
                assert page.total == 0 and not page.rows
            elif family == 'desordres':
                page.navigate(QUrl('page/12'))
                assert select(controller.tabs, 'Historique')
                controller.navigate(QUrl('page/25'))
                assert controller.offset == 25
                assert select(controller.tabs, 'Photographies')
                assert page.offset == 12 and len(page.rows) == 12
                assert select(controller.tabs, 'Historique')
                assert controller.offset == 25
                assert select(controller.tabs, 'Photographies')
                page.navigate(QUrl('page/0'))
                grab(dialog, 'desordre-galerie')
            else:
                grab(dialog, family)
            close(dialog)
        for family, uid, total in [('observations', parents['digues'][1], 545),
                                   ('qgis_prestations_fiches', prestation, 1)]:
            layer, feature = feature_for(family, uid)
            dialog = iface.getFeatureForm(layer, feature)
            dialog.show()
            settle()
            _, page = gallery(dialog.attributeForm(), total)
            assert 'Observation ·' not in page.browser.toPlainText()
            grab(dialog, family)
            close(dialog)
        step('Table attributaire en mode formulaire')
        layer, feature = feature_for('digues', parents['digues'][0])
        table = iface.showAttributeTable(layer)
        table.resize(1100, 720)
        settle()
        dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
        dual.setView(QgsDualView.AttributeEditor)
        dual.setCurrentEditSelection([feature.id()])
        settle()
        form = next(sip.cast(w, QgsAttributeForm) for w in dual.findChildren(QWidget)
                    if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
        controller = tracked(form)._gemapi_details
        assert select(controller.tabs, 'Photographies')
        assert controller.page.total == 545
        controller.page.navigate(QUrl('page/12'))
        dual.setCurrentEditSelection([feature_for('digues', empty)[1].id()])
        settle()
        assert controller.page.total == 0 and controller.page.offset == 0
        dual.setCurrentEditSelection([feature.id()])
        settle()
        assert controller.page.total == 545 and controller.page.offset == 0
        grab(table, 'table-formulaire')
        table.close()
        settle()
        step('Reclassement et conservation de la galerie')
        from qgis.PyQt.QtWidgets import QMessageBox
        uid, visit, photo = parents['reseaux_equipements']
        catalogue = tool.reorganize()
        settle()
        assert catalogue.family.currentData() is None and catalogue.object.selected is None
        assert not catalogue.ok.isEnabled()
        close(catalogue)
        layer, feature = feature_for('reseaux_equipements', uid)
        table = iface.showAttributeTable(layer)
        settle()
        dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
        dual.setView(QgsDualView.AttributeEditor)
        dual.setCurrentEditSelection([feature.id()])
        settle()
        form = next(sip.cast(w, QgsAttributeForm) for w in dual.findChildren(QWidget)
                    if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
        transfer = form.findChild(QPushButton, 'gemapi_transfer')
        assert transfer.isVisible() and transfer.text() == 'Transférer…'
        transfer.click()
        settle()
        changing = tool.reparent_dialog
        assert changing.uid == uid and changing.windowTitle() == 'Transférer'
        assert not changing.confirm.isEnabled()
        changing.family.setCurrentIndex(changing.family.findData('ah_stockage'))
        assert not changing.confirm.isEnabled()
        changing.target.setCurrentIndex(1)
        chosen = changing.proposed()
        assert changing.confirm.isEnabled()
        grab(changing, 'rattachement-composant')
        changing.confirm.click()
        settle()
        assert tool.reparent_dialog is None
        from gemapi_qgis.patrimoine import parent as recorded_parent
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            assert recorded_parent(db, ('reseaux_equipements', uid)) == chosen
        action = form.findChild(QPushButton, 'gemapi_reclassify')
        assert action and action.isVisible() and action.isEnabled() and action.text() == 'Réorganiser…'
        action.click()
        settle()
        modal = tool.reparent_dialog
        assert modal is not None and modal.fixed_origin and modal.object.selected == uid
        assert modal.operation.isVisible() and modal.operation.currentData() == 'class'
        assert modal.operation.findData('dimension') >= 0
        assert modal.target.currentData() is modal.parent_object.currentData() is None
        assert not modal.ok.isEnabled() and modal.effects.isHidden()
        grab(modal, 'destination-neutre')
        modal.target.setCurrentIndex(modal.target.findData('ouvrages_particuliers'))
        family, parent = modal.trail[0]
        assert modal.support.currentData() == family and modal.parent_object.currentData() == parent
        assert modal.target_type.isVisible() and modal.target_type.count() > 0
        assert modal.plan and modal.plan.note and not modal.ok.isEnabled()
        modal.append.setChecked(True)
        settle()
        grab(modal, 'reclassement')
        assert modal.ok.isEnabled(), modal.message.text()
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
            modal.submit()
        assert tool.reparent_dialog is None
        table.close()
        settle()
        layer, feature = feature_for('ouvrages_particuliers', uid)
        dialog = iface.getFeatureForm(layer, feature)
        dialog.show()
        settle()
        _, page = gallery(dialog.attributeForm(), 1)
        assert page.rows[0][0] == photo and page.rows[0][5] == visit
        grab(dialog, 'galerie-reclassee')
        close(dialog)
        step('Changement de dimension et retour vers le suivi')
        from qgis.PyQt.QtWidgets import QApplication, QInputDialog
        from gemapi_qgis.spatialite import transaction
        from gemapi_qgis.spatialite_operations import insert
        from uuid import uuid4

        actor = tool.session.connection().actor
        with closing(connect(root / 'montagny.sqlite', actor)) as db:
            original, = db.execute('SELECT ST_Dimension(geometry) FROM ouvrages_particuliers WHERE id=?', (uid,)).fetchone()
            visit = str(uuid4())
            with transaction(db):
                insert(db, 'observations', dict(id=visit, ouvrage_particulier_id=uid,
                                               date_observation='2025-01-03', designation='Essai de conversion'))
        modal = tool.reorganize('ouvrages_particuliers', uid)
        modal.operation.setCurrentIndex(modal.operation.findData('dimension'))
        kind = 'point' if original != 0 else 'line'
        modal.dimension.setCurrentIndex(modal.dimension.findData(kind))
        with patch.object(QInputDialog, 'getMultiLineText', return_value=(
                '700000 6600000' if kind == 'point' else '700000 6600000\n700010 6600010', True)):
            modal.enter_coordinates()
        assert modal.ok.isEnabled(), modal.message.text()
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.No):
            modal.submit()
        assert tool.reparent_dialog is modal
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
            modal.submit()
        settle()
        assert tool.reparent_dialog is None
        assert any(str(f['id']) == uid for layer in project.mapLayers().values()
                   if layer.isSpatial() and layer.providerType() == 'spatialite'
                   and QgsDataSourceUri(layer.source()).table() == 'ouvrages_particuliers'
                   for f in layer.selectedFeatures())
        modal = tool.reorganize('observations', visit)
        assert modal.ok.isEnabled(), modal.message.text()
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
            modal.submit()
        settle()
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            disorder, = db.execute('SELECT desordre_id FROM observations WHERE id=?', (visit,)).fetchone()
        assert disorder
        modal = tool.reorganize('desordres', disorder)
        modal.operation.setCurrentIndex(modal.operation.findData('demote'))
        assert modal.ok.isEnabled(), modal.message.text()
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes):
            modal.submit()
        settle()
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            assert db.execute('SELECT desordre_id, ouvrage_particulier_id FROM observations WHERE id=?',
                              (visit,)).fetchone() == (None, uid)
        for window in QApplication.topLevelWidgets():
            if window.objectName() == 'gemapi_context_dialog':
                window.close()
        step('Opérations descendantes depuis la fiche native')
        from gemapi_qgis.lifecycle_dialog import Confirmation
        layer, feature = feature_for('ouvrages_particuliers', uid)
        native = iface.getFeatureForm(layer, feature)
        native.show()
        settle()
        button = native.findChild(QToolButton, 'gemapi_lifecycle')
        assert button is not None and button.isVisible() and button.isEnabled()
        bar = native.attributeForm().findChild(QHBoxLayout, 'gemapi_native_commands')
        assert bar and bar.indexOf(button) >= 0 and bar.contentsMargins().left() >= 8
        # Le formulaire peut reconstruire ses widgets en conservant son interface.
        native_form = tracked(native.attributeForm())
        sip.delete(button)
        native_form._gemapi_lifecycle.featureChanged()
        button = native.findChild(QToolButton, 'gemapi_lifecycle')
        assert button is not None and button.isVisible() and button.isEnabled()
        actions = button.menu().actions()
        assert len(actions) == 5

        def confirm(preview):
            if preview.operation == 'archive':
                preview.date.setText('2030-01-01')
            assert preview.confirm.isEnabled(), preview.status.text()
            preview.apply()
            assert preview.applied, preview.status.text()

        with patch.object(Confirmation, 'exec_', new=lambda dialog: dialog.reject()):
            actions[0].trigger()
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            assert db.execute('SELECT 1 FROM observations WHERE id=?', (visit,)).fetchone()
        with patch.object(Confirmation, 'exec_', new=confirm):
            for index in (1, 2, 3, 4):
                actions[index].trigger()
                settle()
            assert layer.startEditing()
            try:
                assert not tool.lifecycle_command(native, 'delete', (('ouvrages_particuliers', uid),), layer=layer)
                assert layer.isEditable()
            finally:
                assert layer.rollBack()
            actions[0].trigger()
            settle()
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            assert db.execute('SELECT 1 FROM observations WHERE id=?', (visit,)).fetchone() is None
            assert db.execute('SELECT 1 FROM ouvrages_particuliers WHERE id=?', (uid,)).fetchone() is None
        close(native)
        step('Créations contextuelles et retour au formulaire parent')
        with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
            disorder, digue = db.execute('SELECT id,digue_id FROM desordres WHERE digue_id IS NOT NULL LIMIT 1').fetchone()
        contextual_creations(root, tool, digue, disorder)
        step('Édition de la photographie depuis sa fiche native')
        contextual_photo_edit(parents['digues'][2])
        step('Recherche et tri sur 402 désordres homonymes')
        large_origin_picker(root, tool, actor, (digue, empty if digue != empty else unvisited))
        assert not errors, errors
        report.update(references=545, familles=list(parents), table_formulaire=True,
                      rattachement_direct=True, reclassement_direct=True, selecteur_volumineux=True,
                      edition_photo_contextuelle=True,
                      changement_dimension=True, suivi_aller_retour=True, cycle_de_vie=True, creations_contextuelles=True)
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False), encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + repr(errors), encoding='utf-8')
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
