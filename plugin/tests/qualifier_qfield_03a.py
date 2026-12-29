"""Qualifier le cycle patrimonial depuis des GeoPackages fictifs."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

from osgeo import ogr
from qgis.core import QgsApplication

from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.record import LINKED_OBJECTS
from gemapi_qgis.terrain.data import STORE, exchange_db
from gemapi_qgis.terrain.heritage import contracts
from gemapi_qgis.terrain.package import prepare
from gemapi_qgis.terrain.transfer import integrate, preview
from qualifier_qfield_02b import create_prestation, delete, feature, with_store

SHAPES = {
    1: 'POINT (833450 6508500)',
    2: 'LINESTRING (833450 6508500,833451 6508501)',
    3: 'POLYGON ((833450 6508500,833455 6508500,833455 6508505,833450 6508500))',
    4: 'MULTIPOINT ((833450 6508500),(833451 6508501))',
    5: 'MULTILINESTRING ((833450 6508500,833451 6508501),(833452 6508502,833454 6508505))',
    6: 'MULTIPOLYGON (((833450 6508500,833455 6508500,833455 6508505,833450 6508500)))',
}


def create(store, table, kind, author, fields, *, wkt=None):
    layer = store.GetLayerByName(table)
    record = ogr.Feature(layer.GetLayerDefn())
    if table.startswith('p_') and layer.GetLayerDefn().GetFieldIndex('date_debut') >= 0:
        fields = {'date_debut': '2025-01-01', **fields}
    uid = str(uuid4())
    for name, value in {'id': uid, 'auteur_id': author, 'instant': '2026-03-01T10:15:00Z', **fields}.items():
        record.SetField(name, value)
    if wkt or kind in SHAPES:
        record.SetGeometry(ogr.CreateGeometryFromWkt(wkt or SHAPES[kind]))
    assert layer.CreateFeature(record) == 0
    return uid



def create_disorder(store, kind, author, fields, *, wkt=None):
    """Fiche unique, puis dessin facultatif dans la dimension choisie."""
    uid = create(store, 'p_desordres_100', 100, author, fields)
    if kind is not None:
        suffix = ('points','lignes','polygones')[(kind-1)%3]
        layer = store.GetLayerByName('desordre_geom_'+suffix)
        record = ogr.Feature(layer.GetLayerDefn())
        record.SetField('desordre_id',uid)
        record.SetGeometry(ogr.ForceTo(ogr.CreateGeometryFromWkt(wkt or SHAPES[kind]),kind))
        assert layer.CreateFeature(record)==0
    return uid


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom LIMIT 2')]
        initial_extents = {family: dict(db.execute(f'SELECT id,geom FROM {family}'))
                           for family in ('ah', 'systemes')}
        specs = contracts(db)
        rows = {field.reference: db.execute(f'SELECT id FROM {field.reference} ORDER BY id LIMIT 1').fetchone()[0]
                for spec in specs.values() for field in spec.fields if field.required and field.reference}
        examples = {
            'parties_physiques': ('type_partie_id', 'TALUS', 'Talus'),
            'structures_constitutives': ('type_structure_id', 'RefNature:3', 'Palplanches'),
            'ouvrages_hydrauliques': ('type_id', 'VAN', 'Vanne'),
            'reseaux_equipements': ('nature_id', 'ARM', 'ARM'),
            'ouvrages_particuliers': ('type_id', 'BAR', 'Barrière'),
            'equipements_mesure': ('type_id', 'PIE', 'Piézomètre'),
            'cheminements': ('type_cheminement_id', 'VAC', "Voie d'accès"),
            'vegetation': ('famille_vegetation', 'ARBRES', 'Arbres'),
        }
        digue, = db.execute('SELECT id FROM digues LIMIT 1').fetchone()
        systeme, = db.execute('SELECT systeme_endiguement_id FROM digues WHERE id=?', (digue,)).fetchone()
        ah, old_name, ah_author, ah_geom = db.execute(
            'SELECT id,designation,cree_par,geom FROM ah ORDER BY id LIMIT 1').fetchone()
        old_storage, = db.execute('SELECT id FROM ah_stockage ORDER BY id LIMIT 1').fetchone()
        existing_observation = db.execute(
            "SELECT parent_famille,parent_id FROM v_liens_patrimoine WHERE famille IN ('observations','desordres') "
            "AND parent_famille='ah_sections' LIMIT 1").fetchone()
    start = perf_counter()
    folder, receipt = prepare(source, office, out / 'terrain', author)
    print(f'Départ Montagny : {perf_counter()-start:.3f} s', flush=True)
    created = {}
    renamed = 'AH renommé pendant la mission'

    def fieldwork(store):
        parents = {'digues': digue, 'ah': ah, 'systemes': systeme}
        try:
            create(store, 'p_ah_100', 100, author, {'designation': 'AH interdit'})
        except RuntimeError as err:
            assert 'au bureau' in str(err)
        else:
            raise AssertionError('Création AH acceptée.')
        for family, spec in specs.items():
            if family == 'ah':
                continue
            for table, kind in spec.layers():
                fields = {} if family in LINKED_OBJECTS else {'designation': f'Recette {family} {kind}'}
                if spec.parents:
                    preferred = next(name for name in ('systemes', 'ah', 'ah_stockage', 'ah_ouvrage', 'milieux_naturels', 'digues')
                                     if name in spec.parents and name in parents)
                    fields.update(famille=preferred, parent_id=parents[preferred])
                for field in spec.fields:
                    if field.required and field.reference:
                        fields[field.name] = rows[field.reference]
                if family in examples:
                    key, value, _ = examples[family]
                    fields[key] = value
                if family == 'vegetation' and kind == 4:
                    fields['invasive'] = 1  # Les deux autres dimensions gardent le défaut 0.
                if spec.valid:
                    fields['valid'] = 1  # Un retour modifié ne valide rien au bureau.
                uid = create(store, table, kind, author, fields)
                created[(family, uid)] = kind
                parents.setdefault(family, uid)
        feature(store, 'p_ah_100', parents['ah'], designation=renamed)
        layer = store.GetLayerByName('catalogue')
        layer.SetAttributeFilter(f"id='{parents['ah']}'")
        assert layer.GetNextFeature().GetField('libelle') == renamed
        layer.SetAttributeFilter(None)
        cancelled = create(store, 'p_digues_2', 2, author,
                           {'designation': 'Digue abandonnée', 'famille': 'systemes', 'parent_id': systeme})
        assert delete(store, 'p_digues_2', cancelled) == 0
        # Préserver un changement de famille dans la même mise à jour.
        feature(store, 'p_equipements_mesure_4', parents['equipements_mesure'],
                famille='ah_ouvrage', parent_id=parents['ah_ouvrage'])
        prestation = create_prestation(
            store, None, famille='ah_stockage', parent_id=parents['ah_stockage'],
            origine='Patrimoine de rattachement')
        layer = store.GetLayerByName('p_ah_100')
        layer.SetAttributeFilter(f"id='{parents['ah']}'")
        row = layer.GetNextFeature()
        try:
            refused = layer.DeleteFeature(row.GetFID()) != 0
        except RuntimeError as err:
            refused = 'objets liés' in str(err)
        assert refused
        layer.SetAttributeFilter(None)
        if existing_observation:
            table, kind = next(specs['ah_sections'].layers())
            try:
                refused = delete(store, table, existing_observation[1]) != 0
            except RuntimeError as err:
                refused = 'objets liés' in str(err)
            assert refused
        return parents, prestation, cancelled

    parents, prestation, abandoned = with_store(folder, fieldwork)
    with exchange_db(folder / STORE) as mobile:
        assert not mobile.execute('SELECT 1 FROM catalogue WHERE id=?', (abandoned,)).fetchone()
        automatic = {(family, uid): name for family, uid, name in mobile.execute(
            'SELECT famille,id,designation FROM collecte_designations')}
        assert set(automatic) == {key for key in created if key[0] in LINKED_OBJECTS}
    start = perf_counter()
    plan = preview(source, office, folder, receipt)
    print(f'Bilan Montagny : {perf_counter()-start:.3f} s', flush=True)
    assert not plan.errors and not plan.conflicts and len(plan.steps) == len(created)+2, plan.summary()
    from gemapi_qgis.terrain import transfer
    write = transfer.apply_steps

    def fail(*args):
        write(*args)
        raise sqlite3.IntegrityError('Rollback de qualification')

    with patch.object(transfer, 'apply_steps', side_effect=fail):
        try:
            integrate(source, office, folder, receipt, importer, plan)
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError('Échec provoqué ignoré.')
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT designation FROM ah WHERE id=?', (ah,)).fetchone() == (old_name,)
        assert not db.execute('SELECT 1 FROM digues WHERE id=?', (next(uid for family, uid in created if family == 'digues'),)).fetchone()
    integrate(source, office, folder, receipt, importer, plan)
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT designation,cree_par,geom FROM ah WHERE id=?', (ah,)).fetchone() == (renamed, ah_author, ah_geom)
        for family, extents in initial_extents.items():
            assert all(db.execute(f'SELECT geom FROM {family} WHERE id=?', (uid,)).fetchone() == (geom,)
                       for uid, geom in extents.items())
        assert db.execute('SELECT ah_id FROM ah_stockage WHERE id=?', (parents['ah_stockage'],)).fetchone() == (parents['ah'],)
        assert db.execute('SELECT ah_ouvrage_id,ah_stockage_id,valid FROM equipements_mesure WHERE id=?',
                          (parents['equipements_mesure'],)).fetchone() == (parents['ah_ouvrage'], None, 0)
        assert db.execute('SELECT valid FROM ah_sections WHERE id=?', (parents['ah_sections'],)).fetchone() == (0,)
        assert db.execute('SELECT p.geom=s.geom,p.mode,p.cree_par FROM prestations_carte p '
                          'JOIN ah_stockage s ON p.ah_stockage_id=s.id WHERE p.id=?', (prestation,)).fetchone() == (
                              1, 'PARENT', author)
        for (family, uid), kind in created.items():
            if family == 'vegetation':
                assert db.execute('SELECT invasive FROM vegetation WHERE id=?', (uid,)).fetchone() == (int(kind == 4),)
            spec = specs[family]
            assert db.execute(f'SELECT cree_par FROM {family} WHERE id=?', (uid,)).fetchone() == (author,)
            if family in LINKED_OBJECTS:
                prefix, name = db.execute(
                    'SELECT prefixe,designation FROM v_numerotation_objets WHERE famille=? AND id=?',
                    (family, uid)).fetchone()
                assert prefix == examples[family][2], (family, prefix)
                assert name == automatic[family, uid] and name.startswith(prefix + '-'), (family, prefix, name)
                assert int(name[len(prefix)+1:]) > 0
            if spec.valid:
                assert db.execute(f'SELECT valid FROM {family} WHERE id=?', (uid,)).fetchone() == (0,)
            if kind in SHAPES:
                expected = 3 if kind == 6 and family != 'milieux_naturels' else kind
                assert db.execute(f'SELECT GeometryType({spec.geometry}) FROM {family} WHERE id=?', (uid,)).fetchone() == (
                    ogr.GeometryTypeToName(expected).replace(' ', '').upper(),)
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    repeat = preview(source, office, folder, receipt)
    assert not repeat.steps and not repeat.errors and not repeat.conflicts and repeat.replayed == len(plan.steps), repeat.summary()

    # Deux départs connaissent l'objet au même état. Le second changement diverge.
    folder2, receipt2 = prepare(source, office, out / 'transfert', author)
    folder3, receipt3 = prepare(source, office, out / 'conflit', importer)

    def transfer_and_delete(store):
        moved = 0
        for family, spec in specs.items():
            if 'ah_stockage' not in spec.parents:
                continue
            for table, _ in spec.layers():
                layer = store.GetLayerByName(table)
                layer.SetAttributeFilter(f"famille='ah_stockage' AND parent_id='{parents['ah_stockage']}'")
                ids = {row.GetField('id') for row in layer}
                layer.SetAttributeFilter(None)
                if family == 'equipements_mesure':
                    ids.add(parents['equipements_mesure'])
                for uid in ids:
                    updates = {'invasive': 0} if family == 'vegetation' and uid == parents[family] else {}
                    feature(store, table, uid, famille='ah_stockage', parent_id=old_storage, **updates)
                    moved += 1
        assert delete(store, 'collecte_prestations', prestation) == 0
        assert delete(store, 'p_ah_stockage_3', parents['ah_stockage']) == 0
        return moved

    moved = with_store(folder2, transfer_and_delete)
    with_store(folder3, lambda store: feature(store, 'p_equipements_mesure_4', parents['equipements_mesure'],
                                              designation='Modifié dans une autre mission'))
    second = preview(source, office, folder2, receipt2)
    assert not second.errors and not second.conflicts and len(second.steps) == moved + 2, second.summary()
    integrate(source, office, folder2, receipt2, importer, second)
    assert preview(source, office, folder3, receipt3).conflicts
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT ah_stockage_id FROM equipements_mesure WHERE id=?',
                          (parents['equipements_mesure'],)).fetchone() == (old_storage,)
        assert not db.execute('SELECT 1 FROM ah_stockage WHERE id=?', (parents['ah_stockage'],)).fetchone()
        assert db.execute('SELECT invasive FROM vegetation WHERE id=?', (parents['vegetation'],)).fetchone() == (0,)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    print(f'{len(created)} combinaisons famille/dimension, transfert, suppression inverse, conflit et rollback', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('montagny', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    app = QgsApplication([], False)
    app.initQgis()
    args.sortie.mkdir()
    qualify(args.montagny.resolve(), args.sortie.resolve())
