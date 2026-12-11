"""Comparer la conversion 906 et la démonstration 907 reconstruite indépendamment."""
import argparse
from contextlib import closing
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from model.convertir_906 import convert
from model.photos_907 import prestation_photos
from plugin.gemapi_qgis.database_builder import SCHEMA
from plugin.gemapi_qgis.spatialite import connect


def qualify(reference, target, scratch):
    source = reference / 'montagny.sqlite'
    digest = sha256(source.read_bytes()).hexdigest()
    converted = convert(source, scratch / 'convertie.sqlite')
    if sha256(source.read_bytes()).hexdigest() != digest:
        raise AssertionError('La source 906 a changé.')
    tables = re.findall(r'^CREATE TABLE (\w+) ', SCHEMA.read_text(encoding='utf-8'), re.M)
    business = [name for name in tables if not name.startswith('_')]
    with closing(connect(target / 'montagny.sqlite', 'Qualification 907', readonly=True)) as db, \
            closing(connect(converted, 'Témoin converti', readonly=True)) as comparison:
        for table in business:
            sql = f'SELECT * FROM {table} ORDER BY id'
            assert all(a == b for a, b in zip_longest(db.execute(sql), comparison.execute(sql))), table
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        locations = db.execute('SELECT prestation_id,ordre,storage_key FROM photos WHERE prestation_id IS NOT NULL').fetchall()
        found = [(uid, order, path) for uid, order, path in locations if (target / path).is_file()]
        absent = [(uid, order, path) for uid, order, path in locations if not (target / path).is_file()]
        assert (len(found), len(absent)) == (85, 20)
        assert all(path == f'photos/absente-test-pdf-{uid}-{order}.jpg' for uid, order, path in absent)
        assert db.execute('SELECT count(*) FROM photos WHERE observation_id IS NOT NULL').fetchone() == (5,)
        assert db.execute('SELECT count(*) FROM v_references_photographiques').fetchone() == (110,)
    photos = {path.name: path.read_bytes() for path in (reference / 'photos').glob('*.jpg')}
    assert len(photos) == 5 and photos == {path.name: path.read_bytes() for path in (target / 'photos').glob('*.jpg')}
    only_comment, = prestation_photos({'id': '00000000-0000-0000-0000-000000000001', 'photo_2_commentaire': 'Commentaire seul'})
    assert only_comment['commentaire'] == 'Commentaire seul' and only_comment['ordre'] == 2 and only_comment['storage_key'] is None
    return {'version': 907, 'source_906_sha256': digest, 'tables_metier_comparees': len(business),
            'references_prestations': len(locations), 'disponibles': len(found),
            'indisponibles_volontaires': len(absent), 'fiches_observations': 5,
            'originaux_identiques': len(photos), 'integrite': 'ok', 'violations_fk': 0}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('reference', type=Path)
    cli.add_argument('target', type=Path)
    args = cli.parse_args()
    with TemporaryDirectory(dir='audits') as scratch:
        print(json.dumps(qualify(args.reference, args.target, Path(scratch)), indent=2, ensure_ascii=False))
