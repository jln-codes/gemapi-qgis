"""Parcours des cartes automatiques dans QGIS Desktop, avec une base jetable."""
from contextlib import closing
import json
import os
from pathlib import Path
import traceback
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QMessageBox, QDialog
from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsGeometry, QgsLayoutExporter,
                       QgsLayoutItem, QgsLayoutItemPage, QgsLegendRenderer, QgsProject,
                       QgsRectangle, QgsVectorLayerUtils)
from qgis import utils
from qgis.utils import iface

from gemapi_qgis.native_layouts import PREFIX, PRINT_DIKE_ID, STRUCTURING, managed, scopes
from gemapi_qgis.project_service import create_project
from gemapi_qgis.session_data import set_local_author
from gemapi_qgis.spatialite import EDITION, connect, create_technician
from gemapi_qgis.surveillance import refresh
from gemapi_qgis.surveillance_data import save

out = Path(os.environ['GEMAPI_FORM02'])
project = QgsProject.instance()
plugin = None
manager = project.layoutManager()
dialogs = []


def note(message):
    with (out / 'etapes.txt').open('a') as stream:
        print(message, file=stream)


def settle(predicate):
    for _ in range(120):
        QgsApplication.processEvents()
        if predicate():
            return
        QTest.qWait(100)
    raise AssertionError('État attendu non atteint après les signaux QGIS.')


def layouts():
    return {layout.customProperty(PREFIX + 'key'): layout for layout in manager.printLayouts()
            if managed(layout)}


def identities():
    return {key: layout.itemById('Carte').uuid() for key, layout in layouts().items()}


def read(path):
    project.setDirty(False)
    assert iface.newProject(False)
    note("Projet précédent fermé")
    assert project.read(str(path))
    note("QGZ lu")
    settle(lambda: plugin.context is not None and plugin.context.path == path.with_suffix('.sqlite')
           or plugin.context is not None and plugin.context.path == path.parent / 'montagny.sqlite')
    assert plugin.layouts_action.isEnabled()
    QTest.qWait(300)


def expected(path):
    with closing(connect(path, readonly=True)) as db:
        return {scope.key: scope for scope in scopes(db)}


def check_layouts(path):
    wanted = expected(path)
    settle(lambda: layouts().keys() == wanted.keys() and all(
        layouts()[key].itemById('Titre').text() == scope.title for key, scope in wanted.items()))
    for key, scope in wanted.items():
        layout = layouts()[key]
        sheet = layout.pageCollection().pages()[0].pageSize()
        extent = QgsRectangle(*scope.bounds)
        assert (sheet.width(), sheet.height()) == ((297, 420) if extent.height() > extent.width() else (420, 297))
        for item in layout.items():
            if isinstance(item, QgsLayoutItem) and not isinstance(item, QgsLayoutItemPage):
                point, size = item.positionWithUnits(), item.sizeWithUnits()
                assert point.x() >= 10 and point.y() >= 10, (key, item.id(), point)
                assert point.x() + size.width() <= sheet.width() - 10 + 0.001, (key, item.id(), size)
                assert point.y() + size.height() <= sheet.height() - 10 + 0.001, (key, item.id(), size)
        frame = layout.itemById('Carte')
        assert frame.extent().contains(extent)
        assert frame.keepLayerSet()
        assert not any('prestations' in layer.source().lower() for layer in frame.layers())
        legend = layout.itemById('Légende')
        assert legend.linkedMap() == frame and legend.legendFilterByMapEnabled()
        assert not any('prestations' in node.layer().source().lower() for node in legend.model().rootGroup().findLayers())
        assert not layout.itemById('Nord').isMissingImage()
        assert layout.itemById('Échelle').linkedMap() == frame
    return wanted


def render(layout, label):
    frame = layout.itemById('Carte')
    layers = frame.layers()
    # Qualification locale reproductible, le fond distant est indisponible
    # dans le profil de recette. Les autres couches et la légende sont réelles.
    frame.setLayers([layer for layer in layers if layer.providerType() != 'wms'])
    settings = QgsLayoutExporter.ImageExportSettings()
    settings.dpi = 110
    try:
        assert QgsLayoutExporter(layout).exportToImage(str(out / f'{label}.png'), settings) == QgsLayoutExporter.Success
        if label == 'montagny-territoire-ensemble':
            pdf = QgsLayoutExporter.PdfExportSettings()
            assert QgsLayoutExporter(layout).exportToPdf(str(out / (label + '.pdf')), pdf) == QgsLayoutExporter.Success
        legend = layout.itemById('Légende')
        need = QgsLegendRenderer(legend.model(), legend.legendSettings()).minimumSize()
        assert need.width() <= legend.sizeWithUnits().width() + 1 and need.height() <= legend.sizeWithUnits().height() + 1, (label, need, legend.sizeWithUnits())
    finally:
        frame.setLayers(layers)


def layer(table, geometry=None):
    selected = [item for item in project.mapLayers().values() if item.providerType() == 'spatialite'
                and QgsDataSourceUri(item.source()).table() == table
                and (geometry is None or QgsDataSourceUri(item.source()).geometryColumn() == geometry)]
    assert len(selected) == 1, (table, selected)
    return selected[0]


def add(target, designation, wkt=None, **attributes):
    geometry = QgsGeometry.fromWkt(wkt) if wkt else QgsGeometry()
    values = {'designation': designation, 'date_debut': '2026-12-20', **attributes}
    feature = QgsVectorLayerUtils.createFeature(target, geometry, {target.fields().indexOf(k): v for k, v in values.items()})
    assert target.addFeature(feature), (target.name(), target.dataProvider().errors())
    return str(feature['id'])


def feature(target, uid):
    return next(f for f in target.getFeatures() if f['id'] == uid)


def commit(anchor):
    assert anchor.commitChanges(), anchor.commitErrors()
    QTest.qWait(300)


def legacy_copy(source, destination):
    with ZipFile(source) as archive, ZipFile(destination, 'w') as result:
        for item in archive.infolist():
            data = archive.read(item)
            if item.filename.endswith('.qgs'):
                root = ET.fromstring(data)
                root.find('Layouts').clear()
                layers = root.find('projectlayers')
                private = layers.find(f'maplayer[id="{PRINT_DIKE_ID}"]')
                if private is not None:
                    layers.remove(private)
                data = ET.tostring(root, encoding='utf-8')
            result.writestr(item, data)


def exercise():
    global plugin
    note('Démarrage du parcours')
    plugin = utils.plugins['gemapi_qgis']
    iface.mapCanvas().freeze(True)
    demo = out / 'Montagny de recette' / 'prestations_demo.qgz'
    db_path = demo.parent / 'montagny.sqlite'
    note("Lecture de Montagny")
    read(demo)
    note("Montagny chargé")
    wanted = check_layouts(db_path)
    assert len(wanted) == 17
    allowed = {'systemes', 'ah', 'territoire'} | {family for family, (root, _) in STRUCTURING.items() if root is None}
    assert {key.split('/')[0] for key in wanted} == allowed
    assert {key for key in wanted if key.startswith('territoire/')} == {
        'territoire/systemes', 'territoire/ah', 'territoire/ensemble'}
    assert project.mapLayer(PRINT_DIKE_ID).readOnly()
    assert project.layerTreeRoot().findLayer(PRINT_DIKE_ID) is None
    for group in ('territoire/systemes', 'territoire/ah', 'territoire/ensemble', 'systemes', 'ah',
                  *(family for family, (root, _) in STRUCTURING.items() if root is None)):
        key = group if group in wanted else next(key for key in wanted if key.startswith(group + '/'))
        render(layouts()[key], 'montagny-' + group.replace('/', '-'))
    note('Démonstration A3 et légendes natives rendues')
    legacy = demo.with_name('Projet 924 existant.qgz')
    legacy_copy(demo, legacy)
    read(legacy)
    check_layouts(db_path)
    note('Projet 924 existant activé sans reconstruction')
    # Reconstituer les métadonnées des cartes individuelles 0.9.54,
    # y compris celles héritées par une copie personnelle renommée.
    obsolete = {}
    for key, scope in wanted.items():
        if key.split('/')[0] not in ('systemes', 'ah'):
            continue
        for member, _, _ in scope.members:
            name = 'Ancienne carte ' + member
            old = manager.duplicateLayout(layouts()[key], name)
            old.setCustomProperty(PREFIX + 'key', member)
            old.setCustomProperty(PREFIX + 'name', name)
            obsolete[member] = old
    assert len(obsolete) == (21 if EDITION == 'gemapi' else 26)
    personal = manager.duplicateLayout(next(iter(obsolete.values())), 'Ancienne carte personnalisée')
    personal.itemById('Titre').setText('Ancien titre personnalisé')
    personal_uuid = personal.itemById('Carte').uuid()
    stored = identities()
    assert project.write()
    read(legacy)
    check_layouts(db_path)
    assert identities() == {key: stored[key] for key in wanted}
    personal = manager.layoutByName('Ancienne carte personnalisée')
    assert personal.itemById('Titre').text() == 'Ancien titre personnalisé'
    assert personal.itemById('Carte').uuid() == personal_uuid
    assert all(manager.layoutByName('Ancienne carte ' + key) is None for key in obsolete)
    assert project.write()
    read(legacy)
    check_layouts(db_path)
    assert manager.layoutByName('Ancienne carte personnalisée').itemById('Carte').uuid() == personal_uuid
    note('Anciennes cartes automatiques retirées à l’ouverture, copie renommée préservée')

    fresh = create_project('Projet vierge', out)
    path = fresh.with_suffix('.sqlite')
    with closing(connect(path)) as db:
        actor = create_technician(db, 'Recette cartographique')
    set_local_author(path, actor)
    read(fresh)
    assert not layouts()
    se, ah, digue = layer('systemes'), layer('ah'), layer('digues', 'geom')
    assert se.startEditing()
    se_id = add(se, 'SE de qualification')
    commit(se)
    assert not layouts()
    assert se.startEditing()
    a = add(digue, 'Digue horizontale', 'LINESTRING(850000 6500000,850600 6500000)', systeme_endiguement_id=se_id)
    b = add(digue, 'Digue verticale', 'LINESTRING(850000 6500000,850000 6500200)', systeme_endiguement_id=se_id)
    assert not layouts()
    commit(se)
    check_layouts(path)
    assert set(layouts()) == {f'systemes/{se_id}', 'territoire/systemes', 'territoire/ensemble'}
    saved_se = identities()
    note('Création native du SE et des deux digues, trois cartes')
    assert ah.startEditing()
    ah_id = add(ah, 'AH de qualification')
    commit(ah)
    assert identities() == saved_se
    assert ah.startEditing()
    ouvrage = layer('ah_ouvrage', 'geom')
    stockage = layer('ah_stockage', 'geom')
    section = layer('ah_sections', 'geom_reference')
    ouvrage_id = add(ouvrage, 'Ouvrage AH', 'LINESTRING(851000 6500300,851000 6500500)', ah_id=ah_id)
    add(stockage, 'Zone de stockage AH', 'POLYGON((851000 6500000,851200 6500000,851200 6500300,851000 6500000))', ah_id=ah_id)
    add(section, 'Cours d’eau AH', 'LINESTRING(850900 6500000,851100 6500000)', ah_id=ah_id)
    commit(ah)
    check_layouts(path)
    assert len(layouts()) == 5
    if 'milieux_naturels' in STRUCTURING:
        natural = layer('milieux_naturels', 'geom')
        assert natural.startEditing()
        natural_id = add(natural, 'Patrimoine naturel', 'MULTIPOLYGON(((850100 6501000,850110 6501000,850110 6501020,850100 6501000)))')
        commit(natural)
        check_layouts(path)
        assert f'milieux_naturels/{natural_id}' in layouts()
        assert natural.startEditing()
        assert natural.deleteFeature(feature(natural, natural_id).id())
        commit(natural)
        check_layouts(path)
        assert len(layouts()) == 5
    assert all(identities()[key] == value for key, value in saved_se.items() if key != 'territoire/ensemble')
    note('Création native AH et ses trois structurants, cinq cartes')
    before = identities()
    layouts()[f'systemes/{se_id}'].itemById('Titre').setFontColor(QColor("#245F35"))
    assert digue.startEditing()
    assert digue.changeGeometry(feature(digue, a).id(), QgsGeometry.fromWkt('LINESTRING(850000 6500000,850000 6501200)'))
    commit(digue)
    settle(lambda: layouts()[f'systemes/{se_id}'].pageCollection().pages()[0].pageSize().height() == 420)
    assert identities()[f'systemes/{se_id}'] == before[f'systemes/{se_id}']
    assert layouts()[f'systemes/{se_id}'].itemById('Titre').fontColor() == QColor('#245F35')
    check_layouts(path)
    assert identities()[f'ah/{ah_id}'] == before[f'ah/{ah_id}']
    assert digue.startEditing()
    assert digue.changeAttributeValue(feature(digue, b).id(), digue.fields().indexOf('designation'), 'Annulation')
    assert digue.rollBack()
    QTest.qWait(300)
    check_layouts(path)
    assert digue.startEditing()
    assert digue.changeAttributeValue(feature(digue, b).id(), digue.fields().indexOf('designation'), 'Digue renommée')
    commit(digue)
    check_layouts(path)
    assert identities() == before
    assert 'SE de qualification' in layouts()[f'systemes/{se_id}'].name()
    # Une géométrie effective de désordre héritée directement ou via un composant.
    before = identities()
    with closing(connect(path, actor)) as db:
        direct, _ = save(db, 'desordres', {'date_debut': '2026-12-20'}, ('digues', a))
        refresh(db, {'desordres'})
    QTest.qWait(300)
    assert identities() == before
    assert any(f['id'] == direct for f in layer('qgis_desordres_effectifs_lignes', 'geom_effective').getFeatures())
    vegetation = layer('vegetation', 'geom_points')
    with closing(connect(path, readonly=True)) as db:
        family, = db.execute('SELECT id FROM familles_vegetation ORDER BY id LIMIT 1').fetchone()
    assert vegetation.startEditing()
    component = add(vegetation, 'Élément secondaire', 'MULTIPOINT((850000 6500100))',
                    digue_id=a, famille_vegetation=family)
    commit(vegetation)
    assert identities() == before
    with closing(connect(path, actor)) as db:
        indirect, _ = save(db, 'desordres', {'date_debut': '2026-12-20'}, ('vegetation', component))
        refresh(db, {'desordres'})
    QTest.qWait(300)
    assert identities() == before
    assert any(f['id'] == indirect for f in layer('qgis_desordres_effectifs_points', 'geom_effective').getFeatures())
    render(layouts()[f'systemes/{se_id}'], 'digue-apres-desordres')
    note('Emprise et orientation modifiées, annulation et désordres directs/indirects')
    # Transférer et supprimer le second enfant, sans affecter l’AH.
    assert se.startEditing()
    other = add(se, 'SE de transfert')
    assert digue.changeAttributeValue(feature(digue, b).id(), digue.fields().indexOf('systeme_endiguement_id'), other)
    commit(se)
    check_layouts(path)
    assert f'systemes/{other}' in layouts()
    assert digue.startEditing()
    assert digue.deleteFeature(feature(digue, b).id())
    commit(digue)
    check_layouts(path)
    assert f'systemes/{other}' not in layouts() and f'digues/{b}' not in layouts()
    assert ah.startEditing()
    other_ah = add(ah, 'AH de transfert')
    assert ouvrage.changeAttributeValue(feature(ouvrage, ouvrage_id).id(), ouvrage.fields().indexOf('ah_id'), other_ah)
    commit(ah)
    check_layouts(path)
    assert f'ah/{other_ah}' in layouts()
    assert ouvrage.startEditing()
    assert ouvrage.changeGeometry(feature(ouvrage, ouvrage_id).id(), QgsGeometry.fromWkt('LINESTRING(851000 6500300,852000 6500300)'))
    commit(ouvrage)
    check_layouts(path)
    assert layouts()[f'ah/{other_ah}'].pageCollection().pages()[0].pageSize().width() == 420
    assert ouvrage.startEditing()
    assert ouvrage.deleteFeature(feature(ouvrage, ouvrage_id).id())
    commit(ouvrage)
    check_layouts(path)
    assert f'ah/{ah_id}' in layouts() and f'ah/{other_ah}' not in layouts()
    assert f'ah_ouvrage/{ouvrage_id}' not in layouts()
    note('Transfert et suppression natifs SE et AH')
    auto = layouts()[f'systemes/{se_id}']
    copy = manager.duplicateLayout(auto, 'Carte personnelle')
    copy.itemById('Titre').setText('Titre personnalisé')
    custom_map = copy.itemById('Carte').uuid()
    old = manager.duplicateLayout(auto, 'Ancienne carte de digue')
    old.setCustomProperty(PREFIX + 'name', old.name())
    old.setCustomProperty(PREFIX + 'key', f'digues/{a}')
    old_copy = manager.duplicateLayout(old, 'Copie ancienne digue')
    old_copy.itemById('Titre').setText('Ancienne digue personnalisée')
    auto.itemById('Titre').setText('Titre endommagé')
    manager.removeLayout(layouts()['territoire/ensemble'])
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes) as confirm:
        plugin.layouts_action.trigger()
        assert confirm.call_count == 1
    check_layouts(path)
    assert manager.layoutByName('Ancienne carte de digue') is None
    assert manager.layoutByName('Copie ancienne digue') is old_copy
    assert old_copy.itemById('Titre').text() == 'Ancienne digue personnalisée'
    assert manager.layoutByName('Carte personnelle') is copy
    assert copy.itemById('Titre').text() == 'Titre personnalisé' and copy.itemById('Carte').uuid() == custom_map
    before = identities()
    assert project.write()
    read(fresh)
    check_layouts(path)
    assert identities() == before
    assert manager.layoutByName('Carte personnelle').itemById('Titre').text() == 'Titre personnalisé'
    assert manager.layoutByName('Copie ancienne digue').itemById('Titre').text() == 'Ancienne digue personnalisée'
    note('Restauration, copie personnelle et réouverture QGZ')
    assert not dialogs, dialogs
    return {'qgis': Qgis.QGIS_VERSION, 'edition': EDITION, 'demo': len(wanted), 'cartes_finales': len(layouts())}


def run():
    try:
        result = exercise()
        (out / 'resultat.json').write_text(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception:
        (out / 'echec.txt').write_text(traceback.format_exc())
    finally:
        for item in project.mapLayers().values():
            if hasattr(item, 'isEditable') and item.isEditable():
                item.rollBack()
        project.setDirty(False)
        QTimer.singleShot(500, iface.actionExit().trigger)


def monitor():
    widget = QApplication.activeModalWidget()
    if isinstance(widget, QDialog):
        dialogs.append(widget.windowTitle())
        note('Dialogue modal : ' + widget.windowTitle())
        widget.reject()


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(200)
QTimer.singleShot(1000, run)
