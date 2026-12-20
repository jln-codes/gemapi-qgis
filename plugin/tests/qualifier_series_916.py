"""Deux missions sans descendants embarqués, mêmes séries et corrections explicites."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil
from uuid import uuid4

from qgis.core import QgsApplication

from gemapi_qgis.terrain.data import STORE, exchange_db
from gemapi_qgis.terrain.heritage import contracts
from gemapi_qgis.terrain.package import prepare
from gemapi_qgis.terrain.scope import Selection
from gemapi_qgis.terrain.transfer import integrate, preview
from gemapi_qgis.spatialite import connect, transaction
from qualifier_qfield_02b import feature, with_store
from qualifier_qfield_03a import create


# Les suffixes sont vérifiés sur le jeu fictif de référence.
CASES = (
    ('parties_physiques', 'type_partie_id', 'TALUS', 'Talus-1'),
    ('structures_constitutives', 'type_structure_id', 'RefNature:3', 'Palplanches-1'),
    ('ouvrages_hydrauliques', 'type_id', 'VAN', 'Vanne-1'),
    ('reseaux_equipements', 'nature_id', 'PYL', 'PYL-1'),
    ('reseaux_equipements', 'nature_id', 'IND', 'IND-1'),
    ('ouvrages_particuliers', 'type_id', 'BAR', 'Barrière-1'),
    ('equipements_mesure', 'type_id', 'PIE', 'Piézomètre-13'),
    ('cheminements', 'type_cheminement_id', 'VAC', "Voie d'accès-1"),
    ('vegetation', 'famille_vegetation', 'ARBRES', 'Arbres-1'),
    ('vegetation', 'famille_vegetation', 'BUISSONS_ARBUSTES', 'Buissons et arbustes-1'),
    ('vegetation', 'famille_vegetation', 'HERBACEES', 'Herbacées-1'),
    ('parties_physiques', 'type_partie_id', 'INDETERMINE', 'Partie physique-1'),
    ('structures_constitutives', 'type_structure_id', 'RefNature:99', 'Structure constitutive-1'),
    ('equipements_mesure', 'type_id', 'IND', 'Équipement de mesure-1'),
    ('cheminements', 'type_cheminement_id', 'IND', 'Cheminement-1'),
    ('desordres', 'type_desordre_id', None, 'IND-9'),
    ('desordres', 'type_desordre_id', 'RefTypeDesordre:99', 'IND-10'),
)


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 2')]
        digue, = db.execute('SELECT id FROM digues ORDER BY id LIMIT 1').fetchone()
        specs = contracts(db, surveillance=True)

    # La série doit tenir compte de ce nom personnalisé resté au bureau.
    reserved = str(uuid4())
    with closing(connect(source, author)) as db, transaction(db):
        db.execute("""INSERT INTO equipements_mesure(date_debut,id,digue_id,designation,type_id,geom_points)
            VALUES('2024-01-01',?,?,'Piézomètre-12','PIE',GeomFromText('MULTIPOINT(10 10)',2154))""", (reserved, digue))
        db.execute("""INSERT INTO desordres(id,digue_id,designation,date_debut,geom_points)
            VALUES(?,?,'IND-8','2025-01-01',GeomFromText('MULTIPOINT(10 10)',2154))""", (str(uuid4()), digue))
    selection = Selection(objects=(('digues', digue),), descendants=False, prestations=False,
                          desordres=False, observations=False, photos='none')

    def add(store):
        result = []
        for family, key, kind_id, expected in CASES:
            layer, kind = next(specs[family].layers())
            values = {'famille': 'digues', 'parent_id': digue}
            if kind_id is not None:
                values[key] = kind_id
            if family == 'desordres':
                values['date_debut'] = '2025-01-01'
                values['categorie_desordre_id'] = 'RefCategorieDesordre:1'
            uid = create(store, layer, kind, author, values)
            result.append((family, layer, uid, expected))
        return result

    def depart(title):
        folder, receipt = prepare(source, office, out / title, author, selection=selection)
        additions = with_store(folder, add)
        with exchange_db(folder / STORE) as mobile:
            assert not mobile.execute('SELECT 1 FROM catalogue WHERE id=?', (reserved,)).fetchone()
            for _, layer, uid, expected in additions:
                name, = mobile.execute(f'SELECT designation FROM {layer} WHERE id=?', (uid,)).fetchone()
                assert name == expected, (layer, name, expected)
        return folder, receipt, additions

    first, first_receipt, initial = depart('un')
    second, second_receipt, other = depart('deux')
    plan = preview(source, office, first, first_receipt)
    assert not (plan.errors or plan.conflicts), plan.summary()
    integrate(source, office, first, first_receipt, importer, plan)
    conflict = preview(source, office, second, second_receipt)
    assert len(conflict.conflicts) == len(CASES), conflict.summary()
    assert all(any(name in warning for warning in conflict.conflicts) for *_, name in CASES)

    def correct(store):
        for _, layer, uid, label in other:
            feature(store, layer, uid, designation='Personnalisé ' + label)

    with_store(second, correct)
    plan = preview(source, office, second, second_receipt)
    assert not (plan.errors or plan.conflicts), plan.summary()
    integrate(source, office, second, second_receipt, importer, plan)
    replay = preview(source, office, second, second_receipt)
    assert not (replay.steps or replay.errors or replay.conflicts), replay.summary()
    with closing(connect(source, readonly=True)) as db:
        for entries, prefix in ((initial, ''), (other, 'Personnalisé ')):
            for family, _, uid, label in entries:
                row = db.execute(f'SELECT designation,cree_par FROM {family} WHERE id=?', (uid,)).fetchone()
                assert row == (prefix + label, author), (family, uid, row)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
    print('Séries 921 · 34 fiches, 17 conflits résolus, 9 familles et 2 missions sans historique')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('montagny', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    app = QgsApplication([], False)
    app.initQgis()
    args.sortie.mkdir()
    qualify(args.montagny.resolve(), args.sortie.resolve())
