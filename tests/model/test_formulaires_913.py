"""Services Desktop 914 sur deux connexions et données strictement fictives."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plugin.gemapi_qgis.associations import LinkDraft, component_choices, linked_sources, linked_contributors
from plugin.gemapi_qgis.photo_records import load_photos
from plugin.gemapi_qgis.record import FIELDS, CapturePreview, insert_prestation, update_prestation
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.spatialite_operations import Conflit
from tests.model.test_prestations_objets_912 import Fixture, POLYGON


class Desktop913(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        f = self.f = Fixture(self.root / "form.sqlite")
        self.db = self.enterContext(closing(f.db))
        self.other = self.enterContext(closing(connect(f.path, f.actor)))
        self.parent = ('digues', f.digue)
        with transaction(self.db):
            seed = f.prestation()
            def obj(table, shape, parent=None):
                return table, f.objet(table, shape, parent)
            self.a = obj('equipements_mesure', 'POINT(1 1)')
            self.b = obj('equipements_mesure', 'POINT(2 2)')
            self.foreign = obj('equipements_mesure', 'POINT(3 3)', f.autre)
            self.point = obj('ouvrages_particuliers', 'POINT(4 4)')
            self.line = obj('cheminements', 'LINESTRING(0 0,10 0)')
            self.area = obj('ouvrages_particuliers', POLYGON)
            self.d = obj('desordres', 'POINT(1 1)', f.autre)
            self.e = obj('desordres', POLYGON)
        self.values = dict(zip(FIELDS, self.db.execute(
            f"SELECT {','.join(FIELDS)} FROM prestations WHERE id=?", (seed,)).fetchone()))
        self.photo = dict(source=Path(__file__).resolve().parents[2]/'demo/photos/photo_1x1.jpg',
                          values={'designation': 'Fictif', 'date_photo': '2026-01-01', 'valid': 1})

    def create(self, *keys, parent=None, **options):
        draft = LinkDraft(self.db)
        draft.selected = set(keys)
        draft.contributors = draft.selected.copy()
        return insert_prestation(self.db, self.values, [parent or self.parent], None, srid=2154,
                                 draft=draft, media_root=self.root, **options)

    def form(self, uid):
        revision, = self.db.execute("SELECT date_modification FROM prestations WHERE id=?", (uid,)).fetchone()
        return uid, revision, LinkDraft(self.db, uid)

    def edit(self, form, *, parent=None, wkt=None, values=None, **options):
        uid, revision, draft = form
        return update_prestation(self.db, uid, revision, self.values, values or self.values,
                                 [self.parent], [parent or self.parent], None, wkt, srid=2154,
                                 draft=draft, media_root=self.root, **options)

    def verify(self, uid):
        self.assertEqual(self.other.execute("""SELECT p.geom=e.geom,p.mode='ASSOCIATIONS'
            FROM prestations_carte p JOIN v_emprises_associations e ON p.id=e.prestation_id WHERE p.id=?""",
            (uid,)).fetchall(), [(1, 1)])
        self.assertFalse(self.other.execute('SELECT * FROM _ecriture').fetchall())
        self.assertFalse(self.other.execute('PRAGMA foreign_key_check').fetchall())

    def test_creation_and_measurements(self):
        uid = self.create(parent=self.a)
        self.assertEqual(self.f.row(uid)[6], 'Patrimoine de rattachement')
        self.assertFalse(linked_sources(self.other, uid))
        for keys, expected in (((self.a, self.b), (2, None, None)),
                               ((self.a, self.point), (2, None, None)),
                               ((self.a, self.line, self.area), (1, 10, 100)),
                               ((self.d, self.e), (1, None, 100))):
            with self.subTest(keys=keys):
                uid = self.create(*keys)
                self.verify(uid)
                self.assertEqual(self.f.row(uid)[2:5], expected)
                self.assertEqual(set(linked_sources(self.other, uid)), set(keys))

    def test_delta_preview_modes_and_parent(self):
        uid = self.create(self.a, self.b)
        initial = self.f.row(uid)
        form = self.form(uid)
        draft = form[2]
        draft.selected = {self.a, self.line}
        draft.contributors = draft.selected.copy()
        with self.assertRaises(CapturePreview) as preview:
            self.edit(form, preview=True)
        self.assertEqual(preview.exception.row[1:], ('Mixte', 1, 10, None))
        self.assertEqual(self.f.row(uid), initial)
        self.assertEqual(linked_sources(self.other, uid), draft.initial)
        self.edit(form)
        self.verify(uid)
        self.assertIsNone(self.f.row(uid)[7])
        self.assertNotEqual(self.f.row(uid)[-1], initial[-1])
        self.assertEqual(linked_sources(self.other, uid)[self.a], draft.initial[self.a])
        with self.assertRaisesRegex(ValueError, 'Retirez'):
            self.edit(self.form(uid), parent=('digues', self.f.autre))
        form = self.form(uid)
        form[2].selected = {self.d, self.e}
        form[2].contributors = form[2].selected.copy()
        self.edit(form)
        self.verify(uid)
        self.assertEqual(self.f.row(uid)[6], 'Objets associés')
        form = self.form(uid)
        form[2].selected.clear()
        form[2].contributors = form[2].selected.copy()
        with self.assertRaisesRegex(sqlite3.IntegrityError, "Emprise effective"):
            self.edit(form)
        self.verify(uid)
        form[2].replacement = "drawing"
        self.edit(form, wkt='POINT(5 6)')
        self.assertEqual(self.f.row(uid)[6], 'Prestation')
        self.assertFalse(linked_sources(self.other, uid))
        uid = self.create(self.a)
        form = self.form(uid)
        form[2].selected.clear()
        form[2].contributors = form[2].selected.copy()
        form[2].replacement = "parent"
        self.edit(form, parent=self.a)
        self.assertEqual(self.f.row(uid)[6], 'Patrimoine de rattachement')
        self.assertEqual(self.other.execute("SELECT equipement_mesure_id FROM prestations WHERE id=?",
                                            (uid,)).fetchone(), (self.a[1],))

    def test_change_parent_and_sources_together(self):
        uid = self.create(self.a)
        form = self.form(uid)
        form[2].selected = {self.foreign}
        form[2].contributors = form[2].selected.copy()
        other = ('digues', self.f.autre)
        self.edit(form, parent=other)
        self.verify(uid)
        self.assertEqual(self.other.execute("SELECT digue_id FROM prestations WHERE id=?", (uid,)).fetchone(),
                         (other[1],))
        self.assertEqual(set(linked_sources(self.other, uid)), {self.foreign})
        self.assertIn(self.a, component_choices(self.other, self.parent))

    def test_history_after_transfer_and_photo(self):
        uid = self.create(self.a, self.line, self.area)
        original = self.f.row(uid)
        with transaction(self.other):
            self.other.execute("""UPDATE equipements_mesure SET digue_id=?,
                geom_points=GeomFromText('MULTIPOINT(6 6)',2154) WHERE id=?""", (self.f.autre, self.a[1]))
        form = self.form(uid)
        self.assertNotIn(self.a, component_choices(self.db, self.parent))
        self.assertIn("historique", component_choices(self.db, self.parent, form[2].initial)[self.a])
        self.edit(form, values=dict(self.values, description='Entretien', quantite='2'),
                  photo_edits=([], [self.photo]))
        saved = self.f.row(uid)
        self.assertEqual(saved[:5], original[:5])
        self.assertNotEqual(saved[-1],original[-1])
        self.assertIsNone(saved[7])
        self.assertEqual(linked_sources(self.other, uid), form[2].initial)
        photo, = load_photos(self.other, 'prestations', uid)
        self.assertTrue((self.root/photo['storage_key']).is_file())
        self.edit(self.form(uid), photo_edits=([photo], [dict(id=photo['id'], values={'commentaire':'OK'})]))
        self.assertEqual(self.f.row(uid), saved)
        self.assertEqual(load_photos(self.other, 'prestations', uid)[0]['commentaire'], 'OK')

    def test_mixed_and_concurrent_sources(self):
        with self.assertRaisesRegex(ValueError, 'directement'):
            self.create(self.foreign)
        mixed = self.create(self.a, self.d)
        self.assertEqual(linked_contributors(self.other, mixed), {self.a, self.d})
        uid = self.create(self.a)
        form = self.form(uid)
        form[2].selected.add(self.b)
        form[2].contributors = form[2].selected.copy()
        with transaction(self.other):
            self.other.execute("UPDATE equipements_mesure SET geom_points=GeomFromText('MULTIPOINT(9 9)',2154) "
                               "WHERE id=?", (self.b[1],))
        with self.assertRaisesRegex(Conflit, 'source'):
            self.edit(form)
        form = self.form(uid)
        with transaction(self.other):
            self.other.execute("DELETE FROM prestations_objets WHERE prestation_id=?", (uid,))
            self.other.execute("""INSERT INTO prestations_objets(prestation_id,equipement_mesure_id,cree_par,cree_le,contribue_emprise)
                                SELECT ?,?,auteur,instant,1 FROM _ecriture""", (uid, self.a[1]))
            self.other.execute("UPDATE prestations SET designation=designation WHERE id=?", (uid,))
        with self.assertRaisesRegex(Conflit, 'prestation'):
            self.edit(form, values=dict(self.values, description='Refus'))
        with self.assertRaisesRegex(Conflit, 'associations'):
            self.edit((uid, self.form(uid)[1], form[2]), values=dict(self.values, description='Refus'))
        form = self.form(uid)
        with transaction(self.other):
            self.other.execute("UPDATE prestations SET description='Autre' WHERE id=?", (uid,))
        with self.assertRaises(Conflit):
            self.edit(form, values=dict(self.values, description='Refus'))
        self.verify(uid)

    def test_rollback_including_photo_after_invalid_capture(self):
        uid = self.create(self.a)
        form = self.form(uid)
        form[2].selected.add(self.b)
        form[2].contributors = form[2].selected.copy()
        before = self.other.execute('SELECT * FROM prestations WHERE id=?', (uid,)).fetchone()
        # Simuler un oubli de recapture après ajout, puis laisser la vraie garde de fermeture statuer.
        actual = LinkDraft.apply_links
        def wrong(draft, db, key):
            actual(draft, db, key)
            db.execute("UPDATE prestations SET geom=GeomFromText('POINT(9 9)',2154) WHERE id=?", (key,))
        with patch.object(LinkDraft, 'apply_links', wrong), self.assertRaisesRegex(sqlite3.IntegrityError, 'CHECK'):
            self.edit(form, values=dict(self.values, description='Annulé'), photo_edits=([], [self.photo]))
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(self.other.execute('SELECT * FROM prestations WHERE id=?', (uid,)).fetchone(), before)
        self.assertEqual(linked_sources(self.other, uid), form[2].initial)
        self.assertFalse(load_photos(self.other, 'prestations', uid))
        self.assertFalse([file for file in (self.root/'photos').rglob('*') if file.is_file()])
        self.verify(uid)

    def test_two_categories_one_geometry_and_identity(self):
        uid = self.create(self.a)
        with transaction(self.other):
            self.other.execute("UPDATE equipements_mesure SET geom_points=GeomFromText('MULTIPOINT(6 6)',2154) "
                               "WHERE id=?", (self.a[1],))
        previous = self.f.row(uid)
        form = self.form(uid)
        form[2].selected.update((self.d, self.e, self.line))
        self.edit(form)
        self.assertEqual(self.f.row(uid), previous)
        self.assertNotEqual(form[1], self.form(uid)[1])
        ids = linked_sources(self.other, uid)
        self.assertEqual(set(ids), form[2].selected)
        self.assertEqual(linked_contributors(self.other, uid), {self.a})
        form = self.form(uid)
        form[2].contributors = {self.d, self.e}
        with self.assertRaises(CapturePreview) as preview:
            self.edit(form, preview=True)
        self.assertEqual(preview.exception.row[1:], ('Mixte', 1, None, 100))
        self.assertEqual(linked_contributors(self.other, uid), {self.a})
        self.assertEqual(self.f.row(uid), previous)
        self.edit(form)
        self.verify(uid)
        self.assertEqual(linked_sources(self.other, uid), ids)
        self.assertEqual(linked_contributors(self.other, uid), {self.d, self.e})
        self.assertEqual(self.f.row(uid)[6], "Objets associés")
        form = self.form(uid)
        form[2].contributors.clear()
        form[2].replacement = "parent"
        self.edit(form)
        self.assertEqual(linked_sources(self.other, uid), ids)
        self.assertFalse(linked_contributors(self.other, uid))
        self.assertEqual(self.f.row(uid)[6], "Patrimoine de rattachement")
        previous = self.f.row(uid)
        form = self.form(uid)
        form[2].selected.remove(self.line)
        self.edit(form)
        self.assertEqual(self.f.row(uid), previous)

    def test_reprise_capture_propre_et_roles_conserves(self):
        with transaction(self.db):
            uid = self.f.prestation()
            self.f.link(uid,self.a[1])
            self.f.capture(uid)
        before = self.other.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?",(uid,)).fetchone()
        self.assertEqual(before[0],"PROPRE")
        form = self.form(uid)
        self.edit(form,values=dict(self.values,description="Correction descriptive"))
        self.assertEqual(self.other.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?",(uid,)).fetchone(),before)
        form = self.form(uid)
        form[2].contributors.clear()
        self.edit(form)
        self.assertEqual(self.other.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?",(uid,)).fetchone(),before)
        self.assertFalse(linked_contributors(self.other,uid))

    def test_links_without_contribution(self):
        for wkt, origin in ((None, "Patrimoine de rattachement"), ("POINT(8 8)", "Prestation")):
            draft = LinkDraft(self.db)
            draft.selected = {self.d, self.a}
            uid = insert_prestation(self.db, self.values, [self.parent], wkt, srid=2154, draft=draft)
            self.assertEqual(self.f.row(uid)[6], origin)
            self.assertFalse(linked_contributors(self.other, uid))
            self.assertEqual(set(linked_sources(self.other, uid)), draft.selected)
            form = self.form(uid)
            form[2].contributors = {self.line}
            with self.assertRaisesRegex(ValueError, 'associée'):
                self.edit(form)
            self.assertFalse(linked_contributors(self.other, uid))

    def test_link_conflict_without_change_to_capture(self):
        uid = self.create(self.a)
        form = self.form(uid)
        with transaction(self.other):
            self.other.execute("""INSERT INTO prestations_objets(prestation_id,desordre_id,cree_par,
                cree_le,contribue_emprise) SELECT ?,?,auteur,instant,0 FROM _ecriture""", (uid, self.d[1]))
        with self.assertRaisesRegex(Conflit, "associations"):
            self.edit(form, values=dict(self.values, description='Refus'))
        self.assertEqual(set(linked_sources(self.other, uid)), {self.a, self.d})
        self.verify(uid)
