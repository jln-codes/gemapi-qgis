"""Qualifier un départ sélectif, un retour mixte et les exclusions canoniques."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

from qgis.core import QgsApplication, QgsMapLayer, QgsProject

from gemapi_qgis.record import LOCATION_DEFAULTS
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.surveillance_media import fingerprint
from gemapi_qgis.terrain import transfer
from gemapi_qgis.terrain.data import STORE, historical_file
from gemapi_qgis.terrain.package import open_return, prepare_mission
from gemapi_qgis.terrain.scope import Selection, calculate
from qualifier_qfield_02b import FAMILY, FK, FULL, delete, draw, feature, with_store
from qualifier_qfield_03a import create, create_disorder
from qualifier_qfield_03b import blocked, observation, photo


def departure(source, office, actor, selection, name):
    timing = {}
    path = prepare_mission(source, office, actor, name, selection=selection, timings=timing)
    return path, path.parent / 'reception.json', timing


def clock_plan(source, root, path, receipt, timings):
    start = perf_counter()
    with open_return(path) as mobile:
        plan = transfer.preview(source, root, mobile, receipt)
    timings['bilan_zip'] = perf_counter() - start
    timings['octets_zip'] = path.stat().st_size
    return plan


def counts(path):
    frame = json.loads(path.read_bytes())
    return {family: len(data) for family, data in frame['terrain'].items() if family != 'suppressions'}


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 2')]
        digue, = db.execute("SELECT id FROM digues WHERE designation='Digue des Prés'").fetchone()
        ah, = db.execute('SELECT id FROM ah ORDER BY id LIMIT 1').fetchone()
        outside, = db.execute(f"SELECT id FROM {FAMILY} ORDER BY id LIMIT 1").fetchone()
        ah_scope = calculate(db, office, Selection(objects=(('ah', ah),)), 2154, historical_file)
        assert any(ah_scope.ids[child] for child in ('ah_ouvrage', 'ah_stockage', 'ah_sections'))
        x, y = db.execute('SELECT X(StartPoint(geom)),Y(StartPoint(geom)) FROM digues WHERE id=?', (digue,)).fetchone()
        spatial = calculate(db, office, Selection(extent=(x-2,y-2,x+2,y+2)), 2154, historical_file)
        assert digue in spatial.ids['digues'] and spatial.ids['systemes']
        commune = db.execute('SELECT c.id FROM communes c CROSS JOIN digues d WHERE d.id=? '
                             'AND ST_Intersects(c.geom,d.geom)=1 LIMIT 1', (digue,)).fetchone()[0]
        territorial = calculate(db, office, Selection(communes=(commune,)), 2154, historical_file)
        assert digue in territorial.ids['digues'] and territorial.ids['communes'] == {commune}
        whole_history = calculate(db, office, Selection(objects=(('digues',digue),), photos='all'), 2154, historical_file)
        no_history = calculate(db, office, Selection(objects=(('digues',digue),), prestations=False,
                               desordres=False, observations=False), 2154, historical_file)
        assert not any(no_history.ids[table] for table in ('prestations','desordres','observations','photos'))
        late = calculate(db, office, Selection(objects=(('digues',digue),), since='2090-01-01'), 2154, historical_file)
        assert not late.ids['observations'] and not late.ids['prestations']
        metadata_only = calculate(db, office, Selection(objects=(('digues',digue),), photos='none'), 2154, historical_file)
        assert metadata_only.ids['photos'] == whole_history.ids['photos']
        assert not metadata_only.available and len(metadata_only.retained) == len(whole_history.available)
        roots = whole_history.selected | whole_history.descendants | {('ah', ah)}
        # Le témoin de suppression doit avoir des descendants uniquement au bureau.
        support = None
        if not FULL:
            support, = db.execute("SELECT id FROM ah WHERE id<>? ORDER BY id LIMIT 1", (ah,)).fetchone()
            roots = roots | {('ah', support)}
        selection = Selection(objects=tuple(sorted(roots)), descendants=False)
        partial = calculate(db, office, selection, 2154, historical_file)
        assert partial.retained and partial.available and partial.missing
        held = next(iter(partial.retained))

    full, full_receipt, full_timing = departure(source, office, author, None, 'Complète')
    selective, receipt, timing = departure(source, office, author, selection, 'Sélective')
    assert selective.stat().st_size < full.stat().st_size / 2
    for path, ref, times in ((full, full_receipt, full_timing), (selective, receipt, timing)):
        plan = clock_plan(source, office, path, ref, times)
        assert not(plan.errors or plan.conflicts or plan.steps), plan.summary()
        print(path.name, sum(counts(ref).values()), json.dumps(times, sort_keys=True), flush=True)

    spatial_zip, _, _ = departure(source, office, author, Selection(extent=(x-2,y-2,x+2,y+2)), 'Emprise')
    with open_return(spatial_zip) as mobile:
        project = QgsProject()
        assert project.read(str(mobile/'prestations_terrain.qgz'))
        layer, = project.mapLayersByName('Digues')
        contour, = project.mapLayersByName('Contour administratif')
        assert contour.featureCount() == 1 and not contour.flags() & QgsMapLayer.Identifiable
        assert layer.flags() & QgsMapLayer.Identifiable
        if FULL:
            basin, = project.mapLayersByName('Bassin versant')
            assert basin.featureCount() == 1 and project.layerTreeRoot().findLayer(basin.id()).isVisible()
        else:
            assert not project.mapLayersByName('Bassin versant')
        actual = next(item for item in layer.getFeatures() if item['id'] == digue)
        with closing(connect(source, readonly=True)) as db:
            expected, = db.execute('SELECT AsBinary(geom) FROM digues WHERE id=?', (digue,)).fetchone()
        assert bytes(actual.geometry().asWkb()) == expected
        project.clear()

    qualify_return(source, office, out, selective, receipt, author, importer, digue, ah, outside, held, support)


def qualify_return(source, office, out, selective, receipt, author, importer, digue, ah, outside, held, support):
    image = next((office / 'photos').glob('*.jpg'))
    with closing(connect(source, readonly=True)) as db:
        outside_before = db.execute(f'SELECT * FROM {FAMILY} WHERE id=?', (outside,)).fetchone()
        retained_path, = db.execute('SELECT storage_key FROM photos WHERE id=?', (held,)).fetchone()
    original_bytes = (office / retained_path).read_bytes()
    # Dossier indépendant pour les altérations de paquet et les écritures canoniques.
    returned = out / 'retour'
    with open_return(selective) as mobile:
        shutil.copytree(mobile, returned)
    assert not (returned/'patrimoine.sqlite').exists()
    frame = json.loads(receipt.read_bytes())
    assert outside in frame['selection']['exclus'][FAMILY]
    with closing(sqlite3.connect(returned/STORE)) as db:
        assert db.execute('SELECT storage_key,fichier_retenu FROM collecte_photos WHERE id=?', (held,)).fetchone() == (
            None,'Fichier historique conservé au bureau')
        assert not db.execute('SELECT 1 FROM catalogue WHERE id=?', (outside,)).fetchone()
    with closing(connect(source, readonly=True)) as db:
        names = ('prestataire_id','technicien_id','statut_id')
        template_fields = dict(zip(names, db.execute(f'SELECT {",".join(names)} FROM prestations LIMIT 1').fetchone()))
        visit_type, category = db.execute(
            "SELECT id, categorie_id FROM types_prestations WHERE code='VISITE_PONCTUELLE'").fetchone()

    def create_parent(store, **values):
        if FULL:
            return create(store, 'p_milieux_naturels_6', 6, author, values)
        return create(store, 'p_ah_stockage_3', 3, author, dict(famille='ah', parent_id=support, **values))

    def make_lot(store):
        blocked(lambda: delete(store, 'p_ah_100', ah), 'conservés au bureau')
        parent = create_parent(store, designation='Parent du départ sélectif')
        hedge = create(store, 'p_vegetation_5', 5, author, dict(
            famille=FAMILY, parent_id=parent, famille_vegetation='HAIE', invasive=1))
        fault = create_disorder(store, 4, author, dict(
            famille=FAMILY, parent_id=parent, categorie_desordre_id='RefCategorieDesordre:2',
            type_desordre_id='RefTypeDesordre:75'))
        visit = observation(store,author,'desordres',fault,'Contrôle du désordre sélectif')
        media = photo(returned,store,image,visit,author,1)
        prestation = create(store,'collecte_prestations',100,author,dict(
            **template_fields, **LOCATION_DEFAULTS, famille='digues',parent_id=digue,
            categorie_prestation_id=category, type_prestation_id=visit_type,
            date_debut='2026-03-01',date_fin='2026-03-01'))
        draw(store, prestation, 'MULTIPOINT ((833450 6508500))', author)
        feature(store,'collecte_photos',held,commentaire='Métadonnée modifiée sans le fichier')
        return parent,hedge,fault,visit,media,prestation

    parent,hedge,fault,visit,(photo_id,photo_file),prestation = with_store(returned, make_lot)
    plan = transfer.preview(source,office,returned,receipt)
    assert len(plan.steps) == 7 and not(plan.errors or plan.conflicts), plan.summary()
    write = transfer.apply_steps

    def fail(*args):
        write(*args)
        raise sqlite3.IntegrityError('rollback témoin')

    with patch.object(transfer,'apply_steps',side_effect=fail):
        blocked(lambda: transfer.integrate(source,office,returned,receipt,importer,plan),'rollback témoin')
    assert not (office/photo_file).exists()
    transfer.integrate(source,office,returned,receipt,importer,plan)
    again = transfer.preview(source,office,returned,receipt)
    assert again.replayed == 7 and not(again.errors or again.conflicts or again.steps), again.summary()
    with closing(connect(source,readonly=True)) as db:
        assert db.execute(f'SELECT * FROM {FAMILY} WHERE id=?', (outside,)).fetchone() == outside_before
        assert db.execute('SELECT desordre_id FROM observations WHERE id=?', (visit,)).fetchone() == (fault,)
        assert db.execute(f'SELECT {FK}, famille_vegetation, invasive, designation FROM vegetation '
                          'WHERE id=?', (hedge,)).fetchone() == (parent, 'HAIE', 1, 'Haie-1')
        assert db.execute(f'SELECT {FK}, type_desordre_id, designation FROM desordres '
                          'WHERE id=?', (fault,)).fetchone() == (parent, 'RefTypeDesordre:75', 'SUI-1')
        assert db.execute('SELECT digue_id, type_prestation_id FROM prestations '
                          'WHERE id=?', (prestation,)).fetchone() == (digue, visit_type)
        assert db.execute('SELECT storage_key,commentaire FROM photos WHERE id=?', (held,)).fetchone() == (
            retained_path,'Métadonnée modifiée sans le fichier')
        assert db.execute('SELECT observation_id,storage_key FROM photos WHERE id=?', (photo_id,)).fetchone() == (visit,photo_file)
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert (office/retained_path).read_bytes() == original_bytes
    assert fingerprint(office/photo_file) == fingerprint(image)

    # La protection canonique demeure effective si le déclencheur du dossier n'est plus présent.
    with closing(sqlite3.connect(returned/STORE)) as db, db:
        db.execute('DROP TRIGGER p_ah_100_dependances_retenues')
        db.execute('DELETE FROM p_ah_100 WHERE id=?', (ah,))
    assert any('descendant conservé au bureau' in msg
               for msg in transfer.preview(source,office,returned,receipt).conflicts)

    with closing(sqlite3.connect(returned/STORE)) as db, db:
        db.execute('DELETE FROM collecte_suppressions WHERE id=?', (ah,))
    assert any('absente du retour' in msg for msg in transfer.preview(source,office,returned,receipt).errors)

    with_store(returned, lambda store: create_parent(store, id=outside, designation='Hors mission'))
    assert any('fiche exclue au départ' in msg for msg in transfer.preview(source,office,returned,receipt).conflicts)

    def cancel(label):
        if label == 'Transfert des photographies':
            raise RuntimeError('Annulation du départ')
    previous = set((office/'terrain').iterdir())
    cancellation_scope = Selection(objects=(('digues', digue),))
    blocked(lambda: prepare_mission(source, office, author, 'Annulée',
                                    progress=cancel, selection=cancellation_scope), 'Annulation')
    assert previous == set((office/'terrain').iterdir())
    print('Périmètres, dépendances, fichiers retenus, retour mixte, reprise, échec et annulation vérifiés.',flush=True)


def benchmark(fixture, out):
    office = out / 'bureau-volume'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    image = next((office / 'photos').glob('*.jpg'))
    with closing(connect(source, readonly=True)) as db:
        author, = db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        digue, = db.execute("SELECT id FROM digues WHERE designation='Digue des Prés'").fetchone()
    sites = [str(uuid4()) for _ in range(240)]
    observations = [str(uuid4()) for _ in range(2400)]
    photos = [str(uuid4()) for _ in range(120)]
    with closing(connect(source, author)) as db, transaction(db):
        canonical = ("GeomFromText('MULTIPOLYGON (((833450 6508500,833455 6508500,"
                     "833455 6508505,833450 6508500)))',2154)")
        db.executemany(f'INSERT INTO milieux_naturels(date_debut,id,designation,geom) VALUES(\'2024-01-01\',?,?,{canonical})',
                       ((uid,f'Site fictif {i}') for i,uid in enumerate(sites)))
        db.executemany('INSERT INTO observations(id,milieu_naturel_id,date_observation) VALUES(?,?,?)',
                        ((uid,sites[i % len(sites)],'2026-03-01') for i,uid in enumerate(observations)))
        for i, uid in enumerate(photos):
            key = f'photos/{uid}.jpg'
            shutil.copyfile(image, office/key)
            db.execute('INSERT INTO photos(id,observation_id,storage_key) VALUES(?,?,?)',(uid,observations[i],key))
    for selection, name in ((None,'Volume complet'), (Selection(objects=(('digues',digue),)), 'Volume sélectif')):
        filename, receipt, timings = departure(source,office,author,selection,name)
        plan = clock_plan(source,office,filename,receipt,timings)
        assert not(plan.errors or plan.conflicts or plan.steps), plan.summary()
        print(filename.name, sum(counts(receipt).values()), json.dumps(timings,sort_keys=True),flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('montagny',type=Path)
    cli.add_argument('sortie',type=Path)
    cli.add_argument('--volume', action='store_true', help='Mesurer un patrimoine fictif enrichi')
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([],False)
    app.initQgis()
    run = benchmark if args.volume else qualify
    run(args.montagny.resolve(),args.sortie.resolve())
