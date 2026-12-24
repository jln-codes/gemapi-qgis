"""Recherche spatiale sur les géométries propres, sans rattachement implicite."""
from math import isfinite
from uuid import UUID
from .spatialite_operations import GEOMETRY_COLUMNS
from .spatialite import STORAGE_SRID_SQL
from .record import LINKED_OBJECTS, TARGETS, LINKS, literal


def candidate_query(wkt, radius_m, watercourse_id=None, *, families=None, details=False):
    """Recherche indexée par distance aux géométries propres des objets."""
    radius_m = float(radius_m)
    if not isfinite(radius_m) or radius_m < 0:
        raise ValueError("Rayon de recherche invalide.")
    families = frozenset(families) if families is not None else None
    search_geometry = f"GeomFromText({literal(str(wkt))},{STORAGE_SRID_SQL})"
    branches = [('cours_eau', 'geom'), ('digues', 'geom'), ('ah_sections', 'geom_reference'),
                ('ah_stockage', 'geom'), ('ah_ouvrage', 'geom'),
                *((key, TARGETS[key].geometry) for key in LINKED_OBJECTS), ('milieux_naturels', 'geom')]
    if families is not None and 'desordres' in families:
        branches.append(('desordres', 'geometry'))
    sql = []

    for family, column in branches:
        if families is not None and family not in families:
            continue
        extra = ''
        if watercourse_id is not None:
            if family != 'cours_eau':
                continue
            extra = f" AND o.id={literal(str(UUID(str(watercourse_id))))}"
        if family == 'desordres':
            inherited = []
            for source, definition in TARGETS.items():
                if source == 'cours_eau':
                    continue
                indexed_fields = GEOMETRY_COLUMNS.get(source, (definition.geometry,))
                match = ' UNION ALL '.join(
                    f"SELECT rowid FROM SpatialIndex WHERE f_table_name='{source}' "
                    f"AND f_geometry_column='{field}' AND search_frame=zone.extent"
                    for field in indexed_fields)
                inherited.append(f"SELECT d.id FROM desordres d JOIN {source} p ON p.id=d.{definition.fk} "
                                 f"WHERE d.geometry IS NULL AND p.rowid IN ({match})")
            own = " UNION ALL ".join(
                    f"SELECT rowid FROM SpatialIndex WHERE f_table_name='desordres' "
                    f"AND f_geometry_column='{field}' AND search_frame=zone.extent"
                    for field in GEOMETRY_COLUMNS[family])
            selected = f"SELECT id FROM desordres WHERE rowid IN ({own}) UNION ALL " + " UNION ALL ".join(inherited)
            distance = "ST_Distance(o.geometry,zone.target)"
            metric = f",{distance} AS distance" if details else ""
            sql.append(f"SELECT 'desordres' AS famille,o.id AS objet_id{metric} FROM zone "
                       f"CROSS JOIN v_desordres_geometrie o WHERE o.id IN ({selected}) AND {distance}<=zone.radius")
            continue
        searches = [
            f"SELECT rowid FROM SpatialIndex WHERE f_table_name='{family}' "
            f"AND f_geometry_column='{field}' AND search_frame=zone.extent"
            for field in GEOMETRY_COLUMNS.get(family, (column,))
        ]
        spatial_filter = "o.rowid IN (" + " UNION ALL ".join(searches) + ")"
        distance = f'ST_Distance(o.{column},zone.target)'
        metric = f',{distance} AS distance' if details else ''
        where = 'distance' if details else distance
        sql.append(f"SELECT {literal(family)} AS famille,o.id AS objet_id{metric} FROM zone CROSS JOIN {family} o "
                   f"WHERE {spatial_filter} AND {where}<=zone.radius{extra}")
    if not sql:
        fields = 'NULL AS famille, NULL AS objet_id' + (', NULL AS designation, NULL AS distance' if details else '')
        return f'SELECT {fields} WHERE 0'
    matches = ' UNION ALL '.join(sql)
    if details:
        matches = (f'SELECT c.famille,c.objet_id,v.designation,c.distance FROM ({matches}) c '
                   'JOIN v_objets_patrimoine v USING(famille,objet_id)')
    return (
        f"WITH search(target,radius) AS (VALUES ({search_geometry},{radius_m!r})), "
        "zone AS MATERIALIZED (SELECT target,radius,BuildMbr(MbrMinX(target)-radius,MbrMinY(target)-radius,"
        "MbrMaxX(target)+radius,MbrMaxY(target)+radius,ST_SRID(target)) AS extent FROM search) "
        + matches)




def effective_candidates(db, family, region):
    """Résoudre uniquement les UUID atteints par les index des dessins et sources."""
    import json
    from collections import defaultdict

    def indexed(table):
        fields = db.execute(
            "SELECT f_geometry_column FROM geometry_columns "
            "WHERE f_table_name=? AND spatial_index_enabled=1", (table,))
        ids = set()
        for field, in fields:
            ids.update(uid for uid, in db.execute(
                f"SELECT id FROM {table} WHERE rowid IN (SELECT rowid FROM SpatialIndex "
                "WHERE f_table_name=? AND f_geometry_column=? AND search_frame=?)",
                (table, field, region)))
        return ids

    parents = {table: indexed(table) for table in TARGETS}
    candidates = defaultdict(set)
    for table in ('desordres', 'observations', 'prestations'):
        if table == 'observations' and family == 'desordres':
            continue
        candidates[table].update(indexed(table))
        for parent, target in TARGETS.items():
            if parent == 'cours_eau' and table != 'prestations':
                continue
            if not parents[parent]:
                continue
            condition = "geometry IS NULL" if table != 'prestations' else "mode='PARENT'"
            candidates[table].update(uid for uid, in db.execute(
                f"SELECT id FROM {table} WHERE {condition} AND {target.fk} IN "
                "(SELECT value FROM json_each(?))", (json.dumps(sorted(parents[parent])),)))
    if family == 'observations':
        candidates[family].update(uid for uid, in db.execute(
            "SELECT id FROM observations WHERE desordre_id IN (SELECT value FROM json_each(?))",
            (json.dumps(sorted(candidates['desordres'])),)))
    if family == 'prestations':
        support = {table: parents[table] for table in LINKED_OBJECTS}
        support['desordres'] = candidates['desordres']
        for table, uids in support.items():
            key = 'desordre_id' if table == 'desordres' else TARGETS[table].fk
            candidates[family].update(uid for uid, in db.execute(
                f"SELECT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id "
                f"WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND a.{key} IN "
                "(SELECT value FROM json_each(?))", (json.dumps(sorted(uids)),)))
    view, column = {'desordres': ('v_desordres_geometrie','geometry'),
                    'observations': ('v_observations_geometrie','geometry'),
                    'prestations': ('v_prestations_geometrie','geom')}[family]
    return {uid for uid, in db.execute(
        f"SELECT id FROM {view} WHERE id IN (SELECT value FROM json_each(?)) "
        f"AND ST_Intersects({column},?)=1", (json.dumps(sorted(candidates[family])), region))}


def resolve_candidates(geometry, rows):
    """Proposer les UUID proches de leur propre géométrie, sans rattachement implicite."""
    allowed = {family: set() for family in LINKS}
    resolutions = {}
    for family, uid, *_ in rows:
        allowed[str(family)].add(str(uid))
        if family == "cours_eau":
            resolutions[str(uid)] = (True, set(), False)
    return allowed, resolutions
