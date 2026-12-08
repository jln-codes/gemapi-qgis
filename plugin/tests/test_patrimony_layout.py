"""Contrats du projet enrichi, sans modifier la référence Montagny."""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
import hashlib
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import QgsDataSourceUri, QgsApplication
from gemapi_qgis.form_layout import configure, STRUCTURAL
from gemapi_qgis.linked_objects import SUPPORTS, AUTONOMOUS
from gemapi_qgis.record import TARGETS
from gemapi_qgis.spatialite import connect
from gemapi_qgis.project_template import project_bytes

ROOT=Path(__file__).resolve().parents[2]


class PatrimonyLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance()
        if cls.app is None:
            cls.app=QgsApplication([],False);cls.app.initQgis()

    def setUp(self):
        self.before=ET.parse(ROOT/'demo/projet/montagny.qgs.in').getroot()
        self.after=deepcopy(self.before)
        with closing(connect(ROOT/'dist/montagny.sqlite','Contrats formulaires',readonly=True)) as db:
            configure(self.after,db)

    def test_matrix_matches_installed_foreign_keys(self):
        with closing(connect(ROOT/'dist/montagny.sqlite','Matrice',readonly=True)) as db:
            for table,allowed in SUPPORTS.items():
                parents={row[2]:row[3] for row in db.execute(f'PRAGMA foreign_key_list("{table}")') if row[2] in TARGETS and TARGETS[row[2]].geometry!='geometry'}
                self.assertEqual(parents,{t:TARGETS[t].fk for t in allowed})
                sql=db.execute('SELECT sql FROM sqlite_schema WHERE name=?',(table,)).fetchone()[0]
                # The count expression is the installed rule, not a new UI schema.
                self.assertIn('<= 1' if table in AUTONOMOUS else '= 1',sql)

    def test_scope_and_relations_preserved(self):
        for before,after in zip(self.before.findall('projectlayers/maplayer'),self.after.findall('projectlayers/maplayer')):
            table=QgsDataSourceUri(before.findtext('datasource')).table()
            if table not in SUPPORTS and table not in STRUCTURAL:
                self.assertEqual(ET.tostring(before),ET.tostring(after),table)
            else:
                self.assertEqual([ET.tostring(r) for r in before.findall('.//attributeEditorRelation')],
                                 [ET.tostring(r) for r in after.findall('.//attributeEditorRelation')],table)
        self.assertEqual(ET.tostring(self.before.find('relations')),ET.tostring(self.after.find('relations')))
        self.assertEqual(len(self.after.findall('relations/relation')),184)

    def test_alternative_keys_never_visible(self):
        for layer in self.after.findall('projectlayers/maplayer'):
            table=QgsDataSourceUri(layer.findtext('datasource')).table()
            if table not in SUPPORTS: continue
            names={TARGETS[t].fk for t in SUPPORTS[table]}
            form=layer.find('attributeEditorForm')
            hidden=form.find(".//attributeEditorContainer[@name='Rattachements techniques']")
            self.assertEqual(hidden.get('visibilityExpression'),'false')
            self.assertEqual({f.get('name') for f in hidden},names)
            for name in names:
                self.assertEqual(layer.find(f"fieldConfiguration/field[@name='{name}']/editWidget").get('type'),'Hidden')
            self.assertEqual(layer.findtext('editforminit'),'gemapi_form')

    def test_canonical_data_and_repeatable_project(self):
        self.assertEqual(hashlib.sha256((ROOT/'dist/montagny.sqlite').read_bytes()).hexdigest(),
                         'f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802')
        self.assertEqual(hashlib.sha256((ROOT/'model/schema.sql').read_bytes()).hexdigest(),
                         '3d13a2ef34af482b774bc7b630b47236562c4dc113ceb4d1c129d0c7c2450897')
        expected=project_bytes(ROOT/'dist/prestations_demo.qgz')
        self.assertEqual(expected,project_bytes(ROOT/'dist/prestations_demo.qgz'))
        self.assertEqual(expected,(ROOT/'dist/prestations_demo.qgz').read_bytes())


if __name__=='__main__':unittest.main()
