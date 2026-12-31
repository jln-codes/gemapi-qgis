"""Cycle 926/16 de bout en bout sur des copies fictives, via le fournisseur OGR."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

from osgeo import ogr
from qgis.core import Qgis, QgsApplication, QgsExpressionContextUtils, QgsMapLayer, QgsProject

from gemapi_qgis.crs import QUALIFIED_BUSINESS_CRS
from gemapi_qgis.measure_display import format_length
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.terrain import transfer
from gemapi_qgis.terrain.association_store import COMMAND, FAMILY, OWNER, TABLE
from gemapi_qgis.terrain.data import PROJECT, STORE
from gemapi_qgis.terrain.package import archive, open_return, prepare
from gemapi_qgis.terrain.scope import Selection
from qualifier_qfield_02b import INSTANT, add_photo, create_prestation, delete, draw, feature, with_store
from qualifier_qfield_03a import SHAPES, create, create_disorder

ASSOCIATED = 'Objets associés'
DRAWING = 'Prestation'
PARENT = 'Patrimoine de rattachement'
POINT = 'MULTIPOINT ((833450 6508500))'
LINE = 'MULTILINESTRING ((833450 6508500,833453 6508504))'


def links(db, uid, *, mobile=False):
    if mobile:
        query = f'SELECT famille,objet_id,id FROM {TABLE} WHERE prestation_id=?'
        args = (uid,)
    else:
        query = """SELECT famille,objet_id,association_id FROM v_prestations_objets WHERE prestation_id=?"""
        args = (uid,)
    rows = db.execute(query, args).fetchall()
    result = {family + '/' + target: key for family, target, key in rows}
    assert len(rows) == len(result) == len(set(result.values()))
    return result


def selection_json(targets, sources=None, mode=None):
    if sources is None:
        sources = targets
    return json.dumps(dict(liens=list(targets), sources=list(sources),
                           mode=mode or ('sources' if sources else 'dessin')))


def choose(store, author, owner, initial, targets, *, sources=None, mode=None, inactive=(), **extra):
    """Même commande que le sélecteur. Aucun accès aux tables canoniques."""
    layer = store.GetLayerByName(COMMAND)
    item = ogr.Feature(layer.GetLayerDefn())
    for name, value in dict(prestation_id=owner, initial=json.dumps([key + ("/0" if key in inactive else "/1") for key in initial]),
                            selection=selection_json(targets, sources, mode), instant=INSTANT,
                            auteur_id=author, **extra).items():
        item.SetField(name, value)
    assert layer.CreateFeature(item) == 0


def snapshot(db, uid):
    row = db.execute("""SELECT geom, capture_le, CASE mode WHEN 'PARENT' THEN 'Patrimoine de rattachement' WHEN 'ASSOCIATIONS' THEN 'Objets associés' ELSE origine_mesures END, nombre_points, longueur_m, surface_m2
                        FROM prestations_carte WHERE id=?""", (uid,)).fetchone()
    assert row
    return row, links(db, uid)


def check_capture(db, uid, expected, origin, measures, srid=2154, *, informational=0):
    assert db.execute("""SELECT p.geom=v.geom, CASE WHEN p.mode='ASSOCIATIONS' THEN 'Objets associés' ELSE p.origine_mesures END, ST_SRID(p.geom),
        p.nombre_points,p.longueur_m,p.surface_m2,v.nombre_objets FROM prestations_carte p
        JOIN v_emprises_associations v ON v.prestation_id=p.id WHERE p.id=?""",
        (uid,)).fetchone() == (1, origin, srid, *measures, len(expected) - informational)
    assert links(db, uid) == expected


def integrity(db):
    assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert not db.execute('SELECT 1 FROM _ecriture').fetchall()


def refused(call, *reasons):
    try:
        call()
    except (RuntimeError, ValueError, sqlite3.Error) as error:
        assert any(text in str(error) for text in reasons), error
    else:
        raise AssertionError(f'Opération acceptée malgré {reasons}')


def check_project(folder, srid, count):
    project = QgsProject()
    assert project.read(str(folder / (PROJECT + '.qgz')))
    assert project.crs().authid() == f'EPSG:{srid}'
    layers = {layer.source().partition('|layername=')[2].partition('|')[0]: layer for layer in project.mapLayers().values()}
    assert layers[OWNER].featureCount() == count and not layers[OWNER].isSpatial() and layers[OWNER].readOnly()
    for prefix in ('dessin', 'interventions'):
        for dim in ('points', 'lignes', 'polygones'):
            layer = layers[prefix + '_' + dim]
            assert layer.crs() == project.crs() and layer.readOnly() == (prefix == 'interventions')
            assert layer.fields().indexOf('prestation_id' if prefix == 'dessin' else 'id') >= 0 and layer.fields().indexOf('quantite') < 0
    prestation = layers[OWNER]
    for layer, field in ((prestation, 'date_debut'), (prestation, 'date_fin'),
                         (layers['collecte_photos'], 'date_photo')):
        setup = layer.editorWidgetSetup(layer.fields().indexOf(field))
        assert setup.type() == 'DateTime'
        assert (setup.config()['field_format'], setup.config()['display_format']) == ('yyyy-MM-dd', 'dd/MM/yyyy')
    for field in ('instant_affichage', 'capture_terrain_affichage'):
        index = prestation.fields().indexOf(field)
        assert index >= 0 and prestation.fields().fieldOrigin(index) == Qgis.FieldOrigin.Expression
        assert 'datetime_from_epoch' in prestation.expressionField(index)
    relations = [rel for rel in project.relationManager().relations().values()
                 if rel.referencingLayer() == layers['collecte_photos'] and rel.referencedLayer() == layers[OWNER]]
    assert len(relations) == 1 and relations[0].isValid()
    groups = project.layerTreeRoot()
    assert groups.findGroup('Suivi du patrimoine')
    assert layers['collecte_photos'].fields().indexOf('ordre') < 0
    observations = layers['p_observations_100']
    assert observations.fields().indexOf('commentaire') >= 0
    assert observations.fields().indexOf('evolution') < 0
    for layer in (layers[OWNER], observations, layers['p_ouvrages_hydrauliques_5']):
        for idx in range(len(layer.fields())):
            setup = layer.editorWidgetSetup(idx)
            if setup.type() == 'ValueRelation':
                assert not setup.config()['AllowNull']
    types = layers['types_desordre']
    assert [(r['id'], r['libelle']) for r in types.getFeatures()
            if r['libelle'].startswith('Indéfini')] == [('RefTypeDesordre:99', 'Indéfini')]
    layer = layers['p_desordres_100']
    assert not layer.isSpatial()
    idx = layer.fields().indexOf('type_desordre_id')
    assert "'RefTypeDesordre:99'" in layer.defaultValueDefinition(idx).expression()
    assert not layer.editorWidgetSetup(idx).config()['AllowNull']
    for suffix in ('points','lignes','polygones'):
        assert layers['desordre_geom_'+suffix].isSpatial()
    for basin in project.mapLayersByName('Bassin versant'):
        assert groups.findLayer(basin.id()).isVisible()
    assert groups.children()[-1].name() == 'Fonds de carte'
    tiles, = groups.children()[-1].findLayers()
    assert not tiles.isVisible() and 'openstreetmap' in tiles.layer().source().lower()
    # Le menu de création prend ses familles, dimensions et droits dans ce contrat.
    from gemapi_qgis.terrain.heritage import HERITAGE
    from gemapi_qgis.spatialite_operations import GEOMETRY_COLUMNS, DIMENSION_COLUMNS
    from gemapi_qgis.surveillance_data import PARENTS
    config = json.loads(QgsExpressionContextUtils.projectScope(project).variable('gemapi_mission'))
    editable = {family: {kind for role, kind in variants.items()
                         if role.startswith('p_') and not layers[role].readOnly()}
                for family, variants in config['tables'].items()}
    editable = {family: kinds for family, kinds in editable.items() if kinds}
    assert set(editable) == set(HERITAGE), editable
    for family, kinds in editable.items():
        if family in GEOMETRY_COLUMNS:
            assert kinds == {4 + DIMENSION_COLUMNS.index(col) for col in GEOMETRY_COLUMNS[family]}
        else:
            assert len(kinds) == 1, (family, kinds)
    assert set(config['parents']['observations']) == {*PARENTS, 'desordres'}
    assert set(editable) - set(PARENTS) == {'ah'}
    project.clear()


def check_troncons(folder, count):
    project = QgsProject()
    assert project.read(str(folder / (PROJECT + '.qgz')))
    layer, = project.mapLayersByName('Tronçons')
    assert layer.isValid() and layer.readOnly() and layer.flags() & QgsMapLayer.Identifiable
    assert not {'date_debut', 'date_fin'}.intersection(layer.fields().names())
    fields = layer.editFormConfig().invisibleRootContainer().children()[0].children()
    displays = ('debut_m_affichage', 'fin_m_affichage', 'longueur_m_affichage')
    assert [field.name() for field in fields] == ['designation', *displays]
    assert not set(displays).intersection(layer.dataProvider().fields().names())
    assert {'debut_m', 'fin_m'} <= set(layer.dataProvider().fields().names())
    for name in displays:
        assert layer.editFormConfig().readOnly(layer.fields().indexFromName(name))
    with closing(sqlite3.connect(folder / STORE)) as db:
        bounds = {uid: (start, end) for uid, start, end in db.execute(
            'SELECT id, debut_m, fin_m FROM carte_troncons_virtuels')}
    assert layer.featureCount() == count == len(bounds)
    for feature in layer.getFeatures():
        assert feature.hasGeometry()
        start, end = bounds[feature['id']]
        assert (feature['debut_m'], feature['fin_m']) == (start, end)
        for field, value in zip(displays, (start, end, float(end) - float(start))):
            assert ''.join(feature[field].split()) == ''.join(format_length(value).split())
    project.clear()


def collect(store, author, digue):
    parent = dict(famille='digues', parent_id=digue)
    point = create(store, 'p_equipements_mesure_4', 4, author, dict(**parent, type_id='ECH', date_debut='2026-03-01'), wkt=POINT)
    line = create(store, 'p_cheminements_5', 5, author, dict(
        **parent, type_cheminement_id='VAC', designation='Chemin témoin'), wkt=LINE)
    area = create(store, 'p_ouvrages_particuliers_6', 6, author, parent)
    components = ['equipements_mesure/' + point, 'cheminements/' + line, 'ouvrages_particuliers/' + area]
    component_parent = dict(famille='equipements_mesure', parent_id=point)
    faults = ['desordres/' + create_disorder(store, k, author, component_parent, wkt=POINT if k == 4 else SHAPES[k])
              for k in (4, 6)]
    for key in components + faults:
        family, uid = key.split('/')
        catalogue = store.GetLayerByName('catalogue')
        support = point if family == 'desordres' else digue
        catalogue.SetAttributeFilter(f"famille='{family}' AND id='{uid}' AND parent_id='{support}'")
        entry = catalogue.GetNextFeature()
        assert entry is not None
        if key == components[0]:
            assert entry.GetField('date_metier') == '2026-03-01'
            assert entry.GetField('libelle').startswith('Échelle limnimétrique-')
        if family == 'desordres':
            assert entry.GetField('libelle').startswith('IND-')
        catalogue.SetAttributeFilter(None)
    mixture = create_prestation(store, None, **parent, quantite='1.25', selection=selection_json(components))
    disorder = create_prestation(store, None, **parent, selection=selection_json(faults))
    direct = create_prestation(store, LINE, famille='equipements_mesure', parent_id=point)
    inherited = create_prestation(store, None, famille='equipements_mesure', parent_id=point,
                                  origine=PARENT)
    return components, faults, mixture, disorder, direct, inherited


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    image = next((office / 'photos').glob('*.jpg'))
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 2')]
        digue, other = [uid for uid, in db.execute('SELECT id FROM digues ORDER BY id LIMIT 2')]
        count, = db.execute('SELECT count(*) FROM prestations').fetchone()
        troncon = db.execute('SELECT id FROM qgis_troncons_virtuels_carte ORDER BY id').fetchall()
        old_id, = db.execute("SELECT id FROM prestations WHERE origine_mesures=? ORDER BY id LIMIT 1",
                             (ASSOCIATED,)).fetchone()
        old = snapshot(db, old_id)

    def depart(name, selection=None):
        times = {}
        folder, receipt = prepare(source, office, out / name, author, selection=selection, timings=times)
        print(name, json.dumps(times, sort_keys=True), flush=True)
        reference = json.loads(receipt.read_bytes())
        assert (reference['format'], reference['modele']) == (16, 926)
        plan = transfer.preview(source, office, folder, receipt)
        assert not (plan.errors or plan.conflicts or plan.steps), plan.summary()
        return folder, receipt

    def commit(folder, receipt, *, inject=False):
        start = perf_counter()
        plan = transfer.preview(source, office, folder, receipt)
        print(f'Bilan {receipt.name} · {perf_counter()-start:.3f} s', flush=True)
        assert plan.steps and not (plan.errors or plan.conflicts), plan.summary()
        if inject:
            original = transfer.apply_steps

            def fail(db, actual, files, srid):
                assert db.execute('PRAGMA defer_foreign_keys').fetchone() == (0,)
                assert db.execute('SELECT auteur FROM _ecriture').fetchone() == (author,)
                refused(lambda: db.execute('PRAGMA defer_foreign_keys=OFF'), 'authorized')
                original(db, actual, files, srid)
                raise sqlite3.IntegrityError('Échec injecté après capture')

            with patch.object(transfer, 'apply_steps', fail):
                refused(lambda: transfer.integrate(source, office, folder, receipt, importer, plan), 'Échec injecté')
            with closing(connect(source, readonly=True)) as db:
                assert not db.execute('SELECT 1 FROM prestations WHERE id=?', (mixture,)).fetchone()
                assert not db.execute('SELECT 1 FROM photos WHERE id=?', (photo,)).fetchone()
                integrity(db)
            assert not (office / file).exists()
        journal = transfer.integrate(source, office, folder, receipt, importer, plan)
        log = json.loads(journal.read_bytes())
        assert (log['auteur_terrain'], log['technicien_import']) == (author, importer)
        second = transfer.preview(source, office, folder, receipt)
        assert not (second.conflicts or second.errors or second.steps), second.summary()
        assert transfer.integrate(source, office, folder, receipt, importer, second) is None

    full, receipt = depart('complet')
    check_project(full, 2154, count)
    check_troncons(full, len(troncon))
    selected_troncon, _ = depart('troncon', Selection(objects=(('troncons_virtuels', troncon[0][0]),),
                                                     descendants=False, photos='none'))
    check_troncons(selected_troncon, 1)
    components, faults, mixture, disorder, direct, inherited = with_store(full, lambda store: collect(store, author, digue))
    # Les trois origines restent possibles avec des liens dès la première insertion.
    def initial(store, mode, wkt=None, contributors=()):
        extra = dict(origine=PARENT) if mode == 'patrimoine' else {}
        component = mode == 'patrimoine'
        return create_prestation(store, wkt,
            famille='equipements_mesure' if component else 'digues',
            parent_id=components[0].split('/')[1] if component else digue,
            selection=selection_json(faults if component else components + faults, contributors, mode),
            **extra)
    secondary = with_store(full, lambda s: initial(s, 'sources', contributors=faults[:1]))
    dated = with_store(full, lambda s: initial(s, 'dessin', LINE))
    monument = with_store(full, lambda s: initial(s, 'patrimoine'))
    with closing(sqlite3.connect(full / STORE)) as db:
        # Une création sans son dessin est refusée en bloc, sans fiche ni liens à abandonner.
        counts = lambda: [db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
                          for table in (OWNER, TABLE, COMMAND, 'collecte_validation')]
        before = counts()
        refused(lambda: with_store(full, lambda s: initial(s, 'dessin')), 'emprise complète')
        assert counts() == before
        for uid in (dated, old_id):
            existing = list(links(db, uid, mobile=True).values())
            refused(lambda: with_store(full, lambda s: choose(
                s, author, uid, existing, (), mode='abandon')), 'Sélection invalide')
    photo, file = with_store(full, lambda store: add_photo(full, store, mixture, image, 1))
    with closing(sqlite3.connect(full / STORE)) as db:
        original = links(db, mixture, mobile=True)
        other_links = links(db, disorder, mobile=True)
        assert original.keys() == set(components) and other_links.keys() == set(faults)
        assert not db.execute('SELECT 1 FROM collecte_validation').fetchall()
        assert db.execute('SELECT prestation_id FROM dessin_lignes WHERE prestation_id=?', (direct,)).fetchone()
    refused(lambda: with_store(full, lambda store: choose(store, author, mixture, original.values(), faults * 2)),
            'Sélection invalide')
    absent = ['desordres/' + str(uuid4())]
    refused(lambda: with_store(full, lambda store: choose(store, author, mixture, original.values(), absent)),
            'absent', 'Le désordre doit relever du patrimoine principal')
    with closing(sqlite3.connect(full / STORE)) as db:
        assert links(db, mixture, mobile=True) == original
    refused(lambda: with_store(full, lambda store: choose(store, author, mixture, [], faults)), 'liens ont changé')
    refused(lambda: with_store(full, lambda store: delete(store, OWNER, disorder)), 'associations')
    returned = out / 'retour.zip'
    archive(full, returned)
    with open_return(returned) as folder:
        commit(folder, receipt, inject=True)
    with closing(connect(source, readonly=True)) as db:
        check_capture(db, mixture, original, ASSOCIATED, (1, 5, 12.5))
        check_capture(db, disorder, other_links, ASSOCIATED, (1, None, 12.5))
        assert snapshot(db, old_id) == old
        for key, origin, number in ((secondary, ASSOCIATED, 5), (dated, DRAWING, 5), (monument, PARENT, 2)):
            assert snapshot(db, key)[0][2] == origin
            assert len(links(db, key)) == number
        assert db.execute('SELECT nombre_objets FROM v_emprises_associations WHERE prestation_id=?',
                          (secondary,)).fetchone() == (1,)
        historical = snapshot(db, mixture)
        assert db.execute('SELECT origine_mesures,longueur_m,equipement_mesure_id FROM prestations WHERE id=?',
                          (direct,)).fetchone() == (DRAWING, 5, components[0].split('/')[1])
        assert db.execute("SELECT CASE p.mode WHEN 'PARENT' THEN 'Patrimoine de rattachement' ELSE p.origine_mesures END,p.geom=e.geometry FROM prestations_carte p JOIN equipements_mesure e "
                          'ON p.equipement_mesure_id=e.id WHERE p.id=?', (inherited,)).fetchone() == (PARENT, 1)
        assert db.execute('SELECT prestation_id,storage_key,cree_par FROM photos WHERE id=?',
                          (photo,)).fetchone() == (mixture, file, author)
        assert (office / file).read_bytes() == image.read_bytes()
        integrity(db)

    # Une seule des trois sources associées est embarquée. La géométrie complète
    # et les liens gardés au bureau restent indépendants de la forme courante.
    point, line, area = [item.split('/')[1] for item in components]
    limited = Selection(objects=(('digues', digue), ('digues', other), ('equipements_mesure', point)),
                        descendants=False, observations=False, desordres=False, photos='none')
    partial, token = depart('partiel', limited)
    excluded = json.loads(token.read_bytes())['selection']['exclus'][FAMILY]
    assert set(excluded) >= {original[key] for key in components[1:]}
    assert not (partial / file).exists()
    with closing(sqlite3.connect(partial / STORE)) as db:
        assert links(db, mixture, mobile=True) == {components[0]: original[components[0]]}
        assert db.execute(f'SELECT verrou FROM {OWNER} WHERE id=?', (mixture,)).fetchone()[0]
        for dim in ('points', 'lignes', 'polygones'):
            assert db.execute(f'SELECT count(*) FROM carte_{dim} WHERE prestation_id=?', (mixture,)).fetchone() == (1,)
        assert not db.execute("SELECT id FROM catalogue WHERE id IN (?,?)", (line, area)).fetchall()
        assert db.execute('SELECT storage_key FROM collecte_photos WHERE id=?', (photo,)).fetchone() == (None,)
        status, = db.execute(f'SELECT id FROM statuts_prestations WHERE id<>(SELECT statut_id FROM {OWNER} '
                             'WHERE id=?) LIMIT 1', (mixture,)).fetchone()

    with closing(connect(source, importer)) as db, transaction(db):
        db.execute('UPDATE cheminements SET geom_lignes=ST_Translate(geom_lignes,1,1,0) WHERE id=?', (line,))
    refused(lambda: with_store(partial, lambda s: choose(s, author, mixture, [original[components[0]]], [])),
            'verrouillée')
    refused(lambda: with_store(partial, lambda s: feature(s, OWNER, mixture, origine=DRAWING)), 'bureau')
    # Les deux gardes BEFORE UPDATE sont applicables. Leur ordre est libre.
    refused(lambda: with_store(partial, lambda s: feature(s, OWNER, mixture, parent_id=other)), 'composants', 'bureau')
    refused(lambda: with_store(partial, lambda s: draw(s, mixture, LINE, author)), 'verrou')
    refused(lambda: with_store(partial, lambda s: delete(s, OWNER, disorder)), 'bureau')
    with_store(partial, lambda s: feature(s, OWNER, mixture, description='Relecture', quantite='2,5', statut_id=status))
    with_store(partial, lambda s: feature(s, 'collecte_photos', photo, commentaire='Photo conservée'))
    commit(partial, token)
    with closing(connect(source, readonly=True)) as db:
        actual = snapshot(db, mixture)
        assert actual[1] == historical[1] and actual[0][1:] == historical[0][1:]
        assert actual[0][0] != historical[0][0]
        assert db.execute('SELECT description,quantite,statut_id FROM prestations WHERE id=?',
                          (mixture,)).fetchone() == ('Relecture', '2.5', status)
        assert db.execute('SELECT storage_key,commentaire FROM photos WHERE id=?',
                          (photo,)).fetchone() == (file, 'Photo conservée')
        assert (office / file).read_bytes() == image.read_bytes()
        integrity(db)
    # Une mission altérée ne peut pas retirer une source même sans les gardes locales.
    with closing(sqlite3.connect(partial / STORE)) as db, db:
        db.execute('DROP TRIGGER lien_retenu')
        db.execute(f'DELETE FROM {TABLE} WHERE id=?', (original[components[0]],))
    refused_plan = transfer.preview(source, office, partial, token)
    assert refused_plan.conflicts or refused_plan.errors, refused_plan.summary()

    # Des liens informatifs sur les trois modes, malgré la modification de la ligne source au bureau.
    both = components + faults
    notes, proof = depart('informatifs')
    with closing(connect(source, readonly=True)) as db:
        snapshots = {k: snapshot(db, k)[0] for k in (mixture, direct, inherited)}
    with_store(notes, lambda s: choose(s, author, mixture, original.values(), both, sources=components))
    with_store(notes, lambda s: choose(s, author, direct, [], faults, sources=[]))
    with_store(notes, lambda s: choose(s, author, inherited, [], faults, sources=[], mode='patrimoine'))
    with closing(sqlite3.connect(notes / STORE)) as db:
        expected = {k: links(db, k, mobile=True) for k in snapshots}
        assert set(expected[mixture]) == set(both)
        assert all(expected[mixture][key] == uid for key, uid in original.items())
        assert db.execute('SELECT count(*) FROM carte_points WHERE prestation_id=?', (mixture,)).fetchone() == (0,)
        with ogr.Open(str(notes / STORE)) as provider:
            layer = provider.GetLayerByName('interventions_points')
            layer.SetAttributeFilter(f"id='{mixture}'")
            assert layer.GetFeatureCount() == 1
        assert db.execute('SELECT count(*) FROM dessin_lignes WHERE prestation_id=?', (direct,)).fetchone() == (1,)
    # Le transfert ultérieur d’un composant déjà associé ne rend pas un lien simple géométrique.
    with closing(connect(source, importer)) as db, transaction(db):
        db.execute('UPDATE ouvrages_particuliers SET digue_id=? WHERE id=?', (other, area))
    commit(notes, proof)
    with closing(connect(source, importer)) as db, transaction(db):
        db.execute('UPDATE ouvrages_particuliers SET digue_id=? WHERE id=?', (digue, area))
    with closing(connect(source, readonly=True)) as db:
        for uid, shape in snapshots.items():
            assert snapshot(db, uid) == (shape, expected[uid])
        assert db.execute('SELECT DISTINCT contribue_emprise FROM prestations_objets WHERE desordre_id IS NOT NULL AND prestation_id=?',
                          (mixture,)).fetchall() == [(0,)]
        integrity(db)
    # Un simple lien hors mission suffit à verrouiller, même avec toutes les sources géométriques.
    complete_shapes, proof = depart('partiel-informatif', Selection(
        objects=(('digues', digue),), desordres=False, observations=False, photos='none'))
    with closing(sqlite3.connect(complete_shapes / STORE)) as db:
        assert links(db, mixture, mobile=True) == original
        assert db.execute(f'SELECT verrou FROM {OWNER} WHERE id=?', (mixture,)).fetchone()[0]
        with db:
            refused(lambda: db.execute(f'UPDATE {TABLE} SET contribue_emprise=0 WHERE prestation_id=?',
                                       (mixture,)), 'verrouillée')
    # Le changement de famille contributrice maintient les deux ensembles et leurs UUID.
    role, proof = depart('roles')
    mixed = expected[mixture]
    inactive = [mixed[k] for k in faults]
    with_store(role, lambda s: choose(s, author, mixture, mixed.values(), both, sources=faults, inactive=inactive))
    refused(lambda: with_store(role, lambda s: choose(
        s, author, mixture, mixed.values(), both, sources=components, inactive=inactive)), 'liens ont changé')
    commit(role, proof)
    with closing(connect(source, readonly=True)) as db:
        assert links(db, mixture) == mixed
        assert db.execute('SELECT CASE mode WHEN \'ASSOCIATIONS\' THEN \'Objets associés\' ELSE origine_mesures END,nombre_points,longueur_m,surface_m2 FROM prestations_carte WHERE id=?',
                          (mixture,)).fetchone() == (ASSOCIATED, 1, None, 12.5)
        assert db.execute('SELECT desordre_id IS NOT NULL, contribue_emprise, count(*) FROM prestations_objets '
                          'WHERE prestation_id=? GROUP BY 1,2 ORDER BY 1,2',
                          (mixture,)).fetchall() == [(0, 0, 3), (1, 1, 2)]
        integrity(db)
    restore, proof = depart('retour-roles')
    with_store(restore, lambda s: choose(s, author, mixture, mixed.values(), components, inactive=original.values()))
    for uid, mode in ((direct, 'dessin'), (inherited, 'patrimoine')):
        ids = expected[uid].values()
        with_store(restore, lambda s: choose(s, author, uid, ids, [], inactive=ids, mode=mode))
    commit(restore, proof)
    with closing(connect(source, readonly=True)) as db:
        check_capture(db, mixture, original, ASSOCIATED, (1, 5, 12.5))
        for uid in (direct, inherited):
            assert snapshot(db, uid) == (snapshots[uid], {})
        integrity(db)

    # Trois transitions de mode et un rejet concurrent sur le même départ.
    selection = Selection(objects=(('digues', digue),), photos='none')
    new, new_token = depart('modes', selection)
    rival, rival_token = depart('concurrent', selection)
    with_store(new, lambda s: choose(s, author, mixture, original.values(), faults))
    with_store(new, lambda s: choose(s, author, disorder, other_links.values(), []))
    incomplete = transfer.preview(source, office, new, new_token)
    assert incomplete.errors or incomplete.conflicts, incomplete.summary()
    with_store(new, lambda s: draw(s, disorder, LINE, author))
    with_store(new, lambda s: choose(s, author, direct, [], faults))
    with closing(sqlite3.connect(new / STORE)) as db:
        new_links = links(db, mixture, mobile=True)
        direct_links = links(db, direct, mobile=True)
        assert new_links.keys() == direct_links.keys() == set(faults)
        assert not db.execute('SELECT 1 FROM dessin_lignes WHERE prestation_id=?', (direct,)).fetchall()
    commit(new, new_token)
    with closing(connect(source, readonly=True)) as db:
        check_capture(db, mixture, new_links, ASSOCIATED, (1, None, 12.5))
        check_capture(db, direct, direct_links, ASSOCIATED, (1, None, 12.5))
        assert not links(db, disorder)
        assert db.execute('SELECT origine_mesures,longueur_m FROM prestations WHERE id=?',
                          (disorder,)).fetchone() == (DRAWING, 5)
        assert db.execute('SELECT prestation_id,storage_key FROM photos WHERE id=?',
                          (photo,)).fetchone() == (mixture, file)
        assert db.execute('SELECT quantite FROM prestations WHERE id=?', (mixture,)).fetchone() == ('2.5',)
        integrity(db)
    with_store(rival, lambda s: choose(s, author, mixture, original.values(), faults))
    concurrent = transfer.preview(source, office, rival, rival_token)
    assert concurrent.conflicts and not concurrent.errors, concurrent.summary()

    # La comparaison des sources est rejouée sous verrou avant toute écriture.
    updated, ref = depart('sources', selection)
    with_store(updated, lambda s: choose(s, author, mixture, new_links.values(), components))
    plan = transfer.preview(source, office, updated, ref)
    assert plan.steps and not (plan.errors or plan.conflicts), plan.summary()
    with closing(connect(source, importer)) as db, transaction(db):
        db.execute('UPDATE cheminements SET geom_lignes=ST_Translate(geom_lignes,1,1,0) WHERE id=?', (line,))
        db.execute('UPDATE ouvrages_particuliers SET digue_id=? WHERE id=?', (other, area))
    conflict = transfer.preview(source, office, updated, ref)
    assert conflict.conflicts, conflict.summary()
    refused(lambda: transfer.integrate(source, office, updated, ref, importer, plan), 'depuis le bilan')
    with closing(connect(source, readonly=True)) as db:
        check_capture(db, mixture, new_links, ASSOCIATED, (1, None, 12.5))
        integrity(db)
    print('Format 16 · acquisitions, ZIP, photos, compensation, verrou, captures, transitions, conflits et rejeu OK',
          flush=True)


def observation_cycle(fixture, out):
    """Une seule fiche par UUID, dessin indépendant et contrôles sur le parent courant."""
    from qualifier_qfield_03b import observation
    from gemapi_qgis.spatialite_operations import insert

    root = out / 'localisation'
    shutil.copytree(fixture, root)
    source = root / 'montagny.sqlite'
    x, y, disorder = [str(uuid4()) for _ in range(3)]
    with closing(connect(source)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
        parent, = db.execute('SELECT id FROM digues LIMIT 1').fetchone()
        db.actor = actor
        with transaction(db):
            for key in (x, y):
                insert(db, 'observations', dict(id=key, digue_id=parent, date_observation='2025-01-01', valid=1))
            insert(db, 'desordres', dict(id=disorder, digue_id=parent, date_debut='2025-01-01',
                                         geometry=db.execute('SELECT GeomFromText(?,2154)', (POINT,)).fetchone()[0]))

    def draw_visit(store, key, wkt=None):
        layer = store.GetLayerByName('observation_geom_points')
        layer.SetAttributeFilter(f"observation_id='{key}'")
        existing = layer.GetNextFeature()
        layer.SetAttributeFilter(None)
        if not wkt:
            assert existing and layer.DeleteFeature(existing.GetFID()) == 0
            return
        item = existing or ogr.Feature(layer.GetLayerDefn())
        item.SetField('observation_id', key)
        item.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
        assert (layer.SetFeature(item) if existing else layer.CreateFeature(item)) == 0

    def accept(count):
        plan = transfer.preview(source, root, folder, token)
        assert not (plan.errors or plan.conflicts) and len(plan.steps) == count, plan.summary()
        transfer.integrate(source, root, folder, token, actor, plan)
        again = transfer.preview(source, root, folder, token)
        assert not (again.errors or again.conflicts or again.steps) and again.replayed, again.summary()

    folder, token = prepare(source, root, root / 'premiere', actor,
                            selection=Selection(objects=(('digues', parent),)))
    new = with_store(folder, lambda s: observation(s, actor, 'digues', parent, 'Visite localisée'))
    with_store(folder, lambda s: draw_visit(s, new, POINT))
    with_store(folder, lambda s: draw_visit(s, x, POINT))
    with closing(connect(source, actor)) as db, transaction(db):
        db.execute('UPDATE observations SET geom_points=GeomFromText(?,2154) WHERE id=?', (POINT, y))
        db.execute("UPDATE digues SET commentaire='Modification au bureau' WHERE id=?", (parent,))
    accept(2)
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT count(*),sum(valid) FROM observations WHERE id IN (?,?,?) '
                          'AND ST_X(ST_GeometryN(CastToMulti(geometry),1))=833450', (new, x, y)).fetchone() == (3, 1)
    folder, token = prepare(source, root, root / 'seconde', actor)
    with_store(folder, lambda s: draw_visit(s, x))
    with_store(folder, lambda s: draw_visit(s, new, 'MULTIPOINT ((833455 6508501))'))
    accept(2)
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT geometry FROM observations WHERE id=?', (x,)).fetchone() == (None,)
        assert db.execute('SELECT ST_X(geometry) FROM observations WHERE id=?', (new,)).fetchone() == (833455,)
    with_store(folder, lambda s: draw_visit(s, y, 'MULTIPOINT ((833460 6508502))'))
    linked = with_store(folder, lambda s: observation(s, actor, 'desordres', disorder, 'Chronologie'))
    before = transfer.preview(source, root, folder, token)
    assert not (before.errors or before.conflicts), before.summary()
    with closing(connect(source, actor)) as db, transaction(db):
        db.execute("UPDATE desordres SET date_debut='2026-03-02' WHERE id=?", (disorder,))
        db.execute('UPDATE observations SET geom_points=NULL WHERE id=?', (y,))
    refused(lambda: transfer.integrate(source, root, folder, token, actor, before), 'depuis le bilan', 'antérieure', y)
    plan = transfer.preview(source, root, folder, token)
    assert any('antérieure' in reason for reason in plan.conflicts) and any(y in msg for msg in plan.conflicts), plan.summary()
    with closing(connect(source, readonly=True)) as db:
        assert not db.execute('SELECT 1 FROM observations WHERE id=?', (linked,)).fetchone()
        assert db.execute('SELECT geometry FROM observations WHERE id=?', (y,)).fetchone() == (None,)
        integrity(db)
    print('Localisations · création, modification, retrait, rejeu, conflits et chronologie validés', flush=True)


def classification_cycle(fixture, out):
    """Deux missions. Un retour complémentaire, un reclassement puis des conflits ciblés."""
    from gemapi_qgis.reclassification import preview, reclassify
    from gemapi_qgis.patrimoine import libelle_metier
    from gemapi_qgis.photo_paths import portable_designation
    from qualifier_qfield_03b import observation, photo

    root = out / 'reclassement'
    shutil.copytree(fixture, root)
    source = root / 'montagny.sqlite'
    image = next((root / 'photos').glob('*.jpg'))
    with closing(connect(source, readonly=True)) as db:
        actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 LIMIT 1").fetchone()
        digue, name = db.execute("SELECT id,designation FROM digues ORDER BY id LIMIT 1").fetchone()
    media_directory = Path('medias', 'digues', portable_designation(libelle_metier(name)), 'reseaux_equipements')
    first, token = prepare(source, root, root / 'premiere', actor,
                           selection=Selection(objects=(('digues', digue),)))
    uid = with_store(first, lambda s: create_disorder(s, 4, actor,
                                            dict(famille='digues', parent_id=digue), wkt=POINT))

    def apply():
        plan = transfer.preview(source, root, first, token)
        assert not (plan.errors or plan.conflicts) and plan.steps, plan.summary()
        transfer.integrate(source, root, first, token, actor, plan)

    apply()
    visit = with_store(first, lambda s: observation(s, actor, 'desordres', uid, 'Visite'))
    apply()
    second, receipt = prepare(source, root, root / 'seconde', actor)
    first_photo = with_store(second, lambda s: photo(second, s, image, visit, actor, 1, family='digues'))
    before = transfer.preview(source, root, second, receipt)
    assert len(before.steps) == 1 and not (before.errors or before.conflicts), before.summary()
    with closing(connect(source, actor)) as db:
        plan = preview(db, 'desordres', uid, 'reseaux_equipements', ('digues', digue))
        reclassify(db, plan, 'Borne', dict(nature_id='BOR', implantation_id='IND', service_id='IND'),
                   tracking_start='2026-03-01',
                   append_note=True)
    refused(lambda: transfer.integrate(source, root, second, receipt, actor, before), 'depuis le bilan')
    result = transfer.preview(source, root, first, token)
    assert any('changement de famille' in msg and uid in msg for msg in result.conflicts), result.summary()
    refused(lambda: transfer.integrate(source, root, first, token, actor, result), 'changement de famille')

    def check_return():
        return transfer.preview(source, root, second, receipt)

    def verify_photo(item, owner):
        from gemapi_qgis.surveillance_media import fingerprint
        key, path = item
        destination = media_directory / Path(path).name
        with closing(connect(source, readonly=True)) as db:
            assert db.execute('SELECT observation_id,storage_key,date_photo,cree_par FROM photos WHERE id=?',
                              (key,)).fetchone() == (owner, destination.as_posix(), '2026-03-01', actor)
            assert fingerprint(root / destination) == fingerprint(second / path) == fingerprint(image)
            integrity(db)

    photos = check_return()
    assert len(photos.steps) == 1 and not (photos.errors or photos.conflicts or photos.recoveries), photos.summary()
    transfer.integrate(source, root, second, receipt, actor, photos)
    verify_photo(first_photo, visit)
    new = with_store(second, lambda s: observation(s, actor, 'desordres', uid, 'Complément'))
    second_photo = with_store(second, lambda s: photo(second, s, image, new, actor, 2, family='digues'))
    compatible = check_return()
    assert len(compatible.steps) == 2 and len(compatible.recoveries) == 1, compatible.summary()
    assert not (compatible.conflicts or compatible.errors), compatible.summary()
    recovered, = [step for step in compatible.steps if step['table'] == 'observations']
    values = recovered['desired']['values']
    assert recovered['id'] == new and values['famille'] == 'reseaux_equipements' and values['parent_id'] == uid
    summary = compatible.summary()
    assert 'Complément' in summary and 'Borne' in summary, summary
    assert uid not in summary and new not in summary, summary
    refused(lambda: transfer.integrate(source, root, second, receipt, actor, compatible), 'Confirmez')
    destination = media_directory / Path(second_photo[1]).name
    assert not (root / destination).exists()
    with_store(second, lambda s: feature(s, 'p_observations_100', new, urgence_id='RefUrgence:4'))
    urgent = check_return()
    assert any('urgence incompatible' in line for line in urgent.conflicts), urgent.summary()
    refused(lambda: transfer.integrate(source, root, second, receipt, actor, urgent,
                                        accept_recoveries=True), 'urgence incompatible')
    refused(lambda: transfer.integrate(source, root, second, receipt, actor, compatible,
                                        accept_recoveries=True), 'depuis le bilan')
    assert not (root / destination).exists() and (second / second_photo[1]).is_file()
    with closing(connect(source, readonly=True)) as db:
        assert not db.execute('SELECT 1 FROM observations WHERE id=?', (new,)).fetchone()
        integrity(db)
    with_store(second, lambda s: feature(s, 'p_observations_100', new, urgence_id='RefUrgence:99'))
    accepted = check_return()
    transfer.integrate(source, root, second, receipt, actor, accepted, accept_recoveries=True)
    verify_photo(second_photo, new)
    again = check_return()
    assert again.replayed == 3 and not (again.errors or again.conflicts or again.steps or again.recoveries), again.summary()
    with closing(connect(source, readonly=True)) as db:
        assert db.execute("""SELECT reseau_equipement_id,urgence_id,designation,date_observation,cree_par
                             FROM observations WHERE id=?""", (new,)).fetchone() == (
                                 uid, 'RefUrgence:99', 'Complément', '2026-03-01', actor)
    with_store(second, lambda s: create_prestation(s, None, famille='digues', parent_id=digue,
               selection=selection_json(['desordres/' + uid])))
    after = transfer.preview(source, root, second, receipt)
    assert after.conflicts and not after.errors, after.summary()
    refused(lambda: transfer.integrate(source, root, second, receipt, actor, after), 'changement de famille')
    with closing(connect(source, readonly=True)) as db:
        assert not db.execute('SELECT id FROM desordres WHERE id=?', (uid,)).fetchone()
        assert db.execute('SELECT reseau_equipement_id FROM observations WHERE id=?', (visit,)).fetchone() == (uid,)
        assert db.execute('SELECT id FROM photos WHERE observation_id=?', (visit,)).fetchall() == [(first_photo[0],)]
        integrity(db)
    print('Reclassement · reprise confirmée, urgence incompatible, photo, rejeu et liens contrôlés', flush=True)


def concurrency_cycle(fixture, out):
    """Deux départs concurrents sur les mêmes digues et des objets distincts."""
    from gemapi_qgis.linked_objects import change_parent
    from gemapi_qgis.reclassification import preview, reclassify
    from gemapi_qgis.spatialite_operations import insert

    root = out / 'concurrence'
    shutil.copytree(fixture, root)
    source = root / 'montagny.sqlite'
    family = 'ouvrages_particuliers'
    layer = 'p_ouvrages_particuliers_4'
    terrain, other, same, removed, moved, changed, desk = keys = [str(uuid4()) for _ in range(7)]
    with closing(connect(source)) as db:
        actor, importer = [r[0] for r in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 2')]
        x, y = [r[0] for r in db.execute('SELECT id FROM digues ORDER BY id LIMIT 2')]
        db.actor = importer
        with transaction(db):
            for i, key in enumerate(keys):
                geom, = db.execute('SELECT GeomFromText(?,2154)', (POINT,)).fetchone()
                insert(db, family, dict(id=key, date_debut='2024-01-01', digue_id=y if key == other else x, geom_points=geom,
                                        designation=f'Témoin {i}', type_id='BOR'))
    complete = prepare(source, root, root / 'complete', actor)
    selected = prepare(source, root, root / 'multi', actor,
                       selection=Selection(objects=(('digues', x), ('digues', y))))
    for folder, receipt in (complete, selected):
        assert set(keys) <= json.loads(receipt.read_bytes())['terrain'][family].keys()

    def edit(mission, key, text):
        with_store(mission[0], lambda s: feature(s, layer, key, commentaire=text))

    def review(mission):
        return transfer.preview(source, root, *mission)

    def accept(mission):
        plan = review(mission)
        assert not (plan.errors or plan.conflicts) and len(plan.steps) == 1, plan.summary()
        transfer.integrate(source, root, *mission, importer, plan)
        again = review(mission)
        assert again.replayed and not (again.errors or again.conflicts or again.steps), again.summary()

    edit(complete, terrain, 'Terrain X')
    edit(selected, other, 'Terrain Y')
    with closing(connect(source, importer)) as db:
        with transaction(db):
            db.execute("UPDATE digues SET commentaire='Bureau Y' WHERE id=?", (y,))
            db.execute("UPDATE ouvrages_particuliers SET commentaire='Bureau X' WHERE id=?", (desk,))
            db.execute("UPDATE ouvrages_particuliers SET commentaire='Correction' WHERE id=?", (same,))
            db.execute('DELETE FROM ouvrages_particuliers WHERE id=?', (removed,))
        version, = db.execute('SELECT version FROM ouvrages_particuliers WHERE id=?', (moved,)).fetchone()
        change_parent(db, family, moved, version, ('digues', x), ('digues', y))
        target = preview(db, family, changed, 'reseaux_equipements', ('digues', x))
        reclassify(db, target, 'Équipement', dict(nature_id='BOR', implantation_id='IND', service_id='IND'),
                   append_note=True)
        integrity(db)
    accept(complete)
    accept(selected)
    for mission in (complete, selected):
        for key in (same, removed, moved, changed):
            edit(mission, key, 'Saisie concurrente')
        plan = review(mission)
        for key in (same, removed, moved, changed):
            assert any(key in line for line in plan.conflicts), plan.summary()
        refused(lambda: transfer.integrate(source, root, *mission, importer, plan), 'conflit')
        with closing(sqlite3.connect(mission[0] / STORE)) as db:
            assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
    with closing(connect(source, readonly=True)) as db:
        values = dict(db.execute('SELECT id,commentaire FROM ouvrages_particuliers'))
        assert [values[k] for k in (terrain, other, desk, same)] == ['Terrain X', 'Terrain Y', 'Bureau X', 'Correction']
        assert db.execute('SELECT commentaire FROM digues WHERE id=?', (y,)).fetchone() == ('Bureau Y',)
        assert db.execute('SELECT digue_id FROM ouvrages_particuliers WHERE id=?', (moved,)).fetchone() == (y,)
        assert changed not in values and removed not in values
        assert db.execute('SELECT id FROM reseaux_equipements WHERE id=?', (changed,)).fetchone() == (changed,)
        integrity(db)
    print('Concurrence · deux digues, missions complète et sélective, rejeux et quatre conflits ciblés', flush=True)


def storage_crs(out):
    """Petits projets autonomes dans les dix SCR, sans dépendance envers Montagny."""
    from tests.model.test_prestations_objets_912 import Fixture

    for srid in QUALIFIED_BUSINESS_CRS:
        office = out / str(srid)
        office.mkdir()
        (office / 'photos').mkdir()
        f = Fixture(office / 'modele.sqlite', srid)
        with closing(f.db) as db, transaction(db):
            f.prestation()
        folder, token = prepare(f.path, office, office / 'terrain', f.actor)
        check_project(folder, srid, 1)
        components, faults, mixture, disorder, direct, inherited = with_store(
            folder, lambda store: collect(store, f.actor, f.digue))
        with closing(sqlite3.connect(folder / STORE)) as db:
            initial = links(db, mixture, mobile=True)
        with_store(folder, lambda store: choose(store, f.actor, mixture, initial.values(),
                                                components + faults, sources=components + faults))
        with closing(sqlite3.connect(folder / STORE)) as db:
            expected = links(db, mixture, mobile=True)
        plan = transfer.preview(f.path, office, folder, token)
        assert plan.steps and not (plan.errors or plan.conflicts), plan.summary()
        transfer.integrate(f.path, office, folder, token, f.actor, plan)
        with closing(connect(f.path, readonly=True)) as db:
            assert len(expected) == 5 and all(expected[key] == link for key, link in initial.items())
            check_capture(db, mixture, expected, ASSOCIATED, (1, 5, 12.5), srid, informational=0)
            assert db.execute('SELECT contribue_emprise FROM prestations_objets WHERE desordre_id IS NOT NULL AND prestation_id=?',
                              (mixture,)).fetchall() == [(1,), (1,)]
            assert db.execute('SELECT DISTINCT ST_SRID(geom) FROM prestations_carte WHERE id IN (?,?,?)',
                              (disorder, direct, inherited)).fetchall() == [(srid,)]
            integrity(db)
        print(f'EPSG:{srid} · retour validé', flush=True)



def geometry_inheritance_cycle(out):
    """Les modes et les dessins restent distincts dans une vraie mission éditée via OGR."""
    from tests.model.test_prestations_objets_912 import Fixture, uid

    office = out / 'heritages'
    office.mkdir()
    f = Fixture(office / 'modele.sqlite')
    source = f.path
    with closing(f.db) as db, transaction(db):
        parent = f.prestation()
        mixed = f.prestation()
        disorder = uid()
        db.execute("INSERT INTO desordres(id,digue_id,date_debut) VALUES(?,?,'2025-01-01')",(disorder,f.digue))
        db.execute("UPDATE prestations SET mode='PARENT',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(parent,))
        first = f.objet('equipements_mesure','POINT(1 1)')
        f.link(mixed,disorder,'desordre_id')
        f.link(mixed,first)
        db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(mixed,))
    selection = Selection(objects=(('digues',f.digue),),photos='none')
    folder, receipt = prepare(source, office, office/'collecte', f.actor, selection=selection)
    with closing(connect(source,f.actor)) as db, transaction(db):
        db.execute("UPDATE digues SET geom=GeomFromText('LINESTRING(0 0,20 0)',2154) WHERE id=?",(f.digue,))
    def descriptive(store):
        feature(store,OWNER,parent,description='Parent · précision')
        feature(store,OWNER,mixed,description='Objets · précision')
        new = create_disorder(store,None,f.actor,dict(famille='digues',parent_id=f.digue,date_debut='2026-03-01'))
        create(store,'p_observations_100',100,f.actor,dict(famille='desordres',parent_id=new,
            date_observation='2026-03-01',designation='Constat sans dessin'))
        return new
    new = with_store(folder,descriptive)
    plan = transfer.preview(source,office,folder,receipt)
    assert not (plan.errors or plan.conflicts),plan.summary()
    transfer.integrate(source,office,folder,receipt,f.actor,plan)
    with closing(connect(source,readonly=True)) as db:
        assert db.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?",(parent,)).fetchone()==('PARENT',None,None,None)
        assert db.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?",(mixed,)).fetchone()==('ASSOCIATIONS',None,None,None)
        assert db.execute("SELECT longueur_m FROM prestations_carte WHERE id=?",(mixed,)).fetchone()==(20,)
        assert db.execute("SELECT d.geometry,ST_Length(v.geometry) FROM desordres d JOIN v_desordres_geometrie v ON v.id=d.id WHERE d.id=?",(new,)).fetchone()==(None,20.)
        integrity(db)
    again = transfer.preview(source,office,folder,receipt)
    assert not (again.steps or again.errors or again.conflicts),again.summary()
    # Une décision géométrique fondée sur une source héritée modifiée au bureau est un conflit.
    fresh, token = prepare(source,office,office/'nouveau',f.actor)
    with closing(connect(source,f.actor)) as db, transaction(db):
        db.execute("UPDATE digues SET geom=GeomFromText('LINESTRING(0 0,30 0)',2154) WHERE id=?",(f.digue,))
    with closing(sqlite3.connect(fresh/STORE)) as db:
        old = links(db,mixed,mobile=True)
    with_store(fresh,lambda store: choose(store,f.actor,mixed,old.values(),
        [*old,'desordres/'+new],sources=[*old,'desordres/'+new]))
    rejected = transfer.preview(source,office,fresh,token)
    assert rejected.conflicts and not rejected.errors,rejected.summary()
    with closing(connect(source,readonly=True)) as db:
        assert len(links(db,mixed))==2
        assert db.execute("SELECT longueur_m FROM prestations_carte WHERE id=?",(mixed,)).fetchone()==(30,)
    from gemapi_qgis.lifecycle import execute, prepare as prepare_lifecycle
    stale, stale_receipt = prepare(source, office, office/'avant-suppression-bureau', f.actor)
    with_store(stale, lambda store: feature(store, 'p_desordres_100', new, designation='Saisie terrain tardive'))
    with closing(connect(source,f.actor)) as db:
        execute(db, prepare_lifecycle(db, 'delete', (('desordres', new),)))
    refused_return = transfer.preview(source, office, stale, stale_receipt)
    assert refused_return.conflicts and not refused_return.steps, refused_return.summary()
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT 1 FROM desordres WHERE id=?', (new,)).fetchone() is None
    print('Héritages · dessins facultatifs, retour descriptif, dépendance géométrique modifiée et rejeu validés',flush=True)
    print('Cycle de vie · aucun retour ne recrée le désordre supprimé au bureau', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('montagny', type=Path)
    cli.add_argument('sortie', type=Path)
    cli.add_argument('--scr', action='store_true', help='Ajouter les dix projets de contrôle des SCR')
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    geometry_inheritance_cycle(args.sortie.resolve())
    observation_cycle(args.montagny.resolve(), args.sortie.resolve())
    classification_cycle(args.montagny.resolve(), args.sortie.resolve())
    concurrency_cycle(args.montagny.resolve(), args.sortie.resolve())
    qualify(args.montagny.resolve(), args.sortie.resolve())
    if args.scr:
        storage_crs(args.sortie.resolve())
