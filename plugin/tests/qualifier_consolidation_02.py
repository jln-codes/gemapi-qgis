"""Qualification native de la conservation du contexte et des nouvelles entités collées."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import traceback

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QAbstractButton, QDialogButtonBox, QTabWidget
from qgis.core import QgsFeature, QgsGeometry, QgsDataSourceUri, QgsVectorLayer
from qgis import utils

from qualifier_formulaires_02 import errors, iface, monitor, project, out, settle, step, QTimer, report
from gemapi_qgis.patrimony_forms import ParentSelector
from gemapi_qgis.session_data import set_local_author
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance import active_editors


def spatial_layer(table, column=None):
    return next(layer for layer in project.mapLayers().values()
                if layer.providerType() == 'spatialite'
                and QgsDataSourceUri(layer.source()).table() == table
                and (column is None or QgsDataSourceUri(layer.source()).geometryColumn() == column))


def edit_hidden_form():
    layer = spatial_layer('qgis_desordres_effectifs_points')
    features = list(layer.getFeatures())[:3]
    assert len(features) == 3
    iface.setActiveLayer(layer)
    layer.selectByIds([feature.id() for feature in features])
    dialog = iface.getFeatureForm(layer, features[0])
    dialog.show()
    settle()
    form = dialog.attributeForm()
    tabs = form.findChild(QTabWidget)
    page = tabs.currentWidget() if tabs else None
    extent = iface.mapCanvas().extent()
    dialog.findChild(QAbstractButton, 'gemapi_edit_in_extension').click()
    editor, = active_editors()
    assert not dialog.isVisible()
    comment = 'Correction fictive des attributs de la fiche masquée'
    editor.attributes.fields['commentaire'].setPlainText(comment)
    editor.save()
    settle()
    assert editor.committed, editor.message.text()
    editor.reject()
    settle()
    assert dialog.isVisible() and form.feature()['commentaire'] == comment
    if tabs:
        assert tabs.currentWidget() is page
    assert {str(f['id']) for f in layer.getSelectedFeatures()} == {str(f['id']) for f in features}
    assert iface.activeLayer() is layer and iface.mapCanvas().extent() == extent
    dialog.reject()
    dialog.deleteLater()
    settle()
    report['fiche_masquee'] = 'Attributs enregistrés, onglet conservé, trois objets toujours sélectionnés'


def fix_pasted_features(count):
    windows = [window for window in QApplication.topLevelWidgets()
               if not sip.isdeleted(window) and window.isVisible() and window.inherits('QgsFixAttributeDialog')]
    if not windows:
        return 0
    window, = windows
    corrected = 0
    for _ in range(count):
        selector = window.findChild(ParentSelector)
        assert selector.family.isEnabled()
        for button in window.findChildren(QAbstractButton):
            if any(word in button.text().casefold() for word in ('quel moyen', 'paste anyway',
                                                                  'incluant les invalides', 'including invalid')):
                assert not button.isVisible() and not button.isEnabled()
        selector.family.setCurrentIndex(selector.family.findData('digues'))
        selector.parent_object.setCurrentIndex(1)
        settle()
        buttons = window.findChild(QDialogButtonBox)
        apply = buttons.button(QDialogButtonBox.Ok)
        assert apply.isEnabled(), selector.message.text()
        apply.click()
        settle()
        corrected += 1
        if sip.isdeleted(window) or not window.isVisible():
            return corrected
    raise AssertionError('La correction native du lot reste ouverte.')


def paste(origin, target, originals, actor):
    existing = {str(f['id']) for f in target.getFeatures()}
    origin.selectByIds([feature.id() for feature in originals])
    iface.setActiveLayer(origin)
    iface.actionCopyFeatures().trigger()
    iface.setActiveLayer(target)
    assert target.startEditing()
    iface.actionPasteFeatures().trigger()
    QTest.qWait(120)
    corrected = fix_pasted_features(len(originals))
    assert target.commitChanges(), target.commitErrors()
    copies = [f for f in target.getFeatures() if str(f['id']) not in existing]
    assert len(copies) == len(originals)
    if origin is not target:
        assert corrected == len(originals)
    copied_ids = {f['id'] for f in copies}
    assert len(copied_ids) == len(copies)
    assert all(f['version'] == 1 and f['cree_par'] == actor and f['digue_id'] for f in copies)
    assert sorted(f.geometry().asWkt() for f in originals) == sorted(f.geometry().asWkt() for f in copies)
    if origin.providerType() == 'spatialite':
        assert not copied_ids.intersection(f['id'] for f in originals)
        assert not {f['cree_le'] for f in copies}.intersection(f['cree_le'] for f in originals)
    settle()
    return copies


def contribution(database):
    with closing(connect(database, readonly=True)) as reader:
        uid, = reader.execute(
            "SELECT prestation_id FROM v_prestations_objets WHERE famille='desordres' LIMIT 1").fetchone()
    plugin = utils.plugins['gemapi_qgis']
    plugin.open_prestation(uid)
    settle()
    form = plugin.creation
    panel = form.sources
    panel.switch(panel.LINKED)
    original_links = set(panel.selected)
    rows = [panel.tree.topLevelItem(group).child(row)
            for group in range(panel.tree.topLevelItemCount())
            for row in range(panel.tree.topLevelItem(group).childCount())]
    item = next(row for row in rows if row.data(0, Qt.UserRole)[0] == 'desordres')
    key = item.data(0, Qt.UserRole)
    remaining = set(panel.contributors) - {key}
    panel.measures.setText('Aperçu avant modification')
    item.setCheckState(1, Qt.Unchecked)
    assert panel.contributors == remaining and form.draft.contributors == remaining
    assert panel.measures.text() == '' and panel.count.text().endswith(f'{len(remaining)} source(s)')
    assert set(panel.selected) == original_links and form.draft.selected == original_links
    item.setCheckState(1, Qt.Checked)
    assert panel.contributors == remaining | {key} and form.draft.contributors == panel.contributors
    assert panel.count.text().endswith(f'{len(remaining) + 1} source(s)')
    plugin._dispose_creation()
    settle()
    report['emprise_prestation'] = 'Contribution modifiable dans la liste principale, liens conservés'


def run():
    try:
        root = out / 'Montagny de recette'
        assert project.read(str(root / 'prestations_demo.qgz'))
        database = root / 'montagny.sqlite'
        with closing(connect(database, readonly=True)) as reader:
            actor, = reader.execute('SELECT id FROM techniciens WHERE actif LIMIT 1').fetchone()
            dependencies = [reader.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                            for table in ('observations', 'photos')]
        set_local_author(database, actor)
        step('Modification depuis la fiche native masquée')
        edit_hidden_form()
        vegetation = spatial_layer('vegetation', 'geom_polygones')
        ouvrages = spatial_layer('ouvrages_particuliers', 'geom_polygones')
        external = QgsVectorLayer('MultiPolygon?crs=EPSG:2154', 'Source fictive', 'memory')
        features = []
        for x in (830000, 830020):
            feature = QgsFeature(external.fields())
            feature.setGeometry(QgsGeometry.fromWkt(f'MULTIPOLYGON((({x} 6500000,{x+5} 6500000,{x+5} 6500005,{x} 6500000)))'))
            features.append(feature)
        assert external.dataProvider().addFeatures(features)[0]
        project.addMapLayer(external)
        fixtures = list(external.getFeatures())
        for count in (1, 2):
            step(f'Collages natifs par lot de {count}')
            copies = paste(external, vegetation, fixtures[:count], actor)
            duplicates = paste(vegetation, vegetation, copies, actor)
            paste(vegetation, ouvrages, duplicates, actor)
        with closing(connect(database, readonly=True)) as reader:
            assert [reader.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                    for table in ('observations', 'photos')] == dependencies
        report['collages'] = 'Simples et multiples, externes, intraclasse et entre familles, sans duplication des dépendances'
        step('Contributions depuis la liste principale de la prestation')
        contribution(database)
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc())
    finally:
        QTimer.singleShot(100, finish)


def finish():
    try:
        step('Fermer la copie de Montagny avant de quitter QGIS')
        # Le projet de recette est jetable. Sa fermeture annule les mises à
        # jour différées des mises en page avant le contrôle de sortie de QGIS.
        project.setDirty(False)
        assert iface.newProject(False)
        settle()
        assert not project.mapLayers()
        monitor()
        assert not errors and not report['demandes_python'], errors
        if not (out/'echec.txt').exists():
            (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False))
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc())
    finally:
        project.setDirty(False)
        iface.actionExit().trigger()


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
