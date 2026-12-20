"""Cartographie de mission. Les vues ne constituent jamais des écritures à réintégrer."""
from osgeo import ogr

from .association_store import OWNER, TABLE


def spatial_view(db, name, query, kind, srid):
    db.execute(f'CREATE VIEW {name} AS {query}')
    db.execute("INSERT INTO gpkg_contents(table_name,data_type,identifier,srs_id) VALUES (?,'features',?,?)",
               (name, name, srid))
    db.execute("INSERT INTO gpkg_geometry_columns VALUES (?,'geom',?,?,0,0)",
               (name, ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid))


def install(db, specs, dimensions, srid):
    db.execute('CREATE INDEX catalogue_parent ON catalogue(parent_famille,parent_id)')
    db.execute('CREATE INDEX photos_visite ON collecte_photos(observation_id)')
    db.execute('CREATE INDEX photos_prestation ON collecte_photos(prestation_id)')
    disorder, _ = next(specs['desordres'].layers())
    visit, _ = next(specs['observations'].layers())
    supports = [(spec.table, table, kind) for spec in specs.values() if spec.variants
                for table, kind in spec.layers()]
    for family in ('digues', 'cours_eau'):
        table = 'carte_' + family
        if db.execute('SELECT 1 FROM gpkg_geometry_columns WHERE table_name=?', (table,)).fetchone():
            db.execute(f'CREATE UNIQUE INDEX {table}_id ON {table}(id)')
            supports.append((family, table, 2 if family == 'digues' else 5))
    inherited = ' AND '.join(f'NOT EXISTS (SELECT 1 FROM desordre_geom_{d} x WHERE x.desordre_id=d.id)'
                             for d in dimensions)
    for dim, (kind, _) in dimensions.items():
        queries = []
        for family, table, shape in supports:
            if shape not in (kind, kind - 3):
                continue
            geom = 'geom' if shape == kind else 'AsGPB(CastToMulti(GeomFromGPB(geom)))'
            queries.append(f"SELECT '{family}' AS famille,id,{geom} AS geom FROM {table} WHERE geom IS NOT NULL")
        db.execute(f'CREATE VIEW supports_{dim} AS ' + ' UNION ALL '.join(queries))
        spatial_view(db, 'suivi_' + dim, f"""
            SELECT d.fid AS OGC_FID,d.id,d.designation,d.date_debut,d.commentaire, x.geom
            FROM {disorder} d JOIN desordre_geom_{dim} x ON x.desordre_id=d.id
            UNION ALL
            SELECT d.fid,d.id,d.designation,d.date_debut,d.commentaire,s.geom
            FROM {disorder} d JOIN supports_{dim} s ON s.famille=d.famille AND s.id=d.parent_id
            WHERE {inherited}""", kind, srid)
        spatial_view(db, 'visites_' + dim, f"""
            SELECT v.fid AS OGC_FID,v.id,v.designation,v.date_observation,v.commentaire,x.geom
            FROM {visit} v JOIN observation_geom_{dim} x ON x.observation_id=v.id""", kind, srid)
        # Dissoudre par dimension. Ne jamais agréger une sélection incomplète.
        db.execute(f"""CREATE VIEW contributions_{dim} AS
            SELECT l.prestation_id,s.geom FROM {TABLE} l JOIN supports_{dim} s
              ON s.famille=l.famille AND s.id=l.objet_id WHERE l.contribue_emprise=1
            UNION ALL
            SELECT l.prestation_id,d.geom FROM {TABLE} l JOIN suivi_{dim} d
              ON l.famille='desordres' AND d.id=l.objet_id WHERE l.contribue_emprise=1""")
        spatial_view(db, 'interventions_' + dim, f"""
            WITH formes AS (
                SELECT prestation_id,geom FROM dessin_{dim}
                UNION ALL
                SELECT p.id,s.geom FROM {OWNER} p JOIN supports_{dim} s
                  ON p.famille=s.famille AND p.parent_id=s.id
                  WHERE p.origine='Patrimoine de rattachement'
                UNION ALL
                SELECT p.id,AsGPB(CastToMulti(ST_Union(GeomFromGPB(c.geom))))
                  FROM {OWNER} p JOIN contributions_{dim} c ON c.prestation_id=p.id
                  WHERE p.origine='Objets associés' AND p.verrou IS NULL GROUP BY p.id
                UNION ALL
                SELECT prestation_id,geom FROM carte_{dim}
            )
            SELECT p.fid AS OGC_FID,p.id,p.designation,p.date_debut,p.date_fin,p.description,
                   p.verrou,f.geom FROM {OWNER} p JOIN formes f ON f.prestation_id=p.id""", kind, srid)
