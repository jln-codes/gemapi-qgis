"""Contrats des références 907 et des écritures communes."""
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID, uuid4

from gemapi_qgis.management import load_prestation
from gemapi_qgis.photo_gallery import PAGE_SIZE, records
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
        self.db = connect(self.database, 'Qualification 907')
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
                self.assertEqual([photo['ordre'] for photo in original], list(range(1, count + 1)))
                for photo in original:
                    reference = Path(photo['storage_key'])
                    self.assertEqual(reference.parent, Path('photos'))
                    self.assertEqual(str(UUID(reference.stem)), reference.stem)
                    self.assertEqual((self.root / reference).read_bytes(), self.source.read_bytes())
                edits = [{'id': row['id'], 'values': {key: row[key] for key in METADATA}}
                         for row in reversed(original)]
                if count:
                    edits[0]['values']['commentaire'] = 'Premier au rapport'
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

    def test_exclusivity_and_reference_sharing(self):
        parent = self.create(1)
        observation, = self.db.execute('SELECT id FROM observations LIMIT 1').fetchone()
        ref = load_photos(self.reader, 'prestations', parent)[0]['storage_key']
        for values in ((None, None), (observation, parent), (None, str(uuid4())), (str(uuid4()), None)):
            with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
                self.db.execute('INSERT INTO photos(observation_id,prestation_id) VALUES(?,?)', values)
        with transaction(self.db):
            self.db.execute('INSERT INTO photos(observation_id,storage_key) VALUES(?,?)', (observation, ref))
        self.assertEqual(self.reader.execute('SELECT count(*) FROM photos WHERE storage_key=?', (ref,)).fetchone(), (2,))
        self.update(parent, load_photos(self.reader, 'prestations', parent), [])
        self.assertTrue((self.root / ref).is_file())

    def test_rollback_of_parent_and_import(self):
        import_items = [{'source': self.source, 'values': {'date_photo': 'date invalide'}}]
        before = self.reader.execute('SELECT count(*) FROM prestations').fetchone()
        with self.assertRaises(sqlite3.IntegrityError):
            insert_prestation(self.db, self.values, self.links, self.geometry, srid=2154,
                              photos=import_items, media_root=self.root)
        self.assertEqual(self.reader.execute('SELECT count(*) FROM prestations').fetchone(), before)
        self.assertFalse(list((self.root / 'photos').iterdir()))

    def test_gallery_paginates_without_reading_files(self):
        parent = self.create(0)
        with transaction(self.db):
            self.db.executemany('INSERT INTO photos(prestation_id,ordre) VALUES(?,?)',
                                ((parent, i) for i in range(1, 2501)))
        total, first = records(self.reader, 'prestations', parent, 0)
        _, end = records(self.reader, 'prestations', parent, 2496)
        self.assertEqual((total, len(first), len(end)), (2500, PAGE_SIZE, 4))
        self.assertFalse({row[0] for row in first} & {row[0] for row in end})
