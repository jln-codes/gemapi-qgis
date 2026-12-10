"""Présélection R-tree et résolution hydrographique sur la base de démonstration."""

import os
from pathlib import Path
import unittest

from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsGeometry

from gemapi_qgis.patrimony_spatial import candidate_query, resolve_candidates
from gemapi_qgis.spatialite import connect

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
