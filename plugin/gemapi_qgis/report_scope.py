"""Périmètres de rapport : filiation 904 et intersections historiques qualifiées."""
from .record import literal

STRUCTURAL = {'cours_eau':"Cours d’eau", 'systemes':"Systèmes d’endiguement", 'digues':'Digues',
              'troncons_virtuels':'Tronçons virtuels', 'ah':'Aménagements hydrauliques',
              'ah_ouvrage':'Ouvrages constitutifs AH', 'ah_sections':'Sections AH',
              'ah_stockage':'Stockages AH', 'site_terrestre':'Sites terrestres'}
CHAINS = (('systemes','digues','troncons_virtuels'), ('ah','ah_sections'),
          ('ah','ah_ouvrage'), ('ah','ah_stockage'))


def compatible_groups(groups):
    patrimony = tuple(g for g in groups if g in STRUCTURAL)
    return len(patrimony) < 2 or any(
        all(g in chain for g in patrimony) and
        list(patrimony)==sorted(patrimony,key=chain.index) for chain in CHAINS)


def ancestry_sql():
    """Parcours ascendant corrélé : seulement les ancêtres de la prestation p."""
    return """WITH RECURSIVE ascendants(famille,objet_id) AS (
        SELECT parent_famille,parent_id FROM v_liens_patrimoine WHERE famille='prestations' AND objet_id=p.id
        UNION SELECT l.parent_famille,l.parent_id FROM v_liens_patrimoine l
        JOIN ascendants a ON l.famille=a.famille AND l.objet_id=a.objet_id
    ) """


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
        ST_UnaryUnion(ST_Intersection(p.geom,s.geom)) AS g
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
            table='sites_terrestres' if family=='site_terrestre' else family
            # La référence descriptive au cours d'eau ne figure pas dans ces liens.
            conditions.append(f"EXISTS ({ancestry_sql()} SELECT 1 FROM ascendants WHERE famille={literal(table)} AND objet_id IN ({values}))")
    return conditions


def parents_sql():
    base=ancestry_sql()+"""SELECT coalesce(json_group_array(json_object(
        'kind',CASE a.famille WHEN 'sites_terrestres' THEN 'site_terrestre' ELSE a.famille END,
        'id',a.objet_id,'nom',o.designation,'direct',json(CASE WHEN EXISTS(
        SELECT 1 FROM v_liens_patrimoine l WHERE l.famille='prestations' AND l.objet_id=p.id
        AND l.parent_famille=a.famille AND l.parent_id=a.objet_id) THEN 'true' ELSE 'false' END),
        'in_scope',json('true'),'section_ids',json('[]'))),'[]')
        FROM ascendants a JOIN v_objets_patrimoine o USING(famille,objet_id)"""
    return '('+base+')'


def sectors_json_sql(ids=()):
    scope='s.id IN ('+','.join(literal(uid) for uid in ids)+')' if ids else 'true'
    return "(SELECT coalesce(json_group_array(json_object('kind','troncons_virtuels','id',x.id,'nom',coalesce(nullif(trim(x.designation),''),d.designation || ' — ' || x.debut_m || ' à ' || x.fin_m || ' m'),'in_scope',json('true'),'points',x.points,'longueur',x.longueur)),'[]') FROM ("+sector_contacts_sql(scope)+") x JOIN digues d ON d.id=x.digue_id WHERE x.points>0 OR x.longueur>0)"
