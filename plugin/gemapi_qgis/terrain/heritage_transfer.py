"""Comparaison des captures patrimoniales et écriture par les primitives GEMAPI."""
from datetime import date
from math import isfinite

from ..spatialite_operations import insert, physical_values
from ..suivi import UNDEFINED_DISORDER_TYPE

from .data import canonical_uuid, digest, geometry, parent_key
from .heritage import FAMILIES
from .heritage_store import reference_tables
from ..photo_records import PARENT_FIELDS


VALIDATION_FIELDS = {
    'desordres': {'categorie_desordre_id', 'type_desordre_id', 'cote_id', 'position_id', 'date_debut', 'date_fin'},
    'observations': {'date_observation', 'urgence_id', 'suite_apporter_id', 'commentaire'},
}


def photo_parent(row):
    return next((family, row[field]) for family, field in PARENT_FIELDS.items() if row.get(field) is not None)


def shapes(spec, row, seed, before):
    if not spec.geometry or (spec.table in ('observations','desordres') and row['wkb'] is None):
        return None
    if seed and row['wkb'] == seed['wkb']:
        return before['wkb']
    # Le type d'une couche simple est exact. Un multi existant reste multi.
    keep_multi = spec.table == 'milieux_naturels' or (before and before['wkb'] and geometry(before['wkb'], True).isMultipart())
    shape = geometry(row['wkb'], keep_multi)
    return bytes(shape.asWkb()).hex()


def desired_object(spec, row, seed, before, refs):
    wkb = shapes(spec, row, seed, before)
    # Une autre représentation d'Indéfini ne constitue ni une correction ni une revalidation.
    if (spec.table == 'desordres' and seed and
            {seed['type_desordre_id'], row['type_desordre_id']} == {None, UNDEFINED_DISORDER_TYPE}):
        row = dict(row, type_desordre_id=seed['type_desordre_id'])
    names = (*[field.name for field in spec.fields], *(('famille', 'parent_id') if spec.parents else ()))
    changed = not seed or wkb != before['wkb'] or any(row[name] != seed[name] for name in names)
    if not changed:
        return before, False
    if spec.table == 'ah_sections' and geometry(wkb, True).length() <= 0:
        raise ValueError('La section doit avoir une longueur positive.')
    values = {}
    for field in spec.fields:
        name, value = field.name, row[field.name]
        # Le choix commun « Indéfini » ne doit jamais effacer une vraie clé
        # historique lors de la modification d’un autre champ.
        if field.reference and seed and value == seed[name]:
            value = before['values'][name]
        if name == 'designation' and field.required and not (value or '').strip():
            raise ValueError('Désignation obligatoire.')
        if value is None:
            if field.required:
                raise ValueError(f'{name} obligatoire.')
        elif (field.type == 'TEXT' and (not isinstance(value, str) or '\x00' in value)
              or field.type == 'INTEGER' and type(value) is not int
              or name == 'invasive' and value not in (0, 1)
              or field.type == 'REAL' and (not isinstance(value, (int, float)) or not isfinite(value))):
            raise ValueError(f'{name} invalide.')
        elif field.reference and value not in refs[field.reference]:
            raise ValueError(f'La référence {name} a disparu au bureau.')
        elif name.startswith('date_') and date.fromisoformat(value).isoformat() != value:
            raise ValueError(f'{name} invalide.')
        values[name] = value
    if spec.table == 'observations' and row['famille'] == 'desordres' and wkb:
        raise ValueError('Une observation de désordre ne peut pas avoir de localisation propre.')
    if spec.table == 'observations' and row['famille'] != 'desordres' and values['urgence_id'] != 'RefUrgence:99':
        raise ValueError('Urgence réservée aux observations de désordre.')
    if values.get('date_debut') and values.get('date_fin') and values['date_fin'] < values['date_debut']:
        raise ValueError('La fin doit suivre ou égaler le début.')
    if spec.table == 'desordres':
        check_classification(values, before['values'] if before else None, refs['types_desordre'])
    if spec.parents:
        if row['famille'] not in spec.parents:
            raise ValueError('Famille de parent incompatible.')
        values.update(famille=row['famille'], parent_id=canonical_uuid(row['parent_id']))
    if spec.valid:
        same_parent = not spec.parents or seed and all(row[name] == seed[name] for name in ('famille', 'parent_id'))
        changed_assessment = before and any(values[name] != before['values'][name] for name in VALIDATION_FIELDS.get(spec.table, ()))
        values['valid'] = (before['values']['valid']
                           if before and same_parent and wkb == before['wkb'] and not changed_assessment else 0)
    return {'values': values, 'wkb': wkb}, True


def check_classification(values, seed, types):
    category, kind = (values[field] for field in ('categorie_desordre_id', 'type_desordre_id'))
    if seed and (category, kind) == (seed['categorie_desordre_id'], seed['type_desordre_id']):
        return
    if category and kind != UNDEFINED_DISORDER_TYPE and types.get(kind) not in (None, category):
        raise ValueError('Le type de désordre ne correspond pas à sa catégorie.')


def references(db, specs):
    return {table: (dict(db.execute('SELECT id,categorie_id FROM types_desordre')) if table == 'types_desordre'
                    else {uid for uid, in db.execute(f'SELECT id FROM {table}')})
            for table in sorted(reference_tables(specs))}


def mobile_parents(mobile, frame, specs):
    """Emprises témoins dans la mission, indépendantes de l'état du bureau."""
    terrain = dict(frame['parents'])
    for family, spec in specs.items():
        for uid, row in mobile[family].items():
            seed = frame['terrain'][family].get(uid)
            before = frame['bureau'][family].get(uid)
            wkb = shapes(spec, row, seed, before)
            terrain[parent_key(family, uid)] = digest(bytes.fromhex(wkb)) if wkb else None
        for uid in mobile['suppressions'][family]:
            terrain.pop(parent_key(family, uid), None)
    return terrain


def check_dates(db, plan):
    """Comparer les dates finales, y compris les observations absentes du départ."""
    starts = {s['id']: s['desired']['values']['date_debut'] for s in plan.steps
              if s['table'] == 'desordres' and s['desired']}
    visits = {s['id']: s['desired'] for s in plan.steps if s['table'] == 'observations'}
    for uid, desired in visits.items():
        if not desired or desired['values']['famille'] != 'desordres':
            continue
        values = desired['values']
        key = values['parent_id']
        if key not in starts:
            row = db.execute('SELECT date_debut FROM desordres WHERE id=?', (key,)).fetchone()
            if not row:
                continue  # Le contrôle de filiation signale le parent absent.
            start = row[0]
        else:
            start = starts[key]
        if values['date_observation'] < start:
            plan.conflicts.append(f'Observation {uid} antérieure au début du désordre {key}.')
    for key, start in starts.items():
        for uid, in db.execute('SELECT id FROM observations WHERE desordre_id=? AND date_observation<?',
                               (key, start)):
            if uid not in visits:
                plan.conflicts.append(f'Début du désordre {key} postérieur à l’observation {uid}.')


def check_links(db, plan, parents, exclusions):
    """Appliquer les filiations du plan à la relation canonique lue au bureau."""
    deleted = {(step['table'], step['id']) for step in plan.steps if step['desired'] is None}
    edges = {}
    if deleted:
        edges = {(family, uid): (parent_family, parent_id)
                 for parent_family, parent_id, family, uid in db.execute('SELECT * FROM v_liens_patrimoine')
                 if (parent_family, parent_id) in deleted}
    edited = set()
    for step in plan.steps:
        family, uid, desired = step['table'], step['id'], step['desired']
        key = family, uid
        if key in deleted:
            edges.pop(key, None)
        elif family == 'photos':
            edges[key] = photo_parent(desired)
            edited.add(key)
        else:
            values = desired if family == 'prestations' else desired['values']
            if 'parent_id' in values:
                edges[key] = (values['famille'], values['parent_id'])
                edited.add(key)
    for child, parent in edges.items():
        if parent in deleted:
            reason = ('descendant conservé au bureau, hors mission' if child[1] in exclusions.get(child[0], ())
                      else 'dépendance conservée')
            plan.conflicts.append(f'{parent[0]} {parent[1]} · {reason} ({child[0]} {child[1]}).')
        elif child in edited and parent_key(*parent) not in parents:
            plan.conflicts.append(f'{child[0]} {child[1]} · parent disparu au bureau ({parent_key(*parent)}).')


def write(db, spec, step, srid, set_fields):
    desired = step['desired']
    uid = step['id']
    values = {**desired['values'], **dict.fromkeys(spec.parents.values())}
    if spec.parents:
        values[spec.parents[values.pop('famille')]] = values.pop('parent_id')
    if spec.geometry and (step['action'] == 'create' or desired['wkb'] != db.execute(
            f"SELECT nullif(lower(hex(AsBinary({spec.geometry}))), '') FROM {spec.table} WHERE id=?", (uid,)).fetchone()[0]):
        shape = None
        if desired['wkb']:
            shape, = db.execute('SELECT GeomFromWKB(?,?)', (bytes.fromhex(desired['wkb']), srid)).fetchone()
            if shape is None:
                raise ValueError('Géométrie de collecte illisible.')
        values[spec.geometry] = shape
    if step['action'] == 'create':
        insert(db, spec.table, {'id': uid, **values})
    else:
        set_fields(db, spec.table, uid, physical_values(db, spec.table, values))
