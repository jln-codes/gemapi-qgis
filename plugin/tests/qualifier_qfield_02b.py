"""Recette indépendante du retour et des contrats canoniques GEMAPI 909."""
import argparse
import json
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from unittest.mock import patch
from uuid import uuid4

from osgeo import ogr
from qgis.core import QgsApplication, QgsProject

from gemapi_qgis.database_builder import build_database
from gemapi_qgis.spatialite import connect, create_technician, transaction
from gemapi_qgis.surveillance_media import pending
from gemapi_terrain.data import FIELDS, STORE, exchange_db
from gemapi_terrain.package import prepare
from gemapi_terrain.transfer import integrate, preview


def feature(store, table, uid, **changes):
    layer = store.GetLayerByName(table)
    layer.SetAttributeFilter(f"id='{uid}'")
    item = layer.GetNextFeature()
    layer.SetAttributeFilter(None)
    assert item is not None, (table, uid)
    for field, value in changes.items():
        item.SetField(field, value)
    assert layer.SetFeature(item) == 0


def create_prestation(store, table='collecte_points', wkt='MULTIPOINT ((833450 6508500))', uid=None, **changes):
    layer = store.GetLayerByName(table)
    template = store.GetLayerByName('collecte_lignes').GetNextFeature()
    item = ogr.Feature(layer.GetLayerDefn())
    values = {**{field: template.GetField(field) for field in (*FIELDS, 'famille', 'parent_id')},
              'id': uid or str(uuid4()), 'designation': 'Recette QField', 'instant': '2026-03-01T10:15:00Z',
              'auteur_id': template.GetField('auteur_id'), **changes}
    for key, value in values.items():
        if value is not None:
            item.SetField(key, value)
    item.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
    assert layer.CreateFeature(item) == 0
    return values['id']


def prestation(layer, photo_parent=None):
    layer.ResetReading()
    for feature in layer:
        uid = feature.GetField('id')
        if photo_parent is None or uid not in photo_parent:
            return uid
    raise AssertionError('Témoin indisponible.')


def add_photo(folder, store, parent, image, order):
    uid, filename = str(uuid4()), f'photos/{uuid4()}.jpg'
    shutil.copyfile(image, folder / filename)
    layer = store.GetLayerByName('collecte_photos')
    layer.ResetReading()
    author = layer.GetNextFeature().GetField('auteur_id')
    photo = ogr.Feature(layer.GetLayerDefn())
    for name, value in {'id': uid, 'prestation_id': parent, 'ordre': order, 'storage_key': filename,
                        'commentaire': f'Photo {order}', 'auteur_id': author, 'instant': '2026-03-01T10:16:00Z'}.items():
        photo.SetField(name, value)
    assert layer.CreateFeature(photo) == 0
    return uid, filename


def with_store(folder, edit):
    store = ogr.Open(str(folder / STORE), 1)
    assert store
    result = edit(store)
    store = None
    return result


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        field_author, desk_author = [row[0] for row in db.execute('SELECT id FROM techniciens ORDER BY id LIMIT 2')]
    missing_parent = str(uuid4())
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute("INSERT INTO sites_terrestres(id,designation,geom) "
                   "SELECT ?, 'Site de recette supprimable',geom FROM sites_terrestres LIMIT 1", (missing_parent,))
        capture_parent, = db.execute("SELECT id FROM sites_terrestres WHERE id<>? LIMIT 1", (missing_parent,)).fetchone()
    witness = source.read_bytes()
    folder, receipt = prepare(source, office, out / 'terrain', field_author)
    assert source.read_bytes() == witness
    other, token = prepare(source, office, out / 'second-terrain', desk_author)
    has_photo = set()
    with exchange_db(folder / STORE) as mobile:
        has_photo = {row[0] for row in mobile.execute('SELECT DISTINCT prestation_id FROM collecte_photos')}
    observed = {}
    def edit(store):
        layer = store.GetLayerByName('collecte_points')
        layer.ResetReading()
        edit_id = next(item.GetField('id') for item in layer)
        feature(store, 'collecte_points', edit_id, designation='Modifié sur le terrain')
        delete_id = prestation(store.GetLayerByName('collecte_polygones'), has_photo)
        feature(store, 'collecte_polygones', delete_id, retirer=1)
        point = create_prestation(store)
        line = create_prestation(store, 'collecte_lignes', 'MULTILINESTRING ((833450 6508500,833453 6508504))')
        poly = create_prestation(store, 'collecte_polygones',
                                 'MULTIPOLYGON (((833450 6508500,833454 6508500,833450 6508503,833450 6508500)))', multiple=1)
        observed['capture'] = create_prestation(store, famille='sites_terrestres', parent_id=capture_parent, reprendre=1)
        photograph, name = add_photo(folder, store, point, next((office / 'photos').glob('*.jpg')), 1)
        second, _ = add_photo(folder, store, point, next((office / 'photos').glob('*.jpg')), 2)
        feature(store, 'collecte_photos', photograph, ordre=3, commentaire='Commentaire corrigé')
        old_photo = store.GetLayerByName('collecte_photos').GetNextFeature()
        observed['photo'] = old_photo.GetField('id')
        feature(store, 'collecte_photos', observed['photo'], ordre=9, commentaire='Commentaire sur une photo existante')
        return edit_id, delete_id, point, line, poly, photograph, second, name
    edit_id, delete_id, point, line, poly, photo, second, name = with_store(folder, edit)
    with closing(connect(source, desk_author)) as db, transaction(db):
        office_id, = db.execute('SELECT id FROM prestations WHERE id NOT IN (?,?) LIMIT 1', (edit_id, delete_id)).fetchone()
        db.execute('UPDATE prestations SET designation=? WHERE id=?', ('Modification uniquement bureau', office_id))
    baseline = preview(source, office, folder, receipt)
    assert not baseline.errors and not baseline.conflicts and len(baseline.steps) == 9, baseline.summary()
    print(baseline.summary(), flush=True)
    before_files = set((office / 'photos').iterdir())
    before = source.read_bytes()
    with (folder / name).open('rb') as stream:
        photo_bytes = stream.read()
    (folder / name).unlink()
    invalid = preview(source, office, folder, receipt)
    assert invalid.errors and not invalid.conflicts and source.read_bytes() == before
    (folder / name).write_bytes(b'Fichier invalide')
    assert preview(source, office, folder, receipt).errors
    (folder / name).write_bytes(photo_bytes)
    from gemapi_terrain import transfer
    write = transfer.apply_steps
    def forced_rollback(*args):
        write(*args)
        raise sqlite3.IntegrityError('Échec provoqué après les écritures')
    with patch.object(transfer, 'apply_steps', side_effect=forced_rollback):
        try:
            integrate(source, office, folder, receipt, desk_author, baseline)
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError('Écriture de qualification validée.')
    assert set((office / 'photos').iterdir()) == before_files and not pending(office)
    with closing(connect(source, readonly=True)) as db:
        assert not db.execute('SELECT 1 FROM prestations WHERE id=?', (point,)).fetchone()
    journal = integrate(source, office, folder, receipt, desk_author, baseline)
    audit = json.loads(journal.read_text())
    assert audit['technicien_import'] == desk_author and audit['auteur_terrain'] == field_author
    assert all(step['provenance']['auteur_terrain'] == field_author for step in audit['opérations'])
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT designation FROM prestations WHERE id=?', (office_id,)).fetchone() == (
            'Modification uniquement bureau',)
        assert not db.execute('SELECT 1 FROM prestations WHERE id=?', (delete_id,)).fetchone()
        assert db.execute('SELECT designation,cree_par,modifie_par FROM prestations WHERE id=?', (edit_id,)).fetchone() == ('Modifié sur le terrain', None, field_author)
        rows = [db.execute('SELECT GeometryType(geom),nombre_points,longueur_m,surface_m2,capture_le,cree_par,modifie_par '
                           'FROM prestations WHERE id=?', (uid,)).fetchone() for uid in (point, line, poly)]
        assert [row[0] for row in rows] == ['POINT', 'LINESTRING', 'MULTIPOLYGON'], rows
        assert rows[0][1] == 1 and rows[1][2] == 5 and rows[2][3] == 6
        assert all(row[-3:] == ('2026-03-01T10:15:00Z', field_author, field_author) for row in rows)
        assert db.execute('SELECT p.geom=s.geom,p.origine_mesures,p.capture_le FROM prestations p '
                          'JOIN sites_terrestres s ON s.id=p.site_terrestre_id WHERE p.id=?',
                          (observed['capture'],)).fetchone() == (1, 'Patrimoine de rattachement', '2026-03-01T10:15:00Z')
        assert db.execute('SELECT ordre,commentaire,cree_par,modifie_par FROM photos WHERE id=?', (observed['photo'],)).fetchone() == (
            9, 'Commentaire sur une photo existante', None, field_author)
        path, rank, comment = db.execute('SELECT storage_key,ordre,commentaire FROM photos WHERE id=?', (photo,)).fetchone()
        assert (rank, comment) == (3, 'Commentaire corrigé') and (office / path).read_bytes() == photo_bytes
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    repeat = preview(source, office, folder, receipt)
    assert not repeat.steps and not repeat.errors and not repeat.conflicts and repeat.replayed == 9, repeat.summary()
    with_store(other, lambda store: feature(store, 'collecte_points', edit_id, designation='Conflit du second terrain'))
    assert preview(source, office, other, token).conflicts
    with_store(other, lambda store: create_prestation(store, uid=point, designation='Collision'))
    assert any('collision' in part for part in preview(source, office, other, token).conflicts)
    with_store(other, lambda store: create_prestation(store, famille='sites_terrestres', parent_id=missing_parent))
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute("UPDATE sites_terrestres SET designation='Site modifié' WHERE id=?", (missing_parent,))
    assert any('Parent modifié' in item for item in preview(source, office, other, token).conflicts)
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute('DELETE FROM sites_terrestres WHERE id=?', (missing_parent,))
    assert any('Parent disparu' in item for item in preview(source, office, other, token).conflicts)
    with closing(sqlite3.connect(other / STORE)) as db, db:
        db.execute('DROP TRIGGER collecte_polygones_retirer')
    def remove_row(store):
        layer = store.GetLayerByName('collecte_polygones')
        layer.SetAttributeFilter(f"id='{delete_id}'")
        assert layer.DeleteFeature(layer.GetNextFeature().GetFID()) == 0
    with_store(other, remove_row)
    assert any('fiche de départ absente' in item for item in preview(source, office, other, token).errors)
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute('UPDATE techniciens SET actif=0 WHERE id=?', (field_author,))
    assert any('désactivé' in error for error in preview(source, office, folder, receipt).errors)
    for srid in (2154, 3948):
        blank = out / f'neuf-{srid}'
        blank.mkdir()
        dbpath = blank / 'vierge.sqlite'
        build_database(dbpath, srid=srid)
        with closing(connect(dbpath)) as db:
            bootstrap = create_technician(db, 'Témoin', 'Recette')
        if srid == 3948:
            with closing(connect(dbpath, bootstrap)) as db, transaction(db):
                db.execute("INSERT INTO sites_terrestres(designation,geom) VALUES "
                           "('Site de recette CC48',GeomFromText("
                           "'MULTIPOLYGON (((1833659 6941640,1833663 6941640,1833659 6941643,1833659 6941640)))',3948))")
        terrain, receipt_blank = prepare(dbpath, blank, out / f'terrain-{srid}', bootstrap)
        project = QgsProject()
        assert project.read(str(terrain / 'prestations_terrain.qgz'))
        assert project.crs().authid() == f'EPSG:{srid}'
        assert all(layer.isValid() for layer in project.mapLayers().values())
        if srid == 3948:
            site, = project.mapLayersByName('Site terrestre')
            assert site.featureCount() == 1 and site.crs().authid() == 'EPSG:3948'
        assert not preview(dbpath, blank, terrain, receipt_blank).steps
        project.clear()
    print('Retour atomique et reprise · invariants 909 · deux collectes · projets vierges EPSG:2154 et EPSG:3948', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('fixture', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    qualify(args.fixture.resolve(), args.sortie.resolve())
