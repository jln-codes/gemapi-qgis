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
    target = f"GeomFromText({literal(str(wkt))},{STORAGE_SRID_SQL})"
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
    matches = ' UNION ALL '.join(sql)
    if details:
        matches = (f'SELECT c.famille,c.objet_id,v.designation,c.distance FROM ({matches}) c '
                   'JOIN v_objets_patrimoine v USING(famille,objet_id)')
    return (
        f"WITH search(target,radius) AS (VALUES ({target},{radius_m!r})), "
        "zone AS MATERIALIZED (SELECT target,radius,BuildMbr(MbrMinX(target)-radius,MbrMinY(target)-radius,"
        "MbrMaxX(target)+radius,MbrMaxY(target)+radius,ST_SRID(target)) AS extent FROM search) "
        + matches)



def resolve_candidates(geometry, rows):
    """Proposer les UUID proches de leur propre géométrie, sans rattachement implicite."""
    allowed = {family: set() for family in LINKS}
    resolutions = {}
    for family, uid, *_ in rows:
        allowed[str(family)].add(str(uid))
        if family == "cours_eau":
            resolutions[str(uid)] = (True, set(), False)
    return allowed, resolutions
