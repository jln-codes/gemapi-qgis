"""Indicateurs QGIS comparés aux calculs physiques 906 et à _axes."""
from pathlib import Path
from contextlib import closing
import shutil,tempfile,unittest
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri,QgsGeometry,QgsExpression
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.project_template import project_bytes
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.form_layout import HYDRO_FIELDS

ROOT=Path(__file__).resolve().parents[2]
class HydroForm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance() or QgsApplication([],False);cls.app.initQgis()

    def test_indicators_match_model_and_invalidation(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'audits') as temp:
            folder=Path(temp);database=folder/'montagny.sqlite';shutil.copyfile(demo_directory()/'montagny.sqlite',database)
            qgz=folder/'projet.qgz';qgz.write_bytes(project_bytes(qgz))
            project=QgsProject.instance();assert project.read(str(qgz))
            layer=next(l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table()=='cours_eau')
            for formula,_,_ in HYDRO_FIELDS.values():
                expression=QgsExpression(formula)
                self.assertFalse(expression.hasParserError(),expression.parserErrorString())
            with closing(connect(database,'Qualification hydrographique')) as db:
                expected={uid:(components,bool(qualified)) for uid,components,qualified,admissible in db.execute(
                    'SELECT c.id,c.section,c.valide,a.admissible FROM cours_eau c JOIN _axes a ON a.id=c.id')}
                for f in layer.getFeatures():
                    self.assertEqual(tuple(f[name] for name in HYDRO_FIELDS),expected[f['id']])
                for name in HYDRO_FIELDS:
                    idx=layer.fields().indexOf(name);self.assertGreaterEqual(idx,0);self.assertTrue(layer.editFormConfig().readOnly(idx))
                cases=[('MULTILINESTRING((850000 6500000,850030 6500040))',1),
                       ('MULTILINESTRING((850000 6500000,850030 6500040),(850030 6500040,850060 6500080))',1),
                       ('MULTILINESTRING((850000 6500000,850030 6500040,850000 6500000))',1),
                       ('MULTILINESTRING((850000 6500000,850030 6500040))',None)]
                ids=[]
                with transaction(db):
                    for geometry,direction in cases:
                        ids.append(db.execute("INSERT INTO cours_eau(designation,source,direction,geom) VALUES('Qualification fictive','Recette',?,GeomFromText(?,2154)) RETURNING id",(direction,geometry)).fetchone()[0])
                layer.reload()
                for f in layer.getFeatures():
                    if f['id'] in ids:
                        expected=db.execute('SELECT c.section,c.valide FROM cours_eau c WHERE c.id=?',(f['id'],)).fetchone()
                        self.assertEqual(tuple(f[name] for name in HYDRO_FIELDS),expected)
                with transaction(db):db.execute("UPDATE cours_eau SET geom=GeomFromText('MULTILINESTRING((850000 6500000,850060 6500080))',2154) WHERE id=?",(ids[0],))
                self.assertEqual(db.execute('SELECT direction,valide FROM cours_eau WHERE id=?',(ids[0],)).fetchone(),(None,0))
                layer.reload()
                feature=next(f for f in layer.getFeatures() if f['id']==ids[0]);self.assertFalse(feature['gemapi_cours_qualifie'])
                self.assertEqual(db.execute('PRAGMA user_version').fetchone(),(906,))
            project.clear()

if __name__=='__main__':unittest.main()
