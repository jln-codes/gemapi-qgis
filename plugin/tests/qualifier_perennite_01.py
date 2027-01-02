"""Recette QGIS Desktop du maître et du dérivé, depuis le ZIP de chaque édition."""
from contextlib import closing
from collections import Counter
import json
import os
from pathlib import Path
import sqlite3
import traceback
from unittest.mock import patch
from urllib.parse import parse_qsl
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QDialog, QFileDialog, QMessageBox
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsFeature, QgsGeometry, QgsLayerTreeGroup,
                       QgsLayoutExporter, QgsLayoutItemMap, QgsLayoutPoint, QgsLayoutSize, QgsPrintLayout,
                       QgsProject, QgsRasterLayer, QgsReadWriteContext, QgsRectangle, QgsRelation, QgsRelationContext,
                       QgsVectorFileWriter, QgsVectorLayer)
from qgis.utils import iface, plugins

from plugin.tools.projet_qgis import archive, canonical, digest

out = Path(os.environ["GEMAPI_FORM02"])
project = QgsProject.instance()


def settle():
    for _ in range(10):
        QgsApplication.processEvents()
        QTest.qWait(50)


def clear():
    project.setDirty(False)
    assert iface.newProject(True)
    settle()


def open_project(path, *, via_extension=False):
    from gemapi_qgis.project_open import open_in_qgis

    clear()
    assert open_in_qgis(iface, path) if via_extension else iface.addProject(str(path))
    settle()


def layer_for(table):
    from gemapi_qgis.project_context import canonical_layer

    return next(layer for layer in project.mapLayers().values()
                if layer.providerType() == 'spatialite' and QgsDataSourceUri(layer.source()).table() == table
                and canonical_layer(layer, project))


def rewrite(path, callback):
    doc = archive(path)
    callback(doc['root'])
    with ZipFile(path, 'w') as destination:
        destination.comment = doc['comment']
        for info, data in doc['members']:
            destination.writestr(info, ET.tostring(doc['root'], encoding='utf-8')
                                 if info.filename == doc['name'] else data)


def database_contents(path):
    """Comparer toutes les données et le schéma, hors statistiques du fournisseur QGIS."""
    from gemapi_qgis.spatialite import connect

    caches = {'geometry_columns_statistics', 'views_geometry_columns_statistics',
              'geometry_columns_field_infos', 'views_geometry_columns_field_infos',
              'views_geometry_columns_auth'}
    with closing(connect(path, readonly=True)) as db:
        result = {'schema': db.execute('SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY name').fetchall()}
        for schema, name, kind, _, without_rowid, _ in db.execute('PRAGMA table_list'):
            if schema != 'main' or kind not in ('table', 'shadow') or name in caches or name == 'sqlite_schema':
                continue
            fields = '*' if without_rowid else 'rowid,*'
            table = '"' + name.replace('"', '""') + '"'
            result[name] = Counter(db.execute(f'SELECT {fields} FROM {table}'))
        return result


def group_contract(root):
    def group(node):
        return [node.get('name'), [group(child) if child.tag == 'layer-tree-group' else child.get('id')
                                  for child in node if child.tag in ('layer-tree-group', 'layer-tree-layer')]]
    return [group(node) for node in root.findall('layer-tree-group/layer-tree-group')]


def personal_layers(demo):
    gpkg = demo / 'analyses-personnelles.gpkg'
    result = []
    for i, (name, definition) in enumerate((
        ('sites', 'Point?crs=EPSG:2154&field=code:integer'),
        ('visites', 'None?field=site:integer'),
    )):
        memory = QgsVectorLayer(definition, name, 'memory')
        feature = QgsFeature(memory.fields())
        feature.setAttributes([1])
        if i == 0:
            feature.setGeometry(QgsGeometry.fromWkt('POINT(849100 6499800)'))
        assert memory.dataProvider().addFeatures([feature])[0]
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = 'GPKG'
        options.layerName = name
        if i:
            options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
        assert QgsVectorFileWriter.writeAsVectorFormatV3(memory, str(gpkg), project.transformContext(), options)[0] == QgsVectorFileWriter.NoError
        layer = QgsVectorLayer(f'{gpkg}|layername={name}', name.capitalize(), 'ogr')
        assert layer.isValid()
        result.append(layer)
    return result


def derived_state(path, digue_id, parent_id, child_id, *, export=False):
    from gemapi_qgis.photo_paths import resolve_photo

    root = project.layerTreeRoot()
    relations = project.relationManager()
    digue, parent, child = (project.mapLayer(key) for key in (digue_id, parent_id, child_id))
    assert digue and project.layerIsEmbedded(digue_id) and digue.isValid()
    assert digue.readOnly() and not digue.startEditing()
    feature = next(parent.getFeatures())
    assert parent.startEditing()
    assert parent.changeAttributeValue(feature.id(), parent.fields().indexOf('code'), 2)
    assert parent.getFeature(feature.id())['code'] == 2 and parent.rollBack()
    relationship = relations.relation('personnelle')
    assert relationship.isValid() and len(list(relationship.getRelatedFeatures(next(parent.getFeatures())))) == 1
    assert resolve_photo(path).is_file()
    layout = project.layoutManager().layoutByName('Atlas personnel')
    atlas = layout.atlas()
    frame = layout.itemById('Carte personnelle')
    assert frame.keepLayerSet() and frame.atlasDriven()
    assert atlas.enabled() and atlas.coverageLayer() == parent
    assert [layer.id() for layer in frame.layers()] == [parent_id, digue_id]
    assert atlas.updateFeatures() == 1 and atlas.beginRender()
    try:
        assert atlas.seekTo(0)
        if export:
            assert QgsLayoutExporter(layout).exportToPdf(
                str(out/'atlas-derivatif.pdf'), QgsLayoutExporter.PdfExportSettings()) == QgsLayoutExporter.Success
    finally:
        atlas.endRender()
    return dict(couches=sorted(project.mapLayers()),
                groupes=[group.name() for group in root.children() if isinstance(group, QgsLayerTreeGroup)],
                relations=sorted(key for key, rel in relations.relations().items() if rel.isValid()),
                atlas=layout.name(), personnel=(parent.source(), child.source(), parent.renderer().symbol().color().name()))


def exercise():
    from gemapi_qgis import project_open
    from gemapi_qgis.photo_paths import resolve_photo
    from gemapi_qgis.project_context import current
    from gemapi_qgis.project_service import create_associated_project, inspect_source, project_layers
    from gemapi_qgis.project_template import IGN_BACKGROUND_ORDER, OSM_ID
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.spatialite import connect, EDITION
    from gemapi_qgis.terrain import rasters, transfer
    from gemapi_qgis.terrain.data import STORE, historical_file
    from gemapi_qgis.terrain.package import prepare, archive as pack, open_return
    from gemapi_qgis.terrain.scope import Selection, calculate
    from tests.terrain_913.test_rasters import create_tile, mosaic

    demo = out / 'Montagny de recette'
    original = demo / 'prestations_demo.qgz'
    dbpath = demo / 'montagny.sqlite'
    master = demo / 'Maitre.qgz'
    plugin = plugins['gemapi_qgis']
    action = plugin.regeneration_action
    assert action.text() == 'Régénérer le projet maître…'
    assert plugin.recreation_action.text() == 'Créer un projet depuis une base existante…'
    with closing(connect(dbpath, readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        photo, = db.execute("SELECT storage_key FROM photos WHERE storage_key LIKE 'photos/%' AND storage_key NOT LIKE '%absente%' LIMIT 1").fetchone()
        se, = db.execute('SELECT id FROM systemes WHERE ST_Intersects(geom,BuildMbr(849000,6499600,849500,6500100,2154))=1 ORDER BY id LIMIT 1').fetchone()
        ah, = db.execute('SELECT id FROM ah ORDER BY id LIMIT 1').fetchone()
    set_local_author(dbpath, actor)
    before_db = database_contents(dbpath)
    identity = dbpath.stat().st_ino
    photos = {path: digest(path) for directory in ('medias', 'photos') for path in (demo/directory).rglob('*')
              if path.is_file()}

    print('Créer le maître depuis la base existante', flush=True)
    project.setDirty(False)
    before_creation = digest(dbpath)
    real_open = project_open.open_in_qgis
    def open_created(interface, path):
        assert digest(dbpath) == before_creation
        return real_open(interface, path)
    with patch.object(QFileDialog, 'getOpenFileName', return_value=(str(dbpath), '')), \
            patch.object(QFileDialog, 'getSaveFileName', return_value=(str(master), '')), \
            patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes), \
            patch.object(project_open, 'open_in_qgis', side_effect=open_created), \
            patch.object(QMessageBox, 'warning') as warning:
        plugin.recreation_action.trigger()
    warning.assert_not_called()
    settle()
    assert Path(project.fileName()) == master
    assert current(project).path == dbpath
    master_standard = archive(master)
    try:
        create_associated_project(dbpath, master)
    except FileExistsError:
        pass
    else:
        raise AssertionError("Une création a remplacé le maître.")
    assert digest(master) == master_standard['hash']
    digue_id = layer_for('digues').id()
    groups = group_contract(master_standard['root'])
    assert [group[0] for group in groups] == [
        'Suivi du patrimoine', 'Prestations', 'Composants du patrimoine', 'Digues et tronçons',
        'Aménagements hydrauliques', *(['Milieux naturels'] if EDITION == 'gemapi' else []),
        'Cours d’eau', 'Territoire', 'Tables et référentiels', 'Fonds de carte',
    ]
    assert groups == group_contract(archive(original)['root'])
    master_ids = set(project_layers(master_standard['root'], master))
    canonical_relations = master_standard['root'].findall('relations/relation')
    background_ids = (*IGN_BACKGROUND_ORDER, OSM_ID)

    def verify_bases():
        assert dbpath.stat().st_ino == identity and database_contents(dbpath) == before_db
        assert {path: digest(path) for path in photos} == photos

    def backups():
        return set(demo.glob(f'{master.stem}-*.qgz.bak'))

    def regenerate(*, previous):
        project.setDirty(False)
        before = backups()
        db_before = digest(dbpath)
        real_reopen = project_open._reopen_master
        def reopen(interface, path, database, expected):
            assert digest(dbpath) == db_before, "La préparation du QGZ a modifié la base."
            return real_reopen(interface, path, database, expected)

        with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes) as confirm, \
                patch.object(QMessageBox, 'information') as done, patch.object(QMessageBox, 'warning') as warning, \
                patch.object(project_open, '_reopen_master', side_effect=reopen) as opened:
            action.trigger()
        assert not warning.called, warning.call_args
        confirm.assert_called_once()
        assert 'ne seront pas reprises' in confirm.call_args.args[2]
        done.assert_called_once()
        opened.assert_called_once()
        saved, = backups() - before
        assert saved.read_bytes() == previous and str(saved) in done.call_args.args[2]
        settle()
        assert Path(project.fileName()) == master
        assert resolve_photo(photo).is_file()
        result = archive(master)
        assert group_contract(result['root']) == groups
        assert set(project_layers(result['root'], master)) == master_ids
        assert canonical(result['root'].find('relations')) == canonical(master_standard['root'].find('relations'))
        fonds = result['root'].find("layer-tree-group/layer-tree-group[@name='Fonds de carte']")
        assert fonds.get('mutually-exclusive') == '1'
        assert tuple(node.get('id') for node in fonds.findall('layer-tree-layer')) == background_ids
        assert fonds.find(f'layer-tree-layer[@id="{OSM_ID}"]').get('checked') == 'Qt::Unchecked'
        for identifier in background_ids:
            xpath = f'./projectlayers/maplayer/id[.="{identifier}"]/..'
            assert canonical(result['root'].find(xpath)) == canonical(master_standard['root'].find(xpath))
            assert project.mapLayer(identifier).isValid()
        verify_bases()

    print('Régénérer le maître standard', flush=True)
    regenerate(previous=master.read_bytes())
    clear()

    print('Créer le dérivé personnalisé avec l’atlas de référence', flush=True)
    for name, _ in groups:
        embedded = project.createEmbeddedGroup(name, str(master), [])
        assert embedded is not None, name
        project.layerTreeRoot().addChildNode(embedded)
    loaded_layers = set(project.mapLayers())
    embedded_relations = set()
    for relation in canonical_relations:
        if {relation.get('referencingLayer'), relation.get('referencedLayer')} <= loaded_layers:
            doc = QDomDocument()
            assert doc.setContent(ET.tostring(relation, encoding='unicode'))[0]
            local = QgsRelation.createFromXml(doc.documentElement(), QgsReadWriteContext(), QgsRelationContext(project))
            assert local.isValid(), local.validationError()
            project.relationManager().addRelation(local)
            embedded_relations.add(local.id())
    parent, child = personal_layers(demo)
    project.addMapLayers([parent, child])
    parent.renderer().symbol().setColor(QColor('#812acb'))
    parent_id, child_id = parent.id(), child.id()
    rel = QgsRelation()
    rel.setId('personnelle')
    rel.setName('Visites du site')
    rel.setReferencingLayer(child_id)
    rel.setReferencedLayer(parent_id)
    rel.addFieldPair('site', 'code')
    assert rel.isValid()
    project.relationManager().addRelation(rel)
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName('Atlas personnel')
    frame = QgsLayoutItemMap(layout)
    frame.setId('Carte personnelle')
    layout.addLayoutItem(frame)
    frame.attemptMove(QgsLayoutPoint(10, 10))
    frame.attemptResize(QgsLayoutSize(220, 150))
    frame.setCrs(parent.crs())
    frame.zoomToExtent(QgsRectangle(848900, 6499600, 849500, 6500100))
    frame.setLayers([parent, project.mapLayer(digue_id)])
    frame.setKeepLayerSet(True)
    frame.setAtlasDriven(True)
    frame.setAtlasScalingMode(QgsLayoutItemMap.Fixed)
    layout.atlas().setEnabled(True)
    layout.atlas().setCoverageLayer(parent)
    assert project.layoutManager().addLayout(layout)
    tile = create_tile(demo / 'Raster fictif.tif', 849000, 6499900, 120)
    vrt = mosaic(demo / 'MNT portable.vrt', [tile])
    raster = QgsRasterLayer(str(vrt), 'VRT uniquement dans le dérivé', 'gdal')
    assert raster.isValid()
    project.addMapLayer(raster)
    derived = demo / 'Derive.qgz'
    project.setFileName(str(derived))
    assert project.write()
    settle()
    derived_hash = digest(derived)
    assert dbpath in inspect_source(derived).databases
    open_project(derived, via_extension=True)
    assert current(project).path == dbpath and not action.isEnabled()
    baseline_derived = derived_state(photo, digue_id, parent_id, child_id)
    assert embedded_relations and set(baseline_derived['relations']) == embedded_relations | {'personnelle'}
    project.setDirty(False)
    with patch.object(QMessageBox, 'warning') as warning, patch.object(QMessageBox, 'question') as confirm:
        plugin._regenerate_project()
    assert 'projet dérivé' in warning.call_args.args[2]
    confirm.assert_not_called()
    assert digest(derived) == derived_hash

    print('Personnaliser le maître et varier la sérialisation de la source IGN', flush=True)
    open_project(master)
    project.addMapLayer(QgsVectorLayer(baseline_derived['personnel'][0], 'Temporaire du maître', 'ogr'))
    attachment = Path(project.createAttachedFile('a-conserver-dans-la-sauvegarde.txt'))
    attachment.write_text('ressource fictive')
    assert project.write()
    clear()
    def vary_ign(root):
        node = root.find('./projectlayers/maplayer/id[.="plan_ign_epure"]/../datasource')
        source = node.text
        node.text = '&'.join(reversed(source.split('&')))
        assert node.text != source
        assert sorted(parse_qsl(source)) == sorted(parse_qsl(node.text))
        assert dict(parse_qsl(source))['url'].endswith('/PLAN.IGN/{z}/{x}/{y}.pbf')
        root.find(".//layer-tree-layer[@id='plan_ign_epure']").set('source', node.text)
    rewrite(master, vary_ign)
    open_project(master)
    custom_bytes = master.read_bytes()
    assert custom_bytes != master_standard['contents']

    print('Annulation et refus sans écriture', flush=True)
    before = backups()
    project.setDirty(False)
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Cancel) as confirm:
        action.trigger()
    confirm.assert_called_once()
    assert master.read_bytes() == custom_bytes and backups() == before
    for case in ('projet modifié', 'édition native', 'brouillon'):
        digue = project.mapLayer(digue_id)
        draft = QDialog(iface.mainWindow())
        draft.has_draft = lambda: True
        project.setDirty(case == 'projet modifié')
        if case == 'édition native':
            assert digue.startEditing()
        windows = (draft,) if case == 'brouillon' else ()
        with patch.object(plugin, '_functional_windows', return_value=windows), \
                patch.object(QMessageBox, 'warning') as warning, patch.object(QMessageBox, 'question') as confirm:
            action.trigger()
        warning.assert_called_once()
        confirm.assert_not_called()
        if case == 'édition native':
            assert digue.isEditable() and digue.rollBack()
        draft.close()
        assert master.read_bytes() == custom_bytes and backups() == before
    project.setDirty(False)
    edited = []
    def change_file(*_):
        rewrite(master, lambda root: setattr(root.find('title'), 'text', 'Écriture externe'))
        edited.append(master.read_bytes())
        return QMessageBox.Yes
    with patch.object(QMessageBox, 'question', side_effect=change_file), patch.object(QMessageBox, 'warning') as warning:
        action.trigger()
    assert 'changé depuis la confirmation' in warning.call_args.args[2]
    assert master.read_bytes() == edited[0] != custom_bytes and backups() == before
    clear()
    master.write_bytes(custom_bytes)
    open_project(master)

    print('Provoquer un échec de réouverture et contrôler la restauration', flush=True)
    def failed_open(_iface, path, *_):
        assert path == master and path.read_bytes() != custom_bytes
        raise ValueError('Échec simulé de réouverture')
    project.setDirty(False)
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes), \
            patch.object(project_open, '_reopen_master', side_effect=failed_open) as reopen, \
            patch.object(QMessageBox, 'warning') as warning:
        action.trigger()
    reopen.assert_called_once()
    assert 'Échec simulé' in warning.call_args.args[2]
    settle()
    saved, = backups() - before
    assert master.read_bytes() == saved.read_bytes() == custom_bytes
    assert Path(project.fileName()) == master
    verify_bases()

    print('Régénérer le maître personnalisé et rouvrir le dérivé sans reconnexion', flush=True)
    regenerate(previous=custom_bytes)
    assert not project.mapLayersByName('Temporaire du maître')
    with ZipFile(saved) as backup, ZipFile(master) as rebuilt:
        assert any(name.endswith(attachment.name) for name in backup.namelist())
        assert not any(name.endswith(attachment.name) for name in rebuilt.namelist())
    assert saved.read_bytes() == custom_bytes
    assert digest(derived) == derived_hash
    open_project(derived, via_extension=True)
    assert current(project).path == dbpath and plugin.session.connection().readonly
    assert derived_state(photo, digue_id, parent_id, child_id, export=True) == baseline_derived
    assert digest(derived) == derived_hash
    verify_bases()
    iface.mainWindow().grab().save(str(out/'derive-apres-regeneration.png'))

    requests = tuple(rasters.snapshot(candidate) for candidate in rasters.candidates(project))
    assert len(requests)==1 and requests[0].name == 'VRT uniquement dans le dérivé'
    selection = Selection(objects=(('systemes',se),('ah',ah)), photos='all')
    with closing(connect(dbpath,readonly=True)) as db:
        scope = calculate(db,demo,selection,2154,historical_file)
        raster_plan = rasters.analyse(db,selection,scope,2154,requests,25)
    # Si le premier système n'intersecte pas la tuile fictive, sélectionner
    # l'emprise de la vue explicitement pour le départ raster.
    if not raster_plan.layers:
        selection = Selection(extent=(849000,6499600,849500,6500100),photos='all')
        with closing(connect(dbpath,readonly=True)) as db:
            scope = calculate(db,demo,selection,2154,historical_file)
            raster_plan = rasters.analyse(db,selection,scope,2154,requests,25)
    assert raster_plan.layers
    print('Mission raster et retour', flush=True)
    folder, receipt = prepare(dbpath,demo,out/'Mission',actor,selection=selection,confirmed=scope,
                              raster_requests=requests,raster_plan=raster_plan)
    with closing(sqlite3.connect(folder/STORE)) as db, db:
        row=db.execute('SELECT id FROM p_ah_100 LIMIT 1').fetchone()
        if row:
            db.execute("UPDATE p_ah_100 SET designation='AH qualification QGZ',instant='2026-12-23T09:00:00.123456Z' WHERE id=?",row)
        else:
            raise AssertionError("AH absent de la mission")
    returned_zip=out/'Retour.zip'
    pack(folder,returned_zip)
    with open_return(returned_zip) as returned:
        preview=transfer.preview(dbpath,demo,returned,receipt)
        assert not preview.errors and not preview.conflicts and preview.steps,preview.summary()
        transfer.integrate(dbpath,demo,returned,receipt,actor,preview)
        replay=transfer.preview(dbpath,demo,returned,receipt)
        assert not replay.steps and not replay.errors and not replay.conflicts
    # Fermer le projet par la commande native et vérifier la libération des
    # couches. Le pilote de recette a figé le canevas et doit arrêter ses tâches.
    project.setDirty(False)
    assert iface.newProject(True)
    settle()
    assert not project.mapLayers()
    return dict(edition=EDITION, qgis=Qgis.QGIS_VERSION, modele=926, format=16,
                couches=len(baseline_derived['couches']), relations=len(baseline_derived['relations']),
                annulation=True, rejeu=True, projet_derive=True, creation=True, sauvegarde=True,
                retour_arriere=True, atlas=True, quatre_fonds=True, maitre_personnalise=True,
                refus_edition=True, refus_brouillon=True, modification_concurrente=True)



def run():
    try:
        iface.mapCanvas().freeze(True)
        record=exercise()
        (out/'resultat.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
    except BaseException:
        (out/'echec.txt').write_text(traceback.format_exc())
        traceback.print_exc()
    finally:
        iface.mapCanvas().stopRendering()
        QgsApplication.taskManager().cancelAll()
        QTimer.singleShot(500, finish)


def finish():
    if QgsApplication.taskManager().countActiveTasks():
        QTimer.singleShot(500, finish)
    else:
        project.setDirty(False)
        iface.actionExit().trigger()


QTimer.singleShot(500,run)
