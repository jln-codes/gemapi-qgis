"""Comparer Montagny 904 et 905 en lecture seule et vérifier le contrat 905."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

ROOTS = {'systemes', 'ah', 'cours_eau', 'sites_terrestres'}
SECONDARY = {'parties_physiques', 'structures_constitutives', 'ouvrages_hydrauliques',
             'ouvrages_particuliers', 'equipements_mesure', 'cheminements', 'vegetation'}
LOCATION = {'cote_id': ('cotes', 'RefCote:99'), 'position_id': ('positions', 'RefPosition:99'),
            'rive_id': ('rives', 'RefRive:99')}
REFERENCES = {
    'cotes': ('RefCote', {1: 'Côté eau', 2: 'Côté terre', 5: 'Les deux côtés', 99: 'Indéfini'}),
    'positions': ('RefPosition', {11: 'Berge', 6: 'Talus', 8: 'Crête', 16: 'Risberme',
                                  10: 'Franc-bord', 17: 'Lit', 7: 'Plusieurs parties', 99: 'Indéfini'}),
    'rives': ('RefRive', {1: 'Gauche', 2: 'Droite', 3: 'Les deux', 99: 'Indéfini'}),
}


def check(previous, current):
    current.execute('ATTACH DATABASE ? AS ancien', (previous.resolve().as_uri() + '?mode=ro',))
    assert current.execute('PRAGMA ancien.user_version').fetchone() == (904,)
    assert current.execute('PRAGMA user_version').fetchone() == (905,)
    assert current.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
    assert not current.execute('PRAGMA foreign_key_check').fetchall()
    assert not current.execute("SELECT 1 FROM sqlite_schema WHERE name='typologies_troncon'").fetchall()
    for ref, (prefix, labels) in REFERENCES.items():
        rows = dict(current.execute(f'SELECT id,libelle FROM {ref}'))
        assert rows == {f'{prefix}:{number}': label for number, label in labels.items()}, ref
    for view in ('v_objets_patrimoine', 'v_liens_patrimoine'):
        for left, right in [('ancien','main'), ('main','ancien')]:
            assert not current.execute(f'SELECT * FROM {left}.{view} EXCEPT SELECT * FROM {right}.{view}').fetchall(), view
    parents = {(f,u):(p,i) for p,i,f,u in current.execute('SELECT * FROM v_liens_patrimoine')}
    objects = current.execute('SELECT famille,objet_id FROM v_objets_patrimoine').fetchall()
    assert len(parents) == current.execute('SELECT COUNT(*) FROM v_liens_patrimoine').fetchone()[0]
    for key in objects:
        visited = set()
        while key[0] not in ROOTS:
            assert key not in visited
            visited.add(key)
            key = parents[key]
        assert key not in parents
    families = ROOTS | SECONDARY | {'digues', 'troncons_virtuels', 'ah_sections', 'ah_ouvrage',
                                     'ah_stockage', 'prestations', 'desordres', 'observations', 'photos'}
    assert {family for family, _ in objects} == families
    direct_links = set()
    for family in families:
        fields = {r[1]:r for r in current.execute(f'PRAGMA table_xinfo({family})')}
        assert 'designation' in fields and not fields.keys() & {'nom','libelle','intitule'}
        expected = set()
        if family in SECONDARY | {'desordres', 'prestations'}:
            expected.add('cote_id')
            if family != 'parties_physiques':
                expected.add('position_id')
        if family == 'prestations':
            expected.add('rive_id')
        links = {r[3]:r[2] for r in current.execute(f'PRAGMA foreign_key_list({family})')}
        for column, target in links.items():
            # La FK virtuelle contrôle la transaction de prestation. Les cours d’eau
            # principaux d’une digue ou d’un AH sont des références descriptives.
            if fields[column][6] or target not in families or (family in {'digues', 'ah'} and column == 'cours_eau_id'):
                continue
            rows = current.execute(f'SELECT {column},id FROM {family} WHERE {column} IS NOT NULL')
            direct_links.update((target, parent_id, family, uid) for parent_id, uid in rows)
        assert fields.keys() & LOCATION.keys() == expected
        for field in expected:
            target, default = LOCATION[field]
            assert links[field] == target and fields[field][3:5] == (1, repr(default))
        old = {r[1] for r in current.execute(f'PRAGMA ancien.table_xinfo({family})')}
        excluded = set(LOCATION)
        if family == 'systemes':
            excluded.add('designation')
        columns = ','.join(sorted((fields.keys() & old) - excluded))
        assert not current.execute(f'SELECT {columns} FROM ancien.{family} EXCEPT SELECT {columns} FROM main.{family}').fetchall(), family
    assert direct_links == set(current.execute('SELECT * FROM v_liens_patrimoine'))
    assert not current.execute("SELECT id FROM prestations WHERE cours_eau_id IS NULL AND rive_id<>'RefRive:99'").fetchall()
    print(f'{len(objects)} objets, {len(parents)} liens. Identités, désignations affichées, géométries, historiques et matrice contrôlés.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source904', type=Path)
    parser.add_argument('montagny905', type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.montagny905.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        check(args.source904, db)
