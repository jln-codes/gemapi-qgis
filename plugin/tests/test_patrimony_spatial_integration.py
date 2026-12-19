"""Présélection R-tree et résolution hydrographique sur la base de démonstration."""

from contextlib import closing
import shutil
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsGeometry

from gemapi_qgis.patrimony_spatial import candidate_query, resolve_candidates
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance_data import PARENTS, save

ROOT = Path(__file__).resolve().parents[2]
DIST = demo_directory()


class SpatialCandidatesTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(DIST / "montagny.sqlite", "Recette", readonly=True)
        self.addCleanup(self.db.close)

    def test_indexed_candidates_match_direct_distance_calculation(self):
        course, point = self.db.execute("""SELECT id,AsWKT(ST_Line_Interpolate_Point(
                         ligne,.5),17) FROM _axes WHERE admissible ORDER BY id LIMIT 1""").fetchone()
        for radius in (0, 7, 300, 100000):
            proximity = self.db.executeSql(candidate_query(point, radius))
            indexed = {row[1] for row in proximity if row[0] == "cours_eau"}
            exact = {identifier for identifier, in self.db.execute("""SELECT id FROM cours_eau
                                     WHERE ST_Distance(geom,GeomFromText(?,2154))<=?""", (point, radius))}
            self.assertEqual(indexed, exact)
        rows = self.db.executeSql(candidate_query(point, 100000, course))
        self.assertTrue(any(row[1] == course for row in rows))
        self.assertTrue(all(row[1] == course if row[0] == "cours_eau" else row[3] == course
                            for row in rows))
        _, resolved = resolve_candidates(QgsGeometry.fromWkt(point), rows)
        self.assertIn(course, resolved)


    def test_surveillance_candidates_use_every_disorder_dimension_and_parent_scope(self):
        folder = TemporaryDirectory(dir=ROOT / 'audits')
        self.addCleanup(folder.cleanup)
        database = Path(folder.name) / 'montagny.sqlite'
        shutil.copyfile(DIST / 'montagny.sqlite', database)
        wkt = ('POINT(850000 6500000)', 'LINESTRING(850000 6500000,850010 6500010)',
               'POLYGON((850000 6500000,850010 6500000,850000 6500010,850000 6500000))',
               'MULTIPOINT((850000 6500000),(850030 6500030))')
        actor, = self.db.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
        with closing(connect(database, actor)) as writer:
            parent = ('digues', writer.execute('SELECT id FROM digues LIMIT 1').fetchone()[0])
            for geometry in wkt:
                save(writer, 'desordres', {'designation': geometry, 'date_debut':'2025-01-01'}, parent, geometry=QgsGeometry.fromWkt(geometry))
        self.db = connect(database, 'Relecture indépendante', readonly=True)
        self.addCleanup(self.db.close)
        forms = dict(self.db.execute(
            "SELECT GeometryType(geometry),AsText(ST_PointOnSurface(geometry)) "
            "FROM desordres WHERE designation LIKE '%850000%'"))
        self.assertEqual({'POINT', 'LINESTRING', 'POLYGON', 'MULTIPOINT'}, forms.keys())
        for kind, point in forms.items():
            with self.subTest(kind=kind):
                matches = self.db.executeSql(candidate_query(point, 500, families=(*PARENTS, 'desordres'), details=True))
                actual = {uid: distance for family, uid, _, distance in matches if family == 'desordres'}
                expected = dict(self.db.execute(
                    'SELECT id,ST_Distance(geometry, GeomFromText(?,2154)) AS distance '
                    'FROM desordres WHERE distance<=500', (point,)))
                self.assertEqual(actual, expected)
                self.assertTrue(actual)
                disorder_candidates = self.db.executeSql(candidate_query(point, 500, families=PARENTS))
                self.assertTrue({family for family, _ in disorder_candidates} <= PARENTS.keys())
