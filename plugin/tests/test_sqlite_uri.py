"""SQLite URI encoding and connection modes, independent of QGIS providers."""
from contextlib import closing
from pathlib import Path, PurePosixPath, PureWindowsPath
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.sqlite_uri import sqlite_uri


class SQLiteURI(unittest.TestCase):
    def test_platform_encodings(self):
        tail = 'espace été Ω # %.sqlite'
        encoded = 'espace%20%C3%A9t%C3%A9%20%CE%A9%20%23%20%25.sqlite'
        self.assertEqual(sqlite_uri(PureWindowsPath('//server/share') / tail),
                         'file:////server/share/' + encoded + '?mode=ro')
        self.assertEqual(sqlite_uri(PureWindowsPath('J:/') / tail, 'rw'),
                         'file:///J:/' + encoded + '?mode=rw')
        path = PurePosixPath('/tmp') / tail
        self.assertEqual(sqlite_uri(path, 'rwc'), path.as_uri() + '?mode=rwc')
        for path in (PurePosixPath('relative.sqlite'), PureWindowsPath('J:relative.sqlite')):
            with self.assertRaises(ValueError):
                sqlite_uri(path)
        with self.assertRaises(ValueError):
            sqlite_uri(PurePosixPath('/tmp/f.sqlite'), 'rw&immutable=1')

    def test_modes(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'espace été Ω # %.sqlite'
            with self.assertRaises(sqlite3.OperationalError):
                sqlite3.connect(sqlite_uri(path, 'rw'), uri=True)
            self.assertFalse(path.exists())
            with closing(sqlite3.connect(sqlite_uri(path, 'rwc'), uri=True)) as db:
                db.execute('CREATE TABLE fiction(id INTEGER)')
                db.commit()
            with closing(sqlite3.connect(sqlite_uri(path), uri=True)) as db:
                with self.assertRaises(sqlite3.OperationalError) as error:
                    db.execute('INSERT INTO fiction VALUES(1)')
                self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_READONLY)
            with closing(sqlite3.connect(sqlite_uri(path, 'rw'), uri=True)) as db:
                db.execute('INSERT INTO fiction VALUES(1)')
                db.commit()
            with closing(sqlite3.connect(sqlite_uri(path), uri=True)) as db:
                self.assertEqual(db.execute('SELECT id FROM fiction').fetchall(), [(1,)])
