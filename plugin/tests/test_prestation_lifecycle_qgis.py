"""Navigation par UUID et suppression révisée sur une démonstration déplacée."""
from contextlib import closing
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from qgis.core import QgsApplication, QgsProject
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'plugin'))
from gemapi_app.plugin import resolve_map_prestation
from gemapi_app.management import load_prestation
from gemapi_app.record import delete_prestation
from gemapi_app.spatialite import connect, transaction
from gemapi_app.spatialite_operations import Conflit


class CyclePrestation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([],True)
        cls.app.initQgis()

    def test_actions_des_trois_vues_et_suppression_concurrente(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for name in ('legacy.sqlite','prestations_demo.qgz'):
                shutil.copyfile(ROOT/'demo'/name,path/name)
            project=QgsProject.instance()
            try:
                self.assertTrue(project.read(str(path/'prestations_demo.qgz')))
                with closing(connect(path/'legacy.sqlite','Agent',profile='prestations')) as db:
                    for name in ('prestations-points','prestations-lignes','prestations-polygones'):
                        layer=project.mapLayersByName(name)[0]
                        f=next(layer.getFeatures())
                        uid=resolve_map_prestation(project,layer.id(),f['id'])
                        row,links=load_prestation(db,uid)
                        self.assertEqual(len(links),1)
                        self.assertEqual(row[0],uid)
                        with self.assertRaises((ValueError,TypeError)):
                            resolve_map_prestation(project,layer.id(),str(f.id()))
                        with transaction(db):
                            db.execute("UPDATE prestations SET description='Révision' WHERE id=?",(uid,))
                        with self.assertRaises(Conflit):
                            delete_prestation(db,uid,row[18])
                        revision=db.execute('SELECT date_modification FROM prestations WHERE id=?',(uid,)).fetchone()[0]
                        delete_prestation(db,uid,revision)
                        with closing(connect(path/'legacy.sqlite','Lecture',readonly=True)) as other:
                            self.assertIsNone(other.execute('SELECT id FROM prestations WHERE id=?',(uid,)).fetchone())
            finally:
                project.clear()


if __name__ == '__main__':
    unittest.main()
