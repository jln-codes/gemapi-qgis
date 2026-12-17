"""Comparer les ensembles typés. La seule géométrie associative publiée vient du modèle."""
from collections import defaultdict

from gemapi_qgis.record import TARGETS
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

    def validate(self, uid, row, initial):
        """Revalider aussi si un retour a été manipulé hors des formulaires."""
        selected = self.received[uid]
        change = self.seed[uid] != selected
        if uid in self.locked:
            if change or not initial or any(row[k] != initial[k] for k in row if k not in EDITABLE | {'instant'}):
                raise ValueError('Prestation partielle · objets liés conservés au bureau. Emprise et associations verrouillées.')
            return False, False
        if row['verrou']:
            raise ValueError('Verrou terrain inattendu.')
        if change and any(selected[k][0] != self.seed[uid][k][0] for k in selected.keys() & self.seed[uid].keys()):
            raise ValueError('Une association conservée doit garder son UUID.')
        sources = contributors(selected)
        recapture = sources != contributors(self.seed[uid])
        if sources:
            modes = {ORIGINS[3] if f == 'desordres' else ORIGINS[2] for f, _ in sources}
            if modes != {row['origine']} or row['wkb'] or row['parent_capture']:
                raise ValueError('Origine ou emprise incompatible avec les associations.')
        elif row['origine'] not in ORIGINS[:2]:
            raise ValueError('Complétez la prestation par un dessin, une reprise ou des associations.')
        if initial and not recapture and not row['wkb'] and row['projections'] != initial['projections']:
            raise ValueError('Représentations historiques altérées ou absentes.')
        if (recapture or row['wkb'] or not initial) and row['projections']:
            raise ValueError('Projections historiques inattendues.')
        if row['origine'] == ORIGINS[0] and (not row['wkb'] or row['parent_capture']):
            raise ValueError('Dessin de prestation absent ou incohérent.')
        if row['origine'] == ORIGINS[1] and not row['parent_capture']:
            if not initial or any(row[k] != initial[k] for k in ('origine','famille','parent_id','wkb')):
                raise ValueError('Reprenez explicitement la géométrie du nouveau patrimoine.')
        if initial and row['origine'] != initial['origine'] and not (recapture or row['wkb']):
            raise ValueError('Nouvelle emprise obligatoire.')
        if initial and any(row[k] != initial[k] for k in ('famille', 'parent_id')):
            if any(k[0] != 'desordres' and k in selected for k in self.seed[uid]):
                raise ValueError('Retirez les composants avant de changer de patrimoine principal.')
        return change, recapture

    def analyse(self, current, parents, trace, replay):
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
            sources = contributors(desired)
            recapture = sources != contributors(initial)
            for family, obj in sorted(desired):
                old = self.frame['bureau'][family].get(obj)
                actual = current[family].get(obj)
                step = steps.get((family, obj))
                # Ne relire comme source que les objets servant à une nouvelle capture.
                # Un transfert ultérieur n’invalide pas un lien historique conservé.
                if old and actual and recapture and (family, obj) in sources:
                    if old['wkb'] != actual['wkb'] or any(
                            old['values'].get(k) != actual['values'].get(k) for k in ('famille', 'parent_id')):
                        plan.conflicts.append(f'{family} {obj} · géométrie ou filiation de source modifiée au bureau.')
                target = step['desired'] if step else actual
                if not target or family + '/' + obj not in parents:
                    plan.conflicts.append(f'{family} {obj} · source disparue au bureau.')
                    continue
                link, flag = desired[family, obj]
                item = self.mobile[FAMILY][link]
                if (family, obj) in initial:
                    if initial[family, obj][1] != flag:
                        plan.steps.append(dict(table=FAMILY, id=link, action='update', desired=item,
                                               provenance=trace(self.frame, item)))
                    continue
                values = target['values']
                if family != 'desordres' and (parent[0] not in PRINCIPALS or
                        (values['famille'], values['parent_id']) != parent):
                    plan.conflicts.append(f'{family} {obj} · parent direct incompatible avec la prestation.')
                if link in self.current:
                    plan.conflicts.append(f'Association {link} · collision d’UUID au bureau.')
                plan.steps.append(dict(table=FAMILY, id=link, action='create', desired=item,
                                       provenance=trace(self.frame, item)))
            if recapture and sources:
                action['sources'] = sorted((f, k, v) for (f, k), v in sources.items())

        dropped = {s['id'] for s in plan.steps if s['table'] == FAMILY and s['action'] == 'delete'}
        for key, link in self.current.items():
            if key not in dropped and any(steps.get(pair, {}).get('action') == 'delete' for pair in (
                    ('prestations', link['prestation_id']), (link['famille'], link['objet_id']))):
                plan.conflicts.append(f'Association {key} · retirez les liens restants, y compris ceux conservés au bureau.')


def remove(db, steps):
    for step in steps:
        if step['table'] == FAMILY and step['action'] == 'delete':
            table = 'desordres_prestations' if step['cible'][0] == 'desordres' else 'prestations_objets'
            db.execute(f'DELETE FROM {table} WHERE id=?', (step['id'],))


def create(db, steps):
    for step in steps:
        if step['table'] != FAMILY or step['action'] == 'delete':
            continue
        row = step['desired']
        family = row['famille']
        table, field = (('desordres_prestations', 'desordre_id') if family == 'desordres'
                        else ('prestations_objets', TARGETS[family].fk))
        if step['action'] == 'update':
            db.execute(f'UPDATE {table} SET contribue_emprise=? WHERE id=?',
                       (row['contribue_emprise'], step['id']))
        else:
            db.execute(f'INSERT INTO {table}(id,{field},prestation_id,cree_par,cree_le,contribue_emprise) '
                       'SELECT ?,?,?,auteur,instant,? FROM _ecriture WHERE id=1',
                       (step['id'], row['objet_id'], row['prestation_id'], row['contribue_emprise']))
    for step in steps:
        if step.get('sources'):
            db.execute("""UPDATE prestations SET (geom,origine_mesures)=(
                          SELECT geom,origine_mesures FROM v_emprises_associations WHERE prestation_id=?),
                          capture_le=(SELECT instant FROM _ecriture WHERE id=1) WHERE id=?""",
                       (step['id'], step['id']))
