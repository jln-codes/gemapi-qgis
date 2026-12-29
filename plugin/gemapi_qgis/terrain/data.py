"""Instantanés GEMAPI et GeoPackage d'échange issu de QFIELD-01."""
from contextlib import closing, contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from uuid import UUID

from osgeo import ogr, osr
from qgis.core import QgsGeometry, QgsWkbTypes

from ..spatialite import EDITION
from ..sqlite_uri import sqlite_uri
from ..cartography import ROOT_EXTENTS
from ..patrimoine import libelle_metier
from ..domains import civil_date, photo_reference, capture_instant
from ..photo_paths import resolve_reference
from ..photo_records import METADATA, PARENT_FIELDS
from ..record import FIELDS, LOCATION_DEFAULTS, TARGETS
from ..surveillance_media import fingerprint
from . import association_store, heritage, heritage_store, observation_shapes, projections, operations

FORMAT = 16
STORE = 'collecte.gpkg'
RECEIPT = 'reception.json'
PROJECT = 'prestations_terrain'
DIMENSIONS = {
    'points': (ogr.wkbMultiPoint, 'Point'),
    'lignes': (ogr.wkbMultiLineString, 'Ligne'),
    'polygones': (ogr.wkbMultiPolygon, 'Surface'),
}
ORIGINS = ('Prestation', 'Patrimoine de rattachement', 'Objets associés')
REFERENCES = {
    'types_prestations': 'type_prestation_id', 'statuts_prestations': 'statut_id',
    'prestataires': 'prestataire_id', 'techniciens': 'technicien_id',
    'cotes': 'cote_id', 'positions': 'position_id', 'rives': 'rive_id',
}
REQUIRED = {'id', 'famille', 'parent_id', *REFERENCES.values(), 'date_debut', 'date_fin', 'instant', 'auteur_id'}
PREST_FIELDS = ('id', 'famille', 'parent_id', *FIELDS,
                'capture_terrain', 'instant', 'auteur_id', 'origine', 'verrou',
                'categorie_prestation_id')
PHOTO_FIELDS = ('id', 'prestation_id', *METADATA, 'storage_key', 'instant', 'auteur_id')
SURVEILLANCE_PHOTO_FIELDS = (*PHOTO_FIELDS, 'observation_id')
INTEGERS = ('valid',)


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
    with closing(sqlite3.connect(sqlite_uri(path.resolve(strict=True)), uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        yield db


def historical_file(root, key):
    return resolve_reference(root, key)


def parent_key(family, uid):
    return f'{family}/{uid}'


def dike_bounds(db, ids):
    clause, args = heritage.id_filter(ids, 'digue_id')
    bounds = {}
    for digue, uid, start, label, revision in db.execute(
            f'SELECT digue_id,id,debut_m,designation,version FROM troncons_virtuels '
            f'WHERE {clause} ORDER BY digue_id,debut_m,id', args):
        bounds.setdefault(digue, []).append([uid, start, label, revision])
    return bounds


def office_state(db, root, specs=None, *, ids=None, retained=None):
    def selection(table):
        return heritage.id_filter(None if ids is None else ids.get(table, ()))

    fks = [target.fk for target in TARGETS.values()]
    clause, args = selection('prestations')
    query = (f'SELECT id,{",".join((*FIELDS, *fks))},nullif(Hex(AsBinary(geom)),\'\'),mode,origine_mesures,'
             f'capture_le,date_modification,cree_par,modifie_par,cree_le FROM prestations WHERE {clause} ORDER BY id')
    prestations = {}
    for uid, *rest in db.execute(query, args):
        family, parent = next((f, v) for f, v in zip(TARGETS, rest[len(FIELDS):]) if v)
        wkb, mode, origin, capture, revision, creator, editor, created = rest[-8:]
        prestations[uid] = {'values': dict(zip(FIELDS, rest)), 'famille': family, 'parent_id': parent,
                            'wkb': wkb.lower() if wkb else None, 'mode': mode, 'origin': origin, 'capture': capture, 'rev': revision, 'created': created,
                            'cree_par': creator, 'modifie_par': editor}
    photos = {}
    surveillance = 'observations' in (specs or {})
    parents = tuple(PARENT_FIELDS.values()) if surveillance else ('prestation_id',)
    columns = ('id', *parents, *METADATA, 'storage_key', 'version', 'date_modification', 'cree_par', 'modifie_par')
    clause, args = selection('photos')
    if not surveillance:
        clause += ' AND prestation_id IS NOT NULL'
    for stored in db.execute(f'SELECT {",".join(columns)} FROM photos WHERE {clause} ORDER BY '
                             'coalesce(date_photo, (SELECT date_observation FROM observations WHERE id=photos.observation_id), '
                             '(SELECT date_fin FROM prestations WHERE id=photos.prestation_id)) DESC,id', args):
        row = dict(zip(columns, stored))
        uid = row.pop('id')
        # Une retouche de métadonnée conserve le fichier retenu au bureau, sans le lire.
        file = None if (retained or {}).get(uid) == row['storage_key'] else historical_file(root, row['storage_key'])
        row['sha256'] = fingerprint(file) if file else None
        photos[uid] = row
    return {'prestations': prestations, 'photos': photos,
            **{family: heritage.office_rows(db, spec, None if ids is None else ids.get(family, ()))
               for family, spec in (specs or {}).items()}}


def parent_state(db, ids=None):
    result = {}
    for family, target in TARGETS.items():
        clause, args = heritage.id_filter(None if ids is None else ids.get(family, ()))
        for uid, wkb in db.execute(
                f'SELECT id,AsBinary({target.geometry}) FROM {family} WHERE {clause}', args):
            result[parent_key(family, uid)] = digest(wkb) if wkb else None
    clause, args = heritage.id_filter(None if ids is None else ids.get('systemes', ()))
    result.update((parent_key('systemes', uid), None) for uid, in db.execute(
        f'SELECT id FROM systemes WHERE {clause}', args))
    clause, args = heritage.id_filter(None if ids is None else ids.get('desordres', ()))
    for uid, wkb in db.execute(f'SELECT id,AsBinary(geometry) FROM v_desordres_geometrie WHERE {clause}', args):
        result[parent_key('desordres', uid)] = digest(wkb) if wkb else None
    return result


def catalog_rows(source, scope=None):
    for family, uid, label in source.execute(
            "SELECT famille, objet_id, designation FROM v_objets_patrimoine ORDER BY famille, objet_id"):
        if family in heritage.CATALOG_FAMILIES | {'systemes'} and (not scope or uid in scope.ids[family]):
            yield family, uid, label


def reference_rows(source):
    for table in REFERENCES:
        names = {
            'techniciens': "trim(coalesce(prenom || ' ', '') || nom)",
            'prestataires': 'nom',
            'types_prestations': 'libelle,categorie_id',
        }.get(table, 'libelle')
        yield table, source.execute(f'SELECT id,{names} FROM {table} ORDER BY id').fetchall()


def add_fields(layer, names):
    for name in names:
        field = ogr.FieldDefn(name, ogr.OFTInteger if name in INTEGERS else ogr.OFTString)
        optional_date = name in ('date_debut', 'date_fin') and layer.GetName() != association_store.OWNER
        field.SetNullable(name not in REQUIRED or optional_date)
        if name == 'origine':
            field.SetDefault("'À dessiner'")
        if name == 'valid':
            field.SetDefault('0')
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


def create_store(folder, source, state, photo_paths, srid, collection, author_id, specs, scope=None):
    ogr.UseExceptions()
    path = folder / STORE
    store = ogr.GetDriverByName('GPKG').CreateDataSource(str(path))
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(srid)
    owners = store.CreateLayer(association_store.OWNER, geom_type=ogr.wkbNone)
    add_fields(owners, PREST_FIELDS)
    layers = {}
    for suffix, (kind, _) in DIMENSIONS.items():
        for prefix in ('dessin', 'carte'):
            layer = store.CreateLayer(f'{prefix}_{suffix}', crs, kind, options=['GEOMETRY_NULLABLE=NO'])
            owner = ogr.FieldDefn('prestation_id', ogr.OFTString)
            owner.SetNullable(False)
            layer.CreateField(owner)
            if prefix == 'dessin':
                add_fields(layer, ('instant', 'auteur_id'))
            layers[prefix, kind] = layer
    photos = store.CreateLayer('collecte_photos', geom_type=ogr.wkbNone)
    add_fields(photos, SURVEILLANCE_PHOTO_FIELDS)
    if scope:
        add_fields(photos, ('fichier_retenu',))
    catalogue = store.CreateLayer('catalogue', geom_type=ogr.wkbNone)
    add_fields(catalogue, ('famille', 'id', 'libelle', 'titre'))
    for field in ('parent_famille', 'parent_id', 'date_metier'):
        catalogue.CreateField(ogr.FieldDefn(field, ogr.OFTString))
    families = ','.join('?' for _ in heritage.CATALOG_FAMILIES)
    links = {(family, key): (parent_family, parent_id)
             for parent_family, parent_id, family, key in source.execute(
                 f'SELECT * FROM v_liens_patrimoine WHERE famille IN ({families})', tuple(heritage.CATALOG_FAMILIES))}

    store.StartTransaction()
    for family, uid, label in catalog_rows(source, scope):
        parent_family, parent_id = links.get((family, uid), (None, None))
        title = libelle_metier(label) or 'Sans désignation'
        values = {'famille': family, 'id': uid, 'libelle': title, 'titre': title,
                  'parent_famille': parent_family, 'parent_id': parent_id,
                  'date_metier': state.get(family, {}).get(uid, {}).get('values', {}).get('date_debut')}
        add_feature(catalogue, values)
    categories = {}
    for table, rows in reference_rows(source):
        ref = store.CreateLayer(table, geom_type=ogr.wkbNone)
        fields = ('id', 'libelle', 'categorie_id') if table == 'types_prestations' else ('id', 'libelle')
        add_fields(ref, fields)
        for values in rows:
            add_feature(ref, dict(zip(fields, values)))
            if table == 'types_prestations':
                categories[values[0]] = values[2]
    systems = store.CreateLayer('systemes', geom_type=ogr.wkbNone)
    system_fields = ('id', 'designation', 'classement', 'population_protegee', 'niveau_protection', 'date_debut', 'date_fin')
    add_fields(systems, system_fields)
    clause, args = heritage.id_filter(scope.ids['systemes'] if scope else None)
    for fields in source.execute(f'SELECT {",".join(system_fields)} FROM systemes WHERE {clause}', args):
        add_feature(systems, dict(zip(system_fields, fields)))
    context_layers(store, source, crs, scope)
    for uid, row in state['prestations'].items():
        mode = dict(zip(('PROPRE','PARENT','ASSOCIATIONS'),ORIGINS))[row['mode']]
        instant = row['capture'] or row['rev'] or row['created']
        locked = scope and ('prestations', uid) in scope.retained_associations
        add_feature(owners, {'id': uid, 'famille': row['famille'], 'parent_id': row['parent_id'],
                             'categorie_prestation_id': categories[row['values']['type_prestation_id']],
                             **row['values'], 'instant': instant, 'origine': mode,
                             'verrou': association_store.LOCK if locked else None,
                             'capture_terrain': row['capture'], 'auteur_id': author_id})
        if row['mode'] == 'PROPRE' and ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb'])).GetGeometryType() in range(1,7):
            shape = ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb']))
            kind = (shape.GetGeometryType() - 1) % 3 + 4
            add_feature(layers['dessin', kind], {'prestation_id': uid, 'instant': row['capture'],
                                               'auteur_id': author_id}, ogr.ForceTo(shape, kind))
    # Collections propres décomposées sans perdre le BLOB original du bordereau.
    # Seules les associations partielles conservent une carte de référence figée.
    for suffix, (kind, _) in DIMENSIONS.items():
        clause, args = heritage.id_filter(scope.ids['prestations'] if scope else None)
        for uid, wkb in source.execute(
                f'SELECT id,AsBinary(geom) FROM qgis_prestations_carte_{suffix} WHERE {clause}', args):
            row = state['prestations'][uid]
            if row['mode'] == 'PROPRE' and ogr.CreateGeometryFromWkb(
                    bytes.fromhex(row['wkb'])).GetGeometryType() == ogr.wkbGeometryCollection:
                add_feature(layers['dessin', kind], {'prestation_id': uid, 'instant': row['capture'],
                            'auteur_id': author_id}, ogr.ForceTo(ogr.CreateGeometryFromWkb(wkb), kind))
            elif row['mode'] == 'ASSOCIATIONS' and scope and ('prestations', uid) in scope.retained_associations:
                add_feature(layers['carte', kind], {'prestation_id': uid}, ogr.ForceTo(ogr.CreateGeometryFromWkb(wkb), kind))
    for uid, row in state['photos'].items():
        instant = row['date_modification']
        if not instant:
            instant, = source.execute('SELECT cree_le FROM photos WHERE id=?', (uid,)).fetchone()
        values = {**{key: row.get(key) for key in SURVEILLANCE_PHOTO_FIELDS}, 'id': uid,
                  'storage_key': photo_paths[uid], 'auteur_id': author_id, 'instant': instant}
        if scope and uid in scope.retained:
            values['fichier_retenu'] = 'Fichier historique conservé au bureau'
        add_feature(photos, values)
    heritage_store.populate(store, source, specs, state, author_id, crs, add_feature, add_fields, set(REFERENCES))
    for family in ('observations','desordres'):
        observation_shapes.populate(store, crs, state[family], DIMENSIONS, add_feature, family=family)
    operations.populate(store)
    association_store.populate(store, state[association_store.FAMILY], author_id, add_feature)
    store.CommitTransaction()
    owners = layer = catalogue = ref = photos = systems = None
    layers.clear()
    store = None

    with closing(sqlite3.connect(path)) as db, db:
        for family in ROOT_EXTENTS:
            table = f"carte_{family}"
            if db.execute("SELECT 1 FROM sqlite_schema WHERE type='table' AND name=?", (table,)).fetchone():
                for event in ("INSERT", "UPDATE", "DELETE"):
                    db.execute(f"CREATE TRIGGER {table}_lecture_{event} BEFORE {event} ON {table} "
                               "BEGIN SELECT RAISE(ABORT, 'Emprise patrimoniale consultative'); END")
        db.execute('''CREATE TABLE collecte_info(edition TEXT NOT NULL, format INTEGER NOT NULL, identifiant TEXT NOT NULL,
                   srid INTEGER NOT NULL, auteur_id TEXT NOT NULL, bordereau_sha256 TEXT,
                   bordereau_surveillance_sha256 TEXT)''')
        db.execute('INSERT INTO collecte_info(edition,format,identifiant,srid,auteur_id) VALUES(?,?,?,?,?)',
                   (EDITION, FORMAT, collection, srid, author_id))
        if scope:
            db.execute('ALTER TABLE collecte_info ADD COLUMN bordereau_selectif_sha256 TEXT')
            db.execute('''CREATE TABLE collecte_dependances_retenues(
                       famille TEXT, id TEXT, PRIMARY KEY(famille,id)) WITHOUT ROWID''')
            db.executemany('INSERT INTO collecte_dependances_retenues VALUES(?,?)', sorted(scope.blocked))
        db.execute('CREATE UNIQUE INDEX catalogue_id ON catalogue(famille,id)')
        allowed = ','.join(f"'{family}'" for family in ('prestations', 'photos', *specs, association_store.FAMILY))
        db.execute(f'''CREATE TABLE collecte_suppressions(
                   famille TEXT NOT NULL CHECK(famille IN ({allowed})),
                   id TEXT NOT NULL, instant TEXT NOT NULL, auteur_id TEXT NOT NULL,
                   PRIMARY KEY(famille,id))''')
        prest_tables = [association_store.OWNER]
        for table in (*prest_tables, 'collecte_photos'):
            family = 'photos' if table == 'collecte_photos' else 'prestations'
            heritage_store.add_guards(db, table, family, selective=bool(scope))
            if family == 'prestations':
                db.execute(f'''CREATE TRIGGER {table}_photos BEFORE DELETE ON {table}
                           WHEN EXISTS(SELECT 1 FROM collecte_photos WHERE prestation_id=OLD.id)
                           BEGIN SELECT RAISE(ABORT,'Supprimez d’abord les fiches photographiques liées'); END''')
        db.execute("CREATE UNIQUE INDEX collecte_photos_chemin ON collecte_photos(storage_key) WHERE storage_key <> ''")
        for table in prest_tables:
            for event in ('INSERT', 'UPDATE'):
                families = ','.join(f"'{family}'" for family in TARGETS)
                checks = ["SELECT RAISE(ABORT,'Objet incompatible avec la famille') WHERE NOT EXISTS "
                          f"(SELECT 1 FROM catalogue WHERE famille=NEW.famille AND famille IN ({families}) AND id=NEW.parent_id);"]
                checks += [f"SELECT RAISE(ABORT,'Référence inconnue ({ref})') WHERE NOT EXISTS "
                           f"(SELECT 1 FROM {ref} WHERE id=NEW.{field});" for ref, field in REFERENCES.items()]
                checks.append("""SELECT RAISE(ABORT,'Type incompatible avec la catégorie de prestation')
                    WHERE NEW.categorie_prestation_id IS NOT NULL AND NEW.categorie_prestation_id IS NOT
                    (SELECT categorie_id FROM types_prestations WHERE id=NEW.type_prestation_id);""")
                if event == 'UPDATE':
                    checks.append("SELECT RAISE(ABORT,'Catégorie obligatoire') WHERE NEW.categorie_prestation_id IS NULL "
                                  "AND OLD.categorie_prestation_id IS NOT NULL;")
                checks.append(f"""SELECT RAISE(ABORT,'Dates de prestation invalides') WHERE
                    NOT ({civil_date('NEW.date_debut')}) OR NOT ({civil_date('NEW.date_fin')})
                    OR NEW.date_fin < NEW.date_debut;""")
                checks.append(f"""SELECT RAISE(ABORT,'Instant de capture invalide')
                    WHERE NEW.capture_terrain IS NOT NULL AND NOT ({capture_instant('NEW.capture_terrain')});""")
                checks += ["SELECT RAISE(ABORT,'Choisissez l’emprise de la prestation') WHERE "
                           "coalesce(NEW.origine,'') NOT IN ('À dessiner','Prestation','Patrimoine de rattachement',"
                           "'Objets associés');"]
                db.execute(f'CREATE TRIGGER {table}_{event} BEFORE {event} ON {table} BEGIN ' + '\n'.join(checks) + ' END')
                if event == 'UPDATE':
                    event += ' OF famille,rive_id'
                db.execute(f"""CREATE TRIGGER {table}_rive_{event.split()[0]} AFTER {event} ON {table}
                    WHEN NEW.famille<>'cours_eau' AND NEW.rive_id<>'{LOCATION_DEFAULTS['rive_id']}'
                    BEGIN UPDATE {table} SET rive_id='{LOCATION_DEFAULTS['rive_id']}' WHERE fid=NEW.fid; END""")
        prestation_exists = ' OR '.join(f'EXISTS(SELECT 1 FROM {table} WHERE id=NEW.prestation_id)' for table in prest_tables)
        observation_table, _ = next(specs['observations'].layers())
        observation_shapes.install(db, observation_table, DIMENSIONS)
        disorder_table, _ = next(specs['desordres'].layers())
        observation_shapes.install(db, disorder_table, DIMENSIONS, family='desordres')
        for event in ('INSERT', 'UPDATE'):
            db.execute(f"""CREATE TRIGGER collecte_photos_{event} BEFORE {event} ON collecte_photos
                WHEN (NEW.prestation_id IS NULL) = (NEW.observation_id IS NULL)
                     OR (NEW.prestation_id IS NOT NULL AND NOT ({prestation_exists}))
                     OR (NEW.observation_id IS NOT NULL AND NOT EXISTS
                         (SELECT 1 FROM {observation_table} WHERE id=NEW.observation_id))
                BEGIN SELECT RAISE(ABORT,'Choisissez une prestation ou une observation enregistrée'); END""")
            db.execute(f"""CREATE TRIGGER collecte_photos_domaines_{event} BEFORE {event} ON collecte_photos
                WHEN (NEW.date_photo IS NOT NULL AND NOT ({civil_date('NEW.date_photo')}))
                  OR (NEW.storage_key IS NOT NULL AND NOT ({photo_reference('NEW.storage_key')}))
                BEGIN SELECT RAISE(ABORT,'Date ou référence photographique invalide'); END""")
        db.execute("""CREATE TRIGGER photo_renseignee BEFORE INSERT ON collecte_photos
                   WHEN coalesce(NEW.storage_key,'')='' AND trim(coalesce(NEW.commentaire,''))=''
                   BEGIN SELECT RAISE(ABORT,'Ajoutez un fichier ou un commentaire à la photographie'); END""")
        db.execute("""CREATE TRIGGER collecte_photos_parent BEFORE UPDATE OF prestation_id,observation_id
                   ON collecte_photos WHEN NEW.prestation_id IS NOT OLD.prestation_id
                   OR NEW.observation_id IS NOT OLD.observation_id
                   BEGIN SELECT RAISE(ABORT,'Parent de la photographie immuable'); END""")
        heritage_store.install(db, source, specs, prest_tables, scope=scope)
        if 'digues' in specs:
            table, kind = next(specs['digues'].layers())
            operations.check_geometry(db, table, kind, 'lignes', srid)
        association_store.install(db, specs, selective=bool(scope))
        install_shapes(db)
        projections.install(db, specs, DIMENSIONS, srid)
        operations.install(db, specs, DIMENSIONS, srid)


def install_shapes(db):
    owner = association_store.OWNER
    # La catégorie n'est qu'une aide de saisie mobile. Le type seul fait foi au bureau.
    db.execute(f"""CREATE TRIGGER classer_prestation AFTER INSERT ON {owner}
        WHEN NEW.categorie_prestation_id IS NULL BEGIN
        UPDATE {owner} SET categorie_prestation_id=(
            SELECT categorie_id FROM types_prestations WHERE id=NEW.type_prestation_id)
        WHERE id=NEW.id; END""")
    locked = ' OR '.join(f'NEW.{f} IS NOT OLD.{f}' for f in PREST_FIELDS
                         if f not in association_store.EDITABLE and f != 'instant')
    db.execute(f"""CREATE TRIGGER verrou_fiche BEFORE UPDATE ON {owner}
        WHEN NEW.verrou IS NOT OLD.verrou OR (OLD.verrou IS NOT NULL AND ({locked}))
        BEGIN SELECT RAISE(ABORT,'Cette prestation conserve des liens au bureau'); END""")
    tables = [f'dessin_{suffix}' for suffix in DIMENSIONS]
    maps = [f'carte_{suffix}' for suffix in DIMENSIONS]
    def clear(names, key, condition='1'):
        return ' '.join(f'DELETE FROM {table} WHERE prestation_id={key} AND ({condition});' for table in names)
    for table in tables + maps:
        db.execute(f'CREATE UNIQUE INDEX {table}_owner ON {table}(prestation_id)')
    db.execute(f"""CREATE TRIGGER retirer_emprises AFTER DELETE ON {owner} BEGIN
        {clear(tables + maps, 'OLD.id')} END""")
    for table in tables:
        db.execute(f"""CREATE TRIGGER {table}_identite BEFORE UPDATE ON {table}
            WHEN NEW.prestation_id IS NOT OLD.prestation_id
            BEGIN SELECT RAISE(ABORT,'Le dessin appartient à une autre fiche'); END""")
        for event in ('INSERT', 'UPDATE'):
            db.execute(f"""CREATE TRIGGER {table}_controle_{event} BEFORE {event} ON {table}
                WHEN NEW.auteur_id IS NOT (SELECT auteur_id FROM collecte_info)
                OR NOT EXISTS(SELECT 1 FROM {owner} WHERE id=NEW.prestation_id AND verrou IS NULL)
                OR EXISTS(SELECT 1 FROM {owner} WHERE id=NEW.prestation_id AND origine NOT IN ('Prestation','À dessiner'))
                BEGIN SELECT RAISE(ABORT,'Choisissez une fiche enregistrée en mode propre et sans verrou'); END""")
            # Une correction native peut ne modifier que le BLOB. L’horloge SQLite
            # donne des millisecondes, les trois derniers chiffres restent nuls.
            condition = 'WHEN NEW.geom IS NOT OLD.geom' if event == 'UPDATE' else ''
            stamp = ("CASE WHEN NEW.instant IS OLD.instant THEN strftime('%Y-%m-%dT%H:%M:%f000Z','now') "
                     "ELSE NEW.instant END" if event == 'UPDATE' else 'NEW.instant')
            db.execute(f"""CREATE TRIGGER {table}_dessiner_{event} AFTER {event} ON {table} {condition} BEGIN
                UPDATE {owner} SET origine='Prestation',
                    capture_terrain={stamp},instant={stamp} WHERE id=NEW.prestation_id;
                END""")
        db.execute(f"""CREATE TRIGGER {table}_retirer AFTER DELETE ON {table} BEGIN
            UPDATE {owner} SET origine='À dessiner',capture_terrain=NULL WHERE id=OLD.prestation_id
              AND NOT EXISTS(SELECT 1 FROM dessin_points WHERE prestation_id=OLD.prestation_id)
              AND NOT EXISTS(SELECT 1 FROM dessin_lignes WHERE prestation_id=OLD.prestation_id)
              AND NOT EXISTS(SELECT 1 FROM dessin_polygones WHERE prestation_id=OLD.prestation_id); END""")
    association_store.install_command(db, lambda changed: clear(tables + maps, 'NEW.prestation_id', changed))


def context_layers(store, source, crs, scope):
    from .scope import CONTEXT, CONTEXT_FIELDS, TRONCONS

    kinds = {family: kind for family, kind in source.execute(
        'SELECT f_table_name,geometry_type FROM geometry_columns WHERE f_geometry_column=\'geom\'')}
    for family in CONTEXT:
        table = TRONCONS if family == 'troncons_virtuels' else family
        fields = tuple(field for _, field, *_ in source.execute(f'PRAGMA table_info({table})')
                       if field in CONTEXT_FIELDS)
        ids = scope.ids.get(family) if scope and family != 'cours_eau' else None
        clause, args = heritage.id_filter(ids)
        if family in ROOT_EXTENTS:
            clause += " AND geom IS NOT NULL"
        rows = source.execute(
            f'SELECT {",".join(fields)},AsBinary(geom) FROM {table} WHERE {clause} ORDER BY id', args).fetchall()
        if not rows and family != 'cours_eau':
            continue
        kind = ogr.wkbLineString if family == 'troncons_virtuels' else kinds[family]
        layer = store.CreateLayer(f'carte_{family}', crs, kind)
        add_fields(layer, (*fields, 'famille'))
        for *values, wkb in rows:
            add_feature(layer, dict(zip((*fields, 'famille'), (*values, family))), ogr.CreateGeometryFromWkb(wkb))
        layer = None


def mobile_state(db, collection, srid, author_id, *, specs):
    if [tuple(row) for row in db.execute('SELECT edition,format,identifiant,srid,auteur_id FROM collecte_info')] != [
            (EDITION, FORMAT, collection, srid, canonical_uuid(author_id))]:
        raise ValueError('Le GeoPackage ne correspond pas au départ enregistré.')
    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        raise ValueError('Le GeoPackage terrain est incomplet ou endommagé.')
    if db.execute(f'''SELECT 1 FROM {association_store.OWNER} WHERE capture_terrain IS NOT NULL
                      AND NOT ({capture_instant('capture_terrain')}) LIMIT 1''').fetchone():
        raise ValueError('Instant de capture terrain hors domaine.')
    if db.execute(f'''SELECT 1 FROM collecte_photos WHERE storage_key IS NOT NULL
                      AND NOT ({photo_reference('storage_key')}) LIMIT 1''').fetchone():
        raise ValueError('Référence photographique terrain hors domaine.')
    parts = {}
    prestations = {}
    for raw in db.execute(f'SELECT {",".join(PREST_FIELDS)} FROM {association_store.OWNER} ORDER BY id'):
        row = dict(zip(PREST_FIELDS, raw))
        uid = canonical_uuid(row.pop('id'))
        if uid in prestations or row['auteur_id'] != author_id:
            raise ValueError(f'Identité ou auteur de prestation invalide · {uid}')
        row.update(wkb=None, projections={})
        prestations[uid] = row
    for suffix, (kind, _) in DIMENSIONS.items():
        for prefix in ('carte', 'dessin'):
            table = f'{prefix}_{suffix}'
            shape = db.execute('SELECT column_name,geometry_type_name,srs_id FROM gpkg_geometry_columns WHERE table_name=?',
                               (table,)).fetchone()
            if shape is None or tuple(shape) != ('geom', ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid):
                raise ValueError(f'Géométrie ou SCR inattendu dans {table}.')
            tracking = ',instant,auteur_id' if prefix == 'dessin' else ''
            for uid, wkb, srs, *meta in db.execute(
                    f'SELECT prestation_id,AsBinary(GeomFromGPB(geom)),ST_SRID(GeomFromGPB(geom)){tracking} FROM {table}'):
                row = prestations.get(uid)
                if (row is None or srs != srid or not wkb or int(geometry(wkb.hex(), True).wkbType()) != kind
                        or suffix in row['projections']):
                    raise ValueError(f'Géométrie ou propriétaire incohérent dans {table} · {uid}')
                if prefix == 'carte':
                    row['projections'][suffix] = digest(wkb)
                else:
                    if meta[1] != author_id or row['origine'] != ORIGINS[0]:
                        raise ValueError(f'Dessin multiple ou incohérent · {uid}')
                    parts.setdefault(uid, []).append(wkb)
    for uid, forms in parts.items():
        if len(forms) == 1:
            prestations[uid]['wkb'] = forms[0].hex()
        else:
            collection_shape = ogr.Geometry(ogr.wkbGeometryCollection)
            for form in forms:
                # SpatiaLite attend des membres simples, sans Multi* imbriqué.
                for part in ogr.CreateGeometryFromWkb(form):
                    collection_shape.AddGeometry(part)
            prestations[uid]['wkb'] = collection_shape.ExportToWkb().hex()
    photos = {}
    paths = set()
    surveillance = 'observations' in (specs or {})
    active = {'prestations': prestations, 'photos': photos}
    active.update(heritage_store.read_mobile(db, specs, srid, author_id, canonical_uuid, geometry))
    if surveillance:
        for family in ('observations','desordres'):
            observation_shapes.read(db, active[family], DIMENSIONS, srid, geometry, family=family)
    fields = SURVEILLANCE_PHOTO_FIELDS if surveillance else PHOTO_FIELDS
    for result in db.execute(f'SELECT {",".join(fields)} FROM collecte_photos ORDER BY id'):
        row = dict(result)
        uid = canonical_uuid(row.pop('id'))
        if row['auteur_id'] != author_id:
            raise ValueError(f'Auteur terrain inattendu pour la photographie {uid}.')
        parents = [(family, row.get(field)) for family, field in PARENT_FIELDS.items() if row.get(field) is not None]
        if uid in photos or len(parents) != 1 or parents[0][1] not in active[parents[0][0]]:
            raise ValueError(f'Photographie dupliquée ou sans rattachement valide : {uid}.')
        path = row['storage_key']
        if path:
            if path in paths:
                raise ValueError(f'Chemin photographique dupliqué : {path}.')
            paths.add(path)
        photos[uid] = row
    active[association_store.FAMILY] = association_store.read_mobile(db, active, author_id, canonical_uuid)
    removed = {family: {} for family in active}
    for family, uid, instant, author in db.execute(
            'SELECT famille,id,instant,auteur_id FROM collecte_suppressions ORDER BY famille,id'):
        canonical_uuid(uid)
        if family not in removed or author != author_id or uid in active[family] or uid in removed[family]:
            raise ValueError(f'Suppression terrain incohérente : {uid}.')
        removed[family][uid] = {'instant': instant, 'auteur_id': author}
    return {**active, 'suppressions': removed}
