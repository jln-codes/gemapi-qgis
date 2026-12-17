"""Vérifier sur une copie de Montagny les limites de l'écriture de rattachement."""
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from gemapi_qgis.linked_objects import (SUPPORTS, change_parent,
                                       linked_record, parent_values, revision_field)
from gemapi_qgis.patrimoine import descendants
from gemapi_qgis.record import TARGETS
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.spatialite_operations import Conflit
from plugin.tools.demo_reference import demo_directory


class ReparentTests(unittest.TestCase):
    def setUp(self):
        source = demo_directory() / 'montagny.sqlite'
        folder = TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / 'audits')
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / source.name
        shutil.copyfile(source, path)
        self.reader = connect(path, readonly=True)
        self.addCleanup(self.reader.close)
        author, = self.reader.execute(
            'SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1').fetchone()
        self.writer = connect(path, author)
        self.addCleanup(self.writer.close)

    def snapshot(self, table, uid):
        return self.reader.execute(f'SELECT * FROM {table} WHERE id=?', (uid,)).fetchone()

    def target(self, family, excluded=None):
        return self.reader.execute(f'SELECT id FROM {family} WHERE id IS NOT ? ORDER BY id LIMIT 1',
                                   (excluded,)).fetchone()[0]

    def protected(self, table, uid):
        ignored = {revision_field(table), 'date_modification', 'modifie_par',
                   *(TARGETS[family].fk for family in SUPPORTS[table])}
        columns = [row[1] for row in self.reader.execute(f'PRAGMA table_xinfo({table})') if row[1] not in ignored]
        return self.reader.execute(f'SELECT {",".join(columns)} FROM {table} WHERE id=?', (uid,)).fetchone()

    def children(self, table, uid):
        return {member.objet: self.snapshot(*member.objet)
                for member in descendants(self.reader, (table, uid))}

    def test_move_each_family_and_keep_other_values(self):
        for table, allowed in SUPPORTS.items():
            with self.subTest(table=table):
                uid = self.target(table)
                original = linked_record(self.reader, table, uid)
                before, children = self.protected(table, uid), self.children(table, uid)
                previous = parent_values(table, original)
                family = next(f for f in allowed if previous is None or f != previous[0])
                proposed = (family, self.target(family))
                self.assertTrue(change_parent(self.writer, table, uid, original['revision'], previous, proposed))
                moved = linked_record(self.reader, table, uid)
                self.assertEqual(parent_values(table, moved), proposed)
                self.assertEqual(1, sum(moved[TARGETS[f].fk] is not None for f in allowed))
                self.assertEqual(before, self.protected(table, uid))
                self.assertEqual(children, self.children(table, uid))
                self.assertNotEqual(original['revision'], moved['revision'])
                same_family = (family, self.target(family, proposed[1]))
                self.assertTrue(change_parent(self.writer, table, uid, moved['revision'], proposed, same_family))
                self.assertEqual(same_family, parent_values(table, linked_record(self.reader, table, uid)))
        self.assertEqual(self.reader.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_noop_invalid_missing_and_conflict(self):
        table = 'parties_physiques'
        uid = self.target(table)
        record = linked_record(self.reader, table, uid)
        previous = parent_values(table, record)
        snapshot = self.snapshot(table, uid)
        changes = self.writer.total_changes
        self.assertFalse(change_parent(self.writer, table, uid, record['revision'], previous, previous))
        self.assertEqual(changes, self.writer.total_changes)
        for invalid in [('sites_terrestres', self.target('sites_terrestres')), ('digues', 'parent absent')]:
            with self.assertRaises(ValueError):
                change_parent(self.writer, table, uid, record['revision'], previous, invalid)
        self.assertEqual(snapshot, self.snapshot(table, uid))
        with transaction(self.writer):
            self.writer.execute('UPDATE parties_physiques SET commentaire=? WHERE id=?', ('Autre auteur', uid))
        snapshot = self.snapshot(table, uid)
        with self.assertRaises(Conflit):
            change_parent(self.writer, table, uid, record['revision'], previous, ('digues', self.target('digues')))
        self.assertEqual(snapshot, self.snapshot(table, uid))

    def test_relative_location_constraints(self):
        for table in (*SUPPORTS, 'desordres', 'prestations'):
            uid = self.target(table)
            columns = {r[1] for r in self.reader.execute(f'PRAGMA table_info({table})')}
            for column in columns & {'cote_id', 'position_id', 'rive_id'}:
                for invalid in (None, 'Référence absente'):
                    with self.subTest(table=table, column=column, invalid=invalid):
                        with self.assertRaises(sqlite3.IntegrityError), transaction(self.writer):
                            self.writer.execute(f'UPDATE {table} SET {column}=? WHERE id=?', (invalid, uid))
        uid, = self.reader.execute('SELECT id FROM prestations WHERE cours_eau_id IS NULL LIMIT 1').fetchone()
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.writer):
            self.writer.execute("UPDATE prestations SET rive_id='RefRive:1' WHERE id=?", (uid,))
        self.assertEqual(self.reader.execute('SELECT rive_id FROM prestations WHERE id=?', (uid,)).fetchone(),
                         ('RefRive:99',))

    def test_no_secondary_object_can_lose_its_parent(self):
        for table, allowed in SUPPORTS.items():
            with self.subTest(table=table):
                uid = self.target(table)
                before = self.snapshot(table, uid)
                assignments = ','.join(TARGETS[family].fk + '=NULL' for family in allowed)
                with self.assertRaises(sqlite3.IntegrityError), transaction(self.writer):
                    self.writer.execute(f'UPDATE {table} SET {assignments} WHERE id=?', (uid,))
                self.assertEqual(self.snapshot(table, uid), before)
