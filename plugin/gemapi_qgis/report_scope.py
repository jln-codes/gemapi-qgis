"""Périmètres de rapport : filiation 904 et intersections historiques qualifiées."""
from .measure_display import sql_length
from .record import literal

STRUCTURAL = {'cours_eau':"Cours d’eau", 'systemes':"Systèmes d’endiguement", 'digues':'Digues',
              'troncons_virtuels':'Tronçons', 'ah':'Aménagements hydrauliques',
              'ah_ouvrage':'Ouvrages AH', 'ah_sections':'Cours d’eau AH',
              'ah_stockage':'Zones de stockage AH', 'milieu_naturel':'Milieux naturels'}
CHAINS = (('systemes','digues','troncons_virtuels'), ('ah','ah_sections'),
          ('ah','ah_ouvrage'), ('ah','ah_stockage'))


def compatible_groups(groups):
    patrimony = tuple(g for g in groups if g in STRUCTURAL)
    return len(patrimony) < 2 or any(
        all(g in chain for g in patrimony) and
        list(patrimony)==sorted(patrimony,key=chain.index) for chain in CHAINS)


def ancestry_sql(family='prestations', alias='p'):
    """Parcours ascendant corrélé sur des identifiants SQL internes."""
    return f"""WITH RECURSIVE ascendants(famille,objet_id) AS (
        SELECT parent_famille,parent_id FROM v_liens_patrimoine WHERE famille={literal(family)} AND objet_id={alias}.id
        UNION SELECT l.parent_famille,l.parent_id FROM v_liens_patrimoine l
        JOIN ascendants a ON l.famille=a.famille AND l.objet_id=a.objet_id
    ) """


def sector_intersection_sql():
    """Intersect each source dimension, then dissolve each resulting dimension.

    A point on a covered line must remain a point contact. Surface/line
    overlaps contribute once to the contact length, never to an allocated area.
    """
    return """(WITH pieces AS (
        SELECT ST_Intersection(ST_CollectionExtract(p.geom,1),s.geom) AS g
        UNION ALL SELECT ST_Intersection(ST_CollectionExtract(p.geom,2),s.geom)
        UNION ALL SELECT ST_Intersection(ST_CollectionExtract(p.geom,3),s.geom)
    ), collected AS (SELECT ST_Collect(g) AS g FROM pieces), dimensions AS (
        SELECT ST_UnaryUnion(ST_CollectionExtract(g,1)) AS g FROM collected
        UNION ALL SELECT ST_UnaryUnion(ST_CollectionExtract(g,2)) FROM collected
    ) SELECT ST_Collect(g) FROM dimensions)"""


def sector_contacts_sql(scope='true'):
    """Convention C6 : borne droite exclue si un tronçon contigu commence ici.

    L'appartenance à la digue est prouvée avant intersection. Une surface
    intersectant le tracé produit une longueur, jamais une surface répartie.
    """
    return f"""WITH decoupage AS (
        SELECT s.*, NOT EXISTS(SELECT 1 FROM troncons_virtuels n
        WHERE n.digue_id=s.digue_id AND n.debut_m=s.fin_m) AS terminal
        FROM qgis_troncons_virtuels_carte s WHERE {scope}
    ), intersections AS (
        SELECT s.id,s.digue_id,s.debut_m,s.fin_m,s.designation,ST_EndPoint(s.geom) AS fin,s.terminal,
        {sector_intersection_sql()} AS g
        FROM decoupage s WHERE ST_Intersects(p.geom,s.geom)=1 AND EXISTS (
        {ancestry_sql()} SELECT 1 FROM ascendants WHERE famille='digues' AND objet_id=s.digue_id)
    ), contacts AS (
        SELECT *, ST_CollectionExtract(g,1) AS ponctuels,coalesce(ST_Length(g),0) AS longueur FROM intersections
    ) SELECT id,digue_id,debut_m,fin_m,coalesce(ST_NumGeometries(ponctuels),0)
        - CASE WHEN NOT terminal AND ST_Intersects(ponctuels,fin)=1 THEN 1 ELSE 0 END AS points,
        longueur,designation FROM contacts"""


def selection_sql(filters):
    """Union dans une famille ; intersection entre familles, comme historiquement."""
    conditions=[]
    for family in STRUCTURAL:
        ids=filters.get(family,())
        if not ids: continue
        values=','.join(literal(uid) for uid in ids)
        if family=='troncons_virtuels':
            conditions.append(f'EXISTS(SELECT 1 FROM ({sector_contacts_sql("s.id IN ("+values+")")}) WHERE points>0 OR longueur>0)')
        else:
            table='milieux_naturels' if family=='milieu_naturel' else family
            # La référence descriptive au cours d'eau ne figure pas dans ces liens.
            conditions.append(f"EXISTS ({ancestry_sql()} SELECT 1 FROM ascendants WHERE famille={literal(table)} AND objet_id IN ({values}))")
    return conditions


def parents_sql():
    base=ancestry_sql()+"""SELECT coalesce(json_group_array(json_object(
        'kind',CASE a.famille WHEN 'milieux_naturels' THEN 'milieu_naturel' ELSE a.famille END,
        'id',a.objet_id,'nom',o.designation,
        'parent_nom',(SELECT t.designation FROM v_liens_patrimoine l JOIN titres t
            ON t.famille=l.parent_famille AND t.objet_id=l.parent_id
            WHERE l.famille=a.famille AND l.objet_id=a.objet_id LIMIT 1),
        'direct',json(CASE WHEN EXISTS(
        SELECT 1 FROM v_liens_patrimoine l WHERE l.famille='prestations' AND l.objet_id=p.id
        AND l.parent_famille=a.famille AND l.parent_id=a.objet_id) THEN 'true' ELSE 'false' END),
        'in_scope',json('true'),'section_ids',json('[]'))),'[]')
        FROM ascendants a JOIN titres o USING(famille,objet_id)"""
    return '('+base+')'


def sectors_json_sql(ids=()):
    scope='s.id IN ('+','.join(literal(uid) for uid in ids)+')' if ids else 'true'
    return f"(SELECT coalesce(json_group_array(json_object('kind','troncons_virtuels','id',x.id,'nom',coalesce(nullif(trim(x.designation),''),d.designation || ' — ' || {sql_length('x.debut_m')} || ' à ' || {sql_length('x.fin_m')} || ' m'),'in_scope',json('true'),'points',x.points,'longueur',x.longueur)),'[]') FROM ("+sector_contacts_sql(scope)+") x JOIN digues d ON d.id=x.digue_id WHERE x.points>0 OR x.longueur>0)"
