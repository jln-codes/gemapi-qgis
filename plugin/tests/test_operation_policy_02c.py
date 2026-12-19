"""La politique Desktop protège l'interface sans terminer un brouillon natif."""
from contextlib import closing
from pathlib import Path
import shutil,tempfile,unittest
from qgis.core import QgsApplication,QgsProject,QgsDataSourceUri
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.project_template import project_bytes
from gemapi_qgis.patrimony_forms import FormsPresentation
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.session_data import set_local_author
from gemapi_qgis.spatialite import connect

class OperationPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance() or QgsApplication([],False);cls.app.initQgis()

    def test_existing_project_draft_reload_and_explicit_field_role(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()/'audits') as name:
            folder=Path(name);shutil.copyfile(demo_directory()/'montagny.sqlite',folder/'montagny.sqlite')
            path=folder/'projet.qgz';path.write_bytes(project_bytes(path))
            project=QgsProject.instance();self.assertTrue(project.read(str(path)))
            visits = [item for item in project.mapLayers().values()
                      if QgsDataSourceUri(item.source()).table() == 'observations']
            self.assertEqual(len(visits), 4)
            layer, = (item for item in visits if not item.isSpatial())
            # Un projet antérieur peut encore avoir un tampon d'édition ouvert.
            project.removeEntry('gemapi','interface');layer.setReadOnly(False)
            with closing(connect(folder/'montagny.sqlite', readonly=True)) as db:
                author, = db.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
                set_local_author(db.path, author)
                self.addCleanup(set_local_author, db.path, None)
            guard=NativeEditing(lambda message:self.fail(message),lambda:None,project)
            self.assertTrue(layer.startEditing());feature=next(layer.getFeatures())
            field=layer.fields().indexOf('designation');old=feature[field]
            self.assertTrue(layer.changeAttributeValue(feature.id(),field,'Brouillon utilisateur'))
            presentation=FormsPresentation(self.app)
            self.assertTrue(layer.isEditable());self.assertTrue(layer.isModified())
            self.assertEqual(layer.getFeature(feature.id())[field],'Brouillon utilisateur')
            self.assertTrue(layer.rollBack());self.assertTrue(layer.readOnly())
            self.assertEqual(layer.getFeature(feature.id())[field],old)
            presentation.close();self.assertTrue(layer.readOnly())
            presentation=FormsPresentation(self.app)
            self.assertEqual(len(presentation._operational), 13)
            for item in visits:
                self.assertIn(item.id(), presentation._operational)
                self.assertTrue(item.readOnly())
            presentation.close()
            # La restriction n'est pas appliquée à un rôle de collecte explicite.
            project.writeEntry('gemapi','interface','qfield');layer.setReadOnly(False)
            presentation=FormsPresentation(self.app)
            self.assertFalse(layer.readOnly());self.assertFalse(presentation._operational)
            presentation.close();guard.close();project.clear()

if __name__=='__main__':unittest.main()
