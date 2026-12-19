"""Une fiche de collecte par observation, avec au plus un dessin lié."""
from osgeo import ogr


def drawings(dimensions):
    for suffix, (kind, title) in dimensions.items():
        yield 'observation_geom_' + suffix, kind, title


def populate(store, crs, rows, dimensions, add_feature):
    layers = {}
    for table, kind, _ in drawings(dimensions):
        layer = store.CreateLayer(table, crs, kind, options=['GEOMETRY_NULLABLE=NO'])
        key = ogr.FieldDefn('observation_id', ogr.OFTString)
        key.SetNullable(False)
        layer.CreateField(key)
        layers[kind] = layer
    for uid, row in rows.items():
        if row['wkb']:
            shape = ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb']))
            kind = shape.GetGeometryType()
            if kind not in layers:
                kind += 3
            add_feature(layers[kind], {'observation_id': uid}, ogr.ForceTo(shape, kind))


def install(db, owner, dimensions):
    tables = [table for table, _, _ in drawings(dimensions)]
    for table in tables:
        db.execute(f'CREATE UNIQUE INDEX {table}_observation ON {table}(observation_id)')
        other = ' OR '.join(f'EXISTS(SELECT 1 FROM {t} WHERE observation_id=NEW.observation_id)'
                            for t in tables if t != table)
        db.execute(f"""CREATE TRIGGER {table}_ajout BEFORE INSERT ON {table} BEGIN
            SELECT RAISE(ABORT,'Observation patrimoniale enregistrée requise')
                WHERE NOT EXISTS(SELECT 1 FROM {owner} WHERE id=NEW.observation_id AND famille<>'desordres');
            SELECT RAISE(ABORT,'Retirez le dessin existant avant de changer de dimension')
                WHERE {other};
            END""")
        db.execute(f"""CREATE TRIGGER {table}_parent BEFORE UPDATE OF observation_id ON {table}
            WHEN NEW.observation_id IS NOT OLD.observation_id
            BEGIN SELECT RAISE(ABORT,'Observation du dessin immuable'); END""")
        for event, ref in (('INSERT', 'NEW'), ('UPDATE', 'NEW'), ('DELETE', 'OLD')):
            db.execute(f"""CREATE TRIGGER {table}_trace_{event} AFTER {event} ON {table} BEGIN
                UPDATE {owner} SET instant=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id={ref}.observation_id;
                END""")
    exists = ' OR '.join(f'EXISTS(SELECT 1 FROM {t} WHERE observation_id=OLD.id)' for t in tables)
    db.execute(f"""CREATE TRIGGER observation_parent BEFORE UPDATE OF famille ON {owner}
        WHEN NEW.famille='desordres' AND ({exists})
        BEGIN SELECT RAISE(ABORT,'Retirez la localisation avant le rattachement au désordre'); END""")
    db.execute(f"""CREATE TRIGGER observation_retrait AFTER DELETE ON {owner} BEGIN
        {''.join(f'DELETE FROM {t} WHERE observation_id=OLD.id;' for t in tables)}
        END""")


def read(db, rows, dimensions, srid, geometry):
    for table, kind, _ in drawings(dimensions):
        column = db.execute('SELECT column_name,geometry_type_name,srs_id FROM gpkg_geometry_columns '
                            'WHERE table_name=?', (table,)).fetchone()
        if not column or tuple(column) != ('geom', ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid):
            raise ValueError(f'Projection inattendue dans {table}.')
        for uid, wkb, code in db.execute(f"""SELECT observation_id, AsBinary(GeomFromGPB(geom)),
                                            ST_SRID(GeomFromGPB(geom)) FROM {table}"""):
            row = rows.get(uid)
            if (not row or row['famille'] == 'desordres' or row['wkb'] or code != srid or not wkb
                    or int(geometry(wkb.hex(), True).wkbType()) != kind):
                raise ValueError(f'Localisation invalide, incompatible ou multiple pour {uid}.')
            row['wkb'] = wkb.hex()
