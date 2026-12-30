"""Recette indépendante du retour et des contrats canoniques GEMAPI 925."""
import argparse
import json
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from osgeo import ogr
from qgis.core import QgsApplication, QgsProject

from gemapi_qgis.database_builder import build_database
from gemapi_qgis.spatialite import connect, create_technician, transaction
from gemapi_qgis.surveillance_media import pending
from gemapi_qgis.terrain.data import EDITION, FIELDS, STORE, exchange_db
from gemapi_qgis.terrain.package import locate_receipt, open_return, prepare, prepare_mission
from gemapi_qgis.terrain.transfer import integrate, preview

FULL = EDITION == 'gemapi'
FAMILY, FK = ('milieux_naturels', 'milieu_naturel_id') if FULL else ('ah_stockage', 'ah_stockage_id')


def feature(store, table, uid, **changes):
    layer = store.GetLayerByName(table)
    layer.SetAttributeFilter(f"id='{uid}'")
    item = layer.GetNextFeature()
    layer.SetAttributeFilter(None)
    assert item is not None, (table, uid)
    for field, value in changes.items():
        item.SetField(field, value)
    assert layer.SetFeature(item) == 0


INSTANT = '2026-03-01T10:15:00.000000Z'


def draw(store, uid, wkt, author, instant=INSTANT):
    shape = ogr.CreateGeometryFromWkt(wkt)
    kind = shape.GetGeometryType()
    assert 4 <= kind <= 6, wkt
    suffix = ('points', 'lignes', 'polygones')[kind - 4]
    layer = store.GetLayerByName('dessin_' + suffix)
    item = ogr.Feature(layer.GetLayerDefn())
    item.SetField('prestation_id', uid)
    item.SetField('auteur_id', author)
    item.SetField('instant', instant)
    item.SetGeometry(shape)
    assert layer.CreateFeature(item) == 0


def create_prestation(store, wkt='MULTIPOINT ((833450 6508500))', uid=None, **changes):
    """Fiche non spatiale puis, en saisie propre seulement, dessin typé."""
    layer = store.GetLayerByName('collecte_prestations')
    layer.ResetReading()
    template = layer.GetNextFeature()
    item = ogr.Feature(layer.GetLayerDefn())
    values = {**{field: template.GetField(field) for field in (*FIELDS, 'famille', 'parent_id')},
              'id': uid or str(uuid4()), 'designation': 'Recette QField', 'instant': INSTANT,
              'auteur_id': template.GetField('auteur_id'), **changes}
    if 'selection' in values:
        selection = values.pop('selection')
        forms = {}
        if wkt:
            kind = ogr.CreateGeometryFromWkt(wkt).GetGeometryType()
            forms[('points','lignes','polygones')[kind - 4]] = wkt
        command = store.GetLayerByName('collecte_validation')
        feature = ogr.Feature(command.GetLayerDefn())
        info = store.ExecuteSQL('SELECT identifiant FROM collecte_info', dialect='SQLITE')
        feature.SetField('mission', info.GetNextFeature().GetField('identifiant'))
        store.ReleaseResultSet(info)
        feature.SetField('famille', 'prestations')
        feature.SetField('auteur_id', values['auteur_id'])
        feature.SetField('instant', INSTANT)
        feature.SetField('operation', json.dumps(dict(fiche=values, initial=[], formes=forms,
                                                      selection=json.loads(selection))))
        assert command.CreateFeature(feature) == 0
        return values['id']
    for key, value in values.items():
        if value is not None:
            item.SetField(key, value)
    assert layer.CreateFeature(item) == 0
    if wkt:
        draw(store, values['id'], wkt, values['auteur_id'])
    return values['id']


def delete(store, table, uid):
    layer = store.GetLayerByName(table)
    layer.SetAttributeFilter(f"id='{uid}'")
    item = layer.GetNextFeature()
    layer.SetAttributeFilter(None)
    assert item is not None, (table, uid)
    return layer.DeleteFeature(item.GetFID())


def parent_capture(store, family, uid):
    return create_prestation(store, None, famille=family, parent_id=uid, origine='Patrimoine de rattachement')


def add_photo(folder, store, parent, image, order):
    from qualifier_qfield_03b import attachment_path

    uid, filename = str(uuid4()), attachment_path(folder, prestation=parent)
    (folder / filename).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(image, folder / filename)
    layer = store.GetLayerByName('collecte_photos')
    layer.ResetReading()
    author = layer.GetNextFeature().GetField('auteur_id')
    photo = ogr.Feature(layer.GetLayerDefn())
    for name, value in {'id': uid, 'prestation_id': parent, 'storage_key': filename,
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
        office_paths = dict(db.execute('SELECT id,storage_key FROM photos WHERE storage_key IS NOT NULL'))
    missing_parent = str(uuid4())
    with closing(connect(source, desk_author)) as db, transaction(db):
        extra = '' if FULL else ',ah_id'
        db.execute(f"INSERT INTO {FAMILY}(date_debut,id,designation,geom{extra}) "
                   f"SELECT '2024-01-01',?, 'Parent de recette supprimable',geom{extra} FROM {FAMILY} LIMIT 1", (missing_parent,))
        capture_point, = db.execute("SELECT id FROM ouvrages_particuliers WHERE ST_Dimension(geometry)=0 LIMIT 1").fetchone()
        capture_line, = db.execute('SELECT id FROM digues LIMIT 1').fetchone()
        capture_parent, = db.execute(f"SELECT id FROM {FAMILY} WHERE id<>? LIMIT 1", (missing_parent,)).fetchone()
    witness = source.read_bytes()
    folder, receipt = prepare(source, office, out / 'terrain', field_author)
    assert source.read_bytes() == witness
    other, token = prepare(source, office, out / 'second-terrain', desk_author)
    with exchange_db(folder / STORE) as mobile:
        edit_id = mobile.execute('SELECT prestation_id FROM dessin_points LIMIT 1').fetchone()[0]
        delete_id = mobile.execute(
            'SELECT prestation_id FROM dessin_polygones WHERE prestation_id NOT IN '
            '(SELECT prestation_id FROM collecte_photos WHERE prestation_id IS NOT NULL) LIMIT 1').fetchone()[0]
    observed = {}
    def edit(store):
        feature(store, 'collecte_prestations', edit_id, designation='Modifié sur le terrain')
        assert delete(store, 'collecte_prestations', delete_id) == 0
        point = create_prestation(store)
        line = create_prestation(store, 'MULTILINESTRING ((833450 6508500,833453 6508504))')
        poly = create_prestation(store, 'MULTIPOLYGON (((833450 6508500,833454 6508500,833450 6508503,833450 6508500)))')
        observed['capture'] = parent_capture(store, FAMILY, capture_parent)
        observed['capture_point'] = parent_capture(store, 'ouvrages_particuliers', capture_point)
        observed['capture_line'] = parent_capture(store, 'digues', capture_line)
        observed['multipart'] = create_prestation(store, wkt='MULTIPOINT ((833450 6508500),(833451 6508501))')
        assert delete(store, 'collecte_prestations', create_prestation(store)) == 0
        photograph, name = add_photo(folder, store, point, next((office / 'photos').glob('*.jpg')), 1)
        second, _ = add_photo(folder, store, point, next((office / 'photos').glob('*.jpg')), 2)
        # Le format 3 de Terrain 0.1.2 exposait encore le champ valid.
        feature(store, 'collecte_photos', photograph, commentaire='Commentaire corrigé', valid=1)
        try:
            blocked = delete(store, 'collecte_prestations', point) != 0
        except RuntimeError as error:
            blocked = 'Supprimez d’abord' in str(error)
        assert blocked, 'Une prestation a été supprimée malgré ses photos'
        photos = store.GetLayerByName('collecte_photos')
        old_photo = photos.GetNextFeature()
        observed['photo'] = old_photo.GetField('id')
        observed['valid'] = old_photo.GetField('valid')
        feature(store, 'collecte_photos', observed['photo'], commentaire='Commentaire sur une photo existante',
                valid=1-observed['valid'])
        photos.ResetReading()
        for item in photos:
            old_uid = item.GetField('id')
            old_key = office_paths.get(old_uid)
            if old_uid not in (observed['photo'], photograph, second) and old_key and (office / old_key).is_file():
                observed['photo_supprimée'] = (old_uid, old_key)
                break
        assert delete(store, 'collecte_photos', observed['photo_supprimée'][0]) == 0
        return edit_id, delete_id, point, line, poly, photograph, second, name
    edit_id, delete_id, point, line, poly, photo, second, name = with_store(folder, edit)
    with closing(connect(source, desk_author)) as db, transaction(db):
        office_id, = db.execute('SELECT id FROM prestations WHERE id NOT IN (?,?) LIMIT 1', (edit_id, delete_id)).fetchone()
        db.execute('UPDATE prestations SET designation=? WHERE id=?', ('Modification uniquement bureau', office_id))
        db.execute(f"UPDATE {FAMILY} SET designation='Parent renommé au bureau' WHERE id=?", (capture_parent,))
    baseline = preview(source, office, folder, receipt)
    assert not baseline.errors and not baseline.conflicts and len(baseline.steps) == 13, baseline.summary()
    print(baseline.summary(), flush=True)
    def photo_files():
        return {path for root in ('photos', 'medias') for path in (office / root).rglob('*') if path.is_file()}

    before_files = photo_files()
    before = source.read_bytes()
    with (folder / name).open('rb') as stream:
        photo_bytes = stream.read()
    (folder / name).unlink()
    invalid = preview(source, office, folder, receipt)
    assert invalid.errors and not invalid.conflicts and source.read_bytes() == before
    (folder / name).write_bytes(b'Fichier invalide')
    assert preview(source, office, folder, receipt).errors
    (folder / name).write_bytes(photo_bytes)
    from gemapi_qgis.terrain import transfer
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
    assert photo_files() == before_files
    assert not pending(office)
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
        assert [row[0] for row in rows] == ['POINT', 'LINESTRING', 'POLYGON'], rows
        assert rows[0][1] == 1 and rows[1][2] == 5 and rows[2][3] == 6
        assert all(row[-3:] == ('2026-03-01T10:15:00.000000Z', field_author, field_author) for row in rows)
        assert db.execute('SELECT p.geom=s.geom,p.mode,p.capture_le FROM prestations_carte p '
                          f'JOIN {FAMILY} s ON s.id=p.{FK} WHERE p.id=?',
                          (observed['capture'],)).fetchone() == (1, 'PARENT', None)
        for family, field, geom in (('ouvrages_particuliers', 'ouvrage_particulier_id', 'geometry'),
                                    ('digues', 'digue_id', 'geom')):
            uid = observed['capture_point' if family == 'ouvrages_particuliers' else 'capture_line']
            assert db.execute(f'SELECT p.geom=s.{geom},p.mode FROM prestations_carte p '
                              f'JOIN {family} s ON s.id=p.{field} WHERE p.id=?', (uid,)).fetchone() == (
                                  1, 'PARENT')
        assert db.execute("SELECT GeometryType(geom) FROM prestations WHERE id=?", (observed['multipart'],)).fetchone() == ('MULTIPOINT',)
        assert db.execute('SELECT commentaire,cree_par,modifie_par FROM photos WHERE id=?', (observed['photo'],)).fetchone() == (
            'Commentaire sur une photo existante', None, field_author)
        assert db.execute('SELECT valid FROM photos WHERE id=?', (observed['photo'],)).fetchone() == (observed['valid'],)
        assert db.execute('SELECT valid FROM photos WHERE id=?', (photo,)).fetchone() == (0,)
        path, comment = db.execute('SELECT storage_key,commentaire FROM photos WHERE id=?', (photo,)).fetchone()
        assert comment == 'Commentaire corrigé' and (office / path).read_bytes() == photo_bytes
        photo_uid, old_key = observed['photo_supprimée']
        assert not db.execute('SELECT 1 FROM photos WHERE id=?', (photo_uid,)).fetchone()
        assert (office / old_key).is_file(), 'Fichier historique effacé'
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    repeat = preview(source, office, folder, receipt)
    assert not repeat.steps and not repeat.errors and not repeat.conflicts and repeat.replayed == 13, repeat.summary()
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute('UPDATE photos SET valid=1 WHERE id=?', (photo,))
    repeat = preview(source, office, folder, receipt)
    assert not repeat.steps and not repeat.conflicts and repeat.replayed == 13, repeat.summary()
    with_store(other, lambda store: feature(store, 'collecte_prestations', edit_id, designation='Conflit du second terrain'))
    assert preview(source, office, other, token).conflicts
    with_store(other, lambda store: create_prestation(store, uid=point, designation='Collision'))
    assert any('collision' in part for part in preview(source, office, other, token).conflicts)
    with_store(other, lambda store: create_prestation(store, famille=FAMILY, parent_id=missing_parent))
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute(f"UPDATE {FAMILY} SET designation='Parent modifié' WHERE id=?", (missing_parent,))
    assert not any('Parent' in item for item in preview(source, office, other, token).conflicts)
    with_store(other, lambda store: parent_capture(store, FAMILY, missing_parent))
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute(f'UPDATE {FAMILY} SET geom=ST_Translate(geom,1,1,0) WHERE id=?', (missing_parent,))
    assert any('Géométrie du nouveau parent modifiée' in item for item in preview(source, office, other, token).conflicts)
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute(f'DELETE FROM {FAMILY} WHERE id=?', (missing_parent,))
    assert any('Parent disparu' in item for item in preview(source, office, other, token).conflicts)
    with closing(sqlite3.connect(other / STORE)) as db, db:
        db.execute('DROP TRIGGER collecte_prestations_supprime')
    def remove_row(store):
        layer = store.GetLayerByName('collecte_prestations')
        layer.SetAttributeFilter(f"id='{delete_id}'")
        assert layer.DeleteFeature(layer.GetNextFeature().GetFID()) == 0
    with_store(other, remove_row)
    assert any('fiche de départ absente' in item for item in preview(source, office, other, token).errors)
    with_store(folder, lambda store: create_prestation(store))
    with closing(connect(source, desk_author)) as db, transaction(db):
        db.execute('UPDATE techniciens SET actif=0 WHERE id=?', (field_author,))
    assert any('désactivé' in error for error in preview(source, office, folder, receipt).errors)
    verify_missions(source, office, out, desk_author)
    for srid in (2154, 3948):
        blank = out / f'neuf-{srid}'
        blank.mkdir()
        dbpath = blank / 'vierge.sqlite'
        build_database(dbpath, srid=srid)
        with closing(connect(dbpath)) as db:
            bootstrap = create_technician(db, 'Témoin', 'Recette')
        if srid == 3948:
            with closing(connect(dbpath, bootstrap)) as db, transaction(db):
                polygon = "POLYGON ((1833659 6941640,1833663 6941640,1833659 6941643,1833659 6941640))"
                if FULL:
                    db.execute("INSERT INTO milieux_naturels(date_debut,designation,geom) VALUES "
                               "('2024-01-01','Site de recette CC48',CastToMultiPolygon(GeomFromText(?,3948)))", (polygon,))
                else:
                    ah = str(uuid4())
                    db.execute("INSERT INTO ah(date_debut,id,designation) VALUES('2024-01-01',?, 'AH de recette CC48')", (ah,))
                    db.execute("INSERT INTO ah_stockage(date_debut,ah_id,designation,geom) VALUES "
                               "('2024-01-01',?, 'Stockage de recette CC48',GeomFromText(?,3948))", (ah, polygon))
        terrain, receipt_blank = prepare(dbpath, blank, out / f'terrain-{srid}', bootstrap)
        project = QgsProject()
        assert project.read(str(terrain / 'prestations_terrain.qgz'))
        assert project.crs().authid() == f'EPSG:{srid}'
        assert all(layer.isValid() for layer in project.mapLayers().values())
        if srid == 3948:
            parent, = project.mapLayersByName('Milieu naturel' if FULL else 'Zones de stockage AH')
            assert parent.featureCount() == 1 and parent.crs().authid() == 'EPSG:3948'
        assert not preview(dbpath, blank, terrain, receipt_blank).steps
        project.clear()
    print('Retour atomique et reprise · invariants 925 · deux collectes · projets vierges EPSG:2154 et EPSG:3948', flush=True)


def verify_missions(source, office, out, actor):
    first = prepare_mission(source, office, actor, 'Tournée secteur nord')
    second = prepare_mission(source, office, actor, 'Tournée secteur sud')
    assert first.parent != second.parent
    with ZipFile(first) as zip:
        assert not any(name.endswith('reception.json') or name == 'reference.json' for name in zip.namelist())
    with open_return(first) as folder:
        receipt = locate_receipt(office, folder)
        assert receipt == first.parent / 'reception.json'
        assert not preview(source, office, folder, receipt).steps
        try:
            preview(source, office, folder, second.parent / 'reception.json')
        except ValueError as exc:
            assert 'ne correspond pas' in str(exc)
        else:
            raise AssertionError('Mauvais bordereau accepté.')
        # Le dossier et le ZIP à répertoire enveloppe suivent le même parcours.
        assert not preview(source, office, folder, receipt).errors
        wrapped = out / 'retour.zip'
        with ZipFile(wrapped, 'w') as zip:
            for path in folder.rglob('*'):
                if path.is_file() and not path.name.endswith(('-wal', '-shm')):
                    zip.write(path, 'mission/' + path.relative_to(folder).as_posix())
            zip.writestr('mission/prestations_terrain.qgz.png', b'QField thumbnail')
    with open_return(wrapped) as folder:
        assert locate_receipt(office, folder) == receipt
    hostile = out / 'retour-hostile.zip'
    with ZipFile(hostile, 'w') as zip:
        zip.writestr('../hors-dossier', 'refus attendu')
    try:
        with open_return(hostile):
            raise AssertionError('Chemin ZIP extérieur accepté.')
    except ValueError as exc:
        assert 'Entrée ZIP non autorisée' in str(exc)
    print('Missions multiples · bordereaux privés · retour ZIP et dossier · refus d’archive dangereuse', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('fixture', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    qualify(args.fixture.resolve(), args.sortie.resolve())
