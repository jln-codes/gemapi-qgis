"""Experimental URI matrix on an explicitly authorized test directory."""
from contextlib import closing
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4
import sqlite3
import sys


parent = Path(sys.argv[1])
assert parent.is_absolute() and parent.is_dir()
root = parent / ('GEMAPI-WINDOWS-01B-' + uuid4().hex)
root.mkdir()
source = root / 'fictif espace été Ω # %.sqlite'
with closing(sqlite3.connect(source)) as db:
    db.execute('CREATE TABLE fiction (id INTEGER PRIMARY KEY, label TEXT)')
    db.execute("INSERT INTO fiction VALUES(1, 'fictif')")
    db.commit()
print('SQLite', sqlite3.sqlite_version)
with closing(sqlite3.connect(':memory:')) as db:
    print('ALLOW_URI_AUTHORITY', db.execute("SELECT sqlite_compileoption_used('ALLOW_URI_AUTHORITY')").fetchone()[0])
canonical = source.resolve(strict=True)
assert canonical.drive.startswith('\\\\'), 'This qualifier requires a real Windows share'
print('Network UNC after resolution:', canonical.drive.startswith('\\\\'))
for label, path in [('original', source), ('canonical', canonical), ('canonical reconstructed', Path(str(canonical)))]:
    for mode in ('ro', 'rw', 'rwc'):
        with closing(sqlite3.connect(sqlite_uri(path, mode), uri=True)) as db:
            assert db.execute('SELECT label FROM fiction WHERE id=1').fetchone() == ('fictif',)
            if mode == 'ro':
                try:
                    db.execute("UPDATE fiction SET label='interdit'")
                except sqlite3.OperationalError as error:
                    assert error.sqlite_errorcode == sqlite3.SQLITE_READONLY
                else:
                    raise AssertionError('ro writable')
            else:
                db.execute("UPDATE fiction SET label='fictif'")
                db.commit()
        print(label, mode, 'OK')
missing = root / 'missing.sqlite'
try:
    sqlite3.connect(sqlite_uri(missing.resolve(), 'rw'), uri=True)
except sqlite3.OperationalError:
    assert not missing.exists()
else:
    raise AssertionError('rw created missing file')
print('rw missing: refused without creation')
with closing(sqlite3.connect(sqlite_uri(missing.resolve(), 'rwc'), uri=True)) as db:
    db.execute('CREATE TABLE fiction(id INTEGER)')
    db.commit()
assert missing.is_file()
print('rwc missing: created')
print('PASS; fictional files retained in dedicated test folder')
