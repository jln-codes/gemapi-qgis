"""Planifier puis appliquer les opérations descendantes du bureau."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date

from .linked_objects import CLASSIFICATION
from .patrimoine import descendants, libelle_metier, parent
from .record import TARGETS
from .spatialite import require_actor, transaction
from .spatialite_operations import Conflit

FAMILIES = frozenset((*CLASSIFICATION, 'systemes', 'digues', 'ah', 'ah_ouvrage', 'ah_sections',
                      # BEGIN GEMAPI
                      'milieux_naturels',
                      # END GEMAPI
                      'ah_stockage', 'cours_eau', 'troncons_virtuels',
                      'prestations', 'desordres', 'observations', 'photos'))
OPERATIONS = {
    'delete': 'Supprimer',
    'archive': 'Archiver en cascade',
    'unarchive': 'Désarchiver en cascade',
    'validate': 'Valider en cascade',
    'review': 'Remettre à vérifier en cascade',
}
ASSOCIATION_FIELDS = {family: TARGETS[family].fk for family in CLASSIFICATION}
ASSOCIATION_FIELDS['desordres'] = 'desordre_id'
ASSOCIATION_FIELDS['prestations'] = 'prestation_id'


@dataclass(frozen=True)
class Record:
    identity: tuple
    name: str
    revision: tuple
    values: tuple


@dataclass(frozen=True)
class Plan:
    operation: str
    roots: tuple
    end_date: str | None
    actor: str
    lineage: tuple
    records: tuple
    changes: tuple
    affected: tuple
    links: tuple
    references: tuple
    remaining: tuple
    blockers: tuple

    @property
    def changed_families(self):
        return {key[0] for key, _, _ in self.changes} | {key[0] for key, _ in self.affected}


def select_by_ids(db, table, column, ids, fields):
    ids = sorted(ids)
    for start in range(0, len(ids), 500):
        chunk = ids[start:start + 500]
        placeholders = ','.join('?' for _ in chunk)
        yield from db.execute(f'SELECT {fields} FROM {table} WHERE {column} IN ({placeholders})', chunk)


def records_for(db, keys):
    groups = defaultdict(list)
    for family, uid in keys:
        groups[family].append(uid)
    result = {}
    for family, ids in groups.items():
        fields = {r[1] for r in db.execute(f'PRAGMA table_info({family})')}
        revision = ['rowid', 'cree_le', 'date_modification']
        revision += ['version'] if 'version' in fields else []
        relevant = [f for f in ('date_debut', 'date_fin', 'date_observation', 'date_photo',
                               'valid', 'debut_m', 'digue_id') if f in fields]
        selected = ','.join(('id', 'designation', *revision, *relevant))
        for uid, name, *values in select_by_ids(db, family, 'id', ids, selected):
            key = family, uid
            details = tuple(zip(relevant, values[len(revision):]))
            result[key] = Record(key, libelle_metier(name), tuple(values[:len(revision)]), details)
    if result.keys() != set(keys):
        raise Conflit('Une fiche a disparu. Actualisez le projet avant de reprendre l’opération.')
    return result


def branch(db, roots):
    depth = dict.fromkeys(roots, 0)
    lineage = {key: parent(db, key) for key in roots}
    for key in roots:
        for member in descendants(db, key):
            depth[member.objet] = max(depth.get(member.objet, 0), member.profondeur)
            lineage[member.objet] = member.parent
    return depth, tuple(sorted(lineage.items()))


def deletion_dependencies(db, branch_records, depth):
    groups = defaultdict(list)
    for family, uid in depth:
        groups[family].append(uid)
    links = set()
    for family, field in ASSOCIATION_FIELDS.items():
        links.update(select_by_ids(db, 'prestations_objets', field, groups[family], 'id'))
    # Lire la cible canonique de chaque lien, y compris si sa prestation disparaît.
    links = tuple(sorted(select_by_ids(db, '_objets_association_prestation', 'id',
                                        [uid for uid, in links],
                                        'id, prestation_id, famille, objet_id, contribue_emprise')))
    affected = set()
    references = []
    remaining = []
    blockers = []
    removed = {row[0] for row in links}
    check = set()
    for key, prestation, family, uid, contributes in links:
        if ('prestations', prestation) not in depth:
            affected.add((('prestations', prestation), 'Association retirée'))
            if contributes:
                check.add(prestation)
        if (family, uid) not in depth:
            affected.add(((family, uid), 'Association retirée'))
    for family in ('ah', 'digues'):
        for uid, water in select_by_ids(db, family, 'cours_eau_id', groups['cours_eau'], 'id,cours_eau_id'):
            if (family, uid) not in depth:
                references.append(((family, uid), water))
                affected.add(((family, uid), 'Référence au cours d’eau retirée'))
    dikes = {dict(row.values)['digue_id'] for key, row in branch_records.items()
             if key[0] == 'troncons_virtuels' and ('digues', dict(row.values)['digue_id']) not in depth}
    for digue in dikes:
        affected.add((('digues', digue), 'Subdivision modifiée'))
    for uid, in select_by_ids(db, 'troncons_virtuels', 'digue_id', dikes, 'id'):
        if ('troncons_virtuels', uid) not in depth:
            affected.add((('troncons_virtuels', uid), 'Bornes de la subdivision à recalculer'))

    for prestation, mode in select_by_ids(db, 'prestations', 'id', check, 'id,mode'):
        if mode != 'ASSOCIATIONS':
            continue
        # Conserver aussi l’empreinte des dessins effectifs pour détecter les
        # changements hérités d’un contributeur extérieur depuis l’aperçu.
        contributors = tuple(db.execute(
            'SELECT id, famille, objet_id, geom FROM _objets_association_prestation '
            'WHERE prestation_id=? AND contribue_emprise=1 ORDER BY id', (prestation,)))
        kept = tuple(row for row in contributors if row[0] not in removed)
        remaining.append((prestation, kept))
        if not any(row[3] is not None for row in kept):
            blockers.append((('prestations', prestation),
                             'Dernier contributeur géométrique retiré. Modifiez d’abord cette prestation.'))
    return tuple(sorted(affected)), links, tuple(sorted(references)), tuple(sorted(remaining)), blockers


def prepare(db, operation, roots, end_date=None):
    if operation not in OPERATIONS:
        raise ValueError('Opération descendante inconnue.')
    roots = tuple(sorted(set(roots)))
    if not roots or any(family not in FAMILIES for family, _ in roots):
        raise ValueError('Sélectionnez des fiches métier enregistrées.')
    if operation == 'archive':
        try:
            if not end_date or date.fromisoformat(end_date).isoformat() != end_date:
                raise ValueError
        except ValueError:
            raise ValueError('Renseignez une date de fin valide au format AAAA-MM-JJ.') from None
    if db.readonly:
        raise ValueError('La base est ouverte en lecture seule.')
    actor = require_actor(db, db.actor)
    depth, lineage = branch(db, roots)
    records = records_for(db, depth)
    affected = links = references = remaining = ()
    blockers = []
    changes = []
    if operation == 'delete':
        affected, links, references, remaining, blockers = deletion_dependencies(db, records, depth)
        records.update(records_for(db, {key for key, _ in affected} - records.keys()))
        # De l’extrémité vers la racine. Dans une subdivision, commencer
        # en aval pour laisser les déclencheurs répartir les bornes restantes.
        ordered = sorted(depth, key=lambda key: (-depth[key], key[0],
                         -dict(records[key].values).get('debut_m', 0), key[1]))
        changes = [(key, None, None) for key in ordered]
    else:
        for key, record in sorted(records.items()):
            fields = dict(record.values)
            if operation in ('validate', 'review') and 'valid' in fields:
                target = int(operation == 'validate')
                if fields['valid'] != target:
                    changes.append((key, 'valid', target))
            if operation in ('archive', 'unarchive') and key[0] != 'prestations' and 'date_fin' in fields:
                if operation == 'archive' and fields['date_fin'] is None:
                    if end_date < fields['date_debut']:
                        blockers.append((key, 'La date de fin précède le début du suivi.'))
                    changes.append((key, 'date_fin', end_date))
                elif operation == 'unarchive' and fields['date_fin'] is not None:
                    changes.append((key, 'date_fin', None))
    return Plan(operation, roots, end_date, actor, lineage, tuple(records[key] for key in sorted(records)),
                tuple(changes), affected, links, references, remaining, tuple(sorted(blockers)))


def execute(db, plan):
    if db.readonly:
        raise ValueError('La base est ouverte en lecture seule.')
    if plan.blockers or not plan.changes:
        raise ValueError('Aucune opération exécutable. Vérifiez le bilan.')
    with transaction(db):
        if prepare(db, plan.operation, plan.roots, plan.end_date) != plan:
            raise Conflit('Le périmètre, les fiches ou les dépendances ont changé. Relancez l’aperçu.')
        db.executemany('DELETE FROM prestations_objets WHERE id=?', [(row[0],) for row in plan.links])
        for (family, uid), _ in plan.references:
            db.execute(f'UPDATE {family} SET cours_eau_id=NULL WHERE id=?', (uid,))
        for (family, uid), field, value in plan.changes:
            if field is None:
                db.execute(f'DELETE FROM {family} WHERE id=?', (uid,))
            else:
                db.execute(f'UPDATE {family} SET {field}=? WHERE id=?', (value, uid))
    return plan.changed_families
