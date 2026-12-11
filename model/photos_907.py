"""Correspondance déterministe des emplacements 906 vers les références 907."""
from uuid import NAMESPACE_URL, uuid5


SLOTS = tuple(field for slot in (1, 2) for field in (f'photo_{slot}', f'photo_{slot}_commentaire'))


def prestation_photos(row):
    metadata = {key: row.get(key) for key in ('cree_le', 'modifie_par', 'date_modification')}
    for slot in (1, 2):
        path = row.get(f'photo_{slot}')
        comment = row.get(f'photo_{slot}_commentaire')
        if (path and path.strip()) or (comment and comment.strip()):
            yield {
                'id': str(uuid5(NAMESPACE_URL, f'gemapi-qgis:photo-906:{row["id"]}:{slot}')),
                'prestation_id': row['id'], 'ordre': slot, 'storage_key': path,
                'commentaire': comment, **metadata,
            }
