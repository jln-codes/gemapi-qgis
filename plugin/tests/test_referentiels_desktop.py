"""Contrats des sélecteurs Desktop sur le catalogue fictif courant."""
from contextlib import closing
import unittest

from qgis.PyQt.QtCore import Qt
from qgis.core import QgsApplication

# BEGIN GEMAPI
from gemapi_qgis.assistant import load_catalog, reference_context
# END GEMAPI
from gemapi_qgis.filter_picker import FilterPicker, ReportTypePicker
from gemapi_qgis.report_data import filter_option_queries
from gemapi_qgis.spatialite import connect
from gemapi_qgis.surveillance_report_data import options
from gemapi_qgis.surveillance_widgets import Attributes
from plugin.tools.demo_reference import demo_directory


class Selecteurs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        cls.app.initQgis()
        cls.path = demo_directory() / 'montagny.sqlite'

    def setUp(self):
        self.db = self.enterContext(closing(connect(self.path, readonly=True)))

    def test_type_sans_categorie(self):
        uid, group = self.db.execute("SELECT id,categorie_id FROM types_desordre WHERE code='IFU'").fetchone()
        editor = Attributes(self.db, 'desordres', {'type_desordre_id': uid})
        category = editor.fields['categorie_desordre_id']
        kind = editor.fields['type_desordre_id']
        self.assertIsNone(category.currentData())
        self.assertEqual(kind.count(), 2)
        self.assertEqual(kind.currentData(), uid)
        category.setCurrentIndex(category.findData(group))
        self.assertEqual(kind.currentData(), uid)
        category.setCurrentIndex(category.findText('Faune'))
        self.assertIsNone(kind.currentData())
        self.assertEqual(kind.findData(uid), -1)
        category.setCurrentIndex(0)
        self.assertEqual(kind.count(), 1)
        self.assertEqual(kind.currentText(), 'Indéfini')

    def test_navigation_rapports(self):
        report = ReportTypePicker('Types', None)
        report.fill(self.db.execute(filter_option_queries()['types']))
        self.assertEqual(report.browser.count(), 8)
        self.assertEqual(report.list.count(), 63)
        visible = lambda picker: [picker.list.item(i) for i in range(picker.list.count())
                                  if not picker.list.item(i).isHidden()]
        self.assertEqual([item.text() for item in visible(report)], ['Indéfini'])
        report.browser.setCurrentIndex(report.browser.findText('Entretien'))
        self.assertEqual(len(visible(report)), 16)
        report.search.setText('fauche')
        item, = visible(report)
        item.setCheckState(Qt.Checked)
        report.search.clear()
        report.browser.setCurrentIndex(report.browser.findText('Travaux'))
        self.assertEqual(report.labels(), ('Fauche',))
        self.assertFalse(item.isHidden())
        category = FilterPicker('Catégories')
        data = options(self.path)
        category.fill(data['categories'])
        picker = ReportTypePicker('Types', None, category)
        picker.fill(data['types'])
        self.assertEqual(picker.list.count(), 69)
        self.assertEqual([item.text() for item in visible(picker)], ['Indéfini'])
        group, = category.list.findItems('Faune', Qt.MatchExactly)
        group.setCheckState(Qt.Checked)
        self.assertEqual(len(visible(picker)), 5)
        self.assertIn('Terrier / galerie', [item.text() for item in visible(picker)])
        dpp, = self.db.execute("SELECT id FROM types_desordre WHERE code='DPP'").fetchone()
        group.setCheckState(Qt.Unchecked)
        degradation, = (category.list.item(i) for i in range(category.list.count())
                        if category.list.item(i).data(Qt.UserRole) == 'RefCategorieDesordre:7')
        degradation.setCheckState(Qt.Checked)
        self.assertIn(dpp, [item.data(Qt.UserRole) for item in visible(picker)])

    # BEGIN GEMAPI
    def test_catalogue_assistant_sans_appel_externe(self):
        catalog = load_catalog(self.db, 'vegetation')
        rows = reference_context(catalog)['types_prestations']
        self.assertEqual(len(rows), 63)
        self.assertIn({'libelle': 'Création de mares', 'categorie': 'Génie écologique'}, rows)
        self.assertEqual(sum(r['libelle'] == 'Indéfini' for r in rows), 1)
    # END GEMAPI


if __name__ == '__main__':
    unittest.main()
