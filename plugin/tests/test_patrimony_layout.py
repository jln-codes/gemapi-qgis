"""Contrats du projet enrichi, sans modifier la référence Montagny."""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
import os
import sqlite3
import shutil
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from plugin.tools.demo_reference import demo_directory
from qgis.core import (QgsDataSourceUri, QgsApplication, QgsVectorLayer, QgsProject, Qgis,
                       QgsAttributeEditorContainer, QgsAttributeEditorField)
from gemapi_qgis.form_layout import configure, STRUCTURAL, PARENT_WIDGET
from gemapi_qgis.linked_objects import SUPPORTS, AUTONOMOUS
from gemapi_qgis.form_catalog import FORM_TARGETS as TARGETS, FORM_SUPPORTS, RELATIONS
from gemapi_qgis.spatialite import connect
from gemapi_qgis.project_template import project_bytes

ROOT=Path(__file__).resolve().parents[2]
DIST=demo_directory()


class PatrimonyLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance()
        if cls.app is None:
            cls.app=QgsApplication([],False);cls.app.initQgis()

    def setUp(self):
        self.before=ET.parse(ROOT/'demo/projet/montagny.qgs.in').getroot()
        self.after=deepcopy(self.before)
        with closing(connect(DIST/'montagny.sqlite','Contrats formulaires',readonly=True)) as db:
            configure(self.after,db)

    def test_matrix_matches_installed_foreign_keys(self):
        with closing(connect(DIST/'montagny.sqlite','Matrice',readonly=True)) as db:
            for table, allowed in FORM_SUPPORTS.items():
                parents = {row[2]: row[3] for row in db.execute(f'PRAGMA foreign_key_list("{table}")') if row[2] in TARGETS}
                self.assertEqual(parents, {key:TARGETS[key].fk for key in allowed})
                for parent in allowed:
                    self.assertIn(table,RELATIONS[parent])
            for parent in ('digues', 'ah_sections', 'ah_ouvrage'):
                self.assertTrue(set(SUPPORTS).issubset(RELATIONS[parent]))
            self.assertEqual(set(RELATIONS['ah_stockage']), (set(SUPPORTS)-{'parties_physiques'})|{'prestations','desordres','observations'})
            for table in SUPPORTS:
                self.assertEqual(set(RELATIONS[table]),{'prestations','desordres','observations'})
            for children in RELATIONS.values():
                self.assertEqual(len(children),len(set(children)))

    def test_scope_and_relations_preserved(self):
        for before,after in zip(self.before.findall('projectlayers/maplayer'),self.after.findall('projectlayers/maplayer')):
            table=QgsDataSourceUri(before.findtext('datasource')).table()
            if table in ('contour_administratif', 'bassin_hydrographique'):
                self.assertEqual(ET.tostring(before.find('renderer-v2')), ET.tostring(after.find('renderer-v2')))
                self.assertEqual(before.findtext('datasource'), after.findtext('datasource'))
                form = after.find('attributeEditorForm')
                self.assertEqual([(field.tag, field.get('name')) for field in form], [
                    ('attributeEditorTextElement', 'Note :'),
                    ('attributeEditorField', 'nom'),
                    ('attributeEditorField', 'surface_km2_numerique'),
                ])
                self.assertEqual(form[0].text, 'Un seul multipolygone autorisé.')
            elif table in RELATIONS:
                self.assertFalse(after.findall('.//attributeEditorRelation'),table)
                tabs=[element.get('name') for element in after.findall('attributeEditorForm/attributeEditorContainer')]
                self.assertEqual(tabs,['Fiche','Relations','Traçabilité'],table)
            for column in after.findall("attributetableconfig/columns/column[@hidden='0']"):
                self.assertNotEqual(column.get('name'),'id')
        self.assertEqual(ET.tostring(self.before.find('relations')),ET.tostring(self.after.find('relations')))
        self.assertEqual(len(self.after.findall('relations/relation')),184)

    def test_alternative_keys_never_visible(self):
        for layer in self.after.findall('projectlayers/maplayer'):
            table=QgsDataSourceUri(layer.findtext('datasource')).table()
            if table not in FORM_SUPPORTS: continue
            names={TARGETS[t].fk for t in FORM_SUPPORTS[table]}
            form=layer.find('attributeEditorForm')
            primary=TARGETS[FORM_SUPPORTS[table][0]].fk
            self.assertEqual({f.get('name') for f in form.findall('.//attributeEditorField')} & names,{primary})
            for name in names:
                self.assertEqual(layer.find(f"fieldConfiguration/field[@name='{name}']/editWidget").get('type'),
                                 PARENT_WIDGET if name==primary else 'Hidden')

    def test_no_executable_form_initialization(self):
        for layer in self.after.findall('projectlayers/maplayer'):
            self.assertFalse(layer.findtext('editforminit'))
            if QgsDataSourceUri(layer.findtext('datasource')).table() in FORM_SUPPORTS.keys() | STRUCTURAL:
                self.assertFalse(layer.findtext('editforminitcode'))
                self.assertEqual(layer.findtext('editforminitcodesource'),'0')
                self.assertFalse(layer.findtext('editforminitfilepath'))
        self.assertFalse(self.after.findtext('.//pythonCode'))

    def test_canonical_data_and_repeatable_project(self):
        with closing(sqlite3.connect(DIST/'montagny.sqlite')) as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],904)
            self.assertFalse(db.execute('SELECT id FROM observations WHERE urgence_id IS NULL').fetchall())
        expected=project_bytes(DIST/'prestations_demo.qgz')
        self.assertEqual(expected,project_bytes(DIST/'prestations_demo.qgz'))
        self.assertEqual(expected,(DIST/'prestations_demo.qgz').read_bytes())

    def test_relation_rows_match_database_for_each_family(self):
        from gemapi_qgis.form_relations import related
        with TemporaryDirectory(dir=ROOT/'audits',prefix='relations-903-') as folder:
            for name in ('montagny.sqlite','prestations_demo.qgz'):
                shutil.copyfile(DIST/name,Path(folder)/name)
            project=QgsProject.instance()
            self.assertTrue(project.read(str(Path(folder)/'prestations_demo.qgz')))
            try:
                layers=project.mapLayers().values()
                with closing(connect(Path(folder)/'montagny.sqlite','Relations',readonly=True)) as db:
                    for parent, families in RELATIONS.items():
                        anchor=next(l for l in layers if QgsDataSourceUri(l.source()).table()==parent)
                        uid=db.execute(f'SELECT id FROM "{parent}" ORDER BY id LIMIT 1').fetchone()[0]
                        for family in families:
                            if parent=='systemes' and family=='troncons_virtuels':
                                sql='SELECT t.id FROM troncons_virtuels t JOIN digues d ON d.id=t.digue_id WHERE d.systeme_endiguement_id=?'
                            else:
                                fk=next(r[3] for r in db.execute(f'PRAGMA foreign_key_list("{family}")') if r[2]==parent)
                                sql=f'SELECT id FROM "{family}" WHERE "{fk}"=?'
                            expected=sorted(row[0] for row in db.execute(sql,(uid,)))
                            actual=sorted(feature['id'] for _,feature in related(anchor,parent,uid,family))
                            self.assertEqual(actual,expected,(parent,family))
            finally:
                project.clear()

    def test_only_exact_094_bootstrap_is_upgraded(self):
        from gemapi_qgis.patrimony_forms import FormsPresentation,LEGACY_FORM_INIT
        source=next(l.findtext('datasource') for l in self.after.findall('projectlayers/maplayer')
                    if QgsDataSourceUri(l.findtext('datasource')).table()=='parties_physiques')
        temporary=TemporaryDirectory(dir=ROOT/'audits',prefix='forms01b-upgrade-')
        self.addCleanup(temporary.cleanup)
        database=Path(temporary.name)/'montagny.sqlite'
        shutil.copyfile(DIST/'montagny.sqlite',database)
        uri=QgsDataSourceUri(source);uri.setDatabase(str(database))
        layer=QgsVectorLayer(uri.uri(),'Recette','spatialite');self.assertTrue(layer.isValid())
        config=layer.editFormConfig()
        root=config.invisibleRootContainer();root.clear()
        group=QgsAttributeEditorContainer('Rattachement',root);root.addChildElement(group)
        hidden=QgsAttributeEditorContainer('Rattachements techniques',root);root.addChildElement(hidden)
        hidden.addChildElement(QgsAttributeEditorField('digue_id',layer.fields().indexOf('digue_id'),hidden))
        config.setInitFunction('gemapi_form');config.setInitCodeSource(Qgis.AttributeFormPythonInitCodeSource(2))
        changed=LEGACY_FORM_INIT+'\n# Initialisation personnelle à préserver\n'
        config.setInitCode(changed);layer.setEditFormConfig(config)
        FormsPresentation.upgrade_known_forms([layer])
        self.assertEqual(layer.editFormConfig().initCode(),changed)
        config=layer.editFormConfig();config.setInitCode(LEGACY_FORM_INIT);layer.setEditFormConfig(config)
        FormsPresentation.upgrade_known_forms([layer])
        self.assertFalse(layer.editFormConfig().initFunction())
        self.assertFalse(layer.editFormConfig().initCode())
        self.assertEqual(layer.editorWidgetSetup(layer.fields().indexOf('digue_id')).type(),PARENT_WIDGET)
        groups=layer.editFormConfig().invisibleRootContainer().children()
        self.assertEqual(len(groups[1].children()),0)
        self.assertEqual(groups[0].children()[0].name(),'digue_id')
        FormsPresentation.upgrade_known_forms([layer])
        self.assertEqual(len(layer.editFormConfig().invisibleRootContainer().children()[0].children()),1)


if __name__=='__main__':unittest.main()
