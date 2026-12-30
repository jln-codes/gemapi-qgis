"""Comparer le retour au départ authentifié et appliquer un lot SQLite atomique."""
from qgis.core import QgsGeometry, QgsWkbTypes
from contextlib import ExitStack, closing
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
from uuid import uuid4

from ..record import FIELDS, LOCATION_DEFAULTS, TARGETS, validate
from ..photo_records import METADATA
from ..photo_paths import PHOTO_UUID, managed_photo, photo_directory
from ..patrimoine import libelle_metier
from ..spatialite import begin_context, connect, installed_srid, require_actor, transaction
from ..spatialite_operations import insert
from ..surveillance_media import fingerprint, image_source, photo_batch

from .data import (ORIGINS, REFERENCES, STORE, canonical_uuid, dike_bounds, exchange_db, geometry,
                   digest, mobile_state, office_state, parent_key, parent_state, payload)
from .heritage import FAMILIES, LABELS, contracts
from . import association_transfer, disorder_names, heritage_transfer
from .association_store import FAMILY as ASSOCIATIONS, SOURCES
from .package import read_reference, write_exclusive

PHOTO_DATA = ('prestation_id', 'observation_id', *METADATA)
PHOTO_CONTENT = tuple(key for key in PHOTO_DATA if key != 'valid')


@dataclass
class Plan:
    collection: str
    steps: list = field(default_factory=list)
    unchanged: int = 0
    replayed: int = 0
    conflicts: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    recoveries: list = field(default_factory=list)
    sections: dict = field(default_factory=dict)

    def summary(self):
        lines = []
        present = {step['table'] for step in self.steps}
        families = [(family, LABELS[family]) for family in FAMILIES if family in present]
        for table, label in (*families, ('prestations', 'Prestations'), ('photos', 'Photographies'),
                             (ASSOCIATIONS, 'Associations de prestations')):
            counts = {name: 0 for name in ('create', 'update', 'delete')}
            for step in self.steps:
                if step['table'] == table:
                    counts[step['action']] += 1
            lines.append(f"{label} · {counts['create']} création(s), {counts['update']} modification(s), "
                         f"{counts['delete']} suppression(s)")
        lines.append(f'{self.unchanged} fiche(s) sans changement terrain · {self.replayed} état(s) déjà présent(s)')
        lines.append(f'{sum("source" in step for step in self.steps)} fichier(s) à intégrer')
        lines.append(f'{len(self.conflicts)} conflit(s) · {len(self.errors)} anomalie(s)')
        if self.recoveries:
            lines.append('Reprise à confirmer · nouvelles observations sur des objets reclassés au bureau')
            lines.extend(self.recoveries)
        for name, length, bounds in self.sections.values():
            markers = ' · '.join(f'{start:g} m' for _, start, _, _ in bounds)
            lines.append(f'{name} · nouveau tracé de {length:g} m. Vérifiez les bornes conservées sur le tracé orienté · {markers}.')
        return '\n'.join(libelle_metier(line) for line in (*lines, *self.conflicts, *self.errors))


def time_value(value):
    if not value:
        raise ValueError('Horodatage terrain obligatoire.')
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() is None:
        raise ValueError('Horodatage terrain sans fuseau.')
    return instant


def same_instant(previous, proposed):
    return time_value(previous) == time_value(proposed)


def trace(frame, row):
    return {'auteur_terrain': row['auteur_id'],
            'instant_terrain': row.get('instant') or frame['depart']}


def canonical_geometry(db, wkb, srid):
    value, = db.execute('SELECT lower(hex(AsBinary(GeomFromWKB(?,?))))', (bytes.fromhex(wkb), srid)).fetchone()
    if not value:
        raise ValueError('Emprise terrain illisible dans le SCR de stockage.')
    return value


def desired_prestation(db, frame, parents, terrain_parents, row, initial, before, link_change):
    changed = link_change or not initial or any(row[key] != initial[key] for key in
                                 (*FIELDS, 'categorie_prestation_id', 'famille', 'parent_id', 'wkb',
                                  'origine'))
    if not changed:
        return before, False
    family, uid = row['famille'], canonical_uuid(row['parent_id'])
    if family not in TARGETS:
        raise ValueError('Famille de patrimoine inconnue.')
    key = parent_key(family, uid)
    if key not in parents:
        raise ValueError(f'Parent disparu au bureau ({key}).')
    if key not in terrain_parents:
        raise ValueError(f'Parent absent du patrimoine de la collecte ({key}).')
    current_quantity = before['values']['quantite'] if before else None
    values = {key: row.get(key) for key in FIELDS}
    if family != 'cours_eau':
        values['rive_id'] = LOCATION_DEFAULTS['rive_id']
    normalized, _ = validate(values, [(family, uid)], existing_quantity=current_quantity)
    values = {key: (normalized[key] or None)
              if not initial or row[key] != initial[key] or key == 'rive_id'
              else before['values'][key] for key in FIELDS}
    for ref, field in REFERENCES.items():
        # Le contrôle de catégorie ci-dessous vérifie aussi l’existence du type.
        if ref != 'types_prestations' and not db.execute(
                f'SELECT 1 FROM {ref} WHERE id=?', (values[field],)).fetchone():
            raise ValueError(f'Référence {field} disparue au bureau ({values[field]}).')
    if not db.execute('SELECT 1 FROM types_prestations WHERE id=? AND categorie_id=?',
                      (values['type_prestation_id'], row['categorie_prestation_id'])).fetchone():
        raise ValueError('Le type de prestation ne correspond pas à sa catégorie au bureau.')
    mode = dict(zip(ORIGINS, ('PROPRE','PARENT','ASSOCIATIONS')))[row['origine']]
    if mode != 'PROPRE':
        wkb, origin, capture = None, None, None
    elif initial and row['wkb'] == initial['wkb'] and before['mode'] == 'PROPRE' and row['origine'] == initial['origine']:
        wkb, origin, capture = before['wkb'], before['origin'], before['capture']
    else:
        # Les parties XY ont déjà été contrôlées à la lecture du GeoPackage.
        shape = QgsGeometry()
        shape.fromWkb(bytes.fromhex(row['wkb']))
        if shape.wkbType() != QgsWkbTypes.GeometryCollection and len(shape.asGeometryCollection()) == 1:
            previous = QgsGeometry()
            if before and before['wkb']:
                previous.fromWkb(bytes.fromhex(before['wkb']))
            if not previous.isMultipart():
                shape.convertToSingleType()
        wkb = canonical_geometry(db, bytes(shape.asWkb()).hex(), frame['srid'])
        origin = ORIGINS[0]
        capture = time_value(row['capture_terrain']).astimezone(timezone.utc).isoformat(
            timespec='microseconds').replace('+00:00', 'Z')
    return {'values': values, 'famille': family, 'parent_id': uid,
            'mode': mode, 'wkb': wkb, 'origin': origin, 'capture': capture}, True


def desired_photo(folder, row, initial, before):
    value = row['storage_key'] or None
    old_value = (initial['storage_key'] or None) if initial else None
    reference = value
    source = None
    sha = None
    if value:
        if not isinstance(value, str):
            raise ValueError('La référence photographique doit être un chemin textuel.')
        known_missing = before and not before['sha256'] and value == old_value
        # Le seul alias hors convention UUID est produit par Montagny pour les PDF.
        demo_missing = known_missing and re.fullmatch(
            rf'photos/absente-test-pdf-{PHOTO_UUID}-[12]\.jpg', value)
        if demo_missing:
            if (folder / value).exists() or (folder / value).is_symlink():
                raise ValueError('La référence absente de démonstration a été remplacée.')
        else:
            candidate = managed_photo(folder, value, attachment=True)
        if not demo_missing and (not known_missing or candidate.exists()):
            if not candidate.is_file():
                raise ValueError(f'Photographie absente : {value}.')
            sha = fingerprint(candidate)
            if value != old_value or not before or before['sha256'] != sha:
                if value == old_value and before and before['sha256']:
                    raise ValueError('Utilisez une nouvelle référence pour remplacer la photographie.')
                if not value.startswith('medias/'):
                    raise ValueError('Une nouvelle acquisition doit être classée sous medias/.')
                extension = image_source(candidate)[1]
                if extension != candidate.suffix.lower():
                    raise ValueError('L’extension de la photographie ne correspond pas au format du fichier.')
                reference = candidate.with_name(candidate.name.split('.')[0] + extension).relative_to(folder).as_posix()
                source = str(candidate)
    if before and heritage_transfer.photo_parent(before) != heritage_transfer.photo_parent(row):
        raise ValueError('Le rattachement d’une photographie enregistrée est immuable.')
    image_changed = not before or value != old_value or sha != before['sha256']
    changed = image_changed or not initial or any(row.get(key) != initial.get(key) for key in PHOTO_CONTENT)
    if not changed:
        return before, False, None
    if not value and not initial and not (row['commentaire'] or '').strip():
        raise ValueError('Ajoutez un fichier ou un commentaire à la photographie.')
    if row['date_photo']:
        date.fromisoformat(row['date_photo'])
    return {**{key: row.get(key) for key in PHOTO_CONTENT},
            'valid': 0 if image_changed else before['valid'],
            'storage_key': before['storage_key'] if before and value == old_value else reference,
            'sha256': sha}, True, source


def equivalent(table, actual, desired, *, exact_path=False, acquisition=False):
    if actual is None or desired is None:
        return actual is desired
    if table == ASSOCIATIONS:
        return all(actual[key] == value for key, value in desired.items())
    if table == 'photos':
        path_matches = (actual['storage_key'] == desired['storage_key'] if exact_path else
                        bool(actual['storage_key']) == bool(desired['storage_key']))
        if acquisition and actual['storage_key'] and desired['storage_key']:
            path_matches = Path(actual['storage_key']).name == Path(desired['storage_key']).name
        return (all(actual.get(key) == desired[key] for key in (*PHOTO_CONTENT, 'sha256'))
                and path_matches)
    if table in FAMILIES:
        return (actual['wkb'] == desired['wkb'] and all(
            actual['values'][name] == value for name, value in desired['values'].items() if name != 'valid'))
    return (all(actual[key] == value for key, value in desired.items() if key != 'capture')
            and (actual['capture'] == desired['capture'] or
                 (actual['capture'] is not None and desired['capture'] is not None and same_instant(actual['capture'], desired['capture']))))


def decide(plan, table, uid, row, before, actual, desired, changed, creations, source=None, *, exact_path=False, link_change=False):
    if not changed:
        plan.unchanged += 1
        return
    if before is None and actual is None and (table, uid) in creations:
        plan.conflicts.append(f'{table} {uid} · création déjà intégrée puis supprimée ou reclassée au bureau.')
        return
    duplicate_id = before is None and actual is not None and (table, uid) not in creations
    # Les liens simples peuvent changer sans différence sur la fiche et sans recapture.
    if not link_change and not duplicate_id and equivalent(
            table, actual, desired, exact_path=exact_path, acquisition=source is not None):
        plan.replayed += 1
        return
    if actual != before:
        reason = "collision d’UUID" if before is None else 'la fiche a changé ou a disparu au bureau'
        plan.conflicts.append(f'{table} {uid} · {reason}.')
        return
    action = 'delete' if desired is None else 'create' if before is None else 'update'
    step = {'table': table, 'id': uid, 'action': action, 'desired': desired, 'provenance': row}
    if source:
        step['source'] = source
        step['photo_reference'] = desired['storage_key']
    plan.steps.append(step)


def reclassified_parent(db, frame, specs, family, uid):
    """Limiter la reprise aux objets connus au départ, identifiables sans ambiguïté."""
    before = frame['bureau'].get(family, {}).get(uid)
    if family not in SOURCES or not before:
        return None
    rows = db.execute("""SELECT famille, cree_par, lower(hex(AsBinary(geometry)))
                         FROM _identites_classement WHERE id=?""", (uid,)).fetchall()
    if len(rows) != 1:
        return None
    target, author, shape = rows[0]
    if (target == family or target == 'desordres' or target not in specs['observations'].parents
            or author != before['cree_par'] or shape != before['wkb']):
        return None
    return target


def check_photo_observation(db, frame, specs, current, plan, uid, visit, touched, resolved):
    """La photo conserve sa FK. Vérifier la continuité de la visite déjà présente au départ."""
    previous = frame['bureau']['observations'].get(visit)
    now = current['observations'].get(visit)
    if not previous or not now:
        return None  # Création ou disparition contrôlée par check_links.
    start, end = previous['values'], now['values']
    parent = start['parent_id']
    if parent != end['parent_id'] or previous['cree_par'] != now['cree_par']:
        plan.conflicts.append(f'Photo {uid} · observation déplacée ou remplacée au bureau.')
    elif start['famille'] != end['famille']:
        target = reclassified_parent(db, frame, specs, start['famille'], parent)
        if target != end['famille'] or ('observations', visit) in touched:
            plan.conflicts.append(f'Photo {uid} · filiation de l’observation à vérifier.')
        else:
            resolved.add(visit)
            return target, parent, now['version']
    return None


def check_classifications(db, plan, initial, mobile, touched, resolved):
    """Contrôler le delta et sa filiation, y compris les créations déjà revenues."""
    for link in initial[ASSOCIATIONS].keys() | mobile[ASSOCIATIONS].keys():
        old, new = initial[ASSOCIATIONS].get(link), mobile[ASSOCIATIONS].get(link)
        if old != new:
            for row in (old, new):
                if row:
                    touched.add((row['famille'], row['objet_id']))
                    touched.add(('prestations', row['prestation_id']))

    # Les parents du départ et du retour sont tous deux concernés par un transfert.
    pending = list(touched)
    while pending:
        family, uid = pending.pop()
        if family == 'observations' and uid in resolved:
            # La filiation de cette observation seule a été vérifiée sur le bureau.
            continue
        for state in (initial, mobile):
            row = state.get(family, {}).get(uid)
            if not row:
                continue
            if family == 'photos':
                parent = heritage_transfer.photo_parent(row)
            elif row.get('parent_id'):
                parent = row['famille'], row['parent_id']
            else:
                continue
            if parent and parent not in touched:
                touched.add(parent)
                pending.append(parent)

    keys = sorted((family, uid) for family, uid in touched if family in SOURCES)
    if not keys:
        return
    for old, uid, new in db.execute("""
            SELECT json_extract(k.value,'$[0]'), o.id, o.famille
            FROM json_each(?) k JOIN _identites_classement o ON o.id=json_extract(k.value,'$[1]')
            WHERE o.famille<>json_extract(k.value,'$[0]') ORDER BY 1,2,3""", (json.dumps(keys),)):
        plan.conflicts.append(f'{old} {uid} · changement de famille ou collision au bureau ({new}). '
                              'Conservez la collecte et vérifiez les rattachements avant toute reprise.')


def analyse(db, root, frame, mobile, folder, creations, specs=None):
    if installed_srid(db) != frame['srid']:
        raise ValueError('Le SCR de la base Desktop a changé.')
    plan = Plan(frame['identifiant'])
    specs = specs or {}
    scope = frame.get('selection')
    ids, map_ids = None, None
    exclusions, retained = {}, {}
    if scope:
        exclusions = {family: set(uids) for family, uids in scope['exclus'].items()}
        retained = scope['fichiers_retenus']
        ids = {family: mobile[family].keys() | mobile['suppressions'][family].keys()
               for family in (*specs, 'prestations', 'photos')}
        map_ids = {family: set(ids.get(family, ())) for family in (*TARGETS, "desordres")}
        for key in frame['parents']:
            family, uid = key.split('/', 1)
            map_ids.setdefault(family,set()).add(uid)
    current = office_state(db, root, specs, ids=ids, retained=retained)
    parents = parent_state(db, map_ids)
    office_parents = parents.copy()
    for family in ('ah', 'observations', 'prestations'):
        parents.update((parent_key(family, uid), None) for uid in current.get(family, ()))
    terrain_parents = heritage_transfer.mobile_parents(mobile, frame, specs)
    changes = association_transfer.Changes(db, plan, frame, mobile, exclusions, time_value)
    touched = set()
    resolved = set()
    replay = set()
    refs = heritage_transfer.references(db, specs)
    for table in (*specs, 'prestations', 'photos'):
        start = len(plan.steps)
        before = frame['bureau'][table]
        initial = frame['terrain'][table]
        removed = mobile['suppressions'][table]
        outside = exclusions.get(table, set()) & (mobile[table].keys() | removed.keys())
        if outside:
            plan.conflicts.extend(f'{table} {uid} · fiche exclue au départ, hors périmètre de la mission.'
                                  for uid in sorted(outside))
        for uid in sorted(initial.keys() - mobile[table].keys() - removed.keys()):
            plan.errors.append(f'{table} {uid} · fiche de départ absente du retour.')
        for uid, row in removed.items():
            touched.add((table, uid))
            try:
                time_value(row['instant'])
                if uid in initial:
                    if (table == 'prestations' and uid not in current[table] and
                            (uid, 'suppression', None) in creations.receipts):
                        replay.add(uid)
                    decide(plan, table, uid, trace(frame, row), before[uid], current[table].get(uid),
                           None, True, creations)
                elif (table, uid) in creations and uid in current[table]:
                    plan.conflicts.append(f'{table} {uid} · fiche déjà intégrée. '
                                          'Préparez un nouveau départ pour la supprimer.')
            except (TypeError, ValueError) as exc:
                plan.errors.append(f'{table} {uid} · {exc}')
        for uid, row in mobile[table].items():
            if uid in outside:
                continue
            actual = current[table].get(uid)
            old, seed = before.get(uid), initial.get(uid)
            source = None
            recovery = None
            photo_parent = None
            try:
                if table == 'prestations':
                    link_change = changes.validate(uid, row, seed)
                    if link_change and actual:
                        stamp = association_transfer.fingerprint(row, changes.received[uid])
                        if ((uid, stamp, actual['rev']) in creations.receipts and
                                changes.received[uid] == changes.actual[uid]):
                            replay.add(uid)
                            plan.replayed += 1
                            continue
                        if actual != old:
                            plan.conflicts.append(f'Prestation {uid} · révision concurrente ou collision d’UUID.')
                            continue
                    desired, changed = desired_prestation(db, frame, parents, terrain_parents, row, seed, old,
                                                         link_change)
                    if (changed and desired['mode'] == 'PARENT' and
                            (not old or old['mode'] != 'PARENT' or
                             any(desired[k] != old[k] for k in ('famille','parent_id'))) and
                            parent_key(desired['famille'],desired['parent_id']) in frame['parents'] and
                            office_parents.get(parent_key(desired['famille'],desired['parent_id'])) !=
                            frame['parents'].get(parent_key(desired['famille'],desired['parent_id'])) and
                            not equivalent(table, actual, desired)):
                        raise ValueError('Géométrie du nouveau parent modifiée au bureau.')
                elif table == 'photos':
                    desired, changed, source = desired_photo(folder, row, seed, old)
                    if changed and not old and row.get('observation_id'):
                        photo_parent = check_photo_observation(db, frame, specs, current, plan, uid,
                                                               row['observation_id'], touched, resolved)
                else:
                    if table == 'ah' and not seed and 'digues' in specs:
                        raise ValueError('Créer les aménagements hydrauliques au bureau.')
                    time_value(row['instant'])
                    desired, changed = heritage_transfer.desired_object(specs[table], row, seed, old, refs)
                    if changed and specs[table].parents and parent_key(
                            row['famille'], row['parent_id']) not in terrain_parents:
                        raise ValueError('Parent absent du patrimoine de la collecte.')
                    if (table == 'observations' and not old
                            and parent_key(row['famille'], row['parent_id']) not in parents):
                        family, parent = row['famille'], row['parent_id']
                        target = reclassified_parent(db, frame, specs, family, parent)
                        if target and desired['values']['urgence_id'] != 'RefUrgence:99':
                            plan.conflicts.append(f'Observation {uid} · urgence incompatible avec le patrimoine reclassé.')
                        elif target:
                            # Le nouveau parent peut ne pas figurer dans la sélection de départ.
                            parents[parent_key(target, parent)] = digest(bytes.fromhex(frame['bureau'][family][parent]['wkb']))
                            desired['values']['famille'] = target
                            resolved.add(uid)
                            name, = db.execute(f'SELECT designation FROM {target} WHERE id=?', (parent,)).fetchone()
                            location = ' · '.join(filter(None, (LABELS[target], libelle_metier(name))))
                            recovery = (f"{date.fromisoformat(row['date_observation']):%d/%m/%Y} · "
                                        f"{row.get('designation') or 'Observation sans désignation'} · {LABELS[family]} → "
                                        f"{location}")
                if changed:
                    touched.add((table, uid))
                count = len(plan.steps)
                decide(plan, table, uid, trace(frame, row), old, actual, desired, changed, creations, source,
                       exact_path=True,
                       link_change=table == 'prestations' and link_change)
                if len(plan.steps) > count:
                    if recovery:
                        plan.recoveries.append(recovery)
                    if photo_parent:
                        plan.steps[-1]['observation_parent'] = photo_parent
            except (ValueError, TypeError, OSError) as exc:
                message = f'{table} {uid} · {exc}'
                if str(exc).startswith(('Parent disparu', 'Parent absent', 'Géométrie du nouveau parent modifiée', 'UUID déjà utilisé')):
                    plan.conflicts.append(message)
                else:
                    plan.errors.append(message)
        if table in specs or table == 'prestations':
            for step in plan.steps[start:]:
                key = parent_key(table, step['id'])
                if step['desired'] is None:
                    parents.pop(key, None)
                else:
                    shape = step['desired']['wkb'] if table in specs else None
                    parents[key] = digest(bytes.fromhex(shape)) if shape else None

    outgoing_paths = set()
    for step in plan.steps:
        reference = step.get('photo_reference')
        if reference in outgoing_paths:
            plan.errors.append(f'Plusieurs photographies réservent le même chemin : {reference}.')
        if reference:
            outgoing_paths.add(reference)
    check_classifications(db, plan, frame["terrain"], mobile, touched, resolved)
    heritage_transfer.check_dates(db, plan)
    heritage_transfer.check_links(db, plan, parents, exclusions)
    disorder_names.check_collisions(db, plan, mobile)
    changes.analyse(current, parents, office_parents, trace, replay)
    changed_traces = {step['id']: step['desired'] for step in plan.steps
                      if step['table'] == 'digues' and step['action'] == 'update'
                      and step['desired']['wkb'] != current['digues'][step['id']]['wkb']}
    if changed_traces:
        bounds = dike_bounds(db, changed_traces)
        departure = frame.get('troncons_digues')
        for uid, desired in changed_traces.items():
            sections = bounds.get(uid, [])
            name = desired['values']['designation']
            length = geometry(desired['wkb'], True).length()
            if departure is not None and departure.get(uid, []) != sections:
                plan.conflicts.append(f'{name} · le découpage a changé depuis le départ.')
            elif sections and sections[-1][1] >= length:
                plan.conflicts.append(f'{name} · une borne dépasse le nouveau tracé. Vérifiez le découpage au bureau.')
            elif sections:
                plan.sections[uid] = (name, length, sections)
    if plan.steps:
        author = db.execute('SELECT actif FROM techniciens WHERE id=?', (frame['auteur_id'],)).fetchone()
        if author is None:
            plan.errors.append('Le technicien du départ a disparu du référentiel.')
        elif author[0] != 1:
            plan.errors.append('Le technicien du départ est désactivé. '
                               'Le modèle GEMAPI exige un technicien actif pour chaque nouvelle écriture.')
    return plan


def set_fields(db, table, uid, assignments):
    fields = ','.join(f'{key}=?' for key in assignments)
    db.execute(f'UPDATE {table} SET {fields} WHERE id=?', (*assignments.values(), uid))


def apply_prestation(db, step, srid):
    uid, desired = step['id'], step['desired']
    assignments = {**{target.fk: None for target in TARGETS.values()}, **desired['values']}
    assignments[TARGETS[desired['famille']].fk] = desired['parent_id']
    if step['action'] == 'update':
        existing = db.execute(
            "SELECT mode,nullif(lower(hex(AsBinary(geom))),''),origine_mesures,capture_le "
            "FROM prestations WHERE id=?", (uid,)).fetchone()
        if existing == tuple(desired[key] for key in ('mode','wkb','origin','capture')):
            # Conserver le BLOB et la provenance exacts pour un retour descriptif.
            set_fields(db, 'prestations', uid, assignments)
            return
    geom = None
    if desired['wkb']:
        geom, = db.execute('SELECT GeomFromWKB(?,?)', (bytes.fromhex(desired['wkb']), srid)).fetchone()
    assignments.update(mode=desired['mode'], geom=geom, origine_mesures=desired['origin'], capture_le=desired['capture'])
    if step['action'] == 'create':
        insert(db, 'prestations', {'id': uid, **assignments})
    else:
        set_fields(db, 'prestations', uid, assignments)


def apply_steps(db, plan, stage_photos, srid):
    later_starts = []
    specs = contracts(db, surveillance=True) if any(step['table'] in FAMILIES for step in plan.steps) else {}
    if plan.sections:
        # Chaque attestation SQL couvre une seule digue. Les contextes
        # successifs restent sous le même verrou et le même COMMIT.
        for step in plan.steps:
            if step['table'] == 'digues' and step['id'] in plan.sections:
                db.execute('DELETE FROM _ecriture')
                begin_context(db, verified_dike=step['id'])
                heritage_transfer.write(db, specs['digues'], step, srid, set_fields)
        db.execute('DELETE FROM _ecriture')
        begin_context(db)
    association_transfer.remove(db, plan.steps)
    if specs:
        for step in plan.steps:
            if step['table'] in specs and step['desired'] is not None:
                if step['table'] == 'digues' and step['id'] in plan.sections:
                    continue
                # Si le début avance, déplacer les observations avant leur parent.
                if (step['table'] == 'desordres' and step['action'] == 'update'
                        and db.execute('SELECT date_debut FROM desordres WHERE id=?', (step['id'],)).fetchone()[0]
                        < step['desired']['values']['date_debut']):
                    later_starts.append(step)
                    continue
                heritage_transfer.write(db, specs[step['table']], step, srid, set_fields)
    for step in plan.steps:
        if step['table'] == 'photos' and step['action'] == 'delete':
            db.execute('DELETE FROM photos WHERE id=?', (step['id'],))
    for step in plan.steps:
        if step['table'] == 'prestations' and step['desired']:
            apply_prestation(db, step, srid)
    association_transfer.create(db, plan.steps)
    for step in plan.steps:
        if step['action'] == 'delete' and step['table'] in ('prestations', 'observations'):
            db.execute(f"DELETE FROM {step['table']} WHERE id=?", (step['id'],))
    for step in later_starts:
        heritage_transfer.write(db, specs['desordres'], step, srid, set_fields)
    for step in reversed(plan.steps):
        if step['table'] in FAMILIES and step['table'] != 'observations' and step['action'] == 'delete':
            db.execute(f"DELETE FROM {step['table']} WHERE id=?", (step['id'],))
    # La date de début d'un désordre a pu différer son transfert jusqu'ici.
    # Classer les fichiers une fois tous les rattachements effectivement écrits.
    files = stage_photos()
    for step in plan.steps:
        if step['table'] != 'photos' or not step['desired']:
            continue
        uid, desired = step['id'], step['desired']
        values = {key: desired[key] for key in PHOTO_DATA}
        if uid in files:
            values['storage_key'] = files[uid]
        elif step['action'] == 'create' or not desired['storage_key']:
            values['storage_key'] = None
        if step['action'] == 'create':
            insert(db, 'photos', {'id': uid, **values})
        else:
            set_fields(db, 'photos', uid, values)


def inputs(source, folder, receipt):
    source, folder, receipt = (Path(path).resolve(strict=True) for path in (source, folder, receipt))
    store = folder / STORE
    if store.is_symlink() or not store.is_file():
        raise ValueError('GeoPackage terrain absent ou extérieur au dossier.')
    return source, folder, receipt, read_reference(folder, receipt, source)


class Integrated(set):
    """Créations attestées et décisions de capture attestées par le journal privé."""

    def __init__(self):
        super().__init__()
        self.receipts = set()


def integrated_creations(receipt, collection):
    creations = Integrated()
    prefix = receipt.stem + '-'
    for path in receipt.parent.iterdir():
        if not path.name.startswith(prefix) or not path.name.endswith('.integration.json') or path.is_symlink():
            continue
        journal = json.loads(path.read_bytes())
        if journal['collecte'] == collection and journal['statut'] == 'intégré':
            creations.receipts.update(tuple(r) for r in journal.get('prestations', ()))
            creations.update((item['table'], item['id']) for item in journal['opérations'] if item['action'] == 'create')
    return creations


def preview(source, root, folder, receipt):
    source, folder, receipt, frame = inputs(source, folder, receipt)
    with closing(connect(source, readonly=True)) as db, exchange_db(folder / STORE) as mobile:
        db.execute('BEGIN')
        specs = contracts(db, surveillance=frame.get('surveillance', False), digues='digues' in frame['terrain'])
        state = mobile_state(mobile, frame['identifiant'], frame['srid'], frame['auteur_id'],
                             specs=specs)
        return analyse(db, Path(root).resolve(), frame, state, folder,
                       integrated_creations(receipt, frame['identifiant']), specs)


def integrate(source, root, folder, receipt, actor, confirmed, *, ensure_saved=None,
              accept_recoveries=False, accept_sections=False):
    """Le plan est contrôlé à nouveau sous le verrou d'écriture du modèle canonique."""
    if confirmed.errors or confirmed.conflicts:
        raise ValueError(confirmed.summary())
    if confirmed.recoveries and not accept_recoveries:
        raise ValueError('Confirmez la reprise des observations après reclassement dans le bilan.')
    if confirmed.sections and not accept_sections:
        raise ValueError('Confirmez les bornes conservées sur les nouveaux tracés dans le bilan.')
    if not confirmed.steps:
        return None
    source, folder, receipt, frame = inputs(source, folder, receipt)
    root = Path(root).resolve()
    if ensure_saved:
        ensure_saved()
    with closing(connect(source, readonly=True)) as db:
        require_actor(db, actor)
    sources = [step for step in confirmed.steps if 'source' in step]
    journal = receipt.with_name(f'{receipt.stem}-{uuid4()}.integration.json')
    audit = {'collecte': frame['identifiant'], 'statut': 'prévu', 'technicien_import': actor,
             'auteur_terrain': frame['auteur_id'],
             'opérations': [{key: step[key] for key in ('table', 'id', 'action', 'provenance')}
                            for step in confirmed.steps]}
    write_exclusive(journal, payload(audit))
    with closing(connect(source, frame['auteur_id'])) as db, exchange_db(folder / STORE) as mobile:
        specs = contracts(db, surveillance=frame.get('surveillance', False), digues='digues' in frame['terrain'])
        state = mobile_state(mobile, frame['identifiant'], frame['srid'], frame['auteur_id'],
                             specs=specs)
        # La préparation des fichiers voit la filiation finale. Leur compensation
        # intervient après le rollback SQL si une écriture ultérieure échoue.
        with ExitStack() as media, transaction(db):
            if ensure_saved:
                ensure_saved()
            require_actor(db, actor)
            actual = analyse(db, root, frame, state, folder, integrated_creations(receipt, frame['identifiant']), specs)
            if actual != confirmed:
                raise ValueError('La collecte ou la base a changé depuis le bilan. Recommencez.\n' + actual.summary())
            def stage_photos():
                photos = [{'source': step['source'],
                           'reference': f"{photo_directory(db, step['desired'])}/{Path(step['photo_reference']).name}"}
                          for step in sources]
                staged = media.enter_context(photo_batch(db, root, photos))
                files = {}
                for step, record in zip(sources, staged):
                    key = record['values']['storage_key']
                    if fingerprint(root / key) != step['desired']['sha256']:
                        raise ValueError('Le fichier de la photographie a changé pendant sa préparation.')
                    files[step['id']] = key
                return files

            apply_steps(db, actual, stage_photos, frame['srid'])
            associations = association_transfer.grouped(state[ASSOCIATIONS])
            audit['prestations'] = []
            for step in actual.steps:
                if step['table'] != 'prestations':
                    continue
                uid = step['id']
                if step['action'] == 'delete':
                    audit['prestations'].append((uid, 'suppression', None))
                else:
                    stamp = association_transfer.fingerprint(state['prestations'][uid], associations[uid])
                    rev, = db.execute('SELECT date_modification FROM prestations WHERE id=?', (uid,)).fetchone()
                    audit['prestations'].append((uid, stamp, rev))
            instant, = db.execute('SELECT instant FROM _ecriture WHERE id=1').fetchone()
    audit.update(statut='intégré', integration=instant)
    # Si le compte rendu final ne peut être publié, conserver le journal prévu et distinguer ce cas d'un rollback.
    replacement = journal.with_suffix('.intégré.tmp')
    try:
        write_exclusive(replacement, payload(audit))
        replacement.replace(journal)
    except OSError as exc:
        raise OSError(f'Lot enregistré dans GEMAPI. Compte rendu resté à l’état prévu · {journal}') from exc
    return journal
