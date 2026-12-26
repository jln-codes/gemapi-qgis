"""Contrat des commandes QField et de leur retour sur une base 925 neuve."""
from contextlib import closing
import json
import re
from pathlib import Path
import sqlite3
import sys
from uuid import uuid4

from osgeo import ogr
from qgis.core import QgsApplication, QgsMapLayer, QgsProject, QgsVectorLayer

from gemapi_qgis.spatialite import transaction
from gemapi_qgis.terrain import transfer
from gemapi_qgis.terrain.data import PROJECT, STORE, exchange_db
from gemapi_qgis.terrain.package import prepare
from tests.model.test_prestations_objets_912 import Fixture

HISTORY = '2026-12-20T14:32:18.123456+00:00'
CAPTURE = '2026-12-20T14:32:19.654321Z'


def uid():
    return str(uuid4())


def submit(folder, family, op, stamp=CAPTURE):
    with closing(sqlite3.connect(folder / STORE)) as db:
        mission, actor = db.execute('SELECT identifiant,auteur_id FROM collecte_info').fetchone()
    ogr.UseExceptions()
    with ogr.Open(str(folder / STORE), 1) as store:
        layer = store.GetLayerByName('collecte_validation')
        item = ogr.Feature(layer.GetLayerDefn())
        for key, v in dict(mission=mission, auteur_id=actor, instant=stamp, famille=family, operation=json.dumps(op)).items():
            item.SetField(key, v)
        assert layer.CreateFeature(item) == 0


def read(folder, key):
    with exchange_db(folder / STORE) as mobile:
        return dict(mobile.execute('SELECT * FROM collecte_prestations WHERE id=?', (key,)).fetchone())


def check_project(folder, historical):
    project = QgsProject()
    assert project.read(str(folder / (PROJECT + '.qgz')))
    public = set()
    for layer in project.mapLayers().values():
        table = layer.source().partition('|layername=')[2].partition('|')[0]
        if not table:
            continue
        if layer.flags() & QgsMapLayer.Private:
            assert not layer.flags() & (QgsMapLayer.Searchable | QgsMapLayer.Identifiable)
            assert not project.layerTreeRoot().findLayer(layer.id())
        else:
            assert table.startswith(('carte_', 'p_', 'suivi_', 'visites_', 'interventions_')) or table == 'systemes'
            assert table not in ('p_desordres_100','p_observations_100')
            if table.startswith(('suivi_', 'visites_', 'interventions_')):
                assert layer.readOnly() and layer.isValid()
                # Les neuf représentations n’exposent aucune fiche concurrente.
                assert all(layer.editorWidgetSetup(i).type() == 'Hidden' for i in range(len(layer.fields())))
                public.add(table)
        if table == 'collecte_prestations':
            assert next(f for f in layer.getFeatures() if f['id'] == historical)['capture_terrain'] == HISTORY
    assert len(public) == 9
    project.clear()


def cycle(root):
    root.mkdir()
    f = Fixture(root / 'source.sqlite')
    with closing(f.db) as db, transaction(db):
        historical = f.prestation()
        edited = f.prestation()
        db.execute('UPDATE prestations SET capture_le=?', (HISTORY,))
        original = db.execute('SELECT geom FROM prestations WHERE id=?', (historical,)).fetchone()[0]
    folder, receipt = prepare(f.path, root, root/'mission', f.actor)
    check_project(folder, historical)
    template = read(folder, historical)
    assert template['capture_terrain'] == HISTORY
    own = dict(mode='dessin', liens=[], sources=[])
    submit(folder, 'prestations', dict(fiche=dict(template, designation='Commentaire seul'),
           revision=template['instant'], formes={}, initial=[], selection=own))
    submit(folder, 'prestations', dict(fiche=read(folder, edited), revision=template['instant'],
           formes=dict(polygones='POLYGON ((0 0,20 0,20 10,0 0))'), initial=[], selection=own))
    # Le refus porte sur la commande entière, y compris les brouillons de dessin.
    for day, stamp in (('0000-01-01', CAPTURE), ('1900-02-29', CAPTURE),
                       ('2026-12-20', '2026-12-20T14:32:19.6543217Z')):
        invalid = uid()
        operation = dict(fiche=dict(template, id=invalid, date_debut=day, date_fin=day),
                         formes=dict(points='POINT (1 1)'), initial=[], selection=own)
        try:
            submit(folder, 'prestations', operation, stamp)
        except RuntimeError as err:
            assert 'invalide' in str(err), err
        else:
            raise AssertionError('Une valeur hors domaine a été acceptée.')
        with exchange_db(folder/STORE) as db:
            assert not db.execute('SELECT 1 FROM collecte_prestations WHERE id=?',(invalid,)).fetchone()
            assert not db.execute('SELECT 1 FROM dessin_points WHERE prestation_id=?',(invalid,)).fetchone()
    with ogr.Open(str(folder / STORE), 1) as store:
        layer = store.GetLayerByName('collecte_photos')
        with exchange_db(folder/STORE) as db:
            actor = db.execute('SELECT auteur_id FROM collecte_info').fetchone()[0]
        for date_photo, key in (('2026-02-29','photos/fictive.jpg'),
                                ('2000-02-29','\u00a0\u2003\u3000')):
            item = ogr.Feature(layer.GetLayerDefn())
            for field,value in dict(id=uid(),prestation_id=historical,date_photo=date_photo,
                                    storage_key=key,instant=CAPTURE,auteur_id=actor,valid=0).items():
                item.SetField(field,value)
            try:
                layer.CreateFeature(item)
            except RuntimeError as err:
                assert 'invalide' in str(err), err
            else:
                raise AssertionError('Une photographie hors domaine a été acceptée.')
    new = uid()
    shapes = dict(points='POINT (1 1)', lignes='LINESTRING (0 0,2 2)', polygones='POLYGON ((0 0,3 0,3 3,0 0))')
    submit(folder, 'prestations', dict(fiche=dict(template, id=new), formes=shapes, initial=[], selection=own))
    # L’éditeur de sommets peut écrire le BLOB seul en conservant les attributs.
    native = uid()
    submit(folder, 'prestations', dict(fiche=dict(template, id=native), formes=shapes, initial=[], selection=own))
    with ogr.Open(str(folder / STORE), 1) as store:
        layer = store.GetLayerByName('dessin_points')
        layer.SetAttributeFilter(f"prestation_id='{native}'")
        feature = layer.GetNextFeature()
        feature.SetGeometry(ogr.CreateGeometryFromWkt('MULTIPOINT ((5 6))'))
        assert layer.SetFeature(feature) == 0
    stamp = read(folder, native)['capture_terrain']
    assert re.fullmatch(r'.*T\d\d:\d\d:\d\d\.\d{3}000Z', stamp), stamp
    parent = uid()
    submit(folder, 'prestations', dict(fiche=dict(template, id=parent), formes={}, initial=[],
           selection=dict(mode='patrimoine', liens=[], sources=[])))
    # Le fournisseur OGR découvre le FID lors de la première ligne d'une vue.
    # Conserver le même objet QGIS pendant la transition, comme dans QField.
    projection = QgsVectorLayer(str(folder / STORE) + '|layername=suivi_lignes', 'Suivi', 'ogr')
    assert projection.isValid() and not list(projection.getFeatures())
    fault, first = uid(), uid()
    signal = dict(fiche=dict(id=fault, famille='digues', parent_id=f.digue, cote_id='RefCote:99',
                  position_id='RefPosition:99', date_debut='2026-12-20', commentaire='Signalement fictif'), formes={},
                  visite=dict(id=first, famille='desordres', parent_id=fault,
                              urgence_id='RefUrgence:99', date_observation='2026-12-19'))
    try:
        submit(folder, 'desordres', signal)
    except RuntimeError as err:
        assert 'antérieure' in str(err), err
    else:
        raise AssertionError('Une visite antérieure a été acceptée.')
    with exchange_db(folder/STORE) as db:
        assert not db.execute('SELECT 1 FROM catalogue WHERE id=?', (fault,)).fetchone()
        assert not db.execute('SELECT 1 FROM collecte_validation').fetchone()
    signal['visite']['date_observation'] = '2026-12-20'
    submit(folder, 'desordres', signal)
    linked = uid()
    links = ['desordres/'+fault]
    submit(folder, 'prestations', dict(fiche=dict(template, id=linked), formes={}, initial=[],
           selection=dict(mode='sources', liens=links, sources=links)))
    with exchange_db(folder/STORE) as db:
        for name in ('collecte_validation','collecte_choix_liens'):
            assert not db.execute('SELECT 1 FROM '+name).fetchone()
        for d in shapes:
            assert db.execute('SELECT count(geom) FROM interventions_'+d+' WHERE id=?', (new,)).fetchone()[0] == 1
        assert db.execute('SELECT ST_Length(GeomFromGPB(geom)) FROM interventions_lignes WHERE id=?',
                          (linked,)).fetchone()[0] == 10
        # Le formulaire métier par UUID doit retrouver la date et la désignation
        # automatique exactes, indépendamment du FID exposé par le fournisseur.
        row = tuple(db.execute('SELECT id,designation,date_debut,commentaire FROM p_desordres_100 WHERE id=?',
                               (fault,)).fetchone())
        assert row[0] == fault and row[1] and row[2] == '2026-12-20'
        assert tuple(db.execute('SELECT id,designation,date_debut,commentaire FROM suivi_lignes WHERE id=?',
                                (fault,)).fetchone()) == row
        assert db.execute('SELECT date_observation FROM p_observations_100 WHERE id=?',
                          (first,)).fetchone()[0] == '2026-12-20'
    projection.reload()
    feature = next(projection.getFeatures())
    assert tuple(feature[name] for name in ('id', 'designation', 'date_debut', 'commentaire')) == row
    del projection
    check_project(folder, historical)
    expected = {historical:HISTORY, edited:CAPTURE, new:CAPTURE, native:stamp, linked:None, parent:None}
    assert {k: read(folder,k)['capture_terrain'] for k in expected} == expected
    args = f.path,root,folder,receipt
    plan = transfer.preview(*args)
    assert not (plan.errors or plan.conflicts), plan.summary()
    transfer.integrate(*args, f.actor, plan)
    with closing(f.reader()) as db:
        assert dict(db.execute('SELECT id,capture_le FROM prestations')) == expected
        assert db.execute('SELECT geom FROM prestations WHERE id=?', (historical,)).fetchone()[0] == original
        assert db.execute('SELECT GeometryType(geom) FROM prestations WHERE id=?', (new,)).fetchone()[0] == 'GEOMETRYCOLLECTION'
        assert db.execute('SELECT nombre_points,longueur_m,surface_m2 FROM prestations WHERE id=?',
                          (native,)).fetchone() == (1, 8 ** 0.5, 4.5)
        assert db.execute('SELECT desordre_id FROM observations WHERE id=?', (first,)).fetchone()[0] == fault
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    replay = transfer.preview(*args)
    assert not (replay.errors or replay.conflicts or replay.steps), replay.summary()
    assert transfer.integrate(*args, f.actor, replay) is None
    with closing(f.reader()) as db:
        assert dict(db.execute('SELECT id,capture_le FROM prestations')) == expected
    print('Terrain 16 · commande atomique, héritage, collection mixte, microsecondes, NULL et rejeu OK')


if __name__ == '__main__':
    app = QgsApplication([], False)
    app.initQgis()
    cycle(Path(sys.argv[1]).resolve())
