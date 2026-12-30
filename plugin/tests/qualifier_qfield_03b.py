"""Qualifier un retour mixte au format 16 sur la démonstration fictive."""
import argparse
from contextlib import closing
from io import BytesIO
import json
from pathlib import Path
import shutil
import sqlite3
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile, ZipInfo

from osgeo import ogr
from qgis.core import QgsApplication, QgsExpression, QgsExpressionContext, QgsExpressionContextUtils, QgsFeature, QgsProject

from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.spatialite_operations import insert
from gemapi_qgis.terrain import transfer
from gemapi_qgis.terrain.data import PROJECT, STORE, exchange_db
from gemapi_qgis.photo_paths import PHOTO_PATTERN, managed_photo
from gemapi_qgis.terrain.heritage import contracts
from gemapi_qgis.terrain.package import archive, entries, open_return, prepare
from qualifier_qfield_02b import FAMILY, FK, FULL, create_prestation, delete, feature, with_store
from qualifier_qfield_03a import SHAPES, create, create_disorder

DATE = '2026-03-01'
DISORDER_SHAPES = {**SHAPES, 6: (
    'MULTIPOLYGON (((833450 6508500,833455 6508500,833455 6508505,833450 6508500)),'
    '((833460 6508510,833465 6508510,833465 6508515,833460 6508510)))')}


def blocked(action, message):
    try:
        assert action() != 0
    except (RuntimeError, ValueError, sqlite3.Error) as exc:
        assert message in str(exc), exc


def invalid_media_paths(folder):
    def rejected(call):
        try:
            call()
        except ValueError:
            return
        raise AssertionError('Chemin photographique non autorisé accepté.')

    media = f'{uuid4()}.jpg'
    root_uuid = str(uuid4())
    for path in (f'medias/inconnue/{root_uuid}/{media}', f'medias/ah/{root_uuid}/ouvrage/{root_uuid}/{media}',
                 f'medias/digues/{root_uuid}/../{media}', f'medias/digues/NUL/{media}',
                 f'medias/cours_eau/{root_uuid}/cheminements/{root_uuid}/{media}',
                 f'photos/inconnue/{media}', f'photos/digues/../{media}', f'/photos/digues/{media}',
                 f'photos/digues/photos/{media}'):
        with ZipFile(BytesIO(), 'w') as package:
            for name in (STORE, PROJECT + '.qgz', path):
                package.writestr(name, b'')
            rejected(lambda: list(entries(package)))
    link = folder / 'medias/digues/Test lien interdit'
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(folder, target_is_directory=True)
    rejected(lambda: managed_photo(folder, f'medias/digues/{link.name}/{media}', create=True))
    with ZipFile(BytesIO(), 'w') as package:
        package.writestr(STORE, b'')
        package.writestr(PROJECT + '.qgz', b'')
        entry = ZipInfo(f'medias/digues/{root_uuid}/{media}')
        entry.external_attr = 0o120777 << 16
        package.writestr(entry, b'')
        rejected(lambda: list(entries(package)))
    link.unlink()


def attachment_path(folder, *, observation=None, prestation=None):
    project = QgsProject.instance()
    assert project.read(str(folder / (PROJECT + '.qgz')))
    layer, = project.mapLayersByName('Photographies terrain')
    expression = json.loads(layer.customProperty('QFieldSync/attachment_naming'))['storage_key']
    feature = QgsFeature(layer.fields())
    feature['prestation_id'] = prestation
    feature['observation_id'] = observation
    context = QgsExpressionContext()
    context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))
    context.setFeature(feature)
    formula = QgsExpression(expression)
    path = formula.evaluate(context)
    assert not formula.hasEvalError(), formula.evalErrorString()
    project.clear()
    path = path.replace('{extension}', 'jpg')
    assert PHOTO_PATTERN.fullmatch(path), path
    return path


def photo(folder, store, image, observation, author, order, *, prestation=None, family='milieux_naturels' if FULL else 'ah',
          native_suffix='jpg'):
    path = attachment_path(folder, observation=observation, prestation=prestation)
    assert path.startswith(f'medias/{family}/'), path
    payload = path.removesuffix('jpg') + native_suffix
    shutil.copyfile(image, managed_photo(folder, payload, create=True, attachment=True))
    uid = create(store, 'collecte_photos', 100, author, dict(observation_id=observation, prestation_id=prestation,
                 storage_key=payload, date_photo=DATE, commentaire=f'Photo {order}', valid=1))
    return uid, path


def redraw(store, table, uid, wkt):
    layer = store.GetLayerByName(table)
    layer.SetAttributeFilter(f"id='{uid}'")
    item = layer.GetNextFeature()
    layer.SetAttributeFilter(None)
    item.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
    assert layer.SetFeature(item) == 0



def redraw_disorder(store, suffix, uid, wkt):
    layer=store.GetLayerByName('desordre_geom_'+suffix)
    layer.SetAttributeFilter(f"desordre_id='{uid}'")
    item=layer.GetNextFeature()
    layer.SetAttributeFilter(None)
    assert item is not None
    item.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
    assert layer.SetFeature(item)==0


def observation(store, author, family, parent, name):
    return create(store, 'p_observations_100', 100, author, dict(
        famille=family, parent_id=parent, designation=name, date_observation=DATE, valid=1))


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    image = next((office / 'photos').glob('*.jpg'))
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 2')]
        specs = contracts(db, surveillance=True)
        assert len(specs['desordres'].parents) == (13 if FULL else 12)
        assert set(specs['observations'].parents) == specs['desordres'].parents.keys() | {'desordres'}
        ah, = db.execute('SELECT id FROM ah ORDER BY id LIMIT 1').fetchone()
        historical, = db.execute('SELECT id FROM desordres ORDER BY id LIMIT 1').fetchone()
        digue, = db.execute('SELECT id FROM digues ORDER BY id LIMIT 1').fetchone()
        category, kind = db.execute(
            'SELECT categorie_id,id FROM types_desordre WHERE categorie_id IS NOT NULL LIMIT 1').fetchone()
        other_category, = db.execute('SELECT id FROM categories_desordre WHERE id<>? LIMIT 1', (category,)).fetchone()

    # Ces témoins couvrent une géométrie multi à une seule partie et la validation déjà accordée.
    with closing(connect(source, importer)) as db, transaction(db):
        multipoint, = db.execute(
            "SELECT GeomFromText('MULTIPOINT ((833450 6508500))',2154)").fetchone()
        validated, assessed = str(uuid4()), str(uuid4())
        insert(db, 'desordres', dict(id=validated, digue_id=digue, date_debut=DATE, geometry=multipoint,
                                     type_desordre_id='RefTypeDesordre:99', valid=1))
        insert(db, 'observations', dict(id=assessed, desordre_id=validated, date_observation=DATE, valid=1))
        old_geometry, = db.execute('SELECT geometry FROM desordres WHERE id=?', (validated,)).fetchone()
    start = perf_counter()
    folder, receipt = prepare(source, office, out / 'terrain', author)
    print(f'Départ mixte Montagny : {perf_counter()-start:.3f} s', flush=True)
    assert not (folder / 'photos').exists()
    with exchange_db(folder / STORE) as mobile:
        for path, in mobile.execute("SELECT storage_key FROM collecte_photos WHERE storage_key IS NOT NULL"):
            assert path.startswith('medias/') and PHOTO_PATTERN.fullmatch(path), path
    invalid_media_paths(folder)

    def fieldwork(store):
        table, shape_type = next(specs[FAMILY].layers())
        fields = {'designation': 'Patrimoine suivi pendant la mission'}
        if not FULL:
            fields.update(famille='ah', parent_id=ah)
        parent = create(store, table, shape_type, author, fields)
        faults = {}
        for number, shape in DISORDER_SHAPES.items():
            container = (number - 1) % 3 + 4
            if number <= 3:
                single = ogr.CreateGeometryFromWkt(shape)
                shape = ogr.ForceTo(single, container).ExportToWkt()
            fields = dict(famille=FAMILY, parent_id=parent, designation=f'Désordre {number}',
                          categorie_desordre_id=category, type_desordre_id=kind, date_debut=DATE, valid=1)
            faults[number] = create_disorder(store, container, author, fields, wkt=shape)
        feature(store, 'p_desordres_100', faults[1], designation='Nouveau désordre renommé')
        blocked(lambda: feature(store, 'p_desordres_100', faults[1], categorie_desordre_id=other_category),
                'Type incompatible')
        feature(store, 'p_desordres_100', validated, commentaire='Une précision descriptive')
        feature(store, 'p_observations_100', assessed, commentaire='Une évolution à revalider')
        first = observation(store, author, 'desordres', faults[1], 'Premier suivi sur nouveau désordre')
        second = observation(store, author, 'desordres', historical, 'Suivi du désordre historique')
        visit = observation(store, author, FAMILY, parent, 'Visite directe')
        abandoned = observation(store, author, 'desordres', faults[1], 'Annulée sur le terrain')
        assert delete(store, 'p_observations_100', abandoned) == 0
        photos = [photo(folder, store, image, first, author, order) for order in (1, 2)]
        blocked(lambda: delete(store, 'p_observations_100', first), 'objets liés')
        blocked(lambda: delete(store, 'p_desordres_100', faults[1]), 'objets liés')
        prestation = create_prestation(store, famille=FAMILY, parent_id=parent)
        direct = photo(folder, store, image, visit, author, 1, native_suffix='terrain.JPG')
        intervention = photo(folder, store, image, None, author, 1, prestation=prestation)
        directory = Path(direct[1]).parent
        assert all(Path(path).parent == directory / 'desordres' for _, path in photos)
        assert Path(intervention[1]).parent == directory / 'prestations'
        assert parent not in directory.parts
        return parent, faults, first, second, visit, abandoned, photos, prestation, direct, intervention

    parent, faults, first, second, visit, abandoned, photos, prestation, direct, intervention = with_store(folder, fieldwork)
    with exchange_db(folder / STORE) as mobile:
        assert mobile.execute('SELECT libelle FROM catalogue WHERE famille=? AND id=?',
                              ('desordres', faults[1])).fetchone()[0] == 'Nouveau désordre renommé'
    start = perf_counter()
    zip_file = out / 'retour.zip'
    archive(folder, zip_file)
    with open_return(zip_file) as returned:
        plan = transfer.preview(source, office, returned, receipt)
        print(f'Bilan retour mixte : {perf_counter()-start:.3f} s (extraction comprise)', flush=True)
        assert not (plan.errors or plan.conflicts) and len(plan.steps) == 17, plan.summary()
        write = transfer.apply_steps

        def fail(*args):
            write(*args)
            raise sqlite3.IntegrityError('Qualification de la compensation des médias')

        with patch.object(transfer, 'apply_steps', side_effect=fail):
            blocked(lambda: transfer.integrate(source, office, returned, receipt, importer, plan), 'compensation')
        with closing(connect(source, readonly=True)) as db:
            assert not db.execute(f'SELECT 1 FROM {FAMILY} WHERE id=?', (parent,)).fetchone()
        assert all(not (office / file).exists() for _, file in (*photos, direct, intervention))
        transfer.integrate(source, office, returned, receipt, importer, plan)
        replay = transfer.preview(source, office, returned, receipt)
        assert replay.replayed == 17 and not (replay.steps or replay.errors or replay.conflicts), replay.summary()

    with closing(connect(source, readonly=True)) as db:
        names = ('POINT', 'LINESTRING', 'POLYGON', 'MULTIPOINT', 'MULTILINESTRING', 'MULTIPOLYGON')
        for number, uid in faults.items():
            assert db.execute('SELECT GeometryType(geometry),valid,cree_par FROM desordres WHERE id=?',
                              (uid,)).fetchone() == (names[number-1], 0, author)
        assert db.execute('SELECT type_desordre_id FROM desordres WHERE id=?',
                          (validated,)).fetchone() == ('RefTypeDesordre:99',)
        assert db.execute('SELECT geometry,valid FROM desordres WHERE id=?',
                          (validated,)).fetchone() == (old_geometry, 1)
        assert db.execute('SELECT valid FROM observations WHERE id=?', (assessed,)).fetchone() == (0,)
        assert db.execute(f'SELECT id,desordre_id,{FK},urgence_id,valid,cree_par FROM observations '
                          'WHERE id IN (?,?,?) ORDER BY id', (first, second, visit)).fetchall() == sorted((
                              (first, faults[1], None, 'RefUrgence:99', 0, author),
                              (second, historical, None, 'RefUrgence:99', 0, author),
                              (visit, None, parent, 'RefUrgence:99', 0, author)))
        assert not db.execute('SELECT 1 FROM observations WHERE id=?', (abandoned,)).fetchone()
        assert db.execute(f'SELECT {FK} FROM prestations WHERE id=?', (prestation,)).fetchone() == (parent,)
        for order, (uid, file) in enumerate(photos, 1):
            assert db.execute('SELECT observation_id,prestation_id,storage_key,commentaire,valid,cree_par FROM photos '
                              'WHERE id=?', (uid,)).fetchone() == (first, None, file, f'Photo {order}', 0, author)
            assert (office / file).read_bytes() == image.read_bytes()
        for expected, observation_id, prestation_id in ((direct, visit, None), (intervention, None, prestation)):
            uid, file = expected
            assert db.execute('SELECT observation_id,prestation_id,storage_key FROM photos WHERE id=?', (uid,)).fetchone() == (
                observation_id, prestation_id, file)
            assert (office / file).read_bytes() == image.read_bytes()
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()

    second_folder, second_receipt = prepare(source, office, out / 'suite', author)
    separate, separate_receipt = prepare(source, office, out / 'concurrent', importer)
    with exchange_db(second_folder / STORE) as mobile:
        direct_transport, = mobile.execute(
            'SELECT storage_key FROM collecte_photos WHERE id=?', (direct[0],)).fetchone()

    # Deux missions légitimes sur le même patrimoine réservent le même numéro hors ligne.
    def new_auto(store, actor):
        return create_disorder(store, 4, actor, dict(
            famille=FAMILY, parent_id=parent, categorie_desordre_id='RefCategorieDesordre:10',
            type_desordre_id='RefTypeDesordre:7'))

    first_auto = with_store(second_folder, lambda store: new_auto(store, author))
    second_auto = with_store(separate, lambda store: new_auto(store, importer))
    assert first_auto != second_auto
    for mission, uid in ((second_folder, first_auto), (separate, second_auto)):
        with exchange_db(mission / STORE) as mobile:
            assert mobile.execute('SELECT designation FROM p_desordres_100 WHERE id=?',
                                  (uid,)).fetchone()[0] == 'TER-1'

    def transfer_and_delete(store):
        # Ni le changement de parent ni celui de type ne renumérotent les fiches.
        feature(store, 'p_desordres_100', first_auto, categorie_desordre_id='RefCategorieDesordre:3',
                type_desordre_id='RefTypeDesordre:18')
        transferred_date = '2026-03-02'
        feature(store, 'p_desordres_100', faults[2], famille='digues', parent_id=digue,
                date_debut=transferred_date)
        redraw_disorder(store, 'lignes', faults[2], SHAPES[5])
        feature(store, 'p_observations_100', visit, famille='desordres', parent_id=faults[2],
                date_observation=transferred_date)
        transferred_photo = photo(second_folder, store, image, visit, author, 3, family='digues')
        assert (second_folder / direct_transport).read_bytes() == image.read_bytes()
        for uid, _ in photos:
            assert delete(store, 'collecte_photos', uid) == 0
        assert delete(store, 'p_observations_100', first) == 0
        assert delete(store, 'p_desordres_100', faults[1]) == 0
        return transferred_photo

    transferred_id, transferred_file = with_store(second_folder, transfer_and_delete)
    plan = transfer.preview(source, office, second_folder, second_receipt)
    assert len(plan.steps) == 8 and not (plan.errors or plan.conflicts), plan.summary()
    transfer.integrate(source, office, second_folder, second_receipt, importer, plan)
    assert not transfer.preview(source, office, second_folder, second_receipt).steps
    conflict = transfer.preview(source, office, separate, separate_receipt)
    assert any('TER-1' in text for text in conflict.conflicts), conflict.summary()
    with_store(separate, lambda store: feature(store, 'p_desordres_100', second_auto, designation='Personnalisé'))
    corrected = transfer.preview(source, office, separate, separate_receipt)
    assert not (corrected.conflicts or corrected.errors), corrected.summary()
    transfer.integrate(source, office, separate, separate_receipt, importer, corrected)
    with_store(separate, lambda store: feature(store, 'p_observations_100', first, commentaire='Mission concurrente'))
    assert transfer.preview(source, office, separate, separate_receipt).conflicts
    with closing(connect(source, readonly=True)) as db:
        details = 'SELECT designation,categorie_desordre_id,type_desordre_id FROM desordres WHERE id=?'
        assert db.execute(details, (first_auto,)).fetchone() == (
            'TER-1', 'RefCategorieDesordre:3', 'RefTypeDesordre:18')
        assert db.execute(details, (second_auto,)).fetchone() == (
            'Personnalisé', 'RefCategorieDesordre:10', 'RefTypeDesordre:7')
        assert db.execute(f'SELECT digue_id,{FK},GeometryType(geometry) FROM desordres WHERE id=?',
                          (faults[2],)).fetchone() == (digue, None, 'MULTILINESTRING')
        assert db.execute(f'SELECT desordre_id,{FK} FROM observations WHERE id=?',
                          (visit,)).fetchone() == (faults[2], None)
        assert db.execute('SELECT observation_id,storage_key FROM photos WHERE id=?', (transferred_id,)).fetchone() == (
            visit, transferred_file)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert all((office / file).is_file() for _, file in photos)

    # Une absence physique sans marqueur explicite constitue une anomalie.
    with closing(sqlite3.connect(separate / STORE)) as db, db:
        db.execute('DROP TRIGGER p_observations_100_supprime')
        db.execute('DELETE FROM p_observations_100 WHERE id=?', (second,))
    assert any('absente du retour' in error for error in
               transfer.preview(source, office, separate, separate_receipt).errors)
    print('Six types canoniques, visites successives et directes, transfert, suppression inverse, '
          'dates, auteurs, validation, photos, rollback et réimportation vérifiés.', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('montagny', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    qualify(args.montagny.resolve(), args.sortie.resolve())
