"""Contrats de consultation des formulaires patrimoniaux et du suivi."""
from qgis.core import QgsDataSourceUri
from .record import TARGETS, Target
from .linked_objects import SUPPORTS

PRESTATION_VIEWS = ('qgis_prestations_fiches', 'qgis_prestations_carte_points',
                    'qgis_prestations_carte_lignes', 'qgis_prestations_carte_polygones')
SURVEILLANCE_TABLES = ('desordres','observations','photos')

FORM_TARGETS = {**TARGETS, 'desordres': Target('Désordre', 'desordre_id', 'designation', 'geometry')}
PATRIMONY = tuple(key for key in TARGETS if key != 'cours_eau')
FORM_SUPPORTS = {**SUPPORTS, 'desordres': PATRIMONY, 'observations': (*PATRIMONY, 'desordres')}
TITLES = {
    'systemes': 'Systèmes d’endiguement', 'ah': 'Aménagements hydrauliques',
    'ah_sections': 'Sections AH', 'ah_ouvrage': 'Ouvrages AH', 'ah_stockage': 'Stockages AH',
    'digues': 'Digues', 'sites_terrestres': 'Sites terrestres', 'troncons_virtuels': 'Tronçons virtuels',
    'parties_physiques': 'Parties physiques', 'structures_constitutives': 'Structures constitutives',
    'ouvrages_hydrauliques': 'Ouvrages hydrauliques', 'ouvrages_particuliers': 'Ouvrages particuliers',
    'equipements_mesure': 'Équipements de mesure', 'cheminements': 'Cheminements', 'vegetation': 'Végétation',
    'prestations': 'Prestations', 'desordres': 'Désordres', 'observations': 'Observations', 'photos': 'Photographies',
}
LAYER_TABLE = {'prestations': 'qgis_prestations_fiches', 'troncons_virtuels': 'qgis_troncons_virtuels_carte'}
RELATIONS = {'systemes': ('digues',), 'ah': ('ah_sections','ah_ouvrage','ah_stockage'),
             'desordres': ('observations',), 'observations': ('photos',)}
for family in PATRIMONY:
    linked = tuple(key for key, parents in SUPPORTS.items() if family in parents)
    RELATIONS[family] = (('troncons_virtuels',) if family == 'digues' else ()) + linked + ('prestations','desordres','observations')

# Historique et galerie donnent accès aux observations et fiches photographiques.
RELATION_TABS = tuple(table for table in RELATIONS if table not in ('desordres', 'observations'))


def reference_layer_ids(layers):
    ids = {}
    for layer in layers:
        uri = QgsDataSourceUri(layer.findtext('datasource'))
        # Une couche sans filtre représente chaque objet quelle que soit sa forme.
        if not uri.sql() or uri.table() not in ids:
            ids[uri.table()] = layer.findtext('id')
    return ids


def business_expression(table, fields, ids):
    if table == 'ah_sections':
        return section_expression('"designation"','"id"')
    if table == 'observations':
        return """coalesce(nullif(trim("designation"),''),concat('Observation du ',format_date(to_date("date_observation"),'dd/MM/yyyy'),' ', "observateur"))"""
    if table == 'photos':
        return """coalesce(nullif(trim("designation"),''),file_name("storage_key"),'Photographie')"""
    if table in ('qgis_prestations__ah', 'qgis_prestations__sites_terrestres'):
        ref = ids['qgis_prestations_fiches']
        return f"""coalesce(attribute(get_feature('{ref}','id',"prestation_id"),'designation'),'Prestation')"""
    if table == 'qgis_troncons_virtuels_carte':
        return '''coalesce(nullif(trim("designation"),''),concat('Tronçon ',format_number("debut_m",0),' – ',format_number("fin_m",0),' m'))'''
    for field in ('libelle', 'nom', 'designation', 'storage_key'):
        if field in fields:
            fallback = FORM_TARGETS[table].label if table in FORM_TARGETS else 'Sans désignation'
            return f"""coalesce(nullif(trim("{field}"),''),'{fallback.replace(chr(39), chr(39)*2)}')"""
    return None


def parent_expression(table, ids):
    parts = []
    families = FORM_SUPPORTS.get(table, ())
    if table in PRESTATION_VIEWS:
        families = TARGETS
    for family in families:
        parent = FORM_TARGETS[family]
        column = parent.name
        label = parent.label.replace("'", "''")
        ref = f"""get_feature('{ids[family]}','id',"{parent.fk}")"""
        name = f"attribute({ref},'{column}')"
        name = section_expression(name, f'"{parent.fk}"') if family=='ah_sections' else f"coalesce({name},'Sans désignation')"
        parts.append(f"""WHEN "{parent.fk}" IS NOT NULL THEN concat('{label}', ' · ',{name})""")
    return 'CASE ' + ' '.join(parts) + ' END' if parts else None


def section_expression(designation, identifier):
    """Même identification concise que v_objets_patrimoine, sans champ redondant."""
    return f"coalesce(nullif(trim({designation}),''),'Section ' || left({identifier},8))"
