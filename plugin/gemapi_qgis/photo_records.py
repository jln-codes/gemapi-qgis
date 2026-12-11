"""Lecture et mise à jour des références communes, dans la transaction du parent."""
from datetime import date

from .spatialite_operations import Conflit, insert


PARENT_FIELDS = {'prestations': 'prestation_id', 'observations': 'observation_id'}
METADATA = ('designation', 'date_photo', 'photographe', 'commentaire', 'valid')


def load_photos(db, family, uid):
    field = PARENT_FIELDS[family]
    columns = ('id', 'version', 'storage_key', 'ordre', *METADATA)
    rows = db.execute(f'SELECT {",".join(columns)} FROM photos WHERE {field}=? ORDER BY ordre,id', (uid,))
    return [dict(zip(columns, row)) for row in rows]


def apply_photos(db, family, uid, imported, edits=None):
    """Appliquer le lot au parent déjà écrit. Les fichiers restent indépendants."""
    field = PARENT_FIELDS[family]
    stored = load_photos(db, family, uid)
    if edits is None:
        first = max((row['ordre'] for row in stored), default=0) + 1
        for order, record in enumerate(imported, first):
            allowed = (*METADATA, 'storage_key')
            values = {key: record['values'][key] for key in allowed if key in record['values']}
            insert(db, 'photos', {'id': record['id'], field: uid, 'ordre': order, **values})
        return
    original, items = edits
    if stored != original:
        raise Conflit('La liste photographique a changé. Rouvrez la fiche.')
    retained = {item['id'] for item in items if 'id' in item}
    existing = {row['id']: row for row in stored}
    if not retained <= existing.keys() or len(retained) + len(imported) != len(items):
        raise ValueError('Liste photographique incohérente.')
    for key in existing.keys() - retained:
        db.execute('DELETE FROM photos WHERE id=?', (key,))
    imported = iter(imported)
    for order, item in enumerate(items, 1):
        values = {key: item['values'][key] for key in METADATA if key in item['values']}
        if values.get('date_photo'):
            values['date_photo'] = date.fromisoformat(values['date_photo']).isoformat()
        values['ordre'] = order
        if 'id' in item:
            row = existing[item['id']]
            changed = {key: value for key, value in values.items() if row[key] != value}
            if changed:
                columns = ','.join(f'{key}=?' for key in changed)
                db.execute(f'UPDATE photos SET {columns} WHERE id=?', (*changed.values(), item['id']))
        else:
            record = next(imported)
            insert(db, 'photos', {**values, 'id': record['id'], field: uid,
                                  'storage_key': record['values']['storage_key']})
