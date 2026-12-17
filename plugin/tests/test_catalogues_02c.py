"""Édition des catalogues physiques, sans altération des géométries ni accès opérationnel natif."""
from pathlib import Path
from contextlib import closing,nullcontext
import json,shutil,tempfile,unittest
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri,QgsVectorLayerUtils
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.project_template import project_bytes
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.linked_objects import SUPPORTS,revision_field
from gemapi_qgis.spatialite import connect

ROOT=Path(__file__).resolve().parents[2]
class Catalogues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance() or QgsApplication([],False);cls.app.initQgis()
        cls.work=tempfile.TemporaryDirectory(dir=ROOT/'audits')

    @classmethod
    def tearDownClass(cls):
        # Le pool fournisseur conserve ses fichiers jusqu'à l'arrêt QGIS sous Windows.
        QgsProject.instance().clear();cls.app.exitQgis();cls.work.cleanup()

    def test_native_attributes_geometry_preserved_and_invalid_creation_refused(self):
        with nullcontext(self.work.name) as temp:
            folder=Path(temp);database=folder/'montagny.sqlite';shutil.copyfile(demo_directory()/'montagny.sqlite',database)
            qgz=folder/'projet.qgz';qgz.write_bytes(project_bytes(qgz))
            project=QgsProject.instance();assert project.read(str(qgz))
            messages=[];guard=NativeEditing(messages.append,lambda:None,project)
            try:
                catalogues=[l for l in project.mapLayers().values() if QgsDataSourceUri(l.source()).table() in SUPPORTS and not l.isSpatial()]
                self.assertEqual(len(catalogues),5)
                with closing(connect(database,'Contrôle indépendant',readonly=True)) as reader:
                    for layer in catalogues:
                        table=QgsDataSourceUri(layer.source()).table();feature=next(layer.getFeatures());uid=feature['id']
                        revision=revision_field(table)
                        before=reader.execute(f'SELECT geometry,{revision} FROM {table} WHERE id=?',(uid,)).fetchone()
                        self.assertFalse(layer.readOnly());self.assertTrue(layer.startEditing())
                        self.assertTrue(layer.changeAttributeValue(feature.id(),layer.fields().indexOf('designation'),'Attribut de catalogue corrigé'))
                        self.assertTrue(layer.commitChanges(),layer.commitErrors())
                        row=reader.execute(f'SELECT geometry,{revision},designation FROM {table} WHERE id=?',(uid,)).fetchone()
                        self.assertEqual(row[0],before[0]);self.assertGreaterEqual(row[1],before[1]);self.assertEqual(row[2],'Attribut de catalogue corrigé')
                        self.assertTrue(layer.startEditing())
                        self.assertTrue(layer.changeAttributeValue(feature.id(),layer.fields().indexOf('designation'),'Brouillon annulé'))
                        self.assertTrue(layer.rollBack())
                        self.assertEqual(reader.execute(f'SELECT geometry,designation FROM {table} WHERE id=?',(uid,)).fetchone(),(before[0],row[2]))
                        self.assertTrue(layer.startEditing())
                        candidate=QgsVectorLayerUtils.createFeature(layer)
                        for name in ('designation','type_id','type_partie_id','type_structure_id','famille_vegetation','digue_id','ah_ouvrage_id','ah_section_id','ah_stockage_id','site_terrestre_id'):
                            if name in candidate.fields().names():candidate[name]=feature[name]
                        candidate['designation']='Création sans géométrie à refuser'
                        added=layer.addFeature(candidate)
                        if added:self.assertFalse(layer.commitChanges())
                        if layer.isEditable():self.assertTrue(layer.rollBack())
                        self.assertEqual(reader.execute(f'SELECT count(*) FROM {table} WHERE designation=?',('Création sans géométrie à refuser',)).fetchone(),(0,))
                    self.assertFalse(reader.execute('PRAGMA foreign_key_check').fetchall())
            finally:
                for layer in project.mapLayers().values():
                    if layer.isEditable():layer.rollBack()
                guard.close();project.clear()

if __name__=='__main__':unittest.main()
