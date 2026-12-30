"""Recherche 901 : proximité propre et identité unique, sans dépendance hydrographique."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gemapi_qgis.patrimony_spatial import candidate_query,resolve_candidates
from gemapi_qgis.record import TARGETS

class ProximityTests(unittest.TestCase):
    def test_indexed_prefilter_all_families(self):
        query=candidate_query('POINT(300 80)',500)
        self.assertEqual(query.count('ST_Distance('), len(TARGETS))
        for family in TARGETS:
            self.assertIn(f"f_table_name='{family}'", query)
        for column in ('geom_points','geom_lignes','geom_polygones'):
            self.assertIn(f"f_table_name='vegetation' AND f_geometry_column='{column}'",query)
        self.assertIn('o.geom_reference',query)
        for obsolete in ('digues_reperes','debut_fraction','fin_fraction','signature'):
            self.assertNotIn(obsolete,query)
        for radius in (-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError):candidate_query('POINT(0 0)',radius)
    def test_unique_objects_without_river_priority(self):
        rows=[('cours_eau','r'),('digues','d'),('digues','d'),('ah_sections','a'),('cheminements','c')]
        allowed,_=resolve_candidates(None,rows)
        self.assertEqual(allowed['cours_eau'],{'r'})
        self.assertEqual(allowed['digues'],{'d'})
        self.assertEqual(allowed['ah_sections'],{'a'})
        self.assertEqual(allowed['cheminements'],{'c'})
    def test_course_filter_is_explicit(self):
        query=candidate_query('POINT(0 0)',100,'00000000-0000-4000-8000-000000000001')
        self.assertEqual(query.count('ST_Distance('),1)
        self.assertIn('FROM zone CROSS JOIN cours_eau',query)
if __name__=='__main__':unittest.main()
