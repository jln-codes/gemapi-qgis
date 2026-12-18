"""Lecture et mise à jour des références communes, dans la transaction du parent."""
from datetime import date

from .spatialite_operations import Conflit, insert


PARENT_FIELDS = {'prestations': 'prestation_id', 'observations': 'observation_id'}
METADATA = ('designation', 'date_photo', 'commentaire', 'valid')


# Le repli sur la date métier ne renseigne jamais une date de prise de vue.
PHOTO_ORDER = '''coalesce(date_photo,
    (SELECT date_observation FROM observations WHERE id=photos.observation_id),
    (SELECT date_fin FROM prestations WHERE id=photos.prestation_id)) DESC,id'''


def load_photos(db, family, uid):
    field = PARENT_FIELDS[family]
    columns = ('id', 'version', 'storage_key', *METADATA)
    rows = db.execute(f'SELECT {",".join(columns)} FROM photos WHERE {field}=? ORDER BY {PHOTO_ORDER}', (uid,))
    return [dict(zip(columns, row)) for row in rows]


def apply_photos(db, family, uid, imported, edits=None):
    """Appliquer le lot au parent déjà écrit. Les fichiers restent indépendants."""
    field = PARENT_FIELDS[family]
    stored = load_photos(db, family, uid)
    if edits is None:
        for record in imported:
            allowed = (*METADATA, 'storage_key')
            values = {key: record['values'][key] for key in allowed if key in record['values']}
            insert(db, 'photos', {'valid': 1, 'id': record['id'], field: uid, **values})
        return
    original, items = edits
    if {row['id']: row for row in stored} != {row['id']: row for row in original}:
        raise Conflit('La liste photographique a changé. Rouvrez la fiche.')
    retained = {item['id'] for item in items if 'id' in item}
    existing = {row['id']: row for row in stored}
    if (not retained <= existing.keys()
            or len(retained) != sum('id' in item for item in items)
            or any('id' not in item and 'source' not in item for item in items)
            or len(imported) != sum('source' in item for item in items)):
        raise ValueError('Liste photographique incohérente.')
    for key in existing.keys() - retained:
        db.execute('DELETE FROM photos WHERE id=?', (key,))
    imported = iter(imported)
    for item in items:
        values = {key: item['values'][key] for key in METADATA if key in item['values']}
        if values.get('date_photo'):
            values['date_photo'] = date.fromisoformat(values['date_photo']).isoformat()
        record = next(imported) if 'source' in item else None
        if record:
            values['storage_key'] = record['values']['storage_key']
        if 'id' in item:
            row = existing[item['id']]
            changed = {key: value for key, value in values.items() if row[key] != value}
            if changed:
                columns = ','.join(f'{key}=?' for key in changed)
                db.execute(f'UPDATE photos SET {columns} WHERE id=?', (*changed.values(), item['id']))
        else:
            insert(db, 'photos', {'valid': 1, **values, 'id': record['id'], field: uid})
