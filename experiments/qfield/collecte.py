"""Construit les tables terrain et leur catalogue à partir de la seule démo livrée."""

from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

from osgeo import ogr, osr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plugin'))
from gemapi_qgis.assistant import OBJECT_QUERIES, REFERENCE_QUERIES, REFERENCES
from gemapi_qgis.record import FIELDS, POSITIONS, RIVES, TARGETS

DIMENSIONS = {
    'points': (ogr.wkbMultiPoint, 'Point'),
    'lignes': (ogr.wkbMultiLineString, 'Ligne'),
    'polygones': (ogr.wkbMultiPolygon, 'Surface'),
}
LOCATION = ('cours_eau', 'digues', 'ah_sections', 'ah_ouvrage')
REQUIRED = {'id', 'famille', 'parent_id', *REFERENCES.values(), 'date_debut', 'date_fin', 'capture_le'}
COLLECT_FIELDS = ('id', 'famille', 'parent_id', *FIELDS, 'capture_le')


def add_fields(layer, names):
    for name in names:
        field = ogr.FieldDefn(name, ogr.OFTReal if name == 'quantite' else ogr.OFTString)
        field.SetNullable(name not in REQUIRED)
        layer.CreateField(field)


def catalog_rows(source):
    for family, query in OBJECT_QUERIES.items():
        rows = list(source.execute(query))
        names = Counter((name, context) for _, name, context in rows)
        for uid, name, context in rows:
            label = name or TARGETS[family].label
            if context and family != 'ah_sections':
                label = f'{label} — {context}'
            if names[name, context] > 1:
                label = f'{label} · {uid[:8]}'
            yield family, uid, label


def create_store(folder):
    ogr.UseExceptions()
    gpkg = folder / 'collecte.gpkg'
    store = ogr.GetDriverByName('GPKG').CreateDataSource(str(gpkg))
    crs = osr.SpatialReference()
    crs.ImportFromEPSG(2154)
    for suffix, (kind, _) in DIMENSIONS.items():
        layer = store.CreateLayer(f'collecte_{suffix}', crs, kind, options=['GEOMETRY_NULLABLE=NO'])
        add_fields(layer, COLLECT_FIELDS)
    for table in ('catalogue', *REFERENCE_QUERIES):
        layer = store.CreateLayer(table, geom_type=ogr.wkbNone)
        add_fields(layer, ('famille', 'id', 'libelle') if table == 'catalogue' else ('id', 'libelle'))
    layer = store = None  # Ferme les tables avant d'ajouter leurs index et déclencheurs.

    with closing(sqlite3.connect(f'{(folder / "montagny.sqlite").as_uri()}?immutable=1', uri=True)) as source, closing(sqlite3.connect(gpkg)) as db, db:
        source.enable_load_extension(True)
        source.load_extension('mod_spatialite')
        source.create_function('concat_ws', -1, lambda sep, *args: sep.join(x for x in args if x))
        db.executemany('INSERT INTO catalogue(famille,id,libelle) VALUES(?,?,?)', catalog_rows(source))
        db.execute('CREATE UNIQUE INDEX catalogue_id ON catalogue(id)')
        for table, query in REFERENCE_QUERIES.items():
            db.executemany(f'INSERT INTO {table}(id,libelle) VALUES(?,?)',
                           ((uid, name) for uid, name, _ in source.execute(query)))
            db.execute(f'CREATE UNIQUE INDEX ref_{table}_id ON {table}(id)')
        for suffix in DIMENSIONS:
            table = f'collecte_{suffix}'
            db.execute(f'CREATE UNIQUE INDEX {table}_id ON {table}(id)')
            for event in ('INSERT', 'UPDATE'):
                checks = ["SELECT RAISE(ABORT,'Objet incompatible avec la famille') WHERE NOT EXISTS "
                          "(SELECT 1 FROM catalogue WHERE famille=NEW.famille AND id=NEW.parent_id);"]
                checks += [f"SELECT RAISE(ABORT,'Référence inconnue ({ref})') WHERE NOT EXISTS "
                           f"(SELECT 1 FROM {ref} WHERE id=NEW.{field});" for ref, field in REFERENCES.items()]
                checks += ["SELECT RAISE(ABORT,'Dates de prestation invalides') WHERE "
                           "date(NEW.date_debut,'+0 days') IS NOT NEW.date_debut OR "
                           "date(NEW.date_fin,'+0 days') IS NOT NEW.date_fin OR NEW.date_fin < NEW.date_debut;",
                           "SELECT RAISE(ABORT,'Horodatage de capture invalide') WHERE julianday(NEW.capture_le) IS NULL;"]
                db.execute(f'CREATE TRIGGER {table}_{event} BEFORE {event} ON {table} BEGIN ' + '\n'.join(checks) + ' END')
            # Un changement de famille peut masquer une valeur précédemment saisie.
            # Normaliser dans le brouillon empêche de la restaurer lors d'une réédition.
            for event in ('INSERT', 'UPDATE OF famille,position,rive'):
                operation = event.split()[0]
                db.execute(f'''CREATE TRIGGER {table}_position_{operation} AFTER {event} ON {table}
                    WHEN NEW.famille NOT IN {LOCATION!r}
                    AND (NEW.position IS NOT 'Indéfini' OR NEW.rive IS NOT 'Indéfinie')
                    BEGIN UPDATE {table} SET position='Indéfini',rive='Indéfinie' WHERE fid=NEW.fid; END''')
