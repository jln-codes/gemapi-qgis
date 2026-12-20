"""Contrôles du refus des formats 6 à 15 sur des supports jetables."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from gemapi_qgis.terrain.heritage_store import add_guards
from gemapi_qgis.terrain.heritage_transfer import desired_object
from gemapi_qgis.terrain import disorder_names
from gemapi_qgis.terrain.heritage import Contract, Field
from gemapi_qgis.terrain.package import mobile_header
from gemapi_qgis.terrain.data import STORE


class Format(unittest.TestCase):
    def test_only_affected_families(self):
        from gemapi_qgis.terrain.transfer import check_classifications, Plan, ASSOCIATIONS
        db = self.enterContext(closing(sqlite3.connect(':memory:')))
        db.execute("CREATE TABLE _identites_classement(famille,id)")
        db.execute("INSERT INTO _identites_classement VALUES('vegetation','d')")
        initial = {'desordres': {'d': {}}, ASSOCIATIONS: {},
                   'observations': {'o': dict(famille='desordres', parent_id='d')}}
        mobile = {**initial, 'photos': {'p': dict(observation_id='o')}}
        for family, key, expected in [('desordres', 'd', True), ('photos', 'p', True),
                                      ('observations', 'o', True), ('desordres', 'autre', False)]:
            plan = Plan('retour')
            check_classifications(db, plan, initial, mobile, {(family, key)}, set())
            self.assertEqual(bool(plan.conflicts), expected)
        for touched, expected in [({('photos', 'p')}, False),
                                  ({('photos', 'p'), ('desordres', 'd')}, True)]:
            plan = Plan('reprise')
            check_classifications(db, plan, initial, mobile, touched, {'o'})
            self.assertEqual(bool(plan.conflicts), expected)
        mobile[ASSOCIATIONS] = {'l': dict(famille='desordres', objet_id='d', prestation_id='a')}
        for start, end in ((initial, mobile), (mobile, initial)):
            plan = Plan('retour')
            check_classifications(db, plan, start, end, set(), set())
            self.assertEqual(len(plan.conflicts), 1)

    def test_numerotation_selective(self):
        source = self.enterContext(closing(sqlite3.connect(':memory:')))
        source.execute('CREATE TABLE v_numerotation_objets(famille,famille_principale,principal_id,designation)')
        source.executemany("INSERT INTO v_numerotation_objets VALUES('desordres','digues',?,?)",
                           [('a', 'IND-2'), ('a', 'IND-12'), ('a', 'Choix personnel-4'), ('b', 'IND-99')])
        db = self.enterContext(closing(sqlite3.connect(':memory:')))
        db.execute('CREATE TABLE catalogue(famille,id,titre,parent_famille,parent_id)')
        db.execute("INSERT INTO catalogue VALUES('digues','a','La digue',NULL,NULL)")
        db.execute('CREATE TABLE types_desordre(id,code)')
        db.execute("INSERT INTO types_desordre VALUES('RefTypeDesordre:99','IND')")
        db.execute('CREATE TABLE p_desordres_4(id,famille,parent_id,type_desordre_id,designation)')
        spec = Contract('desordres', {}, (Field('type_desordre_id', 'TEXT', False, None, 'types_desordre'),),
                        'geometry', (4,), True, True)
        disorder_names.install(db, source, {'desordres': spec})
        self.assertEqual(db.execute('SELECT * FROM collecte_series').fetchall(),
                         [('desordres', 'digues', 'a', 'IND', 12)])
        db.execute(f"""CREATE TRIGGER nom AFTER INSERT ON p_desordres_4 BEGIN
            {disorder_names.allocate(spec, 'p_desordres_4')}
            INSERT INTO catalogue SELECT 'desordres',id,designation,famille,parent_id
            FROM p_desordres_4 WHERE id=NEW.id; END""")
        db.executemany("INSERT INTO p_desordres_4 VALUES(?,'digues','a',?,?)",
                       [('x', 'RefTypeDesordre:99', None), ('y', None, None), ('z', None, 'Choix libre')])
        self.assertEqual(db.execute('SELECT designation FROM p_desordres_4 ORDER BY id').fetchall(),
                         [('IND-13',), ('IND-14',), ('Choix libre',)])
        db.execute("UPDATE p_desordres_4 SET designation='Personnalisé' WHERE id='y'")
        self.assertEqual(db.execute('SELECT id FROM collecte_designations').fetchall(), [('x',)])

    def test_indefini_preserve_la_valeur_et_la_validation_au_retour(self):
        uid = 'RefTypeDesordre:99'
        details = dict(cote_id='RefCote:99', position_id='RefPosition:99', date_debut='2026-03-01', date_fin=None)
        fields = (Field('type_desordre_id', 'TEXT', False, None, 'types_desordre'),
                  Field('categorie_desordre_id', 'TEXT', False, None, 'categories_desordre'),
                  Field('commentaire', 'TEXT', False, None, None),
                  *(Field(name, 'TEXT', False, None, None) for name in details))
        spec = Contract('desordres', {}, fields, None, (), True, True)
        refs = {'types_desordre': {uid: 'autre'}, 'categories_desordre': {'cat'}}
        for physical, mobile in ((None, uid), (uid, None)):
            initial = dict(type_desordre_id=physical, categorie_desordre_id='cat',
                           commentaire=None, valid=1, **details)
            before = {'values': initial, 'wkb': None}
            seed = dict(initial, type_desordre_id=uid)
            row = dict(seed, type_desordre_id=mobile)
            self.assertEqual(desired_object(spec, row, seed, before, refs), (before, False))
            row['commentaire'] = 'Description'
            actual, changed = desired_object(spec, row, seed, before, refs)
            self.assertTrue(changed)
            self.assertEqual(actual['values'], dict(initial, commentaire='Description'))

    def test_validation_retour(self):
        spec = Contract('observations', {}, (
            Field('date_observation', 'TEXT', True, None, None),
            Field('urgence_id', 'TEXT', True, None, None),
            Field('designation', 'TEXT', False, None, None),
            Field('commentaire', 'TEXT', False, None, None),
            Field('suite_apporter_id', 'TEXT', False, None, None),
        ), None, (), True, True)
        row = dict(date_observation='2026-12-10', urgence_id='RefUrgence:99',
                   famille='digues', designation='Visite', commentaire=None,
                   suite_apporter_id=None, valid=1)
        desired, changed = desired_object(spec, row, None, None, {})
        self.assertTrue(changed)
        self.assertEqual(desired['values']['valid'], 0)
        for previous in (None, 0, 1):
            values = {field.name: row[field.name] for field in spec.fields}
            before = {'values': dict(values, valid=previous), 'wkb': None}
            self.assertEqual(desired_object(spec, row, row, before, {}), (before, False))
            for changes, expected in (({'designation': 'Précision'}, previous),
                                      ({'commentaire': 'Nouvel état constaté'}, 0)):
                desired, changed = desired_object(spec, dict(row, **changes), row, before, {})
                self.assertTrue(changed)
                self.assertEqual(desired['values']['valid'], expected)

    def test_validation_retour_geometrie_et_filiation(self):
        from qgis.core import QgsGeometry
        spec = Contract('equipements_mesure', {'digues': 'digue_id'},
                        (Field('designation', 'TEXT', True, None, None),
                         Field('commentaire', 'TEXT', False, None, None)),
                        'geometry', (4,), True, True)
        values = dict(designation='Témoin', commentaire=None,
                      famille='digues', parent_id=str(uuid4()))
        wkb = bytes(QgsGeometry.fromWkt('POINT(1 1)').asWkb()).hex()
        seed = dict(values, wkb=wkb)
        for previous in (None, 0, 1):
            before = dict(values=dict(values, valid=previous), wkb=wkb)
            self.assertEqual(desired_object(spec, seed, seed, before, {}), (before, False))
            for changes, expected in (
                ({'commentaire': 'Précision'}, previous),
                ({'parent_id': str(uuid4())}, 0),
                ({'wkb': bytes(QgsGeometry.fromWkt('POINT(2 2)').asWkb()).hex()}, 0),
            ):
                desired, changed = desired_object(spec, dict(seed, **changes), seed, before, {})
                self.assertTrue(changed)
                self.assertEqual(desired['values']['valid'], expected)

    def test_lecteur_16_refuse_6_a_15(self):
        for version in (6, 7, 8, 9, 10, 11, 12, 13, 14, 15):
            with TemporaryDirectory() as root:
                with closing(sqlite3.connect(Path(root) / STORE)) as db, db:
                    db.execute('CREATE TABLE collecte_info(format,identifiant,srid,auteur_id)')
                    db.execute('INSERT INTO collecte_info VALUES(?,?,2154,?)', (version, str(uuid4()), str(uuid4())))
                with self.assertRaisesRegex(ValueError, 'Format de collecte incompatible'):
                    mobile_header(Path(root))

    def test_deplacement_c_et_changement_b(self):
        db = self.enterContext(closing(sqlite3.connect(':memory:')))
        db.execute('CREATE TABLE collecte_info(auteur_id)')
        db.execute('CREATE TABLE collecte_suppressions(famille,id,instant,auteur_id)')
        actor, key = str(uuid4()), str(uuid4())
        db.execute('INSERT INTO collecte_info VALUES(?)', (actor,))
        for table in ('dessin', 'associee'):
            db.execute(f'CREATE TABLE {table}(id,auteur_id,origine)')
            add_guards(db, table, 'prestations')
        with db:
            db.execute("INSERT INTO dessin VALUES(?,?,'Prestation')", (key, actor))
        # C, même sans les gardes des fichiers et des pivots.
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'déjà supprimé'), db:
            db.execute('DELETE FROM dessin WHERE id=?', (key,))
            db.execute("INSERT INTO associee VALUES(?,?,'Objets associés')", (key, actor))
        self.assertEqual(db.execute('SELECT id FROM dessin').fetchall(), [(key,)])
        # B, même ligne métier, seuls les attributs de mode changent.
        with db:
            db.execute("UPDATE dessin SET origine='Objets associés' WHERE id=?", (key,))
        self.assertEqual(db.execute('SELECT id,origine FROM dessin').fetchall(), [(key, 'Objets associés')])
        self.assertEqual(db.execute('SELECT * FROM collecte_suppressions').fetchall(), [])
