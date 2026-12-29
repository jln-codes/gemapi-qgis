"""Recette QGIS Desktop du QGZ utilisateur, depuis le ZIP de chaque édition."""
from contextlib import closing
from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import sqlite3
import traceback
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QTimer, QVariant
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QFileDialog, QMessageBox, QInputDialog
from qgis.core import (Qgis, QgsApplication, QgsBookmark, QgsDataSourceUri, QgsFeature,
                       QgsField, QgsGeometry, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutPoint, QgsPrintLayout, QgsProject,
                       QgsRasterLayer, QgsReferencedRectangle, QgsRelation, QgsVectorFileWriter,
                       QgsVectorLayer, QgsVectorLayerJoinInfo)
from qgis.utils import iface, plugins

out = Path(os.environ["GEMAPI_FORM02"])
project = QgsProject.instance()


def settle():
    for _ in range(10):
        QgsApplication.processEvents()
        QTest.qWait(50)


def open_project(path, *, via_extension=False):
    from gemapi_qgis.project_open import open_in_qgis
    project.setDirty(False)
    if via_extension:
        assert open_in_qgis(iface, path)
    else:
        assert iface.newProject(True)
        assert iface.addProject(str(path))
    settle()


def layer_for(table):
    from gemapi_qgis.project_context import canonical_layer
    return next(layer for layer in project.mapLayers().values()
                if layer.providerType() == 'spatialite' and QgsDataSourceUri(layer.source()).table() == table
                and canonical_layer(layer, project))


def rewrite(path, callback):
    from gemapi_qgis.project_maintenance import archive
    doc = archive(path)
    callback(doc['root'])
    with ZipFile(path, 'w') as destination:
        destination.comment = doc['comment']
        for info, data in doc['members']:
            destination.writestr(info, ET.tostring(doc['root'], encoding='utf-8')
                                 if info.filename == doc['name'] else data)


def database_contents(path):
    """Comparer les données et le schéma malgré les caches du fournisseur QGIS."""
    from gemapi_qgis.spatialite import connect
    # QGIS peut recalculer ces métadonnées SpatiaLite à l'ouverture des couches.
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


def check_osm(master):
    from gemapi_qgis.project_maintenance import analyse_osm, archive, canonical
    from gemapi_qgis.project_template import IGN_BACKGROUND_ORDER, OSM_ID

    witness = master.with_name('Maître personnalisé sans OSM.qgz')
    shutil.copyfile(master, witness)

    def remove_osm(root):
        layers = root.find('projectlayers')
        layers.remove(layers.find(f"maplayer[id='{OSM_ID}']"))
        tree = root.find('layer-tree-group')
        fonds = tree.find("layer-tree-group[@name='Fonds de carte']")
        fonds.remove(fonds.find(f"layer-tree-layer[@id='{OSM_ID}']"))
        fonds.set('name', 'Fonds personnalisés')
        fonds.set('mutually-exclusive-child', '1')
        fonds.find(f"layer-tree-layer[@id='{IGN_BACKGROUND_ORDER[1]}']").set('checked', 'Qt::Checked')
        order = tree.find('custom-order')
        order.remove(order.find(f"item[.='{OSM_ID}']"))
        # La comparaison ciblée accepte la source personnalisée du Plan Épuré.
        layer = layers.find(f"maplayer[id='{IGN_BACKGROUND_ORDER[0]}']")
        layer.find('datasource').text += '&legacy_test=1'
        properties = root.find('properties')
        properties.remove(properties.find('CopyrightLabel'))

    rewrite(witness, remove_osm)
    original = archive(witness)
    plan = analyse_osm(witness)
    assert plan.pending and not plan.report['conflits']
    assert witness.read_bytes() == original['contents']
    backup = plan.apply(witness.parent, backup_suffix='.qgz.bak')
    assert backup.read_bytes() == original['contents']
    assert not analyse_osm(witness).pending
    updated = archive(witness)
    assert {i.filename: data for i, data in updated['members'] if i.filename != updated['name']} == {
        i.filename: data for i, data in original['members'] if i.filename != original['name']}
    group = updated['root'].find("layer-tree-group/layer-tree-group[@name='Fonds personnalisés']")
    assert tuple(node.get('id') for node in group.findall('layer-tree-layer')[:4]) == (*IGN_BACKGROUND_ORDER, OSM_ID)
    assert group.find(f"layer-tree-layer[@id='{OSM_ID}']").get('checked') == 'Qt::Unchecked'
    remove_added = updated['root']
    remove_added.find('projectlayers').remove(remove_added.find(f"projectlayers/maplayer[id='{OSM_ID}']"))
    group.remove(group.find(f"layer-tree-layer[@id='{OSM_ID}']"))
    order = remove_added.find('layer-tree-group/custom-order')
    order.remove(order.find(f"item[.='{OSM_ID}']"))
    properties = remove_added.find('properties')
    properties.remove(properties.find('CopyrightLabel'))
    assert canonical(remove_added) == canonical(original['root'])


def exercise():
    from gemapi_qgis.project_context import current, canonical_layer
    from gemapi_qgis.project_maintenance import analyse, archive, canonical, digest
    from gemapi_qgis import project_open
    from gemapi_qgis.project_service import inspect_source, project_layers
    from gemapi_qgis.photo_paths import resolve_photo
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.spatialite import connect, EDITION
    from gemapi_qgis.native_layouts import managed, map_layers, Scope, make_layout, update_layout
    from gemapi_qgis.terrain import rasters, transfer
    from gemapi_qgis.terrain.data import STORE, historical_file
    from gemapi_qgis.terrain.package import prepare, archive as pack, open_return
    from gemapi_qgis.terrain.scope import Selection, calculate
    from tests.terrain_913.test_rasters import create_tile, mosaic

    demo = out / 'Montagny de recette'
    master = demo / 'prestations_demo.qgz'
    dbpath = demo / 'montagny.sqlite'
    print('Projet standard et analyse initiale', flush=True)
    before = digest(master)
    initial_plan = analyse(master)
    assert not initial_plan.pending and not initial_plan.report['conflits']
    check_osm(master)
    open_project(master, via_extension=True)
    assert current(project).path == dbpath and digest(master) == before
    digue = layer_for('digues')
    original_ids = set(project.mapLayers())
    original_relations = set(project.relationManager().relations())
    feature = next(digue.getFeatures())
    uid = feature['id']
    with closing(connect(dbpath, readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        photo, = db.execute("SELECT storage_key FROM photos WHERE storage_key LIKE 'photos/%' AND storage_key NOT LIKE '%absente%' LIMIT 1").fetchone()
        se, = db.execute('SELECT id FROM systemes WHERE ST_Intersects(geom,BuildMbr(849000,6499600,849500,6500100,2154))=1 ORDER BY id LIMIT 1').fetchone()
        ah, = db.execute('SELECT id FROM ah ORDER BY id LIMIT 1').fetchone()
    assert resolve_photo(photo).is_file()
    set_local_author(dbpath, actor)

    # Créer un vrai GeoPackage externe et une relation/jointure vers la digue.
    memory = QgsVectorLayer('Point?crs=EPSG:2154&field=parent:string&field=note:string', 'Analyse', 'memory')
    point = QgsFeature(memory.fields())
    point.setAttributes([uid, 'fictif'])
    point.setGeometry(QgsGeometry.fromWkt('POINT(849100 6499800)'))
    assert memory.dataProvider().addFeatures([point])[0]
    vector = demo / 'analyse.gpkg'
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = 'GPKG'
    options.layerName = 'analyse'
    assert QgsVectorFileWriter.writeAsVectorFormatV3(memory, str(vector), project.transformContext(), options)[0] == QgsVectorFileWriter.NoError
    extra = QgsVectorLayer(str(vector)+'|layername=analyse', 'Analyse personnelle', 'ogr')
    assert extra.isValid()
    group = project.layerTreeRoot().insertGroup(0, 'Analyses personnelles')
    project.addMapLayer(extra, False)
    group.addLayer(extra)
    relation = QgsRelation()
    relation.setId('personnelle')
    relation.setName('Association personnelle')
    relation.setReferencingLayer(extra.id())
    relation.setReferencedLayer(digue.id())
    relation.addFieldPair('parent', 'id')
    assert relation.isValid()
    project.relationManager().addRelation(relation)
    join = QgsVectorLayerJoinInfo()
    join.setJoinLayer(extra)
    join.setJoinFieldName('parent')
    join.setTargetFieldName('id')
    join.setPrefix('perso_')
    digue.addJoin(join)
    digue.addExpressionField("'personnelle'", QgsField('valeur_perso', QVariant.String))
    digue.setName('Mes digues')
    digue.setFieldAlias(digue.fields().indexOf('designation'), 'Ma désignation')
    digue.renderer().symbol().setColor(QColor('#623F98'))
    if digue.labeling():
        labeling = digue.labeling().clone()
        settings = labeling.settings()
        settings.fieldName = 'designation'
        settings.isExpression = False
        labeling.setSettings(settings)
        digue.setLabeling(labeling)
    tree = project.layerTreeRoot()
    node = tree.findLayer(digue.id())
    moved = node.clone()
    group.insertChildNode(0, moved)
    node.parent().removeChildNode(node)
    moved.setItemVisibilityChecked(False)
    duplicate = digue.clone()
    duplicate.setName('Une digue sélectionnée')
    duplicate.setSubsetString(f"id='{uid}'")
    project.addMapLayer(duplicate, False)
    group.addLayer(duplicate)
    assert not canonical_layer(duplicate, project)
    assert duplicate.id() not in {layer.id() for _, layer in map_layers(project, dbpath)}
    fault = layer_for('desordres').clone()
    fault.setReadOnly(False)
    project.addMapLayer(fault, False)
    group.addLayer(fault)
    assert fault.readOnly(), "Une copie opérationnelle doit rester consultative."
    tile = create_tile(demo / 'Raster fictif.tif', 849000, 6499900, 120)
    vrt = mosaic(demo / 'MNT portable.vrt', [tile])
    for path in (tile, vrt):
        raster = QgsRasterLayer(str(path), path.stem, 'gdal')
        assert raster.isValid()
        project.addMapLayer(raster, False)
        group.addLayer(raster)

    # Le cadre standard se réoriente ; un cadre déplacé par l'utilisateur
    # conserve sa page et sa position tout en couvrant le nouveau périmètre.
    for customized in ('standard', 'cadre', 'annotation'):
        sample = make_layout(project, Scope('test','Essai',(0,0,500,40),()),
                             project.crs(), [], 'Essai', 'avant', {})
        sample_frame = sample.itemById('Carte')
        if customized == 'cadre':
            sample_frame.attemptMove(QgsLayoutPoint(20,35))
        if customized == 'annotation':
            annotation = QgsLayoutItemLabel(sample)
            annotation.setText('Annotation personnelle')
            sample.addLayoutItem(annotation)
            annotation.attemptMove(QgsLayoutPoint(180, 17))
        update_layout(sample, Scope('test','Essai',(0,0,40,500),()), 'Essai', 'après')
        page = sample.pageCollection().pages()[0].pageSize()
        assert (page.width(),page.height()) == ((297,420) if customized == 'standard' else (420,297))
        if customized == 'cadre':
            assert (sample_frame.positionWithUnits().x(),sample_frame.positionWithUnits().y()) == (20,35)
        if customized == 'annotation':
            assert (annotation.positionWithUnits().x(), annotation.positionWithUnits().y()) == (180,17)
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName('Plan personnalisé')
    frame = QgsLayoutItemMap(layout)
    layout.addLayoutItem(frame)
    frame.setLayers([digue, extra])
    frame.setKeepLayerSet(True)
    assert project.layoutManager().addLayout(layout)
    standard = next(item for item in project.layoutManager().printLayouts() if managed(item))
    copied = project.layoutManager().duplicateLayout(standard, 'Copie personnelle')
    assert copied is not None and not managed(copied)
    bookmark = QgsBookmark()
    bookmark.setName('Secteur personnel')
    bookmark.setExtent(QgsReferencedRectangle(digue.extent(), digue.crs()))
    project.bookmarkManager().addBookmark(bookmark)
    attachment = project.createAttachedFile('personnel.txt')
    assert attachment, "QGIS n’a pas pu créer la ressource embarquée de qualification."
    attached = Path(attachment)
    attached.write_text('ressource fictive')
    custom = demo / 'Projet personnalisé.qgz'
    project.setFileName(str(custom))
    assert project.write()
    settle()
    ids = set(project.mapLayers())
    personal_id = duplicate.id()
    original_hash = digest(custom)
    clean_plan = analyse(custom)
    assert not clean_plan.pending and not clean_plan.report["conflits"], clean_plan.report
    print('Réouverture du projet personnalisé', flush=True)
    open_project(custom)
    assert digest(custom) == original_hash
    assert set(project.mapLayers()) == ids
    assert original_ids <= ids
    live = layer_for('digues')
    assert live.name() == 'Mes digues'
    assert live.attributeAlias(live.fields().indexOf('designation')) == 'Ma désignation'
    assert live.renderer().symbol().color() == QColor('#623F98')
    assert live.fields().indexOf('valeur_perso') >= 0 and live.vectorJoins()
    assert not project.layerTreeRoot().findLayer(live.id()).isVisible()
    assert project.mapLayer(personal_id).subsetString() == f"id='{uid}'"
    assert project.mapLayer(personal_id).name() == 'Une digue sélectionnée'
    assert set(project.relationManager().relations()) == original_relations | {'personnelle'}
    assert project.layoutManager().layoutByName('Plan personnalisé')
    assert project.layoutManager().layoutByName('Copie personnelle')
    assert [b.name() for b in project.bookmarkManager().bookmarks()] == ['Secteur personnel']
    assert resolve_photo(photo).is_file()
    iface.mainWindow().grab().save(str(out/'projet-personnalise.png'))
    active_layer = layer_for('desordres')
    dialog = iface.getFeatureForm(active_layer, next(active_layer.getFeatures()))
    dialog.show()
    settle()
    dialog.close()
    dialog.deleteLater()

    # Retirer une relation et une commande canoniques, altérer un widget.
    # Tous les autres membres ZIP et éléments personnels sont conservés.
    relation_id = next(iter(original_relations))
    digue_id = live.id()
    project.setDirty(False)
    assert iface.newProject(True)
    def damage(root):
        relation = root.find(f'./relations/relation[@id="{relation_id}"]')
        root.find('relations').remove(relation)
        layer = root.find(f'./projectlayers/maplayer/id[.="{digue_id}"]/..')
        action = layer.find('attributeactions/actionsetting')
        layer.find('attributeactions').remove(action)
        layer.find('./fieldConfiguration/field[@name="id"]/editWidget').set('type','TextEdit')
    rewrite(custom, damage)
    damaged = archive(custom)
    db_before = digest(dbpath)
    print('Analyse et réparation ciblées', flush=True)
    plan = analyse(custom)
    assert plan.pending and not plan.report['conflits'], plan.report
    assert digest(custom) == damaged['hash']
    backup = plan.apply(demo, backup_suffix='.qgz.bak')
    assert digest(backup) == damaged['hash']
    assert digest(dbpath) == db_before
    result = archive(custom)
    assert {e.filename:d for e,d in damaged['members'] if e.filename!=damaged['name']} == {
        e.filename:d for e,d in result['members'] if e.filename!=result['name']}
    for tag in ('layer-tree-group','Layouts','Bookmarks','projectCrs','mapcanvas'):
        assert canonical(damaged['root'].find(tag)) == canonical(result['root'].find(tag)), tag
    for layer in damaged['root'].findall('projectlayers/maplayer'):
        key = layer.findtext('id')
        actual = result['root'].find(f'./projectlayers/maplayer/id[.="{key}"]/..')
        if key not in original_ids:
            assert canonical(actual) == canonical(layer)
        elif key == digue_id:
            for tag in ('renderer-v2','labeling','aliases','expressionfields','vectorjoins','attributeEditorForm'):
                assert canonical(actual.find(tag)) == canonical(layer.find(tag)), tag
    second = analyse(custom)
    assert not second.pending and not second.report['conflits'], second.report
    assert second.apply(demo) is None
    db_contents = database_contents(dbpath)

    standard = demo / 'Restauration standard.qgz'
    standard.write_bytes(custom.read_bytes())
    plan = analyse(standard, restore_standard=True)
    assert plan.pending and not plan.report['conflits'], plan.report
    before_standard = archive(standard)
    restored_backup = plan.apply(demo, backup_suffix='.qgz.bak')
    assert digest(restored_backup) == before_standard['hash']
    restored = archive(standard)['root']
    previous = before_standard['root']
    fonds = restored.find("layer-tree-group/layer-tree-group[@name='Fonds de carte']")
    assert fonds.get('mutually-exclusive') == '1'
    assert len(fonds.findall('layer-tree-layer')) == 4
    for tag in ('Bookmarks', 'projectCrs', 'mapcanvas'):
        assert canonical(restored.find(tag)) == canonical(previous.find(tag)), tag
    for name in ('Plan personnalisé', 'Copie personnelle'):
        xpath = f'Layouts/Layout[@name="{name}"]'
        assert canonical(restored.find(xpath)) == canonical(previous.find(xpath))
    for key in ids - original_ids:
        xpath = f'./projectlayers/maplayer/id[.="{key}"]/..'
        assert canonical(restored.find(xpath)) == canonical(previous.find(xpath))
    assert not analyse(standard, restore_standard=True).pending
    assert database_contents(dbpath) == db_contents
    # L'actualisation ordinaire des mesures d'un QGZ antérieur conserve
    # les expressions personnelles et les autres éléments du document.
    lengths = demo/'Longueurs anciennes.qgz'
    shutil.copyfile(custom, lengths)
    def old_lengths(root):
        layer = root.find(f'./projectlayers/maplayer/id[.="{digue_id}"]/..')
        field = layer.find('expressionfields/field[@name="longueur_m_numerique"]')
        field.set('expression', 'round(length($geometry),0)')
        field.set('precision', '2')
        widget = layer.find('fieldConfiguration/field[@name="longueur_m_numerique"]/editWidget')
        widget.clear()
        widget.set('type', 'TextEdit')
        section = next(node for node in root.findall('projectlayers/maplayer')
                       if 'table="ah_sections"' in node.findtext('datasource', ''))
        section.find('expressionfields/field[@name="longueur_m_numerique"]').set('expression','length($geometry)*2')
    rewrite(lengths, old_lengths)
    old = archive(lengths)
    lengths_plan = analyse(lengths)
    assert any('longueur numérique exacte' in change for change in lengths_plan.report['changements'])
    assert lengths_plan.report['personnalisations_conservees']
    assert not lengths_plan.report['conflits'] and digest(lengths) == old['hash']
    open_project(lengths)
    plugin = plugins['gemapi_qgis']
    assert plugin.maintenance_action.text() == 'Actualiser le projet actuel…'
    project.setDirty(False)
    # Exercer la commande réelle : aperçu, annulation puis échec de réouverture.
    with patch.object(QInputDialog, 'getItem', side_effect=AssertionError('Menu intermédiaire')), \
            patch.object(QMessageBox, 'exec', return_value=QMessageBox.Cancel):
        plugin.maintenance_action.trigger()
    assert digest(lengths) == old['hash']
    with patch.object(QMessageBox, 'exec', return_value=QMessageBox.Yes), \
            patch.object(QMessageBox, 'warning') as warning, \
            patch.object(project_open, 'open_in_qgis', return_value=False) as failed_open:
        plugin.maintenance_action.trigger()
    failed_open.assert_called_once()
    warning.assert_called_once()
    settle()
    assert digest(lengths) == old['hash'] and Path(project.fileName()) == lengths
    saved = next(demo.glob(f'{lengths.stem}-{old["hash"][:16]}.qgz.bak'))
    assert digest(saved) == old['hash']
    assert database_contents(dbpath) == db_contents
    project.setDirty(False)
    with patch.object(QMessageBox, 'exec', return_value=QMessageBox.Yes), \
            patch.object(QMessageBox, 'information') as done, \
            patch.object(QMessageBox, 'warning') as warning:
        plugin.maintenance_action.trigger()
    done.assert_called_once()
    warning.assert_not_called()
    settle()
    revised = archive(lengths)
    assert canonical(old['root'].find('layer-tree-group')) == canonical(revised['root'].find('layer-tree-group'))
    assert any(field.get('expression') == 'length($geometry)*2' for field in revised['root'].findall('.//expressionfields/field'))
    assert not analyse(lengths).pending
    once = digest(lengths)
    db_once = digest(dbpath)
    project.setDirty(False)
    with patch.object(QMessageBox, 'exec', return_value=QMessageBox.Ok), \
            patch.object(QMessageBox, 'information') as done:
        plugin.maintenance_action.trigger()
    done.assert_not_called()
    assert digest(lengths) == once
    assert digest(dbpath) == db_once and database_contents(dbpath) == db_contents
    # Procédure documentée de récupération, par copie de la sauvegarde.
    restored = demo/'Restaure.qgz'
    shutil.copyfile(backup, restored)
    assert digest(restored) == damaged['hash'] and digest(dbpath) == db_once
    conflict = demo/'Conflit.qgz'
    shutil.copyfile(custom, conflict)
    rewrite(conflict, lambda root: root.find(f'./relations/relation[@id="{relation_id}"]').set('referencedLayer', personal_id))
    conflict_hash = digest(conflict)
    disputed = analyse(conflict)
    assert disputed.report['conflits']
    try:
        disputed.apply(demo)
    except ValueError:
        pass
    else:
        raise AssertionError("Conflit non refusé.")
    assert digest(conflict) == conflict_hash

    # Reconstituer un projet à côté de la même base sans écraser un autre QGZ.
    print('Reconstruction du projet perdu', flush=True)
    recovered = demo/'Maitre retrouve.qgz'
    assert plugin.recreation_action.text() == 'Créer un projet depuis une base existante…'
    project.setDirty(False)
    before_recovery = digest(dbpath)
    open_in_qgis = project_open.open_in_qgis
    def open_recovered(interface, path):
        assert digest(dbpath) == before_recovery
        return open_in_qgis(interface, path)
    with patch.object(QFileDialog, 'getOpenFileName', return_value=(str(dbpath), '')), \
            patch.object(QFileDialog, 'getSaveFileName', return_value=(str(recovered), '')), \
            patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes), \
            patch.object(project_open, 'open_in_qgis', side_effect=open_recovered), \
            patch.object(QMessageBox, 'warning') as warning:
        plugin.recreation_action.trigger()
    warning.assert_not_called()
    settle()
    assert Path(project.fileName()) == recovered
    assert database_contents(dbpath) == db_contents
    assert set(project_layers(archive(recovered)['root'], recovered)) == original_ids
    assert resolve_photo(photo).is_file()
    project.setDirty(False)
    assert iface.newProject(True)
    # Projet dérivé, groupes intégrés nativement avec identités du maître.
    master_groups = archive(master)['root'].findall('./layer-tree-group/layer-tree-group')
    for holder in master_groups:
        embedded = project.createEmbeddedGroup(holder.get('name'), str(master), [])
        assert embedded is not None, holder.get('name')
        project.layerTreeRoot().addChildNode(embedded)
    raster = QgsRasterLayer(str(vrt), 'VRT uniquement dans le dérivé', 'gdal')
    project.addMapLayer(raster)
    derived = demo/'Derive.qgz'
    project.setFileName(str(derived))
    assert project.write()
    from gemapi_qgis.project_maintenance import analyse_osm
    try:
        analyse_osm(derived)
    except ValueError as error:
        assert 'projet maître' in str(error)
    else:
        raise AssertionError('Ajout OSM proposé au projet dérivé.')
    settle()
    assert dbpath in inspect_source(derived).databases
    project.setDirty(False)
    assert iface.newProject(True)
    print('Analyse du projet dérivé', flush=True)
    deriv_plan = analyse(derived)
    assert not deriv_plan.report['conflits'], deriv_plan.report
    assert deriv_plan.report['projet_derive']
    deriv_plan.apply(demo, backup_suffix='.qgz.bak')
    # Le maître reconstitué retrouve la même adresse et les identifiants
    # canoniques. Garder la copie source pour la preuve de récupération.
    saved_master = demo/'Maitre original.qgz.bak'
    master.rename(saved_master)
    recovered.rename(master)
    assert set(project_layers(archive(master)['root'], master)) == original_ids
    def rename_master(root):
        root.find(f'./projectlayers/maplayer/id[.="{digue_id}"]/../layername').text = 'Digue du maître actualisé'
        root.find(f'./layer-tree-group//layer-tree-layer[@id="{digue_id}"]').set('name','Digue du maître actualisé')
    rewrite(master, rename_master)
    open_project(derived, via_extension=True)
    assert current(project).path == dbpath
    assert original_ids - {'patrimoine_digues_impression'} <= set(project.mapLayers())
    assert original_relations <= set(project.relationManager().relations())
    assert resolve_photo(photo).is_file()
    assert project.layerIsEmbedded(digue_id)
    layer = layer_for('digues')
    assert layer.name() == 'Digue du maître actualisé'
    assert layer.readOnly() and not layer.startEditing()
    assert plugin.session.connection().readonly
    with patch('gemapi_qgis.lifecycle_dialog.Confirmation.exec_', side_effect=AssertionError('Aperçu ouvert dans le dérivé')):
        assert not plugin.lifecycle_command(iface.mainWindow(), 'delete', (('systemes', se),), layer=layer)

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
    return dict(edition=EDITION,qgis=Qgis.QGIS_VERSION,modele=925,format=16,couches=len(ids),
                relations=len(original_relations)+1,ressources='identiques',actualisation=plan.report['changements'],
                annulation=True,rejeu=True,projet_derive=True,recuperation=True,sauvegarde=True,
                harmonisation_longueurs=True,retour_arriere=True,commandes_directes=True)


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
