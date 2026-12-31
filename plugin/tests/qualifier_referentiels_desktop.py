"""Parcours réels Desktop 925 à passer à qualifier_formulaires_02.py --script."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import traceback
from unittest.mock import patch

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qgis.core import QgsApplication, QgsDataSourceUri, QgsGeometry, QgsVectorLayerUtils
from qgis.gui import QgsAttributeEditorContext
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QCheckBox, QComboBox, QDialogButtonBox, QLineEdit, QMessageBox
from qualifier_formulaires_02 import (QTimer, close, errors, grab, iface, layer_for, monitor, out,
                                      project, report, settle, step, utils)


def networks(reader):
    from gemapi_qgis.patrimony_forms import ParentSelector
    layers = [layer for layer in project.mapLayers().values()
              if QgsDataSourceUri(layer.source()).table() == 'reseaux_equipements']
    assert len(layers) == 4
    for layer in layers:
        for field in ('nature_id', 'service_id', 'implantation_id'):
            idx = layer.fields().indexOf(field)
            assert idx >= 0 and layer.defaultValueDefinition(idx).expression() == "'IND'", field
    layer = next(layer for layer in layers if QgsDataSourceUri(layer.source()).geometryColumn() == 'geom_points')
    assert layer.startEditing()
    shape = next(f.geometry() for f in layer.getFeatures() if f.hasGeometry())
    feature = QgsVectorLayerUtils.createFeature(layer, shape)
    dialog = iface.getFeatureForm(layer, feature)
    selector = dialog.findChild(ParentSelector)
    selector.form.setMode(QgsAttributeEditorContext.AddFeatureMode)
    dialog.show()
    settle()
    selector.family.setCurrentIndex(selector.family.findData('digues'))
    selector.parent_object.setCurrentIndex(1)
    for field, initial, label in (('nature_id', 'Indéfini', 'Pylône'), ('service_id', 'Indéfini', 'Électricité'),
                                  ('implantation_id', 'Indéfinie', 'Aérienne')):
        box = dialog.findChild(QComboBox, field)
        assert box and box.currentText() == initial, (field, box and box.currentText())
        assert sum(box.itemText(i) == initial for i in range(box.count())) == 1
        box.setCurrentIndex(box.findText(label))
        assert box.currentText() == label
    settle()
    grab(dialog, 'reseau-creation')
    accept = dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok)
    assert accept.isEnabled(), selector.message.text()
    accept.click()
    settle()
    assert not dialog.isVisible(), selector.message.text()
    dialog.deleteLater()
    settle()
    assert layer.commitChanges(), layer.commitErrors()
    assert reader.execute("SELECT designation,nature_id,service_id,implantation_id FROM reseaux_equipements "
                          "WHERE id=?", (feature['id'],)).fetchone() == ('PYL-1', 'PYL', 'ELE', 'AER')


def vegetation(reader):
    from gemapi_qgis.patrimony_forms import ParentSelector
    from gemapi_qgis.form_relations import request_equal
    layers = [layer for layer in project.mapLayers().values()
              if QgsDataSourceUri(layer.source()).table() == 'vegetation']
    assert len(layers) == 4  # Catalogue et trois variantes spatiales.
    for layer in layers:
        idx = layer.fields().indexOf('invasive')
        assert idx >= 0 and layer.attributeDisplayName(idx) == 'Végétation invasive'
        assert layer.editorWidgetSetup(idx).type() == 'CheckBox'
        assert not layer.editorWidgetSetup(idx).config()['AllowNull']
        assert layer.defaultValueDefinition(idx).expression() == '0'
        assert not layer.defaultValueDefinition(idx).applyOnUpdate()
    layer = next(layer for layer in layers if any(f.hasGeometry() for f in layer.getFeatures()))
    shape = next(f.geometry() for f in layer.getFeatures() if f.hasGeometry())
    disorders = reader.execute("SELECT count(*) FROM desordres").fetchone()
    for create in (True, False):
        assert layer.startEditing()
        if create:
            feature = QgsVectorLayerUtils.createFeature(layer, shape)
            uid = feature['id']
        else:
            feature = next(layer.getFeatures(request_equal('id', uid)))
        dialog = iface.getFeatureForm(layer, feature)
        selector = dialog.findChild(ParentSelector)
        form = selector.form
        if create:
            form.setMode(QgsAttributeEditorContext.AddFeatureMode)
        dialog.show()
        settle()
        check = dialog.findChild(QCheckBox, 'invasive')
        assert check is not None and check.isEnabled() and check.isVisible()
        assert check.isChecked() != create
        group = dialog.findChild(QComboBox, 'famille_vegetation')
        if create:
            assert group.currentText() == 'Indéfini', group.currentText()
            group.setCurrentIndex(group.findText('Haie'))
            selector.family.setCurrentIndex(selector.family.findData('digues'))
            selector.parent_object.setCurrentIndex(1)
        assert group.currentText() == 'Haie'
        check.click()
        settle()
        assert form.currentFormFeature()['invasive'] == int(create)
        grab(dialog, 'vegetation-creation' if create else 'vegetation-modification')
        accept = dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok)
        assert accept.isEnabled(), selector.message.text()
        accept.click()
        settle()
        assert not dialog.isVisible(), (selector.message.text(), layer.dataProvider().errors())
        dialog.deleteLater()
        settle()
        assert layer.commitChanges(), layer.commitErrors()
        row = reader.execute(
            "SELECT designation,invasive,version FROM vegetation WHERE id=?", (uid,)).fetchone()
        assert row, (uid, layer.dataProvider().errors(), layer.commitErrors())
        name, flag, revision = row
        assert flag == int(create) and name.startswith('Haie-'), (name, flag)
        if create:
            initial = name, revision
        else:
            assert name == initial[0] and revision > initial[1]
        assert reader.execute("SELECT count(*) FROM desordres").fetchone() == disorders


def disorders(tool, reader):
    home = tool.show_surveillance()
    parent = ('digues', reader.execute('SELECT id FROM digues ORDER BY id LIMIT 1').fetchone()[0])
    form = home.launch('desordres', parent=parent)
    settle()
    category, kind = (form.attributes.fields[f] for f in ('categorie_desordre_id', 'type_desordre_id'))
    assert kind.count() == 1 and kind.currentText() == 'Indéfini'
    assert category.count() == 11
    for i in range(1, category.count()):
        category.setCurrentIndex(i)
        expected = reader.execute("SELECT libelle FROM types_desordre WHERE categorie_id=? AND code<>'IND' "
                                  "ORDER BY libelle,id", (category.currentData(),))
        assert [kind.itemText(j) for j in range(kind.count())] == ['Indéfini', *(r[0] for r in expected)]
        assert kind.currentText() == 'Indéfini'
        kind.setCurrentIndex(1)
    category.setCurrentIndex(category.findText('Végétation'))
    kind.setCurrentIndex(kind.findText('Végétation invasive'))
    assert kind.currentText() == 'Végétation invasive'
    form.geometry = QgsGeometry.fromWkt('POINT(850000 6500000)')
    grab(form, 'desordre-vegetation')
    form.save()
    assert form.committed, form.message.text()
    uid = form.uid
    close(form)
    query = "SELECT d.designation,t.code FROM desordres d JOIN types_desordre t ON t.id=d.type_desordre_id WHERE d.id=?"
    name, code = reader.execute(query, (uid,)).fetchone()
    assert name.startswith('VEI-') and code == 'VEI'
    edit = home.launch('desordres', uid=uid)
    category, kind = (edit.attributes.fields[f] for f in ('categorie_desordre_id', 'type_desordre_id'))
    assert kind.currentText() == 'Végétation invasive'
    category.setCurrentIndex(category.findText('Érosion interne'))
    assert kind.currentText() == 'Indéfini'
    kind.setCurrentIndex(kind.findText('Suintement'))
    grab(edit, 'desordre-suintement')
    edit.save()
    assert edit.committed, edit.message.text()
    close(edit)
    assert reader.execute(query, (uid,)).fetchone() == (name, 'SUI')
    observation = home.launch('observations', parent=('desordres', uid))
    settle()
    urgency = observation.attributes.fields['urgence_id']
    assert urgency.isVisible()
    urgency.setCurrentIndex(urgency.findData('RefUrgence:4'))
    observation.parent_selector.set_parent(parent)
    settle()
    assert urgency.isHidden() and urgency.currentData() == 'RefUrgence:4'
    assert 'Indéfini' in observation.attachment_note.text()
    observation.parent_selector.set_parent(('desordres', uid))
    assert urgency.isVisible() and urgency.currentData() == 'RefUrgence:4'
    assert not observation.attachment_note.isVisible()
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes) as confirmation:
        close(observation)
    assert confirmation.called
    home.close()
    settle()


def prestations(tool, reader):
    from gemapi_qgis.form_relations import request_equal
    key, = reader.execute("SELECT id FROM equipements_mesure LIMIT 1").fetchone()
    layer = layer_for('equipements_mesure')
    dialog = iface.getFeatureForm(layer, next(layer.getFeatures(request_equal('id', key))))
    dialog.show()
    settle()
    from qgis.PyQt import sip
    form = dialog.attributeForm()
    links = tool._forms_presentation.forms.get(sip.unwrapinstance(form), form)._gemapi_relations
    links.tabs.setCurrentWidget(links)
    links.family.setCurrentIndex(links.family.findData('prestations'))
    links.create.click()
    settle()
    close(dialog)
    for create, name in ((True, 'Création de mares'), (False, 'Indéfini')):
        if not create:
            tool.open_prestation(uid)
            settle()
        editor = tool.creation
        picker = editor.typeCombo
        if not create:
            assert picker.currentText() == 'Création de mares'
        picker.showPopup()
        settle()
        assert picker.entries.count() == 7
        families = [picker.entries.item(i).data(Qt.UserRole)[1] for i in range(7)]
        if create:
            grab(picker.popup, 'categories-prestation')
        for index, category in enumerate(families):
            picker._choose(picker.entries.item(index))
            expected = reader.execute("SELECT libelle FROM types_prestations WHERE categorie_id=? AND actif=1 "
                                      "ORDER BY libelle,id", (category,))
            assert [picker.entries.item(i).text() for i in range(1, picker.entries.count())] == [r[0] for r in expected]
            picker._choose(picker.entries.item(0))
        kind, family = reader.execute("SELECT id,categorie_id FROM types_prestations WHERE libelle=?", (name,)).fetchone()
        item = picker.entries.item(families.index(family))
        picker.entries.scrollToItem(item)
        QTest.mouseClick(picker.entries.viewport(), Qt.LeftButton, pos=picker.entries.visualItemRect(item).center())
        settle()
        if create:
            grab(picker.popup, 'types-prestation')
        item = picker.entries.findItems(name, Qt.MatchExactly)[0]
        picker.entries.scrollToItem(item)
        QTest.mouseClick(picker.entries.viewport(), Qt.LeftButton, pos=picker.entries.visualItemRect(item).center())
        assert picker.currentData() == kind
        if create:
            for field in (editor.prestataireCombo, editor.statutCombo, editor.technicienCombo):
                if not field.currentData():
                    field.setCurrentIndex(1)
            editor.intituleEdit.setText('Essai de prestation')
        editor.saveButton.click()
        settle()
        assert editor._save_completed, editor.statusLabel.text()
        if create:
            uid = editor.saved_prestation_id
        assert reader.execute("SELECT type_prestation_id,equipement_mesure_id FROM prestations WHERE id=?",
                              (uid,)).fetchone() == (kind, key)


def reports():
    from gemapi_qgis.report_dialog import ReportDialog
    dlg = ReportDialog(iface)
    dlg.show()
    settle()
    for family, count in (('prestations', 63), ('surveillance', 69)):
        dlg.familyCombo.setCurrentIndex(dlg.familyCombo.findData(family))
        settle()
        types = dlg.pickers['types']
        assert types.list.count() == count, (family, types.list.count(), count)
        items = [types.list.item(i) for i in range(count)]
        assert [item.text() for item in items if not item.isHidden()] == ['Indéfini']
        if family == 'prestations':
            types.browser.setCurrentIndex(types.browser.findText('Entretien'))
        else:
            categories = dlg.pickers['categories'].list
            degradation, = (categories.item(i) for i in range(categories.count())
                            if categories.item(i).data(Qt.UserRole) == 'RefCategorieDesordre:7')
            degradation.setCheckState(Qt.Checked)
            assert any(item.data(Qt.UserRole) == 'RefTypeDesordre:88' and not item.isHidden()
                       for item in items)
        visible = sum(not item.isHidden() for item in items)
        if family == 'prestations':
            assert visible == 16, visible
        else:
            assert 1 < visible <= 14
        selected = next(item for item in items if not item.isHidden() and item.text() != 'Indéfini')
        selected.setCheckState(Qt.Checked)
        types.search.setText('zzz')
        assert types.values() == (selected.data(Qt.UserRole),) and not selected.isHidden()
        types.search.clear()
        grab(dlg, 'filtres-' + family)
    close(dlg)


def sections(reader):
    from gemapi_qgis.secteurs import SectorDialog
    key, = reader.execute("SELECT id FROM digues WHERE designation='Digue des Prés'").fetchone()
    from qgis.gui import QgsMapMouseEvent
    from qgis.PyQt.QtCore import QEvent, QPoint
    from qgis.PyQt.QtWidgets import QPushButton
    layer = layer_for('digues')
    canvas = iface.mapCanvas()
    original_tool = canvas.mapTool()

    def geometry():
        return reader.execute('SELECT geom FROM digues WHERE id=?', (key,)).fetchone()[0]

    def opened():
        dialog = SectorDialog(iface, layer, key)
        dialog.show()
        settle()
        assert dialog.windowTitle().startswith('Gestion des tronçons')
        assert not any('tracé' in b.text() for b in dialog.findChildren(QPushButton))
        return dialog

    def bounds():
        return reader.execute("SELECT debut_m,fin_m FROM v_bornes_troncons WHERE digue_id=? "
                              "ORDER BY debut_m", (key,)).fetchall()

    def save(dialog):
        dialog.save()
        assert dialog.result() == dialog.Accepted, dialog.status.text()
        assert geometry() == initial
        spans = bounds()
        assert all(a < b and (a == spans[i-1][1] if i else a == 0) for i, (a, b) in enumerate(spans))
        if spans:
            assert spans[-1][1] == reader.execute('SELECT ST_Length(geom) FROM digues WHERE id=?',
                                                  (key,)).fetchone()[0]
        settle()

    def click(dialog, distance, move=False):
        if move:
            dialog.move_boundary()
        else:
            dialog.split()
        tool = canvas.mapTool()
        assert tool is dialog.capture and not dialog.isVisible()
        point = dialog.shape.interpolate(distance).asPoint()
        event = QgsMapMouseEvent(canvas, QEvent.MouseButtonRelease, QPoint(), Qt.LeftButton)
        event.setMapPoint(point)
        tool.canvasMoveEvent(event)
        tool.canvasReleaseEvent(event)
        assert canvas.mapTool() is original_tool and dialog.isVisible()
        assert geometry() == initial

    initial = geometry()
    before = bounds()
    dialog = opened()
    table = dialog.table
    assert table.rowCount() == 3
    table.setCurrentCell(1, 0)
    dialog.remove_sector()
    assert table.rowCount() == 2 and dialog.start_at(1) == 875
    click(dialog, 376.123456)
    assert abs(dialog.start_at(1) - 376.123456) < 1e-7 and table.item(1, 0).text() == '376'
    click(dialog, 875)
    assert table.rowCount() == 3 and dialog.status.text()
    click(dialog, 980, move=True)
    assert dialog.status.text() and dialog.start_at(1) < 875
    click(dialog, 450.123456, move=True)
    assert dialog.preview.numberOfVertices() >= 2
    grab(dialog, 'bornes')
    dialog.split()
    dialog.capture.cancel()
    dialog.reject()
    settle()
    assert geometry() == initial and bounds() == before

    dialog = opened()
    dialog.table.setCurrentCell(1, 0)
    dialog.remove_sector()
    save(dialog)
    assert bounds()[1][0] == 875
    dialog = opened()
    click(dialog, 376.123456)
    exact = dialog.start_at(1)
    save(dialog)
    assert bounds()[1][0] == exact
    # La valeur arrondie affichée ne doit jamais être rescannée à l’ouverture.
    dialog = opened()
    assert dialog.start_at(1) == exact
    table = dialog.table
    idx = table.model().index(1, 0)
    editor = QLineEdit(table)
    delegate = table.itemDelegateForColumn(0)
    delegate.setEditorData(editor, idx)
    assert float(editor.text().replace(',', '.')) == exact
    delegate.setModelData(editor, table.model(), idx)
    assert dialog.start_at(1) == exact
    editor.setText('376')
    delegate.setModelData(editor, table.model(), idx)
    assert dialog.start_at(1) == 376
    editor.setText('376,1234567')
    delegate.setModelData(editor, table.model(), idx)
    assert dialog.start_at(1) == 376.1234567
    dialog.reject()
    settle()
    assert bounds()[1][0] == exact
    dialog = opened()
    save(dialog)
    assert bounds()[1][0] == exact
    dialog = opened()
    dialog.table.setCurrentCell(1, 0)
    click(dialog, 410.32, move=True)
    assert abs(dialog.start_at(1) - 410.32) < 1e-7
    dialog.table.item(1, 0).setText("450")
    assert float(dialog.table.item(0, 1).text()) == 450
    save(dialog)
    assert bounds()[:2] == [(0, 450), (450, 875)]
    dialog = SectorDialog(iface, layer, key, edit_trace=True)
    dialog.show()
    dialog.change_trace(reader.execute('SELECT AsBinary(ST_Reverse(geom)) FROM digues WHERE id=?',
                                       (key,)).fetchone()[0])
    dialog.save()
    assert dialog.confirm.isVisible() and 'revalidation' in dialog.status.text()
    dialog.reject()
    assert geometry() == initial
    key, = reader.execute("SELECT id FROM digues WHERE NOT EXISTS (SELECT 1 FROM troncons_virtuels "
                          "WHERE digue_id=digues.id) ORDER BY id LIMIT 1").fetchone()
    initial = geometry()
    dialog = opened()
    length = dialog.shape.length()
    click(dialog, length * 0.63)
    click(dialog, length * 0.18)
    assert dialog.table.rowCount() == 3 and dialog.start_at(0) == 0
    save(dialog)
    assert len(bounds()) == 3
    for remaining in (2, 1, 0):
        dialog = opened()
        dialog.table.setCurrentCell(0, 0)
        dialog.remove_sector()
        save(dialog)
        assert len(bounds()) == remaining


def run():
    try:
        step('Ouverture du projet')
        from gemapi_qgis.session_data import set_local_author
        from gemapi_qgis.spatialite import connect
        folder = out / 'Montagny de recette'
        assert project.read(str(folder / 'prestations_demo.qgz'))
        settle()
        tool = utils.plugins['gemapi_qgis']
        report['desktop'] = utils.pluginMetadata('gemapi_qgis', 'version')
        with closing(connect(folder / 'montagny.sqlite', readonly=True)) as reader:
            actor, = reader.execute('SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1').fetchone()
            set_local_author(reader.path, actor)
            step('Tronçons')
            sections(reader)
            step('Réseaux et équipements')
            networks(reader)
            step('Désordres')
            disorders(tool, reader)
            step('Prestations')
            prestations(tool, reader)
            step('Rapports')
            reports()
            step('Végétation')
            vegetation(reader)
            assert not reader.execute('SELECT * FROM _ecriture').fetchall()
            assert not reader.execute('PRAGMA foreign_key_check').fetchall()
            assert reader.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert not errors, errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False), encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + repr(errors), encoding='utf-8')
    finally:
        for layer in project.mapLayers().values():
            if layer.isEditable():
                layer.rollBack()
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
