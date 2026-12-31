"""Refus d'admission et conservation des liens historiques au modèle 926."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.associations import LinkDraft, admissible_disorders
from plugin.gemapi_qgis.photo_paths import patrimonial_directory
from plugin.gemapi_qgis.project_service import inspect_source
from plugin.gemapi_qgis.spatialite import transaction
from tests.model.test_prestations_objets_912 import Fixture, uid


class Corrections(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(TemporaryDirectory())
        self.f = Fixture(Path(temp) / 'modele.sqlite')
        self.db = self.enterContext(closing(self.f.db))

    def test_admissions_et_conservation(self):
        f = self.f
        with transaction(self.db):
            p = f.prestation()
            d = f.objet('desordres', 'POINT(1 1)')
            e = f.objet('desordres', 'POINT(2 2)', f.autre)
            secondary = f.objet('cheminements', 'LINESTRING(0 0,10 0)')
            subordinate = uid()
            self.db.execute("""INSERT INTO desordres(id,cheminement_id,date_debut)
                                VALUES(?,?,'2026-01-01')""", (subordinate, secondary))
            historical = f.link(p, d, 'desordre_id', contribute=0)
            contributor = f.link(p, subordinate, 'desordre_id', contribute=1)
            capture = self.db.execute('SELECT geom,capture_le,quantite FROM prestations WHERE id=?', (p,)).fetchone()
            self.db.execute('UPDATE desordres SET digue_id=? WHERE id=?', (f.autre, d))
        self.assertEqual(admissible_disorders(self.db, ('digues', f.digue)), {subordinate})
        historical_row = self.db.execute('SELECT * FROM prestations_objets WHERE id=?', (historical,)).fetchone()
        with transaction(self.db):
            self.db.execute("UPDATE prestations SET description='Correction fictive' WHERE id=?", (p,))
        self.assertEqual(self.db.execute('SELECT geom,capture_le,quantite FROM prestations WHERE id=?', (p,)).fetchone(),
                         capture)
        for flag in (0, 1):
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'patrimoine principal'), transaction(self.db):
                f.link(p, e, 'desordre_id', contribute=flag)
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'Promotion'), transaction(self.db):
            self.db.execute('UPDATE prestations_objets SET contribue_emprise=1 WHERE id=?', (historical,))
        self.assertEqual(self.db.execute('SELECT * FROM prestations_objets WHERE id=?', (historical,)).fetchone(),
                         historical_row)
        with transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?', (historical,))
            self.db.execute("""UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,
                             origine_mesures=NULL,capture_le=NULL WHERE id=?""", (p,))
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'patrimoine principal'), transaction(self.db):
            f.link(p, d, 'desordre_id', key=historical, contribute=0)
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'Emprise effective'), transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?', (contributor,))

    def test_brouillon_refuse_un_frere_et_un_ascendant(self):
        with transaction(self.db):
            a = self.f.objet('cheminements', 'LINESTRING(0 0,10 0)')
            b = self.f.objet('cheminements', 'LINESTRING(1 0,10 0)')
            d1, d2 = uid(), uid()
            for disorder, component in ((d1, a), (d2, b)):
                self.db.execute("INSERT INTO desordres(id,cheminement_id,date_debut) VALUES(?,?,'2026-01-01')",
                                (disorder, component))
            ancestor = self.f.objet('desordres', 'POINT(2 2)')
        draft = LinkDraft(self.db)
        draft.selected = {('desordres', d1)}
        draft.check(self.db, None, ('cheminements', a))
        for d in (d2, ancestor):
            draft.selected = {('desordres', d)}
            with self.assertRaisesRegex(ValueError, 'patrimoine principal'):
                draft.check(self.db, None, ('cheminements', a))

    def test_unicode_et_archives(self):
        def insert(value):
            return self.db.execute("INSERT INTO systemes(designation,date_debut) VALUES(?,'2026-01-01') RETURNING id",
                                   (value,)).fetchone()[0]
        with transaction(self.db):
            designation = 'E\u0301cluse   Straße'
            original = insert(designation)
            self.db.execute("UPDATE systemes SET date_fin='2026-01-02' WHERE id=?", (original,))
            insert('Ecluse STRASSE')
            insert('각')
            insert('e\u0301' * 60)
        self.assertEqual(self.db.execute('SELECT designation FROM systemes WHERE id=?', (original,)).fetchone()[0],
                         designation)
        for duplicate in ('éCLUSE\u2002STRASSE', '각'):
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'équivalente'), transaction(self.db):
                insert(duplicate)
        for invalid in ('CON.txt', 'LPT¹', 'Fin.', 'a/b', '\u2002Début', 'Fin\u00a0', 'e\u0301' * 61):
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'non portable'), transaction(self.db):
                insert(invalid)

    def test_validation_initiale_et_referentiel(self):
        with transaction(self.db):
            p = self.f.prestation()
        self.assertEqual(self.db.execute('SELECT valid FROM prestations WHERE id=?', (p,)).fetchone(), (0,))
        from plugin.gemapi_qgis.lifecycle import prepare, execute
        plan = prepare(self.db, 'validate', (('digues', self.f.digue),))
        execute(self.db, plan)
        self.assertEqual(self.db.execute('SELECT valid FROM prestations WHERE id=?', (p,)).fetchone(), (1,))
        self.assertEqual(self.db.execute("SELECT id,libelle,categorie_id FROM types_desordre WHERE code='DPP'").fetchone(),
                         ('RefTypeDesordre:88', 'Dégradation de palplanches', 'RefCategorieDesordre:7'))

    def test_ouverture_et_dossier_historique(self):
        source = inspect_source(self.f.path, find_projects=False)
        self.assertEqual(source.kind, 'database', source.reason)
        original = patrimonial_directory(self.db, ('digues', self.f.digue), 'prestations')
        name, = self.db.execute('SELECT designation FROM digues WHERE id=?', (self.f.digue,)).fetchone()
        reference = f'{original}/{uid()}.jpg'
        with transaction(self.db):
            prestation = self.f.prestation()
            self.db.execute('INSERT INTO photos(prestation_id,storage_key) VALUES (?,?)', (prestation, reference))
            self.db.execute("UPDATE digues SET designation='Digue renommée' WHERE id=?", (self.f.digue,))
            self.db.execute('UPDATE digues SET designation=? WHERE id=?', (name, self.f.autre))
        with self.assertRaisesRegex(ValueError, 'références historiques'):
            patrimonial_directory(self.db, ('digues', self.f.autre), 'prestations')
        self.assertEqual(self.db.execute('SELECT storage_key FROM photos WHERE prestation_id=?',
                                         (prestation,)).fetchone(), (reference,))
