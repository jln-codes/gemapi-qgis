"""Contrôler le modèle administratif installé, ses agrégats et ses coûts de lecture."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
from statistics import median
import sys
import tempfile
from time import perf_counter
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.generer import build
from plugin.gemapi_qgis.spatialite import connect, transaction

COMPONENTS = ('digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage')
SECONDARY = ('parties_physiques', 'structures_constitutives', 'ouvrages_hydrauliques',
             'ouvrages_particuliers', 'equipements_mesure', 'cheminements', 'vegetation')
FAMILIES = (*COMPONENTS, 'troncons_virtuels', *SECONDARY, 'desordres', 'observations', 'prestations')
AREA = "SELECT coalesce(sum(surface_ha),0) FROM ah_stockage WHERE ah_id=?"
COUNTS = """SELECT composante,composante_id,famille,count(DISTINCT objet_id)
            FROM v_patrimoine_administratif WHERE unite=? AND unite_id=?
            GROUP BY composante,composante_id,famille"""


def reconcile(db):
    """Résoudre chaque ligne vers le haut, depuis ses FK et le catalogue des tables."""
    owners = {(table, uid): (table, uid) for table in ('systemes', 'ah')
              for uid, in db.execute(f'SELECT id FROM {table}')}
    expected = set()
    for family in FAMILIES:
        fks = [(row[2], row[3]) for row in db.execute(f'PRAGMA foreign_key_list({family})')
               if row[2] in ('systemes', 'ah', *FAMILIES)]
        assert fks
        for uid, *refs in db.execute(f"SELECT id,{','.join(column for _, column in fks)} FROM {family}"):
            known = [owners[(table, ref)] for (table, _), ref in zip(fks, refs) if (table, ref) in owners]
            if not known:
                continue
            assert len(known) == 1
            component = known[0] + (family, uid) if family in COMPONENTS else known[0]
            owners[(family, uid)] = component
            expected.add((*component, family, uid))
    actual = db.execute('SELECT * FROM v_patrimoine_administratif').fetchall()
    assert len(actual) == len(expected) and set(actual) == expected
    expected_links = {(m[1], m[5]) for m in expected if m[0] == 'ah' and m[4] == 'prestations'}
    assert expected_links == set(db.execute('SELECT ah_id,prestation_id FROM prestations__ah'))
    return len(expected)


def storage_crs(path, srid, *, modele=903):
    build(path, srid=srid)
    with closing(connect(path, 'Recette')) as writer, closing(connect(path, 'Lecture', readonly=True)) as reader:
        source, target, first, second = [str(uuid4()) for _ in range(4)]
        square = 'POLYGON((0 0,100 0,100 100,0 100,0 0))'
        if modele == 904:
            for table in ('contour_administratif', 'bassin_hydrographique'):
                with transaction(writer):
                    writer.execute(f'INSERT INTO {table}(id,geom) VALUES(1,CastToMultiPolygon(GeomFromText(?,?)))',
                                   (square, srid))
                    assert not reader.execute(f'SELECT id FROM {table}').fetchall()
                assert reader.execute(f'SELECT surface_km2 FROM {table}').fetchall() == [(0.01,)]
                with transaction(writer):
                    writer.execute(f"""UPDATE {table} SET nom='Contour témoin',
                        geom=GeomFromText('MULTIPOLYGON(((0 0,200 0,200 200,0 200,0 0)))',?)""", (srid,))
                assert reader.execute(f'SELECT nom,surface_km2 FROM {table}').fetchall() == [('Contour témoin', 0.04)]
        with transaction(writer):
            writer.executemany("INSERT INTO ah(date_debut,id,nom) VALUES('2024-01-01',?,'AH de recette')", [(source,), (target,)])
        assert not reader.execute('SELECT * FROM v_patrimoine_administratif').fetchall()
        with transaction(writer):
            writer.executemany("""INSERT INTO ah_stockage(date_debut,id,nom,ah_id,geom)
                VALUES('2024-01-01',?,'Stockage',?,GeomFromText(?,?))""",
                [(uid, source, square, srid) for uid in (first, second)])
            assert writer.execute(AREA, (source,)).fetchone() == (2,)
            assert reader.execute(AREA, (source,)).fetchone() == (0,)
            if modele == 904:
                assert writer.execute('SELECT surface_m2,surface_ha,surface_km2 FROM v_ah_surfaces WHERE ah_id=?',
                                      (source,)).fetchone() == (20000, 2, 0.02)
                assert writer.execute('SELECT surface_m2,surface_ha,surface_km2 FROM ah_stockage WHERE id=?',
                                      (first,)).fetchone() == (10000, 1, 0.01)
        assert reader.execute(AREA, (source,)).fetchone() == (2,)
        assert reconcile(reader) == 2
        with transaction(writer):
            writer.execute('UPDATE ah_stockage SET geom=GeomFromText(?,?), ah_id=? WHERE id=?',
                           ('POLYGON((0 0,200 0,200 100,0 100,0 0))', srid, target, first))
            query = 'SELECT unite_id FROM v_patrimoine_administratif WHERE objet_id=?'
            assert writer.execute(query, (first,)).fetchall() == [(target,)]
            assert reader.execute(query, (first,)).fetchall() == [(source,)]
        assert reader.execute(AREA, (source,)).fetchone() == (1,)
        assert reader.execute(AREA, (target,)).fetchone() == (2,)
        assert reader.execute(query, (first,)).fetchall() == [(target,)]
        try:
            with transaction(writer):
                writer.execute('DELETE FROM ah_stockage WHERE id=?', (first,))
                assert writer.execute(AREA, (target,)).fetchone() == (0,)
                raise RuntimeError('annulation de recette')
        except RuntimeError as err:
            assert str(err) == 'annulation de recette'
        assert reader.execute(AREA, (target,)).fetchone() == (2,)
        with transaction(writer):
            writer.execute('DELETE FROM ah_stockage WHERE id=?', (first,))
            writer.execute("INSERT INTO observations(ah_stockage_id,date_observation) VALUES(?,'2026-01-01')", (second,))
        assert reader.execute(AREA, (target,)).fetchone() == (0,)
        if modele == 904:
            assert reader.execute('SELECT surface_m2,surface_ha,surface_km2 FROM v_ah_surfaces WHERE ah_id=?',
                                  (target,)).fetchone() == (0, 0, 0)
            with transaction(writer):
                writer.execute("UPDATE ah_stockage SET nom='Nouveau libellé' WHERE id=?", (second,))
            assert reader.execute('SELECT nom,surface_m2,surface_ha,surface_km2 FROM ah_stockage WHERE id=?',
                                  (second,)).fetchone() == ('Nouveau libellé', 10000, 1, 0.01)
        assert reader.execute('SELECT urgence_id FROM observations').fetchone() == ('RefUrgence:99',)
        for sql in ('UPDATE observations SET urgence_id=NULL', 'UPDATE ah_stockage SET surface_ha=0'):
            try:
                with transaction(writer):
                    writer.execute(sql)
            except sqlite3.DatabaseError:
                pass
            else:
                raise AssertionError(sql)
        assert reconcile(reader) == 2
        assert reader.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not reader.execute('PRAGMA foreign_key_check').fetchall()


def benchmark(db, params):
    measured = []
    for _ in range(8):
        start = perf_counter()
        counts = db.execute(COUNTS, params).fetchall()
        measured.append((perf_counter() - start) * 1000)
    return dict(mediane_ms=round(median(measured[1:]), 2), lignes=sum(row[-1] for row in counts))


def qualify(demo, results):
    results.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=results.parent) as tmp:
        folder = Path(tmp)
        for srid in (2154, *range(3942, 3951)):
            storage_crs(folder / f'{srid}.sqlite', srid)
        path = folder / 'volume.sqlite'
        shutil.copyfile(demo, path)
        with closing(connect(path, 'Recette')) as db:
            sqlite, spatialite = db.execute('SELECT sqlite_version(),spatialite_version()').fetchone()
            report = dict(sqlite=sqlite, spatialite=spatialite, scr=10, membres_montagny=reconcile(db))
            system, digue = db.execute('SELECT systeme_endiguement_id,id FROM digues ORDER BY id LIMIT 1').fetchone()
            ah, stockage = db.execute('SELECT ah_id,id FROM ah_stockage ORDER BY id LIMIT 1').fetchone()
            report['montagny'] = {table: benchmark(db, (table, uid)) for table, uid in [('systemes', system), ('ah', ah)]}
            with transaction(db):
                for parent, key in [('ah_stockage_id', stockage), ('digue_id', digue)]:
                    db.executemany(f"INSERT INTO observations({parent},date_observation) VALUES(?,'2026-01-01')",
                                   ((key,) for _ in range(5000)))
            report['membres_synthetiques'] = reconcile(db)
            report['montagny_plus_10000_observations'] = {
                table: benchmark(db, (table, uid)) for table, uid in [('systemes', system), ('ah', ah)]}
    results.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    parser.add_argument('resultats', type=Path)
    args = parser.parse_args()
    qualify(args.database, args.resultats)
