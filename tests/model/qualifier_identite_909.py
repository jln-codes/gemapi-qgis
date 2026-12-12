"""Qualifier l’amorçage 909 et la conservation des données après conversion 908."""
import argparse
from contextlib import closing, contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sqlite3

from model.convertir_909 import REMOVED, convert
from model.generer import build
from plugin.gemapi_qgis.spatialite import connect, create_technician, technician_name, transaction, utc_now


@contextmanager
def refused():
    try:
        yield
    except (sqlite3.DatabaseError, ValueError):
        pass
    else:
        raise AssertionError('Écriture incompatible acceptée')


def verify_blank(work):
    path = build(work / 'vierge.sqlite')
    with closing(connect(path)) as db:
        with refused(), transaction(db):
            db.execute("INSERT INTO prestataires(nom) VALUES ('Impossible')")
        first = create_technician(db, 'Dupont', 'Alice')
        assert db.execute('SELECT cree_par,modifie_par FROM techniciens').fetchone() == (None, None)
        assert not db.execute('SELECT 1 FROM _ecriture').fetchone()
        db.actor = first
        second = create_technician(db, 'Témoin', 'Robin')
        assert db.execute('SELECT cree_par,modifie_par FROM techniciens WHERE id=?', (second,)).fetchone() == (first, first)
        with transaction(db):
            uid, = db.execute("INSERT INTO prestataires(nom) VALUES ('Structure fictive') RETURNING id").fetchone()
        with closing(connect(path, readonly=True)) as witness:
            original = witness.execute('SELECT cree_le,cree_par,date_modification,modifie_par FROM prestataires').fetchone()
        assert original[1] == original[3] == first
        db.actor = second
        with transaction(db):
            db.execute("UPDATE prestataires SET nom='Fiche modifiée' WHERE id=?", (uid,))
        with refused(), transaction(db):
            db.execute("UPDATE prestataires SET cree_par=NULL WHERE id=?", (uid,))
        with refused(), transaction(db):
            db.execute("UPDATE prestataires SET cree_le=NULL WHERE id=?", (uid,))
        with refused(), transaction(db):
            db.execute("DELETE FROM techniciens WHERE id=?", (first,))
        with transaction(db):
            db.execute('UPDATE techniciens SET actif=0 WHERE id=?', (first,))
        with refused(), transaction(db):
            db.execute('UPDATE techniciens SET actif=0 WHERE id=?', (second,))
        db.actor = first
        with refused(), transaction(db):
            db.execute("UPDATE prestataires SET nom='Refusé' WHERE id=?", (uid,))
        assert technician_name(db, first) == 'Alice Dupont'
        assert technician_name(db, first, active=True) is None
        db.actor = second
        try:
            with transaction(db):
                db.execute("UPDATE prestataires SET nom='Annulé' WHERE id=?", (uid,))
                raise RuntimeError('annulation')
        except RuntimeError:
            pass
    with closing(connect(path, readonly=True)) as db:
        after = db.execute('SELECT cree_le,cree_par,date_modification,modifie_par,nom FROM prestataires').fetchone()
        assert after[:2] == original[:2] and after[2] > original[2] and after[3:] == (second, 'Fiche modifiée')
        assert not db.execute('SELECT 1 FROM _ecriture').fetchone()
        assert not db.execute('PRAGMA foreign_key_check').fetchall()


def sample_historical_values(source, copy):
    shutil.copyfile(source, copy)
    with closing(sqlite3.connect(copy)) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        db.enable_load_extension(False)
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA recursive_triggers=ON')
        tech, _, _ = db.execute('SELECT id,prenom,nom FROM techniciens ORDER BY id LIMIT 1').fetchone()
        other, = db.execute('SELECT id FROM techniciens ORDER BY id LIMIT 1 OFFSET 1').fetchone()
        rows = [r[0] for r in db.execute('SELECT id FROM observations ORDER BY id LIMIT 4')]
        for author, sql, args in (
            ('postgres', "UPDATE techniciens SET login='recette-fictive' WHERE id=?", (tech,)),
            ('postgres', "UPDATE techniciens SET login='identite ambiguë' WHERE id=?", (other,)),
            ('postgres', "UPDATE techniciens SET prenom='Identite',nom='Ambiguë' WHERE id=?", (tech,)),
            ('Identite Ambiguë', "UPDATE observations SET observateur='Rôle historique fictif' WHERE id=?", (rows[0],)),
            ('recette-fictive', "UPDATE observations SET observateur='Rôle historique fictif' WHERE id=?", (rows[1],)),
            ('compte-inconnu', "UPDATE observations SET observateur='Rôle historique fictif' WHERE id=?", (rows[2],)),
            (tech, "UPDATE observations SET observateur='Rôle historique fictif' WHERE id=?", (rows[3],)),
        ):
            with db:
                db.execute('INSERT INTO _ecriture(id,auteur,instant) VALUES (1,?,?)', (author, utc_now()))
                db.execute(sql, args)
                db.execute('DELETE FROM _ecriture')
    return tech, rows


def verify_conversion(source, work):
    old_copy = work / 'historique.sqlite'
    technician, ids = sample_historical_values(source, old_copy)
    before_hash = sha256(old_copy.read_bytes()).digest()
    migrated = convert(old_copy, work / 'converti', media_root=source.parent)
    assert sha256(old_copy.read_bytes()).digest() == before_hash
    details = json.loads((migrated.parent / 'conversion-identites-909.json').read_text())
    assert len(details['champs_supprimés']) == 6
    assert {item['résolution'] for item in details['derniers_auteurs']} >= {
        'ambigu', 'identité technique', 'inconnu', 'référentiel exact et unique', 'uuid exact'}
    with closing(connect(migrated, readonly=True)) as db, closing(sqlite3.connect(old_copy)) as old:
        old.enable_load_extension(True)
        old.load_extension('mod_spatialite')
        old.enable_load_extension(False)
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        tables = re.findall(r'^CREATE TABLE (\w+) ', Path('model/schema.sql').read_text(), re.M)
        tracked = []
        for table in (table for table in tables if not table.startswith('_')):
            previous = {r[1] for r in old.execute(f'PRAGMA table_xinfo({table})')}
            current = {r[1] for r in db.execute(f'PRAGMA table_xinfo({table})')}
            lost = {REMOVED[table]} if table in REMOVED else set()
            assert previous - current == lost, table
            fields = ','.join(sorted((previous & current) - {'modifie_par'}))
            sql = f'SELECT {fields} FROM {table} ORDER BY id'
            assert old.execute(sql).fetchall() == db.execute(sql).fetchall(), table
            if 'cree_par' in current:
                tracked.append(table)
                assert not db.execute(f'SELECT 1 FROM {table} WHERE cree_par IS NOT NULL').fetchone(), table
                refs = {r[3]: (r[2],r[4],r[6]) for r in db.execute(f'PRAGMA foreign_key_list({table})')}
                assert refs['cree_par'] == refs['modifie_par'] == ('techniciens','id','RESTRICT'), table
        assert len(tracked) == 24
        assert [db.execute('SELECT modifie_par FROM observations WHERE id=?', (uid,)).fetchone()[0] for uid in ids] == [
            None, technician, None, technician]
    assert len(details['références_photo']) == 20
    photos = [p for p in (source.parent / 'photos').glob('*.jpg')]
    assert len(photos) == 90
    assert all(p.read_bytes() == (migrated.parent / 'photos' / p.name).read_bytes() for p in photos)
    print(f'24 tables tracées · 90 JPEG conservés · {len(details["champs_supprimés"])} valeurs de recette au relevé privé')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_908', type=Path)
    parser.add_argument('sortie', type=Path)
    args = parser.parse_args()
    args.sortie.mkdir()
    verify_blank(args.sortie)
    verify_conversion(args.source_908.resolve(), args.sortie)
