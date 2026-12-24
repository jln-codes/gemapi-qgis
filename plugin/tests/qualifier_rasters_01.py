"""Cycle de mission 924/16 avec mosaïques synthétiques, sans réseau."""
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import sys
from time import perf_counter

from osgeo import gdal
from qgis.core import (QgsApplication, QgsProject, QgsRasterLayer,
                       QgsMapSettings, QgsMapRendererParallelJob, QgsRectangle, QgsPointXY)
from qgis.PyQt.QtCore import QEventLoop, QSize
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.terrain import rasters, transfer
from gemapi_qgis.terrain.data import PROJECT, STORE, historical_file
from gemapi_qgis.terrain.package import prepare, archive, open_return
from gemapi_qgis.terrain.preparation import PreparationCancelled
from gemapi_qgis.terrain.scope import Selection, calculate
from tests.terrain_913.test_rasters import create_tile, mosaic, sha

X, Y = 849000, 6499900


def rectangle(x1, y1, x2, y2):
    return f'(({x1} {y1},{x2} {y1},{x2} {y2},{x1} {y2},{x1} {y1}))'


def snapshots(db):
    return {family: db.execute(f'SELECT id,geom FROM {family} ORDER BY id').fetchall()
            for family in ('ah', 'systemes')}


def render_map(settings):
    # Les expressions cartographiques peuvent lire une couche métier via Qt.
    job = QgsMapRendererParallelJob(settings)
    loop = QEventLoop()
    job.finished.connect(loop.quit)
    job.start()
    if job.isActive():
        loop.exec()
    assert not job.errors(), job.errors()
    return job.renderedImage()


def main(demo, out):
    out.mkdir(parents=True)
    office = out / 'bureau'
    shutil.copytree(demo, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        se, = db.execute('SELECT id FROM systemes WHERE geom IS NOT NULL ORDER BY id LIMIT 1').fetchone()
        ah, = db.execute('SELECT id FROM ah WHERE geom IS NOT NULL ORDER BY id LIMIT 1').fetchone()
        absent, = db.execute('SELECT id FROM systemes WHERE geom IS NULL LIMIT 1').fetchone()
    with closing(connect(source, actor)) as db, transaction(db):
        for table, uid, parts in (
            ('systemes', se, (rectangle(X+30,Y-160,X+180,Y-40), rectangle(X+800,Y-160,X+950,Y-40))),
            ('ah', ah, (rectangle(X+260,Y-160,X+300,Y-40),)),
        ):
            db.execute(f'UPDATE {table} SET geom=GeomFromText(?,2154) WHERE id=?',
                       ('MULTIPOLYGON(' + ','.join(parts) + ')', uid))
    library = out / 'Bibliothèque fictive'
    tiles = [create_tile(library / f'série {i//8}' / f'tuile {i%8}.tif',
                         X+256*i, Y, 110+i) for i in range(32)]
    # Une seconde mosaïque partage des tuiles et a une étendue propre.
    first = mosaic(library / 'MNT principal.vrt', tiles)
    second = mosaic(library / 'MNT complément.vrt', tiles[1:12],
                    outputBounds=(X+280,Y-200,X+12*256,Y-20))
    project = QgsProject.instance()
    for path in (first, second):
        layer = QgsRasterLayer(str(path), path.stem, 'gdal')
        assert layer.isValid()
        layer.renderer().setOpacity(.8 if path == first else .5)
        project.addMapLayer(layer)
    requests = tuple(rasters.snapshot(layer) for layer in rasters.candidates(project))
    assert len(requests) == 2
    project.clear()
    selection = Selection(objects=(('systemes', se), ('ah', ah), ('systemes', absent)), photos='all')
    times = {}
    with closing(connect(source, readonly=True)) as db:
        reference = snapshots(db)
        scope = calculate(db, office, selection, 2154, historical_file)
        plan = rasters.analyse(db, selection, scope, 2154, requests, 25, timings=times)
        assert {tile.path for tile in plan.tiles} == {tiles[i] for i in (0,1,3)}, plan.summary()
        assert 'géométrie absente' in plan.summary()
        assert 'partiellement couvert' in plan.summary() or 'tampon partiel' in plan.summary()
        view = Selection(extent=(X+15,Y-180,X+190,Y-25))
        view_scope = calculate(db,office,view,2154,historical_file)
        view_plan = rasters.analyse(db,view,view_scope,2154,requests,0)
        assert {t.path for t in view_plan.tiles} == {tiles[0]}
        commune, = db.execute('SELECT id FROM communes LIMIT 1').fetchone()
        commune_sel = Selection(communes=(commune,))
        region = rasters.footprint(db,commune_sel,None,2154)[0]
        assert not region.isEmpty()
        full, _ = rasters.footprint(db,None,None,2154)
        assert not full.isEmpty()
        digue, = db.execute('SELECT id FROM digues WHERE systeme_endiguement_id=? ORDER BY id LIMIT 1',(se,)).fetchone()
        child_sel = Selection(objects=(('digues',digue),),descendants=False)
        child_scope = calculate(db,office,child_sel,2154,historical_file)
        child_shape, _ = rasters.footprint(db,child_sel,child_scope,2154)
        assert child_shape.type() == 1
    start = perf_counter()
    folder, receipt = prepare(source,office,out/'mission sans raster',actor,selection=selection,confirmed=scope)
    times['mission_sans_raster'] = perf_counter()-start
    assert not (folder/'rasters').exists()
    no_rasters = json.loads(receipt.read_text())
    def cancel(label):
        if label == 'Copie des tuiles raster':
            raise PreparationCancelled()
    try:
        prepare(source,office,out/'mission annulée',actor,selection=selection,confirmed=scope,
                raster_requests=requests,raster_plan=plan,progress=cancel)
    except PreparationCancelled:
        assert not (out/'mission annulée').exists()
        assert not (out/'mission annulée.reception.json').exists()
    else:
        raise AssertionError('Annulation non prise en compte')
    start = perf_counter()
    mobile, receipt = prepare(source,office,out/'mission avec raster',actor,selection=selection,confirmed=scope,
                              raster_requests=requests,raster_plan=plan,timings=times)
    times['mission_avec_rasters'] = perf_counter()-start
    with_rasters = json.loads(receipt.read_text())
    for key in ('bureau','parents','selection'):
        assert no_rasters[key] == with_rasters[key], key
    assert with_rasters['format'] == 16 and with_rasters['modele'] == 924
    expected = {tile.name:sha(tile.path) for tile in plan.tiles}
    original_bytes = sum(tile.stat().st_size for tile in tiles)
    actual_bytes = sum(p.stat().st_size for p in (mobile/'rasters').rglob('*') if p.is_file())
    for name,digest in expected.items():
        assert sha(mobile/'rasters'/'tiles'/name) == digest
    moved = out/'Mission portable déplacée'
    mobile.rename(moved)
    library.rename(out/'bibliothèque indisponible')
    assert project.read(str(moved/(PROJECT+'.qgz')))
    order = project.layerTreeRoot()
    assert [g.name() for g in order.children()][-2:] == [rasters.GROUP,'Fonds cartographiques']
    group = order.findGroup(rasters.GROUP)
    nodes = group.findLayers()
    assert len(nodes) == 2
    osm, = order.findGroup('Fonds cartographiques').findLayers()
    assert not osm.isVisible() and all(node.isVisible() for node in nodes)
    assert all(node.layer().isValid() for node in nodes)
    assert sorted(round(node.layer().renderer().opacity(),2) for node in nodes) == [.5,.8]
    checked = {node.layerId():node.itemVisibilityChecked() for node in order.findLayers()}
    nodes[0].setItemVisibilityChecked(False)
    assert all(node.itemVisibilityChecked()==checked[node.layerId()] for node in order.findLayers()
               if node.layerId()!=nodes[0].layerId())
    nodes[0].setItemVisibilityChecked(True)
    settings = QgsMapSettings()
    settings.setLayers([layer for layer in order.layerOrder() if order.findLayer(layer.id()).isVisible()])
    settings.setDestinationCrs(project.crs())
    settings.setExtent(QgsRectangle(X-50,Y-270,X+1100,Y+50))
    settings.setOutputSize(QSize(1200,650))
    with_image = render_map(settings)
    assert with_image.save(str(out/'carte-portable.png'))
    # Les polygones de contexte ne doivent pas recouvrir les rasters.
    settings.setLayers([layer for layer in settings.layers() if layer.id() not in {n.layerId() for n in nodes}])
    without_image = render_map(settings)
    assert without_image.save(str(out/'carte-sans-raster.png'))
    def pixel(image, x, y):
        point = settings.mapToPixel().transform(QgsPointXY(x,y))
        return image.pixelColor(round(point.x()),round(point.y()))
    assert pixel(with_image,X+128,Y-80) != pixel(without_image,X+128,Y-80)
    assert pixel(with_image,X+650,Y-80) == pixel(without_image,X+650,Y-80)
    # Un départ préparé normalement doit s'ouvrir directement sur le secteur utile.
    project.clear()
    with closing(sqlite3.connect(moved/STORE)) as db, db:
        db.execute("UPDATE p_ah_100 SET designation='AH qualification raster',instant='2026-12-23T09:00:00.123456Z' WHERE id=?",(ah,))
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
    zip_return = out/'retour.zip'
    start=perf_counter()
    archive(moved,zip_return)
    times['compression_retour']=perf_counter()-start
    with open_return(zip_return) as returned:
        assert not (returned/'rasters').exists()
        preview = transfer.preview(source,office,returned,receipt)
        assert not preview.errors and not preview.conflicts and preview.steps, preview.summary()
        transfer.integrate(source,office,returned,receipt,actor,preview)
        replay = transfer.preview(source,office,returned,receipt)
        assert not replay.steps and not replay.errors and not replay.conflicts,replay.summary()
    with closing(connect(source,readonly=True)) as db:
        assert snapshots(db)==reference
        assert db.execute('SELECT designation FROM ah WHERE id=?',(ah,)).fetchone()==('AH qualification raster',)
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    result = dict(edition=with_rasters['edition'], modele=924, format=16, tuiles_bibliotheque=len(tiles),
                  tuiles_embarquees=len(plan.tiles), octets_bibliotheque=original_bytes,
                  octets_estimes=plan.size, octets_reels=actual_bytes, diagnostic=plan.summary(),
                  temps_s={k:round(v,5) for k,v in times.items()}, retour='réintégré, rejeu vide', geometriques='identiques')
    (out/'resultat.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)


if __name__ == '__main__':
    app = QgsApplication([],False)
    app.initQgis()
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
