"""Contrats des références photographiques et des écritures communes."""
from contextlib import closing
import os
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from gemapi_qgis.management import load_prestation
from gemapi_qgis.photo_gallery import PAGE_SIZE, records
from gemapi_qgis.photo_paths import patrimonial_directory, resolve_reference
from gemapi_qgis.photo_records import METADATA, load_photos
from gemapi_qgis.record import FIELDS, delete_prestation, insert_prestation, update_prestation
from gemapi_qgis.report_data import build_report_query, prepare_rows
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.spatialite_operations import Conflit
from plugin.tools.demo_reference import demo_directory


class Medias(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.database = self.root / 'montagny.sqlite'
        shutil.copyfile(demo_directory() / 'montagny.sqlite', self.database)
        with closing(connect(self.database, readonly=True)) as reader:
            actor, = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
        self.db = connect(self.database, actor)
        self.addCleanup(self.db.close)
        self.reader = connect(self.database, 'Relecture', readonly=True)
        self.addCleanup(self.reader.close)
        self.source = next((demo_directory() / 'photos').glob('*.jpg'))
        row, links = load_prestation(self.db, self.db.execute('SELECT id FROM prestations LIMIT 1').fetchone()[0])
        self.values = dict(zip(FIELDS, [*row[1:5], row[15], *row[5:10], row[21], row[17], row[18]]))
        self.links = [(family, uid) for family, uid, name in links]
        self.geometry = row[10]

    def create(self, count):
        photos = [{'source': self.source, 'values': {'commentaire': f'Commentaire {index}'}} for index in range(count)]
        return insert_prestation(self.db, self.values, self.links, self.geometry, srid=2154,
                                 photos=photos, media_root=self.root)

    def update(self, uid, original, items):
        rev, = self.db.execute('SELECT date_modification FROM prestations WHERE id=?', (uid,)).fetchone()
        return update_prestation(self.db, uid, rev, self.values, self.values, self.links, self.links,
                                 self.geometry, self.geometry, srid=2154, photo_edits=(original, items),
                                 media_root=self.root)

    def test_order_pdf_and_file_conservation(self):
        for count in (0, 1, 2, 4):
            with self.subTest(count=count):
                uid = self.create(count)
                original = load_photos(self.reader, 'prestations', uid)
                self.assertEqual(len(original), count)
                self.assertEqual(original, sorted(original, key=lambda p: p['id']))
                self.assertTrue(all(p['date_photo'] is None for p in original))
                for photo in original:
                    reference = Path(photo['storage_key'])
                    self.assertEqual(reference.parent, Path(patrimonial_directory(self.reader, self.links[0], 'prestations')))
                    self.assertEqual(str(UUID(reference.stem)), reference.stem)
                    self.assertEqual((self.root / reference).read_bytes(), self.source.read_bytes())
                self.assertEqual(len({(self.root / photo['storage_key']).stat().st_ino for photo in original}), count)
                edits = [{'id': row['id'], 'values': {key: row[key] for key in METADATA}}
                         for row in reversed(original)]
                if count:
                    edits[0]['values'].update(commentaire='Premier au rapport', date_photo='2099-01-01')
                    self.assertTrue(self.update(uid, original, edits))
                    with self.assertRaises(Conflit):
                        self.update(uid, original, [])
                result = next(row for row in prepare_rows(
                    self.reader.execute(build_report_query({}, include_geometry=True)).fetchall()) if row['id'] == uid)
                self.assertEqual(result['photo_1_commentaire'], 'Premier au rapport' if count else None)
                self.assertEqual(bool(result['photo_2']), count > 1)
                revision, = self.db.execute('SELECT date_modification FROM prestations WHERE id=?', (uid,)).fetchone()
                if count:
                    with self.assertRaisesRegex(ValueError, 'références photographiques'):
                        delete_prestation(self.db, uid, revision)
                    self.update(uid, load_photos(self.reader, 'prestations', uid), [])
                    self.assertTrue(all((self.root / row['storage_key']).is_file() for row in original))
                delete_prestation(self.db, uid, revision)

    def test_historical_named_files_and_project_relocation(self):
        references = ('medias/digues/Digue fictive/Année 2020/Photo 1.jpg',
                      'photo/digues/ancienne.jpg', 'photos/prestations/ancienne.jpg', 'ancien.jpg')
        for reference in references:
            target = self.root / (reference if '/' in reference else f'photos/{reference}')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.source, target)
            self.assertEqual(resolve_reference(self.root, reference), target)
        moved = self.root / 'projet déplacé'
        moved.mkdir()
        for directory in ('medias', 'photo', 'photos'):
            (self.root / directory).rename(moved / directory)
        for reference in references:
            self.assertIsNone(resolve_reference(self.root, reference))
            self.assertEqual(resolve_reference(moved, reference).read_bytes(), self.source.read_bytes())
        (moved / 'medias' / 'sortie').symlink_to(self.source)
        self.assertIsNone(resolve_reference(moved, 'medias/sortie'))
        self.assertIsNone(resolve_reference(moved, 'medias/../photos/ancien.jpg'))

    def test_readonly_path_report_detects_shared_and_missing_files(self):
        from hashlib import sha256
        from scripts.auditer_chemins_photographiques import plan

        owner = self.create(0)
        name, missing = f'{uuid4()}.jpg', f'{uuid4()}.jpg'
        refs = (f'photo/{name}', f'photos/{name}', f'photo/{missing}')
        for directory in ('photo', 'photos'):
            (self.root / directory).mkdir()
        shutil.copyfile(self.source, self.root / refs[0])
        os.link(self.root / refs[0], self.root / refs[1])
        with transaction(self.db):
            self.db.executemany('INSERT INTO photos(prestation_id,storage_key) VALUES(?,?)',
                                [(owner, reference) for reference in refs])
        before = sha256(self.database.read_bytes()).hexdigest()
        rows = {row['actuel']: row for row in plan(self.reader, self.root)}
        digest = sha256(self.source.read_bytes()).hexdigest()
        for reference in refs[:2]:
            self.assertEqual(rows[reference]['sha256'], digest)
            self.assertIn('Fichier partagé entre plusieurs références.', rows[reference]['alertes'])
            self.assertIn('Collision entre destinations prévues.', rows[reference]['alertes'])
        self.assertIn('Fichier manquant ou lien symbolique.', rows[refs[2]]['alertes'])
        self.assertEqual(sha256(self.database.read_bytes()).hexdigest(), before)
        self.assertFalse((self.root / 'medias').exists())

    def test_effective_patrimonial_roots(self):
        from gemapi_qgis.spatialite import EDITION
        from gemapi_qgis.patrimoine import libelle_metier
        from gemapi_qgis.photo_paths import managed_photo, portable_designation

        roots = ('digues', 'cours_eau')
        for table in (*roots, 'milieux_naturels') if EDITION == 'gemapi' else roots:
            uid, designation = self.reader.execute(f'SELECT id,designation FROM {table} LIMIT 1').fetchone()
            expected = f'medias/{table}/{portable_designation(libelle_metier(designation))}'
            self.assertEqual(patrimonial_directory(self.reader, (table, uid), 'prestations'),
                             expected + '/prestations')
        storage, name = self.reader.execute(
            'SELECT s.id,a.designation FROM ah_stockage s JOIN ah a ON a.id=s.ah_id LIMIT 1').fetchone()
        self.assertEqual(patrimonial_directory(self.reader, ('ah_stockage', storage)),
                         f'medias/ah/{portable_designation(name)}/ah_stockage')
        fault, family, parent = self.reader.execute("""
            SELECT objet_id,parent_famille,parent_id FROM v_liens_patrimoine
            WHERE famille='desordres' LIMIT 1""").fetchone()
        self.assertEqual(patrimonial_directory(self.reader, ('desordres', fault)),
                         patrimonial_directory(self.reader, (family, parent), 'desordres'))
        self.assertEqual(portable_designation(' .. LPT1.jpg '), '_LPT1.jpg')
        self.assertEqual(portable_designation('École / Nord:1.'), 'École _ Nord_1')
        with self.assertRaises(ValueError):
            managed_photo(self.root, f'medias/digues/CON/{uuid4()}.jpg')

    def test_exclusivity_unique_reference_and_optional_path(self):
        parent = self.create(1)
        observation, = self.db.execute('SELECT id FROM observations LIMIT 1').fetchone()
        ref = load_photos(self.reader, 'prestations', parent)[0]['storage_key']
        for values in ((None, None), (observation, parent), (None, str(uuid4())), (str(uuid4()), None)):
            with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
                self.db.execute('INSERT INTO photos(observation_id,prestation_id) VALUES(?,?)', values)
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'photos.storage_key'), transaction(self.db):
            self.db.execute('INSERT INTO photos(observation_id,storage_key) VALUES(?,?)', (observation, ref))
        with transaction(self.db):
            self.db.executemany('INSERT INTO photos(observation_id,commentaire) VALUES(?,?)',
                                [(observation, 'Premier commentaire'), (observation, 'Deuxième commentaire')])
        self.assertEqual(self.reader.execute(
            'SELECT count(*) FROM photos WHERE observation_id=? AND storage_key IS NULL', (observation,)).fetchone(), (2,))
        self.update(parent, load_photos(self.reader, 'prestations', parent), [])
        self.assertTrue((self.root / ref).is_file())

    def test_rollback_of_parent_and_import(self):
        import_items = [{'source': self.source, 'values': {'date_photo': 'date invalide'}}]
        before = self.reader.execute('SELECT count(*) FROM prestations').fetchone()
        with self.assertRaises(sqlite3.IntegrityError):
            insert_prestation(self.db, self.values, self.links, self.geometry, srid=2154,
                              photos=import_items, media_root=self.root)
        self.assertEqual(self.reader.execute('SELECT count(*) FROM prestations').fetchone(), before)
        self.assertFalse(any(path.is_file() for path in (self.root / 'medias').rglob('*')))

    def test_import_never_overwrites_or_fills_a_reserved_path(self):
        parent = self.create(1)
        row, = load_photos(self.reader, 'prestations', parent)
        reserved = self.root / row['storage_key']
        witness = reserved.read_bytes()
        with patch('gemapi_qgis.surveillance_media.uuid4', side_effect=[uuid4(), UUID(row['id'])]):
            with self.assertRaisesRegex(ValueError, 'chemin photographique est déjà réservé'):
                self.create(1)
        self.assertEqual(reserved.read_bytes(), witness)
        reserved.unlink()
        with patch('gemapi_qgis.surveillance_media.uuid4', side_effect=[uuid4(), UUID(row['id'])]):
            with self.assertRaisesRegex(ValueError, 'chemin photographique est déjà réservé'):
                self.create(1)
        self.assertFalse(reserved.exists())
        orphan = uuid4()
        existing = reserved.with_name(f'{orphan}.jpg')
        existing.write_bytes(b'Fichier preexistant')
        with patch('gemapi_qgis.surveillance_media.uuid4', side_effect=[uuid4(), orphan]):
            with self.assertRaises(FileExistsError):
                self.create(1)
        self.assertEqual(existing.read_bytes(), b'Fichier preexistant')
        self.assertEqual(list(existing.parent.iterdir()), [existing])

    def test_direct_observations_and_gallery_pagination(self):
        from gemapi_qgis.form_catalog import FORM_SUPPORTS, FORM_TARGETS
        from gemapi_qgis.photo_records import PARENT_FIELDS, PHOTO_ORDER
        self.assertEqual(PARENT_FIELDS, {'prestations': 'prestation_id', 'observations': 'observation_id'})
        with transaction(self.db):
            self.db.execute('DELETE FROM photos')
            parents = {}
            for family in FORM_SUPPORTS['observations']:
                field = FORM_TARGETS[family].fk
                uid, = self.db.execute(f'SELECT id FROM {family} ORDER BY id LIMIT 1').fetchone()
                observation, = self.db.execute(f"INSERT INTO observations({field},date_observation) "
                                               "VALUES(?,'2026-03-15') RETURNING id", (uid,)).fetchone()
                photo, = self.db.execute("INSERT INTO photos(observation_id,designation) "
                                         "VALUES(?,?) RETURNING id", (observation, family)).fetchone()
                parents[family] = (uid, observation, photo)
            parent, observation, photo = parents['digues']
            component, = self.db.execute("SELECT id FROM reseaux_equipements WHERE digue_id IS NOT NULL LIMIT 1").fetchone()
            dike, = self.db.execute("SELECT digue_id FROM reseaux_equipements WHERE id=?", (component,)).fetchone()
            if dike != parent:
                # Vérifier aussi un lien réel enfant-parent, quelle que soit la digue de démonstration choisie.
                visit, = self.db.execute("INSERT INTO observations(digue_id,date_observation) "
                                         "VALUES(?,'2026-03-15') RETURNING id", (dike,)).fetchone()
                self.db.execute("INSERT INTO photos(observation_id) VALUES(?)", (visit,))
            self.db.executemany("INSERT INTO photos(observation_id,date_photo) VALUES(?,?)",
                                ((observation, '2026-03-16' if index % 2 else None) for index in range(540)))
            prestation, = self.db.execute("SELECT id FROM prestations LIMIT 1").fetchone()
            self.db.execute("INSERT INTO photos(prestation_id) VALUES(?)", (prestation,))
        for family, (uid, visit, key) in parents.items():
            total, page = records(self.reader, family, uid, 0)
            if family == 'digues':
                self.assertEqual(total, 541)
                received = []
                for offset in range(0, total, PAGE_SIZE):
                    count, rows = records(self.reader, family, uid, offset)
                    self.assertEqual(count, total)
                    self.assertLessEqual(len(rows), PAGE_SIZE)
                    received.extend(row[0] for row in rows)
                    self.assertTrue(all(row[5] == visit for row in rows))
                expected = self.reader.execute(f"SELECT id FROM photos WHERE observation_id=? ORDER BY {PHOTO_ORDER}",
                                               (visit,)).fetchall()
                self.assertEqual(received, [row[0] for row in expected])
                self.assertEqual(len(set(received)), total)
                self.assertTrue(any(row[2] is None for row in records(self.reader, family, uid, 528)[1]))
            else:
                self.assertEqual(total, 1)
                self.assertEqual([row[0] for row in page], [key])
            count, rows = records(self.reader, 'observations', visit, 0)
            self.assertEqual((count, rows), (total, page))
        self.assertEqual(records(self.reader, 'prestations', prestation, 0)[0], 1)
        self.assertEqual(records(self.reader, 'digues', str(uuid4()), 0), (0, []))

    def test_gallery_paginates_without_reading_files(self):
        parent = self.create(0)
        with transaction(self.db):
            self.db.executemany('INSERT INTO photos(prestation_id) VALUES(?)',
                                ((parent,) for _ in range(1, 2501)))
        total, first = records(self.reader, 'prestations', parent, 0)
        _, end = records(self.reader, 'prestations', parent, 2496)
        self.assertEqual((total, len(first), len(end)), (2500, PAGE_SIZE, 4))
        self.assertFalse({row[0] for row in first} & {row[0] for row in end})

    def test_gallery_scopes_and_secondary_associations(self):
        from tests.model.test_prestations_objets_912 import Fixture
        from gemapi_qgis.photo_gallery import categories
        fixture = Fixture(self.root / 'galeries.sqlite')
        self.addCleanup(fixture.db.close)
        db = fixture.db
        def photo(field, owner):
            return db.execute(f'INSERT INTO photos({field}) VALUES(?) RETURNING id', (owner,)).fetchone()[0]
        def observation(field, owner):
            return db.execute(f"INSERT INTO observations({field},date_observation) VALUES(?,'2026-03-15') RETURNING id", (owner,)).fetchone()[0]
        with transaction(db):
            component = fixture.objet('equipements_mesure', 'POINT(1 1)')
            disorder = fixture.objet('desordres', 'POINT(1 1)')
            child_disorder = fixture.objet('desordres', 'POINT(1 1)', parent=component, parent_fk='equipement_mesure_id')
            direct = observation('digue_id', fixture.digue)
            child = observation('equipement_mesure_id', component)
            visit = observation('desordre_id', disorder)
            child_visit = observation('desordre_id', child_disorder)
            p_direct = fixture.prestation()
            p_component = fixture.prestation(parent=component, fk='equipement_mesure_id')
            fixture.link(p_direct, component, contribute=0)
            direct_photo = photo('observation_id', direct)
            child_photo = photo('observation_id', child)
            disorder_photo = photo('observation_id', visit)
            child_disorder_photo = photo('observation_id', child_visit)
            direct_job_photo = photo('prestation_id', p_direct)
            child_job_photo = photo('prestation_id', p_component)
            db.executemany('INSERT INTO photos(observation_id) VALUES(?)', ((visit,) for _ in range(2500)))
        with closing(fixture.reader()) as reader:
            def ids(family, key, category=None):
                total, page = records(reader, family, key, 0, category)
                return total, {r[0] for r in page}
            self.assertEqual(ids('digues', fixture.digue, 'observations'), (1, {direct_photo}))
            self.assertEqual(ids('digues', fixture.digue, 'prestations'), (1, {direct_job_photo}))
            self.assertEqual(ids('equipements_mesure', component, 'observations'), (1, {child_photo}))
            self.assertEqual(ids('equipements_mesure', component, 'desordres'), (1, {child_disorder_photo}))
            self.assertEqual(ids('equipements_mesure', component, 'prestations'), (2, {direct_job_photo, child_job_photo}))
            self.assertEqual(ids('prestations', p_direct), (1, {direct_job_photo}))
            self.assertEqual(ids('observations', child_visit), (1, {child_disorder_photo}))
            total, first = records(reader, 'digues', fixture.digue, 0, 'desordres')
            _, last = records(reader, 'digues', fixture.digue, 2496, 'desordres')
            self.assertEqual((total, len(first), len(last)), (2501, 12, 5))
            self.assertTrue(all(row[5] == visit and row[7] == disorder for row in first + last))
            self.assertEqual(records(reader, 'desordres', disorder, 0), (total, first))
            self.assertFalse({row[0] for row in first} & {row[0] for row in last})
            self.assertFalse(categories('systemes'))
            self.assertFalse(categories('ah'))
            self.assertEqual([key for key, _ in categories('cours_eau')], ['prestations'])
