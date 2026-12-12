"""Instantanés GEMAPI et GeoPackage d'échange issu de QFIELD-01."""
from collections import Counter
from contextlib import closing, contextmanager
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sqlite3
from uuid import UUID

from osgeo import ogr, osr
from qgis.core import QgsGeometry, QgsWkbTypes

from gemapi_qgis.assistant import OBJECT_QUERIES
from gemapi_qgis.photo_records import METADATA
from gemapi_qgis.record import FIELDS, LOCATION_DEFAULTS, TARGETS
from gemapi_qgis.surveillance_media import fingerprint

FORMAT = 3
DATABASE = 'patrimoine.sqlite'
STORE = 'collecte.gpkg'
RECEIPT = 'reception.json'
PROJECT = 'prestations_terrain'
DIMENSIONS = {
    'points': (ogr.wkbMultiPoint, 'Point'),
    'lignes': (ogr.wkbMultiLineString, 'Ligne'),
    'polygones': (ogr.wkbMultiPolygon, 'Surface'),
}
ORIGINS = ('Prestation', 'Patrimoine de rattachement')
REFERENCES = {
    'types_prestations': 'type_prestation_id', 'statuts_prestations': 'statut_id',
    'prestataires': 'prestataire_id', 'techniciens': 'technicien_id',
    'cotes': 'cote_id', 'positions': 'position_id', 'rives': 'rive_id',
}
REQUIRED = {'id', 'famille', 'parent_id', *REFERENCES.values(), 'date_debut', 'date_fin', 'instant', 'auteur_id'}
PREST_FIELDS = ('id', 'famille', 'parent_id', *FIELDS, 'parent_capture', 'type_capture',
                'capture_terrain', 'instant', 'auteur_id')
PHOTO_FIELDS = ('id', 'prestation_id', *METADATA, 'ordre', 'storage_key', 'instant', 'auteur_id')
INTEGERS = ('type_capture', 'valid', 'ordre')
PHOTO_PATTERN = re.compile(r'photos/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\.[a-z0-9]{1,12}')


def canonical_uuid(value):
    if not isinstance(value, str) or str(UUID(value)) != value:
        raise ValueError(f'UUID de collecte invalide : {value!r}')
    return value


def payload(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def digest(value):
    return sha256(value).hexdigest()


def identity(path):
    stat = path.stat()
    return [stat.st_dev, stat.st_ino]


@contextmanager
def exchange_db(path):
    with closing(sqlite3.connect(path.resolve(strict=True).as_uri() + '?mode=ro', uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        yield db


def historical_file(root, key):
    if not key or not key.strip():
        return None
    normal = key.strip().replace('\\', '/')
    path = Path(normal)
    if path.is_absolute():
        return path if path.is_file() else None
    relative = PurePosixPath(normal)
    if PureWindowsPath(normal).drive or not relative.parts or '..' in relative.parts:
        return None
    allowed = (root / 'photos').resolve()
    if not allowed.is_relative_to(root):
        return None
    parts = relative.parts[1:] if relative.parts[0] == 'photos' else relative.parts
    file = allowed.joinpath(*parts).resolve()
    return file if file.is_relative_to(allowed) and file.is_file() else None


def parent_key(family, uid):
    return f'{family}/{uid}'


def office_state(db, root):
    fks = [target.fk for target in TARGETS.values()]
    query = (f'SELECT id,{",".join((*FIELDS, *fks))},Hex(AsBinary(geom)),origine_mesures,'
             'capture_le,date_modification,cree_par,modifie_par FROM prestations ORDER BY id')
    prestations = {}
    for uid, *rest in db.execute(query):
        family, parent = next((f, v) for f, v in zip(TARGETS, rest[len(FIELDS):]) if v)
        wkb, origin, capture, revision, creator, editor = rest[-6:]
        prestations[uid] = {'values': dict(zip(FIELDS, rest)), 'famille': family, 'parent_id': parent,
                            'wkb': wkb.lower(), 'origin': origin, 'capture': capture, 'rev': revision,
                            'cree_par': creator, 'modifie_par': editor}
    photos = {}
    columns = ('id', 'prestation_id', *METADATA, 'ordre', 'storage_key', 'version', 'date_modification', 'cree_par', 'modifie_par')
    for stored in db.execute(f'SELECT {",".join(columns)} FROM photos WHERE prestation_id IS NOT NULL'):
        row = dict(zip(columns, stored))
        file = historical_file(root, row['storage_key'])
        row['sha256'] = fingerprint(file) if file else None
        photos[row.pop('id')] = row
    return {'prestations': prestations, 'photos': photos}


def parent_state(db):
    result = {}
    for family, target in TARGETS.items():
        for uid, wkb in db.execute(
                f'SELECT id,AsBinary({target.geometry}) FROM {family}'):
            result[parent_key(family, uid)] = digest(wkb) if wkb else None
    return result


def catalog_rows(source):
    for family, query in OBJECT_QUERIES.items():
        rows = list(source.execute(query))
        names = Counter((name, context) for _, name, context in rows)
        for uid, name, context in rows:
            label = name or TARGETS[family].label
            if context and family != 'ah_sections':
                label = f'{label} — {context}'
            if names[name, context] > 1:
                label = f'{label} · {uid[:8]}'
            yield family, uid, label


def reference_rows(source):
    for table in REFERENCES:
        names = {
            'techniciens': "trim(coalesce(prenom || ' ', '') || nom)",
            'prestataires': 'nom',
        }.get(table, 'libelle')
        yield table, source.execute(f'SELECT id,{names} FROM {table} ORDER BY id').fetchall()


def add_fields(layer, names):
    for name in names:
        field = ogr.FieldDefn(name, ogr.OFTInteger if name in INTEGERS else ogr.OFTString)
        field.SetNullable(name not in ('id', 'prestation_id', *REQUIRED))
        if name in ('ordre', 'valid'):
            field.SetDefault('1' if name == 'ordre' else '0')
        layer.CreateField(field)


def add_feature(layer, values, geometry=None):
    feature = ogr.Feature(layer.GetLayerDefn())
    for key, value in values.items():
        if value is not None:
            feature.SetField(key, value)
    if geometry is not None:
        feature.SetGeometry(geometry)
    layer.CreateFeature(feature)


def geometry(wkb, keep_multi):
    shape = QgsGeometry()
    shape.fromWkb(bytes.fromhex(wkb))
    if shape.isEmpty() or not shape.isGeosValid():
        raise ValueError('Emprise terrain invalide ou vide.')
    flat = QgsWkbTypes.flatType(shape.wkbType())
    if flat not in (1, 2, 3, 4, 5, 6) or shape.wkbType() != flat:
        raise ValueError('Emprise terrain non XY ou dimension inattendue.')
    if shape.isMultipart() and not keep_multi and len(shape.asGeometryCollection()) == 1:
        shape.convertToSingleType()
    return shape


def create_store(folder, source, state, photo_paths, srid, collection, author_id):
    ogr.UseExceptions()
    path = folder / STORE
    store = ogr.GetDriverByName('GPKG').CreateDataSource(str(path))
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(srid)
    layers = {}
    for suffix, (kind, _) in DIMENSIONS.items():
        layer = store.CreateLayer(f'collecte_{suffix}', crs, kind, options=['GEOMETRY_NULLABLE=NO'])
        add_fields(layer, PREST_FIELDS)
        layers[kind] = layer
    photos = store.CreateLayer('collecte_photos', geom_type=ogr.wkbNone)
    add_fields(photos, PHOTO_FIELDS)
    catalogue = store.CreateLayer('catalogue', geom_type=ogr.wkbNone)
    add_fields(catalogue, ('famille', 'id', 'libelle', 'emprise', 'type_capture'))

    store.StartTransaction()
    geoms = {(family, uid): wkb for family, target in TARGETS.items()
             for uid, wkb in source.execute(f'SELECT id,AsBinary({target.geometry}) FROM {family}') if wkb}
    for family, uid, label in catalog_rows(source):
        values = {'famille': family, 'id': uid, 'libelle': label}
        if wkb := geoms.get((family, uid)):
            shape = QgsGeometry()
            shape.fromWkb(wkb)
            kind = int(shape.wkbType())
            if not shape.isMultipart():
                shape.convertToMultiType()
            wkt = shape.asWkt(17)
            if kind in range(1, 7) and QgsGeometry.fromWkt(wkt).asWkb() == shape.asWkb():
                values.update(type_capture=kind, emprise=wkt)
        add_feature(catalogue, values)
    for table, rows in reference_rows(source):
        ref = store.CreateLayer(table, geom_type=ogr.wkbNone)
        add_fields(ref, ('id', 'libelle'))
        for uid, label in rows:
            add_feature(ref, {'id': uid, 'libelle': label})
    for uid, row in state['prestations'].items():
        shape = ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb']))
        kind = ogr.GT_Flatten(shape.GetGeometryType())
        if kind not in layers:
            kind += 3
            shape = ogr.ForceTo(shape, kind)
        add_feature(layers[kind], {'id': uid, 'famille': row['famille'], 'parent_id': row['parent_id'],
                                   **row['values'], 'instant': row['capture'],
                                   'capture_terrain': row['capture'], 'auteur_id': author_id}, shape)
    for uid, row in state['photos'].items():
        add_feature(photos, {**{key: row.get(key) for key in PHOTO_FIELDS}, 'id': uid,
                             'storage_key': photo_paths[uid], 'auteur_id': author_id,
                             'instant': row['date_modification'] or state['prestations'][row['prestation_id']]['capture']})
    store.CommitTransaction()
    layer = catalogue = ref = photos = None
    layers.clear()
    store = None

    with closing(sqlite3.connect(path)) as db, db:
        db.execute('''CREATE TABLE collecte_info(format INTEGER NOT NULL, identifiant TEXT NOT NULL,
                   srid INTEGER NOT NULL, auteur_id TEXT NOT NULL, bordereau_sha256 TEXT)''')
        db.execute('INSERT INTO collecte_info(format,identifiant,srid,auteur_id) VALUES(?,?,?,?)',
                   (FORMAT, collection, srid, author_id))
        db.execute('CREATE UNIQUE INDEX catalogue_id ON catalogue(famille,id)')
        db.execute('''CREATE TABLE collecte_suppressions(
                   famille TEXT NOT NULL CHECK(famille IN ('prestations','photos')),
                   id TEXT NOT NULL, instant TEXT NOT NULL, auteur_id TEXT NOT NULL,
                   PRIMARY KEY(famille,id))''')
        prest_tables = [f'collecte_{suffix}' for suffix in DIMENSIONS]
        for table in (*prest_tables, 'collecte_photos'):
            db.execute(f'''CREATE UNIQUE INDEX {table}_id ON {table}(id)''')
            family = 'photos' if table == 'collecte_photos' else 'prestations'
            if family == 'prestations':
                db.execute(f'''CREATE TRIGGER {table}_photos BEFORE DELETE ON {table}
                           WHEN EXISTS(SELECT 1 FROM collecte_photos WHERE prestation_id=OLD.id)
                           BEGIN SELECT RAISE(ABORT,'Supprimez d’abord les fiches photographiques liées'); END''')
            db.execute(f'''CREATE TRIGGER {table}_supprime AFTER DELETE ON {table} BEGIN
                       INSERT INTO collecte_suppressions VALUES
                       ('{family}',OLD.id,strftime('%Y-%m-%dT%H:%M:%fZ','now'),OLD.auteur_id); END''')
            db.execute(f'''CREATE TRIGGER {table}_uuid_supprime BEFORE INSERT ON {table}
                       WHEN EXISTS(SELECT 1 FROM collecte_suppressions WHERE famille='{family}' AND id=NEW.id)
                       BEGIN SELECT RAISE(ABORT,'UUID déjà supprimé dans cette collecte'); END''')
            db.execute(f'''CREATE TRIGGER {table}_identite BEFORE UPDATE OF id ON {table}
                       WHEN NEW.id IS NOT OLD.id BEGIN SELECT RAISE(ABORT,'Identité de collecte immuable'); END''')
            for event in ('INSERT', 'UPDATE'):
                db.execute(f'''CREATE TRIGGER {table}_auteur_{event} BEFORE {event} ON {table}
                           WHEN NEW.auteur_id IS NOT (SELECT auteur_id FROM collecte_info)
                           BEGIN SELECT RAISE(ABORT,'Auteur terrain différent de celui du départ'); END''')
        db.execute("CREATE UNIQUE INDEX collecte_photos_chemin ON collecte_photos(storage_key) WHERE storage_key <> ''")
        for table in prest_tables:
            for event in ('INSERT', 'UPDATE'):
                checks = ["SELECT RAISE(ABORT,'Objet incompatible avec la famille') WHERE NOT EXISTS "
                          "(SELECT 1 FROM catalogue WHERE famille=NEW.famille AND id=NEW.parent_id);"]
                checks += [f"SELECT RAISE(ABORT,'Référence inconnue ({ref})') WHERE NOT EXISTS "
                           f"(SELECT 1 FROM {ref} WHERE id=NEW.{field});" for ref, field in REFERENCES.items()]
                checks += ["SELECT RAISE(ABORT,'Dates de prestation invalides') WHERE "
                           "date(NEW.date_debut,'+0 days') IS NOT NEW.date_debut OR "
                           "date(NEW.date_fin,'+0 days') IS NOT NEW.date_fin OR NEW.date_fin < NEW.date_debut;"]
                db.execute(f'CREATE TRIGGER {table}_{event} BEFORE {event} ON {table} BEGIN ' + '\n'.join(checks) + ' END')
                if event == 'UPDATE':
                    event += ' OF famille,rive_id'
                db.execute(f"""CREATE TRIGGER {table}_rive_{event.split()[0]} AFTER {event} ON {table}
                    WHEN NEW.famille<>'cours_eau' AND NEW.rive_id<>'{LOCATION_DEFAULTS['rive_id']}'
                    BEGIN UPDATE {table} SET rive_id='{LOCATION_DEFAULTS['rive_id']}' WHERE fid=NEW.fid; END""")
        parent_exists = ' OR '.join(f'EXISTS(SELECT 1 FROM {table} WHERE id=NEW.prestation_id)' for table in prest_tables)
        for event in ('INSERT', 'UPDATE'):
            db.execute(f"""CREATE TRIGGER collecte_photos_{event} BEFORE {event} ON collecte_photos
                       WHEN NOT ({parent_exists}) BEGIN SELECT RAISE(ABORT,'Prestation terrain absente'); END""")


def mobile_state(db, collection, srid, author_id):
    if [tuple(row) for row in db.execute('SELECT format,identifiant,srid,auteur_id FROM collecte_info')] != [
            (FORMAT, collection, srid, canonical_uuid(author_id))]:
        raise ValueError('Le GeoPackage ne correspond pas au départ enregistré.')
    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        raise ValueError('Le GeoPackage terrain est incomplet ou endommagé.')
    prestations = {}
    for suffix, (kind, _) in DIMENSIONS.items():
        table = f'collecte_{suffix}'
        shape = db.execute('SELECT column_name,geometry_type_name,srs_id FROM gpkg_geometry_columns WHERE table_name=?',
                           (table,)).fetchone()
        if shape is None or tuple(shape) != ('geom', ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid):
            raise ValueError(f'Géométrie ou SCR inattendu dans {table}.')
        for result in db.execute(f'SELECT {",".join(PREST_FIELDS)},AsBinary(GeomFromGPB(geom)),'
                                 f'ST_SRID(GeomFromGPB(geom)) FROM {table} ORDER BY id'):
            row = dict(zip(PREST_FIELDS, result))
            uid = canonical_uuid(row.pop('id'))
            if row['auteur_id'] != author_id:
                raise ValueError(f'Auteur terrain inattendu pour {uid}.')
            if uid in prestations or result[-1] != srid or result[-2] is None:
                raise ValueError(f'UUID dupliqué, géométrie ou SCR invalide : {uid}.')
            shape = geometry(result[-2].hex(), True)
            row['wkb'] = bytes(shape.asWkb()).hex()
            prestations[uid] = row
    photos = {}
    paths = set()
    for result in db.execute(f'SELECT {",".join(PHOTO_FIELDS)} FROM collecte_photos ORDER BY id'):
        row = dict(result)
        uid = canonical_uuid(row.pop('id'))
        if row['auteur_id'] != author_id:
            raise ValueError(f'Auteur terrain inattendu pour la photographie {uid}.')
        if uid in photos or row['prestation_id'] not in prestations:
            raise ValueError(f'Photographie dupliquée ou sans prestation : {uid}.')
        path = row['storage_key']
        if path:
            if path in paths:
                raise ValueError(f'Chemin photographique dupliqué : {path}.')
            paths.add(path)
        photos[uid] = row
    active = {'prestations': prestations, 'photos': photos}
    removed = {'prestations': {}, 'photos': {}}
    for family, uid, instant, author in db.execute(
            'SELECT famille,id,instant,auteur_id FROM collecte_suppressions ORDER BY famille,id'):
        canonical_uuid(uid)
        if family not in removed or author != author_id or uid in active[family] or uid in removed[family]:
            raise ValueError(f'Suppression terrain incohérente : {uid}.')
        removed[family][uid] = {'instant': instant, 'auteur_id': author}
    return {**active, 'suppressions': removed}
