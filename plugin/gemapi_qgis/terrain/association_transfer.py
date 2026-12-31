"""Comparer les ensembles typés. La seule géométrie associative publiée vient du modèle."""
from collections import defaultdict

from .. import patrimoine
from ..record import TARGETS
from .association_store import FAMILY, EDITABLE, PRINCIPALS, office_rows
from .data import ORIGINS, digest, payload


def grouped(rows):
    by_owner = defaultdict(dict)
    for uid, row in rows.items():
        by_owner[row['prestation_id']][(row['famille'], row['objet_id'])] = (uid, row['contribue_emprise'])
    return by_owner


def contributors(links):
    return {key: uid for key, (uid, enabled) in links.items() if enabled}


def fingerprint(row, links):
    return digest(payload([row, sorted((f, key, uid, flag) for (f, key), (uid, flag) in links.items())]))


def check_state(plan, frame, mobile, exclusions, time_value):
    old = frame['terrain'][FAMILY]
    received = mobile[FAMILY]
    markers = mobile['suppressions'][FAMILY]
    if exclusions.get(FAMILY, set()) & (received.keys() | markers.keys()):
        plan.conflicts.append('Association exclue au départ de la mission.')
    for uid in old.keys() - received.keys() - markers.keys():
        plan.errors.append(f'Association {uid} · lien de départ absent sans retrait explicite.')
    for uid, row in received.items():
        if uid in old and any(row[k] != old[uid][k] for k in ('famille','objet_id','prestation_id','auteur_id')):
            plan.errors.append(f'Association {uid} · lien existant modifié. Retirez-le puis recréez-le.')
    for changes in (markers, received):
        for uid, row in changes.items():
            try:
                time_value(row['instant'])
            except (TypeError, ValueError) as err:
                plan.errors.append(f'Association {uid} · {err}')


class Changes:
    def __init__(self, db, plan, frame, mobile, exclusions, time_value):
        check_state(plan, frame, mobile, exclusions, time_value)
        self.seed = grouped(frame['terrain'][FAMILY])
        self.start = grouped(frame['bureau'][FAMILY])
        self.received = grouped(mobile[FAMILY])
        self.current = office_rows(db)
        self.actual = grouped(self.current)
        self.locked = set(frame.get('selection', {}).get('liens_retenus', []))
        self.frame = frame
        self.mobile = mobile
        self.plan = plan
        self.db = db

    def disorder_in_branch(self, uid, principal, steps):
        """Vérifier la filiation après application des mutations prévues."""
        key = ('desordres', uid)
        visited = set()
        while key and key not in visited:
            if key == principal:
                return True
            visited.add(key)
            step = steps.get(key)
            if step:
                values = step['desired']['values'] if step['desired'] else {}
                key = (values['famille'], values['parent_id']) if values.get('parent_id') else None
            else:
                key = patrimoine.parent(self.db, key)
        return False

    def validate(self, uid, row, initial):
        """Revalider aussi si un retour a été manipulé hors des formulaires."""
        selected = self.received[uid]
        change = self.seed[uid] != selected
        if uid in self.locked:
            if change or not initial or any(row[k] != initial[k] for k in row if k not in EDITABLE | {'instant'}):
                raise ValueError('Prestation partielle · objets liés conservés au bureau. Emprise et associations verrouillées.')
            return False
        if row['verrou']:
            raise ValueError('Verrou terrain inattendu.')
        if change and any(selected[k][0] != self.seed[uid][k][0] for k in selected.keys() & self.seed[uid].keys()):
            raise ValueError('Une association conservée doit garder son UUID.')
        sources = contributors(selected)
        if row['origine'] not in ORIGINS:
            raise ValueError('Choisissez un mode géométrique.')
        if row['origine'] == ORIGINS[2] and not sources:
            raise ValueError('Sélectionnez un contributeur ou changez de mode.')
        if row['origine'] == ORIGINS[1] and sources:
            raise ValueError('Le mode patrimoine exclut les contributeurs.')
        if row['projections']:
            raise ValueError('Emprise de départ réservée aux prestations partielles.')
        if row['origine'] == ORIGINS[0] and not row['wkb']:
            raise ValueError('Dessin de prestation absent.')
        if (row['origine'] == ORIGINS[0]) != (row['capture_terrain'] is not None):
            raise ValueError('Acquisition incompatible avec la localisation choisie.')
        if initial and any(row[k] != initial[k] for k in ('famille', 'parent_id')):
            if any(k[0] != 'desordres' and k in selected for k in self.seed[uid]):
                raise ValueError('Retirez les composants avant de changer de patrimoine principal.')
        return change

    def analyse(self, current, parents, office_parents, trace, replay):
        plan = self.plan
        removed = self.mobile['suppressions'][FAMILY]
        active = self.mobile['prestations']
        deleted = self.mobile['suppressions']['prestations']
        steps = {(s['table'], s['id']): s for s in plan.steps}
        for uid in sorted(self.locked & deleted.keys()):
            plan.conflicts.append(f'Prestation {uid} · suppression interdite, associations conservées au bureau.')
        for key in sorted(removed.keys() - self.frame['terrain'][FAMILY].keys()):
            if key in self.current:
                plan.conflicts.append(f'Lien {key} déjà présent au bureau. Préparez une nouvelle mission.')
        touched = {key for family, key in steps if family == 'prestations'}
        for uid in sorted(self.seed.keys() | self.received.keys() | deleted.keys() | touched):
            initial, desired = self.seed[uid], self.received[uid]
            action = steps.get(('prestations', uid))
            old_mode = self.frame['bureau']['prestations'].get(uid, {}).get('mode')
            new_mode = (action.get('desired') or {}).get('mode') if action else old_mode
            # A change in the effective geometric source is checked independently
            # from an ordinary descriptive or photographic edit.
            if new_mode == 'ASSOCIATIONS' and (old_mode != new_mode or contributors(initial) != contributors(desired)) and uid not in replay:
                for family, obj in contributors(desired):
                    old = self.frame['bureau'][family].get(obj)
                    actual = current[family].get(obj)
                    key = family + '/' + obj
                    if old and (not actual or self.frame['parents'].get(key) != office_parents.get(key)
                                or any(old['values'].get(k) != actual['values'].get(k)
                                       for k in ('famille','parent_id'))):
                        plan.conflicts.append(f'{family} {obj} · géométrie ou filiation de source modifiée au bureau.')
            if initial == desired:
                if action and self.actual[uid] != self.start[uid]:
                    plan.conflicts.append(f'Prestation {uid} · les associations ont changé au bureau.')
                continue
            if uid in replay:
                continue
            if uid in self.locked or self.actual[uid] != self.start[uid]:
                plan.conflicts.append(f'Prestation {uid} · associations hors périmètre ou modifiées au bureau.')
                continue
            if uid not in active and uid not in deleted:
                plan.errors.append(f'Prestation {uid} absente du retour.')
                continue
            if not action:
                plan.conflicts.append(f'Prestation {uid} · modification concurrente ou retrait incomplet.')
                continue
            for key in sorted(initial.keys() - desired.keys()):
                link, _ = initial[key]
                if link in removed:
                    plan.steps.append(dict(table=FAMILY, id=link, action='delete', desired=None,
                                           cible=key, provenance=trace(self.frame, removed[link])))
            row = active.get(uid)
            parent = (row['famille'], row['parent_id']) if row else None
            for family, obj in sorted(desired):
                actual = current[family].get(obj)
                step = steps.get((family, obj))
                target = step['desired'] if step else actual
                if not target or family + '/' + obj not in parents:
                    plan.conflicts.append(f'{family} {obj} · source disparue au bureau.')
                    continue
                link, flag = desired[family, obj]
                item = self.mobile[FAMILY][link]
                known = (family, obj) in initial
                if not known or (flag and not initial[family, obj][1]):
                    if family == 'desordres':
                        if not self.disorder_in_branch(obj, parent, steps):
                            plan.conflicts.append(f'Désordre {obj} · hors de la filiation du principal de la prestation.')
                    else:
                        values = target['values']
                        if not parent or parent[0] not in PRINCIPALS or (values['famille'], values['parent_id']) != parent:
                            plan.conflicts.append(f'{family} {obj} · parent direct incompatible avec la prestation.')
                if known:
                    if initial[family, obj][1] != flag:
                        plan.steps.append(dict(table=FAMILY, id=link, action='update', desired=item,
                                               provenance=trace(self.frame, item)))
                    continue
                if link in self.current:
                    plan.conflicts.append(f'Association {link} · collision d’UUID au bureau.')
                plan.steps.append(dict(table=FAMILY, id=link, action='create', desired=item,
                                       provenance=trace(self.frame, item)))

        dropped = {s['id'] for s in plan.steps if s['table'] == FAMILY and s['action'] == 'delete'}
        for key, link in self.current.items():
            if key not in dropped and any(steps.get(pair, {}).get('action') == 'delete' for pair in (
                    ('prestations', link['prestation_id']), (link['famille'], link['objet_id']))):
                plan.conflicts.append(f'Association {key} · retirez les liens restants, y compris ceux conservés au bureau.')


def remove(db, steps):
    for step in steps:
        if step['table'] == FAMILY and step['action'] == 'delete':
            db.execute('DELETE FROM prestations_objets WHERE id=?', (step['id'],))


def create(db, steps):
    for step in steps:
        if step['table'] != FAMILY or step['action'] == 'delete':
            continue
        row = step['desired']
        family = row['famille']
        field = 'desordre_id' if family == 'desordres' else TARGETS[family].fk
        if step['action'] == 'update':
            db.execute('UPDATE prestations_objets SET contribue_emprise=? WHERE id=?',
                       (row['contribue_emprise'], step['id']))
        else:
            db.execute(f'INSERT INTO prestations_objets(id,{field},prestation_id,cree_par,cree_le,contribue_emprise) '
                       'SELECT ?,?,?,auteur,instant,? FROM _ecriture WHERE id=1',
                       (step['id'], row['objet_id'], row['prestation_id'], row['contribue_emprise']))
