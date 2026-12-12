"""Comparer le retour au départ authentifié et appliquer un lot SQLite atomique."""
from contextlib import closing
from dataclasses import dataclass, field
from datetime import date, datetime
import json
from pathlib import Path
from uuid import uuid4

from gemapi_qgis.record import FIELDS, LOCATION_DEFAULTS, TARGETS, validate
from gemapi_qgis.photo_records import METADATA
from gemapi_qgis.spatialite import connect, installed_srid, require_actor, transaction
from gemapi_qgis.spatialite_operations import insert
from gemapi_qgis.surveillance_media import fingerprint, image_source, photo_batch

from .data import (ORIGINS, PHOTO_PATTERN, REFERENCES, STORE, canonical_uuid, exchange_db,
                   digest, geometry, mobile_state, office_state, parent_key, parent_state, payload)
from .package import read_reference, write_exclusive

PHOTO_DATA = ('prestation_id', *METADATA, 'ordre')
PHOTO_CONTENT = tuple(key for key in PHOTO_DATA if key != 'valid')


@dataclass
class Plan:
    collection: str
    steps: list = field(default_factory=list)
    unchanged: int = 0
    replayed: int = 0
    conflicts: list = field(default_factory=list)
    errors: list = field(default_factory=list)

    def summary(self):
        lines = []
        for table, label in (('prestations', 'Prestations'), ('photos', 'Photographies')):
            counts = {name: 0 for name in ('create', 'update', 'delete')}
            for step in self.steps:
                if step['table'] == table:
                    counts[step['action']] += 1
            lines.append(f"{label} · {counts['create']} création(s), {counts['update']} modification(s), "
                         f"{counts['delete']} suppression(s)")
        lines.append(f'{self.unchanged} fiche(s) sans changement terrain · {self.replayed} état(s) déjà présent(s)')
        lines.append(f'{sum("source" in step for step in self.steps)} fichier(s) à intégrer')
        lines.append(f'{len(self.conflicts)} conflit(s) · {len(self.errors)} anomalie(s)')
        return '\n'.join([*lines, *self.conflicts, *self.errors])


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


def desired_prestation(db, frame, parents, row, initial, before):
    changed = not initial or any(row[key] != initial[key] for key in
                                 (*FIELDS, 'famille', 'parent_id', 'wkb', 'parent_capture', 'type_capture'))
    if not changed:
        return before, False
    family, uid = row['famille'], canonical_uuid(row['parent_id'])
    if family not in TARGETS:
        raise ValueError('Famille de patrimoine inconnue.')
    key = parent_key(family, uid)
    if key not in parents:
        raise ValueError(f'Parent disparu au bureau ({key}).')
    if key not in frame['parents']:
        raise ValueError(f'Parent absent du catalogue de départ ({key}).')
    current_quantity = before['values']['quantite'] if before else None
    values = {key: row.get(key) for key in FIELDS}
    if family != 'cours_eau':
        values['rive_id'] = LOCATION_DEFAULTS['rive_id']
    normalized, links = validate(values, [(family, uid)], existing_quantity=current_quantity)
    values = {key: (normalized[key] or None)
              if not initial or row[key] != initial[key] or key == 'rive_id'
              else before['values'][key] for key in FIELDS}
    for ref, field in REFERENCES.items():
        if not db.execute(f'SELECT 1 FROM {ref} WHERE id=?', (values[field],)).fetchone():
            raise ValueError(f'Référence {field} disparue au bureau ({values[field]}).')
    redraw = not initial or row['wkb'] != initial['wkb']
    recapture = row['parent_capture'] is not None
    if recapture:
        kind = row['type_capture']
        if initial or row['parent_capture'] != key or type(kind) is not int or kind not in range(1, 7):
            raise ValueError('Provenance de la capture patrimoniale incohérente.')
        shape = geometry(row['wkb'], kind >= 4)
        wkb = canonical_geometry(db, bytes(shape.asWkb()).hex(), frame['srid'])
        if int(shape.wkbType()) != kind or digest(bytes.fromhex(wkb)) != frame['parents'][key]:
            raise ValueError('La capture ne correspond pas à l’emprise patrimoniale du départ.')
        origin = ORIGINS[1]
    elif redraw:
        keep_multi = bool(before and geometry(before['wkb'], True).isMultipart())
        shape = geometry(row['wkb'], keep_multi)
        wkb = canonical_geometry(db, bytes(shape.asWkb()).hex(), frame['srid'])
        origin = ORIGINS[0]
    else:
        wkb, origin = before['wkb'], before['origin']
        if links[0] != (before['famille'], before['parent_id']):
            origin = ORIGINS[0]
    capture = (row['capture_terrain'] or row['instant']) if redraw else before['capture']
    time_value(capture)
    return {'values': values, 'famille': family, 'parent_id': uid,
            'wkb': wkb, 'origin': origin, 'capture': capture}, True


def photo_file(folder, value):
    if not PHOTO_PATTERN.fullmatch(value):
        raise ValueError(f'Chemin photographique inattendu : {value}.')
    photo_dir = (folder / 'photos').resolve()
    file = folder / value
    if (photo_dir != folder / 'photos' or file.is_symlink() or not file.is_file()
            or file.resolve().parent != photo_dir):
        raise ValueError(f'Photographie absente ou hors du dossier : {value}.')
    return file


def desired_photo(folder, row, initial, before):
    value = row['storage_key'] or None
    old_value = (initial['storage_key'] or None) if initial else None
    source = None
    sha = None
    if value:
        known_missing = before and not before['sha256'] and value == old_value
        if not known_missing or (folder / value).exists():
            candidate = photo_file(folder, value)
            sha = fingerprint(candidate)
            if value != old_value or not before or before['sha256'] != sha:
                image_source(candidate)
                source = str(candidate)
    if before and before['prestation_id'] != row['prestation_id']:
        raise ValueError('Une photographie enregistrée ne change pas de prestation.')
    image_changed = not before or value != old_value or sha != before['sha256']
    changed = image_changed or not initial or any(row[key] != initial[key] for key in PHOTO_CONTENT)
    if not changed:
        return before, False, None
    if type(row['ordre']) is not int or row['ordre'] < 1:
        raise ValueError('Ordre photographique invalide.')
    if not value and not initial and not (row['commentaire'] or '').strip():
        raise ValueError('Ajoutez un fichier ou un commentaire à la photographie.')
    if row['date_photo']:
        date.fromisoformat(row['date_photo'])
    return {**{key: row[key] for key in PHOTO_CONTENT},
            'valid': 0 if image_changed else before['valid'],
            'storage_key': before['storage_key'] if before and value == old_value else value,
            'sha256': sha}, True, source


def equivalent(table, actual, desired):
    if actual is None or desired is None:
        return actual is desired
    if table == 'photos':
        return (all(actual[key] == desired[key] for key in (*PHOTO_CONTENT, 'sha256'))
                and bool(actual['storage_key']) == bool(desired['storage_key']))
    return (all(actual[key] == value for key, value in desired.items() if key != 'capture')
            and same_instant(actual['capture'], desired['capture']))


def decide(plan, table, uid, row, before, actual, desired, changed, creations, source=None):
    if not changed:
        plan.unchanged += 1
        return
    duplicate_id = before is None and actual is not None and (table, uid) not in creations
    if not duplicate_id and equivalent(table, actual, desired):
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
    plan.steps.append(step)


def analyse(db, root, frame, mobile, folder, creations):
    if installed_srid(db) != frame['srid']:
        raise ValueError('Le SCR de la base Desktop a changé.')
    plan = Plan(frame['identifiant'])
    current = office_state(db, root)
    parents = parent_state(db)
    for table in ('prestations', 'photos'):
        before = frame['bureau'][table]
        initial = frame['terrain'][table]
        removed = mobile['suppressions'][table]
        for uid in sorted(initial.keys() - mobile[table].keys() - removed.keys()):
            plan.errors.append(f'{table} {uid} · fiche de départ absente du retour.')
        for uid, row in removed.items():
            try:
                time_value(row['instant'])
                if uid in initial:
                    decide(plan, table, uid, trace(frame, row), before[uid], current[table].get(uid),
                           None, True, creations)
                elif (table, uid) in creations and uid in current[table]:
                    plan.conflicts.append(f'{table} {uid} · fiche déjà intégrée. '
                                          'Préparez un nouveau départ pour la supprimer.')
            except (TypeError, ValueError) as exc:
                plan.errors.append(f'{table} {uid} · {exc}')
        for uid, row in mobile[table].items():
            actual = current[table].get(uid)
            old, seed = before.get(uid), initial.get(uid)
            source = None
            try:
                if table == 'prestations':
                    if (row['parent_capture'] is None) != (row['type_capture'] is None):
                        raise ValueError('Métadonnées de capture patrimoniale incomplètes.')
                    desired, changed = desired_prestation(db, frame, parents, row, seed, old)
                    if changed and row['parent_capture'] and not equivalent(table, actual, desired):
                        if parents[row['parent_capture']] != frame['parents'][row['parent_capture']]:
                            raise ValueError(f"Emprise du parent modifiée au bureau ({row['parent_capture']}). "
                                             'Le modèle 909 exige une emprise identique au moment de la première intégration.')
                else:
                    desired, changed, source = desired_photo(folder, row, seed, old)
                    if old is None and db.execute('SELECT 1 FROM photos WHERE id=? AND observation_id IS NOT NULL',
                                                  (uid,)).fetchone():
                        raise ValueError('UUID déjà utilisé par une photographie d’observation.')
                decide(plan, table, uid, trace(frame, row), old, actual, desired, changed, creations, source)
            except (ValueError, TypeError, OSError) as exc:
                message = f'{table} {uid} · {exc}'
                if str(exc).startswith(('Parent disparu', 'Parent absent', 'Emprise du parent modifiée', 'UUID déjà utilisé')):
                    plan.conflicts.append(message)
                else:
                    plan.errors.append(message)

    deleted_photos = {s['id'] for s in plan.steps if s['table'] == 'photos' and s['action'] == 'delete'}
    for step in plan.steps:
        if step['table'] == 'prestations' and step['action'] == 'delete':
            held = [uid for uid, row in current['photos'].items()
                    if row['prestation_id'] == step['id'] and uid not in deleted_photos]
            if held:
                plan.conflicts.append(f"Prestations {step['id']} · références encore présentes au bureau ({', '.join(held)}).")
        elif step['table'] == 'photos' and step['desired']:
            parent = step['desired']['prestation_id']
            if parent not in current['prestations'] and not any(
                    s['id'] == parent and s['table'] == 'prestations' and s['action'] == 'create' for s in plan.steps):
                plan.conflicts.append(f"Photos {step['id']} · prestation {parent} absente au bureau.")
    if plan.steps:
        author = db.execute('SELECT actif FROM techniciens WHERE id=?', (frame['auteur_id'],)).fetchone()
        if author is None:
            plan.errors.append('Le technicien du départ a disparu du référentiel.')
        elif author[0] != 1:
            plan.errors.append('Le technicien du départ est désactivé. '
                               'Le modèle 909 exige un technicien actif pour chaque nouvelle écriture.')
    return plan


def set_fields(db, table, uid, assignments):
    fields = ','.join(f'{key}=?' for key in assignments)
    db.execute(f'UPDATE {table} SET {fields} WHERE id=?', (*assignments.values(), uid))


def apply_prestation(db, step, srid):
    uid, desired = step['id'], step['desired']
    assignments = {**{target.fk: None for target in TARGETS.values()}, **desired['values']}
    assignments[TARGETS[desired['famille']].fk] = desired['parent_id']
    if step['action'] == 'update':
        existing, origin, capture = db.execute(
            'SELECT lower(hex(AsBinary(geom))),origine_mesures,capture_le FROM prestations WHERE id=?', (uid,)).fetchone()
        if existing == desired['wkb'] and origin == desired['origin'] and same_instant(capture, desired['capture']):
            set_fields(db, 'prestations', uid, assignments)
            return
    geom, = db.execute('SELECT GeomFromWKB(?,?)', (bytes.fromhex(desired['wkb']), srid)).fetchone()
    assignments.update(geom=geom, origine_mesures=desired['origin'], capture_le=desired['capture'])
    if step['action'] == 'create':
        insert(db, 'prestations', {'id': uid, **assignments})
    else:
        set_fields(db, 'prestations', uid, assignments)


def apply_steps(db, plan, files, srid):
    for step in plan.steps:
        if step['table'] == 'photos' and step['action'] == 'delete':
            db.execute('DELETE FROM photos WHERE id=?', (step['id'],))
    for step in plan.steps:
        if step['table'] == 'prestations' and step['desired']:
            apply_prestation(db, step, srid)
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
    for step in plan.steps:
        if step['table'] == 'prestations' and step['action'] == 'delete':
            db.execute('DELETE FROM prestations WHERE id=?', (step['id'],))


def inputs(source, folder, receipt):
    source, folder, receipt = (Path(path).resolve(strict=True) for path in (source, folder, receipt))
    store = folder / STORE
    if store.is_symlink() or not store.is_file():
        raise ValueError('GeoPackage terrain absent ou extérieur au dossier.')
    return source, folder, receipt, read_reference(folder, receipt, source)


def integrated_creations(receipt, collection):
    creations = set()
    prefix = receipt.stem + '-'
    for path in receipt.parent.iterdir():
        if not path.name.startswith(prefix) or not path.name.endswith('.integration.json') or path.is_symlink():
            continue
        journal = json.loads(path.read_bytes())
        if journal['collecte'] == collection and journal['statut'] == 'intégré':
            creations.update((item['table'], item['id']) for item in journal['opérations'] if item['action'] == 'create')
    return creations


def preview(source, root, folder, receipt):
    source, folder, receipt, frame = inputs(source, folder, receipt)
    with closing(connect(source, readonly=True)) as db, exchange_db(folder / STORE) as mobile:
        db.execute('BEGIN')
        state = mobile_state(mobile, frame['identifiant'], frame['srid'], frame['auteur_id'])
        return analyse(db, Path(root).resolve(), frame, state, folder, integrated_creations(receipt, frame['identifiant']))


def integrate(source, root, folder, receipt, actor, confirmed, *, ensure_saved=None):
    """Le plan est contrôlé à nouveau sous le verrou d'écriture du modèle canonique."""
    if confirmed.errors or confirmed.conflicts:
        raise ValueError(confirmed.summary())
    if not confirmed.steps:
        return None
    source, folder, receipt, frame = inputs(source, folder, receipt)
    root = Path(root).resolve()
    if ensure_saved:
        ensure_saved()
    with closing(connect(source, readonly=True)) as db:
        require_actor(db, actor)
    sources = [step for step in confirmed.steps if 'source' in step]
    photos = [{'source': step['source']} for step in sources]
    journal = receipt.with_name(f'{receipt.stem}-{uuid4()}.integration.json')
    audit = {'collecte': frame['identifiant'], 'statut': 'prévu', 'technicien_import': actor,
             'auteur_terrain': frame['auteur_id'],
             'opérations': [{key: step[key] for key in ('table', 'id', 'action', 'provenance')}
                            for step in confirmed.steps]}
    write_exclusive(journal, payload(audit))
    with closing(connect(source, frame['auteur_id'])) as db, exchange_db(folder / STORE) as mobile:
        state = mobile_state(mobile, frame['identifiant'], frame['srid'], frame['auteur_id'])
        with photo_batch(db, root, photos) as staged, transaction(db):
            if ensure_saved:
                ensure_saved()
            require_actor(db, actor)
            actual = analyse(db, root, frame, state, folder, integrated_creations(receipt, frame['identifiant']))
            if actual != confirmed:
                raise ValueError('La collecte ou la base a changé depuis le bilan. Recommencez.\n' + actual.summary())
            files = {}
            for step, record in zip(sources, staged):
                key = record['values']['storage_key']
                if fingerprint(root / key) != step['desired']['sha256']:
                    raise ValueError(f"Le fichier de la photographie {step['id']} a changé pendant sa préparation.")
                files[step['id']] = key
            apply_steps(db, actual, files, frame['srid'])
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
