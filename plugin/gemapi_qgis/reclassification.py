"""Correction individuelle de la famille, sans modification de la géométrie."""
from dataclasses import dataclass
import json

from .date_display import display_date
from .linked_objects import CLASSIFICATION, REFERENCE_FIELDS, SUPPORTS, characteristic_fields, revision_field
from .record import TARGETS
from .spatialite import transaction
from .spatialite_operations import Conflit, GEOMETRY_COLUMNS, insert

DISORDER = 'desordres'
KEYS = {family: TARGETS[family].fk for family in SUPPORTS}
KEYS[DISORDER] = 'desordre_id'


def fields(family):
    if family == DISORDER:
        return {'type_desordre_id': ('Type', 'types_desordre'),
                'categorie_desordre_id': ('Catégorie', 'categories_desordre'),
                'date_debut': ('Début du désordre', None), 'date_fin': ('Fin du désordre', None),
                'position_id': REFERENCE_FIELDS['position_id'], 'cote_id': REFERENCE_FIELDS['cote_id']}
    field, reference = CLASSIFICATION[family]
    result = {field: ('Nature' if field == 'nature_id' else 'Type', reference)}
    for key in characteristic_fields(family):
        result[key] = REFERENCE_FIELDS.get(key, ('Invasive', None))
    return result


def rows(db, table, condition, *args):
    cursor = db.execute(f'SELECT * FROM {table} WHERE {condition} ORDER BY id', args)
    keys = [field[0] for field in cursor.description]
    return [dict(zip(keys, row)) for row in cursor]


def related(db, family, uid):
    fk = KEYS[family]
    children = [] if family == DISORDER else rows(db, DISORDER, f'{fk}=?', uid)
    observations = rows(db, 'observations', f'{fk}=? OR desordre_id IN (SELECT value FROM json_each(?))',
                        uid, json.dumps([r['id'] for r in children]))
    linked = f'id IN (SELECT prestation_id FROM prestations_objets WHERE {fk}=?)'
    services = (rows(db, 'prestations', linked, uid) if family == DISORDER
                else rows(db, 'prestations', f'{fk}=? OR {linked}', uid, uid))
    ids = json.dumps([r['id'] for r in services])
    links = rows(db, 'prestations_objets', 'prestation_id IN (SELECT value FROM json_each(?))', ids)
    photos = rows(db, 'photos', 'prestation_id IN (SELECT value FROM json_each(?)) OR '
                  'observation_id IN (SELECT value FROM json_each(?))', ids,
                  json.dumps([r['id'] for r in observations]))
    return dict(desordres=children, observations=observations, prestations=services,
                prestations_objets=links, photos=photos)


@dataclass(frozen=True)
class Plan:
    source: str
    uid: str
    target: str
    parent: tuple
    original: dict
    support: dict
    dependencies: dict
    note: str
    missing: dict
    blockers: tuple

    def summary(self):
        names = ('desordres', 'observations', 'photos', 'prestations')
        labels = ('désordre rattaché', 'observation', 'photo', 'prestation')
        parts = []
        for key, label in zip(names, labels):
            count = len(self.dependencies[key])
            if count > 1:
                label = 'désordres rattachés' if key == 'desordres' else label + 's'
            parts.append(f'{count} {label}')
        return ' · '.join(parts)


def preview(db, source, uid, target, parent):
    if source not in KEYS or target not in SUPPORTS or source == target:
        raise ValueError('Changement de famille interdit.')
    if not parent or parent[0] not in SUPPORTS[target]:
        raise ValueError('Choisissez un parent autorisé.')
    objects = rows(db, source, 'id=?', uid)
    supports = rows(db, parent[0], 'id=?', parent[1])
    if not objects or not supports:
        raise Conflit('Objet ou parent introuvable.')
    original = objects[0]
    blockers = []
    if db.execute('SELECT count(*) FROM _identites_classement WHERE id=?', (uid,)).fetchone()[0] != 1:
        blockers.append('Collision d’UUID entre familles.')
    if not any(original.get(k) for k in GEOMETRY_COLUMNS[target]):
        blockers.append('Géométrie incompatible avec cette famille.')
    deps = related(db, source, uid)
    if source == DISORDER and any(o['urgence_id'] != 'RefUrgence:99' for o in deps['observations']):
        blockers.append('Reclassement impossible\nUne ou plusieurs observations comportent un niveau '
                        'd’urgence, réservé aux désordres. Si ces urgences sont erronées, ramenez-les '
                        'à « Indéfini » avant de retenter le reclassement.')
    for service in deps['prestations']:
        if (service.get(KEYS[source]) == uid and service['origine_mesures'] == 'Patrimoine de rattachement'
                and not db.execute('SELECT AsBinary(?) IS AsBinary(?)',
                                   (service['geom'], original['geometry'])).fetchone()[0]):
            blockers.append('Capture parentale différente de la géométrie actuelle.')
            break
    old, new = fields(source), fields(target)
    notes = []
    for key, (title, ref) in old.items():
        value = original[key]
        if (key in new and old[key] == new[key]) or value is None:
            continue
        if ref:
            label = db.execute(f'SELECT libelle FROM {ref} WHERE id=?', (value,)).fetchone()
            value = (label and label[0]) or value
        elif key in ('date_debut', 'date_fin'):
            value = display_date(value)
        elif key == 'invasive':
            value = 'Oui' if value else 'Non'
        notes.append(f'{title} — {value}')
    label = 'Désordre' if source == DISORDER else TARGETS[source].label
    note = label + ' — ' + '  ·  '.join(notes) if notes else ''
    missing = {key: spec for key, spec in new.items() if old.get(key) != spec}
    return Plan(source, uid, target, parent, original, supports[0], deps, note, missing, tuple(blockers))


def verify_dependencies(db, plan):
    current = related(db, plan.target, plan.uid)
    old, new = KEYS[plan.source], KEYS[plan.target]
    for table, records in plan.dependencies.items():
        previous = {r['id']: r for r in records}
        if set(previous) != {r['id'] for r in current[table]}:
            raise Conflit('Dépendances modifiées.')
        for record in current[table]:
            expected = previous[record['id']].copy()
            if expected.get(old) == plan.uid:
                expected.update({old: None, new: plan.uid})
                if table != 'prestations_objets':
                    for key in ('version', 'modifie_par', 'date_modification'):
                        if key in expected:
                            expected[key] = record[key]
            if record != expected:
                raise Conflit(f'Conservation impossible dans {table}.')


def reclassify(db, plan, designation, values, *, append_note=False, tracking_start=None):
    if plan.blockers:
        raise ValueError('\n'.join(plan.blockers))
    if set(values) != set(plan.missing) or not designation.strip():
        raise ValueError('Complétez la désignation et les caractéristiques de la cible.')
    if plan.note and not append_note:
        raise ValueError('Confirmez la conservation des données spécifiques dans le commentaire.')
    source, target, uid = plan.source, plan.target, plan.uid
    row = plan.original
    mandate = json.dumps(dict(source=source, cible=target, id=uid, date=row['cree_le'],
                              auteur=row['cree_par'], forme=row['geometry'].hex().upper()))
    with transaction(db, reclassification=mandate):
        if preview(db, source, uid, target, plan.parent) != plan:
            raise Conflit('Le dossier a changé depuis le bilan. Recommencez.')
        data = dict(id=uid, designation=designation.strip(), valid=0, cree_le=row['cree_le'],
                    commentaire=row['commentaire'], multi_explicite=row['multi_explicite'])
        data[TARGETS[plan.parent[0]].fk] = plan.parent[1]
        if plan.note:
            data['commentaire'] = '\n'.join(x for x in (row['commentaire'], plan.note) if x)
        if source == DISORDER:
            if not tracking_start:
                raise ValueError('Renseignez le début du suivi patrimonial.')
            data['date_debut'] = tracking_start
        else:
            data.update(date_debut=row['date_debut'], date_fin=row['date_fin'])
        if revision_field(target) == 'version':
            data['version'] = row.get('version', 0) + 1
        for key in (*GEOMETRY_COLUMNS[target], *fields(target)):
            data[key] = values.get(key, row.get(key))
        insert(db, target, data)
        old, new = KEYS[source], KEYS[target]
        tables = ['observations', 'prestations_objets']
        if source != DISORDER:
            tables.extend(('desordres', 'prestations'))
        for table in tables:
            db.execute(f'UPDATE {table} SET {old}=NULL,{new}=? WHERE {old}=?', (uid, uid))
        db.execute(f'DELETE FROM {source} WHERE id=?', (uid,))
        verify_dependencies(db, plan)
        result, = rows(db, target, 'id=?', uid)
        if (result['modifie_par'] != db.actor or result['geometry'] != row['geometry']
                or any(result[k] != v for k, v in data.items())
                or [x[:3] for x in db.execute("PRAGMA foreign_key_check")] != [('_ecriture', 1, '_ecriture')]):
            raise Conflit('Contrôle final du reclassement en échec.')
