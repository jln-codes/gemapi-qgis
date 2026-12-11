"""Contrats de suivi et ancien point d’entrée redirigé vers Surveillance."""
from .record import TARGETS

FIELDS = {
    'desordres': ('designation', 'type_desordre_id', 'categorie_desordre_id', 'lieu_dit', 'cote_id',
                  'position_id', 'source_id', 'date_debut', 'date_fin', 'commentaire', 'valid'),
    'observations': ('designation', 'date_observation', 'observateur', 'urgence_id', 'evolution',
                     'suite', 'suite_apporter_id', 'nombre_desordres', 'valid'),
    'photos': ('designation', 'date_photo', 'photographe', 'storage_key', 'commentaire', 'valid'),
}
REFS = dict(type_desordre_id='types_desordre', categorie_desordre_id='categories_desordre',
            cote_id='cotes', position_id='positions', source_id='sources_information',
            urgence_id='urgences', suite_apporter_id='suites_apporter')
TITLES = {'desordres': 'Désordre', 'observations': 'Observation', 'photos': 'Photographie'}
LABELS = {'storage_key': 'Fichier du projet', 'valid': 'Validé', 'designation': 'Désignation',
          'date_observation': 'Date d’observation', 'evolution': 'Évolution', 'type_desordre_id': 'Type de désordre',
          'categorie_desordre_id': 'Catégorie', 'suite_apporter_id': 'Suite à apporter'}

def destination(family, operation):
    if operation == 'éditer' and family in FIELDS:
        return family, None
    if operation == 'photographier' and family == 'observations':
        return 'photos', 'observation_id'
    if operation == 'visiter' and family == 'desordres':
        return 'observations', 'desordre_id'
    if family in TARGETS and family != 'cours_eau' and operation in ('visiter', 'signaler'):
        return ('observations' if operation == 'visiter' else 'desordres'), TARGETS[family].fk
    raise ValueError('Cette action de suivi ne correspond pas à la couche.')


def ouvrir(iface, layer_id, object_id, operation):
    from .surveillance import dispatch
    return dispatch(iface,layer_id,object_id,operation)
