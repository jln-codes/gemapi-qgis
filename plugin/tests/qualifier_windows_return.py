"""Changed format-16 mission through an installed edition, fictional demo only."""
from contextlib import closing
import importlib
from pathlib import Path
import sys
import sqlite3
from uuid import uuid4

from qgis.core import QgsApplication


plugins, package, root = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
sys.path.insert(0, str(plugins))
module = lambda name: importlib.import_module(package + '.' + name)
app = QgsApplication([], False)
app.initQgis()
source = root / 'montagny.sqlite'
sp = module('spatialite')
with closing(sp.connect(source, readonly=True)) as db:
    actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
folder, receipt = module('terrain.package').prepare(source, root, root/('r'+uuid4().hex[:5]), actor)
with closing(sqlite3.connect(module('sqlite_uri').sqlite_uri(folder/'collecte.gpkg', 'rw'), uri=True)) as db:
    sp.load_spatialite(db)
    key, = db.execute('SELECT id FROM collecte_prestations LIMIT 1').fetchone()
    db.execute("UPDATE collecte_prestations SET designation='Retour fictif Windows',instant=? WHERE id=?",
               (sp.utc_now(), key))
    db.commit()
transfer = module('terrain.transfer')
plan = transfer.preview(source, root, folder, receipt)
assert not (plan.errors or plan.conflicts) and plan.steps, plan.summary()
transfer.integrate(source, root, folder, receipt, actor, plan)
with closing(sp.connect(source, readonly=True)) as db:
    assert db.execute('SELECT designation FROM prestations WHERE id=?',(key,)).fetchone() == ('Retour fictif Windows',)
    assert not db.execute('SELECT * FROM _ecriture').fetchall()
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
replay = transfer.preview(source, root, folder, receipt)
assert not (replay.errors or replay.conflicts or replay.steps), replay.summary()
print(package, 'changed mission integrated, independent integrity and idempotent replay OK', flush=True)
app.exitQgis()
