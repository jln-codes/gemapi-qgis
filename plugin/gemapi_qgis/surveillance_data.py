"""Opérations métier de surveillance, sans dépendance à un formulaire."""
from datetime import date
from uuid import UUID, uuid4

from .record import TARGETS
from .suivi import FIELDS, UNDEFINED_DISORDER_TYPE
from .spatialite import transaction, installed_srid
from .spatialite_operations import Conflit, insert, physical_values
from .photo_paths import patrimonial_directory
from .surveillance_media import photo_batch
from .photo_records import apply_photos

PARENTS = {family: target.fk for family, target in TARGETS.items() if family != 'cours_eau'}


def parent_values(table, parent):
    allowed = dict(PARENTS)
    if table == 'observations':
        allowed['desordres'] = 'desordre_id'
    if not parent or parent[0] not in allowed or not parent[1]:
        raise ValueError('Choisissez un patrimoine de rattachement autorisé.')
    values = dict.fromkeys(allowed.values())
    values[allowed[parent[0]]] = str(UUID(str(parent[1])))
    return values


def attributes(table, values):
    if table not in FIELDS or set(values) - set(FIELDS[table]):
        raise ValueError('Attribut de suivi inconnu.')
    result = dict(values)
    for key, value in result.items():
        if key.startswith('date_') and value:
            try: result[key] = date.fromisoformat(value).isoformat()
            except ValueError: raise ValueError('Date incorrecte : ' + key) from None
    if table == 'observations':
        if not result.get('date_observation'):
            raise ValueError('La date d’observation est obligatoire.')
        if not result.get('urgence_id'):
            raise ValueError('L’urgence de l’observation est obligatoire.')
    if result.get('date_fin') and result.get('date_debut') and result['date_fin'] < result['date_debut']:
        raise ValueError('La date de fin doit suivre la date de début.')
    return result


def read_record(db, table, uid):
    if table not in ('desordres', 'observations', 'photos'):
        raise ValueError('Famille de suivi inconnue.')
    cursor = db.execute(f'SELECT * FROM {table} WHERE id=?', (str(UUID(str(uid))),))
    row = cursor.fetchone()
    if row is None:
        raise Conflit('La fiche a été supprimée. Actualisez la liste.')
    return dict(zip((c[0] for c in cursor.description), row))


def write_record(db, table, uid, revision, values):
    if revision is None:
        insert(db, table, {'valid': 1, **values, 'id': uid})
    else:
        values = physical_values(db, table, values)
        cursor = db.execute(f'UPDATE {table} SET ' + ','.join(f'{key}=?' for key in values) +
                            ' WHERE id=? AND version=?', (*values.values(), uid, revision))
        if cursor.rowcount != 1:
            raise Conflit('Cette fiche a changé depuis son ouverture. Fermez-la puis rouvrez-la.')


def save(db, table, values, parent, *, uid=None, revision=None, geometry=None,
         remove_geometry=False, initial=None, photos=(), media_root=None, photo_edits=None):
    """Une transaction SQL ; seuls les fichiers créés par ce lot sont compensés.

    geometry=None en modification conserve exactement les colonnes géométriques.
    Les photos sont des fichiers en attente, jamais des fichiers à supprimer.
    """
    if table not in ('desordres', 'observations'):
        raise ValueError('Opération de suivi inconnue.')
    if db.readonly:
        raise ValueError('La base est ouverte en lecture seule.')
    if bool(uid) != (revision is not None):
        raise ValueError('Identité et révision doivent être fournies ensemble.')
    uid = str(UUID(str(uid))) if uid else str(uuid4())
    values = {**attributes(table, values), **parent_values(table, parent)}
    if remove_geometry:
        if table != 'observations' or geometry is not None:
            raise ValueError('Retrait de localisation incompatible.')
        values['geometry'] = None
    if geometry is not None:
        if parent[0] == 'desordres':
            raise ValueError('Une observation de désordre ne peut pas avoir de localisation propre.')
        if geometry.isNull() or geometry.isEmpty() or not geometry.isGeosValid():
            raise ValueError('La géométrie doit être valide et non vide.')
        values['geometry'] = db.execute('SELECT GeomFromWKB(?,?)',
            (bytes(geometry.asWkb()), installed_srid(db))).fetchone()[0]
        if values['geometry'] is None:
            raise ValueError('Géométrie illisible.')
    if table == 'desordres':
        if geometry is None and revision is None:
            raise ValueError('Dessinez une géométrie pour le désordre.')
        if (revision is None or 'date_debut' in values) and not values.get('date_debut'):
            raise ValueError('La date de début du désordre est obligatoire.')
        if initial is not None and revision is not None:
            raise ValueError('Ajoutez une observation distincte à ce désordre existant.')
    elif parent[0] != 'desordres' and values['urgence_id'] != 'RefUrgence:99':
        raise ValueError('Une visite du patrimoine exige une urgence indéfinie.')
    elif initial is not None:
        raise ValueError('Une observation ne contient pas d’observation initiale.')
    observation_id = uid if table == 'observations' else (str(uuid4()) if initial is not None else None)
    if photos and observation_id is None:
        raise ValueError('Activez une observation pour y associer des photographies.')
    observation = attributes('observations', initial) if initial is not None else None
    if photo_edits is not None:
        if observation_id is None:
            raise ValueError('Une observation est nécessaire pour ses photographies.')
        photos = [item for item in photo_edits[1] if 'source' in item]
    directory = patrimonial_directory(db, parent) if photos else None
    with photo_batch(db, media_root, photos, directory=directory) as imported, transaction(db):
        if photos and patrimonial_directory(db, parent) != directory:
            raise Conflit('La filiation a changé avant l’enregistrement des photos.')
        if (table == 'desordres' and values.get('type_desordre_id') not in (None, UNDEFINED_DISORDER_TYPE)
                and values.get('categorie_desordre_id')):
            category = db.execute('SELECT categorie_id FROM types_desordre WHERE id=?',
                                  (values['type_desordre_id'],)).fetchone()
            if category and category[0] and category[0] != values['categorie_desordre_id']:
                raise ValueError('Le type de désordre ne correspond pas à sa catégorie.')
        write_record(db, table, uid, revision, values)
        if observation is not None:
            write_record(db, 'observations', observation_id, None, {**observation, 'desordre_id': uid})
        if imported or photo_edits is not None:
            apply_photos(db, 'observations', observation_id, imported, photo_edits)
    return uid, observation_id


def save_photo(db, uid, revision, values):
    """Corriger les métadonnées, sans changer l'observation ni le fichier référencé."""
    if db.readonly:
        raise ValueError('La base est ouverte en lecture seule.')
    if revision is None or 'storage_key' in values:
        raise ValueError('La référence du fichier est conservée ; corrigez uniquement ses métadonnées.')
    values=attributes('photos',values)
    with transaction(db):
        write_record(db,'photos',str(UUID(str(uid))),revision,values)
    return uid


def delete_record(db, table, uid, revision):
    """Une suppression explicite, sans cascade ni opération sur les fichiers."""
    if db.readonly:
        raise ValueError('La base est ouverte en lecture seule.')
    if table not in ('desordres','observations','photos') or revision is None:
        raise ValueError('Fiche de suivi enregistrée requise.')
    uid=str(UUID(str(uid)))
    with transaction(db):
        record=read_record(db,table,uid)
        if record['version']!=revision:
            raise Conflit('Cette fiche a changé. Actualisez la liste avant de la supprimer.')
        if table == 'desordres' and db.execute(
                'SELECT 1 FROM prestations_objets WHERE desordre_id=? LIMIT 1', (uid,)).fetchone():
            raise ValueError('Retirez d’abord les associations à ce désordre dans le module Prestations.')
        child={'desordres':('observations','desordre_id','observation(s)'),
               'observations':('photos','observation_id','référence(s) photographique(s)')}.get(table)
        if child:
            count=db.execute(f'SELECT count(*) FROM {child[0]} WHERE {child[1]}=?',(uid,)).fetchone()[0]
            if count:
                raise ValueError(f'Suppression refusée : cette fiche possède {count} {child[2]}. '
                                 'Examinez puis supprimez explicitement ces fiches si nécessaire. Aucune suppression en cascade n’est effectuée.')
        cursor=db.execute(f'DELETE FROM {table} WHERE id=? AND version=?',(uid,revision))
        if cursor.rowcount!=1:
            raise Conflit('Cette fiche a changé. Actualisez la liste.')
    return uid
