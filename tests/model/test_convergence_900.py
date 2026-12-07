"""Recette indépendante du catalogue installé, de ses référentiels et de son écriture."""
import argparse
from collections import Counter
from contextlib import closing
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import unittest
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.generer import build
from plugin.gemapi_qgis.spatialite import begin_context, connect, transaction

SPEC = ROOT / 'docs/modele-physique/lot08'
PROJECTIONS = (2154, *range(3942, 3951))
GEOMETRIES = ('GEOMETRY', 'POINT', 'LINESTRING', 'POLYGON', 'MULTIPOINT', 'MULTILINESTRING', 'MULTIPOLYGON')
SORTIE = None


def spatial_connection(path):
    db = sqlite3.connect(path, uri=True, isolation_level=None)
    db.enable_load_extension(True)
    try:
        db.load_extension('mod_spatialite')
    finally:
        db.enable_load_extension(False)
    return db


def contract(db, srid):
    """Installer exclusivement les déclarations documentaires dans le témoin en mémoire."""
    inventory = (SPEC / 'inventaire.md').read_text(encoding='utf-8')
    uuid_check = re.search(r'^CHECK\(length\(x\).*', inventory, re.M).group()
    tables, geometries = set(), {}
    for table, block in re.findall(r'^## (\w+)\n(.*?)(?=^## |\Z)', inventory, re.M | re.S):
        declarations = []
        for row in block.splitlines():
            if row.startswith('| `'):
                field, data_type, nullable, definition, geom_type, _ = row[2:-2].split(' | ')
                name = field.strip('`')
                declaration = definition.strip('`') if definition != '—' else ''
                declaration = re.sub(r'UUID\((\w+)\)', lambda m: re.sub(r'\bx\b', m[1], uuid_check), declaration)
                declarations.append(f'{name} {data_type} {declaration}')
                if geom_type != '—':
                    geometries[table, name] = GEOMETRIES.index(geom_type)
            elif row.startswith('- `'):
                declarations.append(row[3:-1].replace('ST_SRID(geom)=2154', f'ST_SRID(geom)={srid}'))
        db.execute(f'CREATE TABLE {table} ({",".join(declarations)}) STRICT')
        tables.add(table)
    return tables, geometries


def unique_keys(db, table):
    return sorted(tuple(col[2] for col in db.execute(f'PRAGMA index_info("{name}")'))
                  for _, name, unique, origin, _ in db.execute(f'PRAGMA index_list("{table}")')
                  if unique and origin != 'pk')


def table_definition(db, table):
    return db.execute('SELECT sql FROM sqlite_schema WHERE type=? AND name=?', ('table', table)).fetchone()[0]


def constraint_expressions(sql):
    """SQLite n’expose pas les CHECK dans un PRAGMA. Extraire leurs jetons, littéraux compris."""
    tokens = re.findall(r"'(?:''|[^'])*'|\w+|[^\s]", sql)
    checks = []
    for index, token in enumerate(tokens):
        if token.upper() != 'CHECK':
            continue
        depth = 0
        for stop in range(index + 1, len(tokens)):
            depth += int(tokens[stop] == '(') - int(tokens[stop] == ')')
            if depth == 0:
                checks.append(tuple(tokens[index + 1:stop + 1]))
                break
    return Counter(checks)


def seeds():
    document = (SPEC / 'referentiels.md').read_text(encoding='utf-8')
    for table, size, block in re.findall(r'^## (\w+) \((\d+)\)\n(.*?)(?=^## |\Z)', document, re.M | re.S):
        # Enlever les séparateurs Markdown sans rogner les espaces des valeurs.
        fields, *rows = [line[2:-2].split(' | ') for line in block.splitlines() if line.startswith('| ')]
        assert len(rows) == int(size)
        yield table, fields, sorted(tuple(None if value == 'NULL' else value for value in row) for row in rows)


class Convergence900(unittest.TestCase):
    maxDiff = 5000

    def compare_schema(self, db, reference, srid):
        tables, geometries = contract(reference, srid)
        strict = {name for _, name, kind, _, _, flag in db.execute('PRAGMA table_list') if flag and kind == 'table'}
        self.assertEqual(strict, tables)
        self.assertEqual(len(tables), 49)
        self.assertEqual(db.execute('PRAGMA application_id').fetchone(), (1195724097,))
        self.assertEqual(db.execute('PRAGMA user_version').fetchone(), (900,))
        counts = Counter()
        for table in sorted(tables):
            with self.subTest(table=table):
                fields = db.execute(f'PRAGMA table_xinfo({table})').fetchall()
                self.assertEqual(fields, reference.execute(f'PRAGMA table_xinfo({table})').fetchall())
                foreign = sorted(db.execute(f'PRAGMA foreign_key_list({table})'))
                self.assertEqual(foreign, sorted(reference.execute(f'PRAGMA foreign_key_list({table})')))
                keys = unique_keys(db, table)
                self.assertEqual(keys, unique_keys(reference, table))
                installed = table_definition(db, table)
                expected = table_definition(reference, table)
                checks = constraint_expressions(installed)
                self.assertEqual(checks, constraint_expressions(expected))
                for pattern in [r'\bDEFERRABLE\s+INITIALLY\s+DEFERRED\b', r'(?<!IS )\bNOT NULL\b']:
                    self.assertEqual(len(re.findall(pattern, installed, re.I)), len(re.findall(pattern, expected, re.I)))
                counts.update(columns=len(fields), pk=sum(bool(row[5]) for row in fields), fk=len(foreign),
                              checks=sum(checks.values()), unique=len(keys), explicit_not_null=len(re.findall(r'(?<!IS )\bNOT NULL\b', installed)))
                writable = [row[1] for row in fields if not row[6]]
                # Préparer les trois instructions force SQLite à résoudre NEW/OLD dans les déclencheurs.
                for query in [f'INSERT INTO {table} DEFAULT VALUES', f'DELETE FROM {table}',
                              f'UPDATE {table} SET ' + ','.join(f'{name}={name}' for name in writable)]:
                    db.execute('EXPLAIN ' + query).fetchall()
        self.assertEqual(counts, dict(columns=454, pk=48, fk=112, checks=248, unique=22, explicit_not_null=133))
        geo_rows = list(db.execute('SELECT f_table_name,f_geometry_column,geometry_type,coord_dimension,srid,spatial_index_enabled FROM geometry_columns'))
        self.assertEqual({(table, field): kind for table, field, kind, *_ in geo_rows}, geometries)
        self.assertEqual(len(geo_rows), 23)
        for table, field, _, dimension, code, indexed in geo_rows:
            self.assertEqual((dimension, code), (2, srid))
            self.assertEqual(bool(indexed), table not in ('_qgis_types', 'contour_administratif', 'bassin_hydrographique'))
            if indexed:
                rtree = db.execute('SELECT sql FROM sqlite_schema WHERE name=?', (f'idx_{table}_{field}',)).fetchone()
                self.assertIn('USING rtree', rtree[0])
        self.assertEqual(db.execute('SELECT auth_srid FROM spatial_ref_sys WHERE lower(auth_name)=? AND srid=?', ('epsg', srid)).fetchall(), [(srid,)])
        views = list(db.execute('SELECT view_name,view_geometry,view_rowid,read_only FROM views_geometry_columns'))
        self.assertGreaterEqual(len(views), 29)
        for view, field, rowid, readonly in views:
            db.execute(f'SELECT {field},{rowid} FROM {view} LIMIT 1').fetchall()
            self.assertEqual(readonly, 1)
        reference_rows = list(seeds())
        self.assertEqual(len(reference_rows), 21)
        self.assertEqual(sum(len(rows) for _, _, rows in reference_rows), 259)
        for table, fields, rows in reference_rows:
            # CAST préserve la distinction NULL/texte et les espaces significatifs.
            expressions = ', '.join(f'CAST({field} AS TEXT)' for field in fields)
            self.assertEqual(sorted(db.execute(f'SELECT {expressions} FROM {table}')), rows, table)
        for table in tables - {t for t, _, _ in reference_rows}:
            self.assertEqual(db.execute(f'SELECT count(*) FROM {table}').fetchone(), (0,), table)
        self.assertEqual(db.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
        self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def exercise(self, path, srid):
        with closing(connect(path, 'Qualification 08B')) as db, closing(spatial_connection(path.as_uri() + '?mode=ro')) as reader:
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'Connexion GEMAPI'):
                db.execute("INSERT INTO systemes(libelle) VALUES('Sans contexte')")
            db.execute('BEGIN IMMEDIATE')
            begin_context(db)
            with self.assertRaises(sqlite3.IntegrityError):
                db.commit()
            db.rollback()
            with transaction(db):
                def insert(table, **values):
                    columns = ','.join(values)
                    placeholders = ','.join('?' for _ in values)
                    return db.execute(f'INSERT INTO {table}({columns}) VALUES ({placeholders}) RETURNING id', tuple(values.values())).fetchone()[0]

                se = insert('systemes', libelle='Système de contrôle')
                line = db.execute("SELECT GeomFromText('LINESTRING(700000 6600000,700050 6600000)',?)", (srid,)).fetchone()[0]
                digue = insert('digues', nom='Digue de contrôle', systeme_endiguement_id=se, geom=line)
                ah = insert('ah', nom='Aménagement de contrôle')
                ouvrage = insert('ah_ouvrage', ah_id=ah, geom=line)
                role = db.execute('SELECT id FROM types_structure ORDER BY id LIMIT 1').fetchone()[0]
                structure = insert('structures_constitutives', type_structure_id=role, digue_id=digue)
                with self.assertRaises(sqlite3.IntegrityError):
                    insert('structures_constitutives', type_structure_id=role)
                with self.assertRaises(sqlite3.IntegrityError):
                    insert('structures_constitutives', type_structure_id=role, digue_id=digue, ah_ouvrage_id=ouvrage)
                with self.assertRaises(sqlite3.IntegrityError):
                    insert('desordres', digue_id=digue, structure_id=structure)
                with self.assertRaises(sqlite3.IntegrityError):
                    insert('observations', date_observation='2026-01-01', digue_id=digue, structure_id=structure)
                with self.assertRaises(sqlite3.IntegrityError):
                    insert('parties_physiques', type_partie_id='BERGE', digue_id=str(uuid4()))
                ident = insert('ouvrages_particuliers', designation='Autonome')
                observation = insert('observations', date_observation='2026-01-01', ouvrage_particulier_id=ident)
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute('DELETE FROM ouvrages_particuliers WHERE id=?', (ident,))
                self.assertEqual(reader.execute('SELECT count(*) FROM structures_constitutives').fetchone(), (0,))
            wrong_srid = 3946 if srid == 2154 else 2154
            wrong = db.execute("SELECT SetSRID(?,?)", (line, wrong_srid)).fetchone()[0]
            with self.assertRaises(sqlite3.IntegrityError):
                with transaction(db):
                    insert('digues', nom='SCR incorrect', systeme_endiguement_id=se, geom=wrong)
            self.assertEqual(reader.execute('SELECT version,modifie_par FROM structures_constitutives WHERE id=?', (structure,)).fetchone(), (1, 'Qualification 08B'))
            self.assertEqual(reader.execute('SELECT ouvrage_particulier_id FROM observations WHERE id=?', (observation,)).fetchone(), (ident,))
            with transaction(db):
                old = db.execute('SELECT date_modification FROM structures_constitutives WHERE id=?', (structure,)).fetchone()[0]
                db.execute("UPDATE structures_constitutives SET commentaire='Renseigné' WHERE id=?", (structure,))
            version, updated = reader.execute('SELECT version,date_modification FROM structures_constitutives WHERE id=?', (structure,)).fetchone()
            self.assertEqual(version, 2)
            self.assertGreater(updated, old)
            # Tester l'échéance au COMMIT : l'insertion elle-même doit réussir.
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'FOREIGN KEY'):
                with transaction(db):
                    prestation = dict(type_prestation_id=db.execute('SELECT id FROM types_prestations LIMIT 1').fetchone()[0],
                                      statut_id=db.execute('SELECT id FROM statuts_prestations LIMIT 1').fetchone()[0],
                                      prestataire_id=insert('prestataires', nom='Témoin'), technicien_id=insert('techniciens', nom='Témoin'),
                                      date_debut='2026-01-01', date_fin='2026-01-01', origine_mesures='Prestation',
                                      capture_le='2026-01-01T10:00:00Z', geom=line)
                    insert('prestations', **prestation)
                    self.assertEqual(db.execute('SELECT count(*) FROM prestations').fetchone(), (1,))
            self.assertEqual(reader.execute('SELECT count(*) FROM prestations').fetchone(), (0,))
            self.assertEqual(reader.execute('SELECT count(*) FROM _ecriture').fetchone(), (0,))

        # SpatiaLite réalise des opérations temporaires pour CheckSpatialIndex.
        # Tester la copie éditée avec une connexion indépendante ouverte en lecture/écriture.
        with closing(spatial_connection(path.as_uri() + '?mode=rw')) as inspector:
            indexed = inspector.execute('SELECT f_table_name,f_geometry_column FROM geometry_columns WHERE spatial_index_enabled=1')
            for table, field in indexed:
                self.assertEqual(inspector.execute('SELECT CheckSpatialIndex(?,?)', (table, field)).fetchone(), (1,))

    def test_ten_databases(self):
        parent = ROOT / 'audits/GEMAPI-CONVERGENCE-C1/controle'
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as temporary:
            directory = SORTIE or Path(temporary)
            for srid in PROJECTIONS:
                with self.subTest(srid=srid):
                    path = build(directory / f'EPSG-{srid}.sqlite', srid=srid)
                    with closing(spatial_connection(path.as_uri() + '?mode=ro')) as reader, closing(spatial_connection(':memory:')) as reference:
                        self.compare_schema(reader, reference, srid)
                    working = Path(temporary) / f'essai-{srid}.sqlite'
                    shutil.copyfile(path, working)
                    self.exercise(working, srid)
                    print(f'EPSG:{srid} vérifié', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sortie', type=Path, help='Nouveau dossier où conserver les dix bases vierges qualifiées')
    args, unittest_args = cli.parse_known_args()
    if args.sortie:
        SORTIE = args.sortie.resolve()
        SORTIE.mkdir(parents=True)
    unittest.main(argv=[sys.argv[0], *unittest_args])
