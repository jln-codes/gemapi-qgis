"""Une fiche de collecte par observation, avec au plus un dessin lié."""
from osgeo import ogr


def drawings(dimensions, family='observations'):
    prefix = 'observation' if family == 'observations' else 'desordre'
    for suffix, (kind, title) in dimensions.items():
        yield prefix + '_geom_' + suffix, kind, title


def populate(store, crs, rows, dimensions, add_feature, *, family='observations'):
    key_field = 'observation_id' if family == 'observations' else 'desordre_id'
    layers = {}
    for table, kind, _ in drawings(dimensions, family):
        layer = store.CreateLayer(table, crs, kind, options=['GEOMETRY_NULLABLE=NO'])
        key = ogr.FieldDefn(key_field, ogr.OFTString)
        key.SetNullable(False)
        layer.CreateField(key)
        layers[kind] = layer
    for uid, row in rows.items():
        if row['wkb']:
            shape = ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb']))
            kind = shape.GetGeometryType()
            if kind not in layers:
                kind += 3
            add_feature(layers[kind], {key_field: uid}, ogr.ForceTo(shape, kind))


def install(db, owner, dimensions, *, family='observations'):
    key_field = 'observation_id' if family == 'observations' else 'desordre_id'
    condition = " AND famille<>'desordres'" if family == 'observations' else ''
    tables = [table for table, _, _ in drawings(dimensions, family)]
    for table in tables:
        db.execute(f'CREATE UNIQUE INDEX {table}_observation ON {table}({key_field})')
        other = ' OR '.join(f'EXISTS(SELECT 1 FROM {t} WHERE {key_field}=NEW.{key_field})'
                            for t in tables if t != table)
        db.execute(f"""CREATE TRIGGER {table}_ajout BEFORE INSERT ON {table} BEGIN
            SELECT RAISE(ABORT,'Observation patrimoniale enregistrée requise')
                WHERE NOT EXISTS(SELECT 1 FROM {owner} WHERE id=NEW.{key_field}{condition});
            SELECT RAISE(ABORT,'Retirez le dessin existant avant de changer de dimension')
                WHERE {other};
            END""")
        db.execute(f"""CREATE TRIGGER {table}_parent BEFORE UPDATE OF {key_field} ON {table}
            WHEN NEW.{key_field} IS NOT OLD.{key_field}
            BEGIN SELECT RAISE(ABORT,'Observation du dessin immuable'); END""")
        for event, ref in (('INSERT', 'NEW'), ('UPDATE', 'NEW'), ('DELETE', 'OLD')):
            db.execute(f"""CREATE TRIGGER {table}_trace_{event} AFTER {event} ON {table} BEGIN
                UPDATE {owner} SET instant=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id={ref}.{key_field};
                END""")
    exists = ' OR '.join(f'EXISTS(SELECT 1 FROM {t} WHERE {key_field}=OLD.id)' for t in tables)
    if family == 'observations':
        db.execute(f"""CREATE TRIGGER observation_parent BEFORE UPDATE OF famille ON {owner}
        WHEN NEW.famille='desordres' AND ({exists})
        BEGIN SELECT RAISE(ABORT,'Retirez la localisation avant le rattachement au désordre'); END""")
    db.execute(f"""CREATE TRIGGER {family}_retrait AFTER DELETE ON {owner} BEGIN
        {''.join(f'DELETE FROM {t} WHERE {key_field}=OLD.id;' for t in tables)}
        END""")


def read(db, rows, dimensions, srid, geometry, *, family='observations'):
    key_field = 'observation_id' if family == 'observations' else 'desordre_id'
    for table, kind, _ in drawings(dimensions, family):
        column = db.execute('SELECT column_name,geometry_type_name,srs_id FROM gpkg_geometry_columns '
                            'WHERE table_name=?', (table,)).fetchone()
        if not column or tuple(column) != ('geom', ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid):
            raise ValueError(f'Projection inattendue dans {table}.')
        for uid, wkb, code in db.execute(f"""SELECT {key_field}, AsBinary(GeomFromGPB(geom)),
                                            ST_SRID(GeomFromGPB(geom)) FROM {table}"""):
            row = rows.get(uid)
            if (not row or (family == 'observations' and row['famille'] == 'desordres') or row['wkb'] or code != srid or not wkb
                    or int(geometry(wkb.hex(), True).wkbType()) != kind):
                raise ValueError(f'Localisation invalide, incompatible ou multiple pour {uid}.')
            row['wkb'] = wkb.hex()
