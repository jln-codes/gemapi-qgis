"""Contrôles des lectures de fiches indépendamment de leur rendu Qt."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import shutil
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsApplication, QgsProject, QgsDataSourceUri
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QImage
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis import feature_details as details
from gemapi_qgis.photo_gallery import records, thumbnail
from gemapi_qgis.form_layout import PRESTATION_NOTICE

ROOT = Path(__file__).resolve().parents[2]


class FeatureDetails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        cls.app.initQgis()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT/'audits', prefix='details03-')
        self.root = Path(self.tmp.name)
        self.database = self.root/'montagny.sqlite'
        shutil.copyfile(demo_directory()/'montagny.sqlite', self.database)
        self.db = connect(self.database, 'Qualification')

    def tearDown(self):
        self.db.close()
        QgsProject.instance().setFileName('')
        self.tmp.cleanup()

    def test_inventory_and_follow_match_physical_foreign_keys(self):
        tables = (*details.FAMILIES, 'systemes', 'ah', 'troncons_virtuels', 'cours_eau')
        children = defaultdict(set)
        for table in set(tables):
            for fk in self.db.execute(f'PRAGMA foreign_key_list({table})'):
                parent, field = fk[2], fk[3]
                if parent not in tables or field == 'cours_eau_id' and table in ('digues','ah'):
                    continue
                for uid, owner in self.db.execute(f'SELECT id,{field} FROM {table} WHERE {field} IS NOT NULL'):
                    children[(parent, owner)].add((table,uid))
        for table in (*details.STRUCTURES, *details.SUPPORTS):
            for uid, in self.db.execute(f'SELECT id FROM {table}'):
                pending = list(children[(table,uid)])
                visited = set()
                while pending:
                    current = pending.pop()
                    if current in visited or current[0]=='photos': continue
                    visited.add(current)
                    pending.extend(children[current])
                self.assertEqual(details.snapshot(self.db,(table,uid)), Counter(f for f,_ in visited))

    def test_structure_contracts_and_no_photo_loading(self):
        for family in details.STRUCTURES:
            uid, = self.db.execute(f'SELECT id FROM {family} LIMIT 1').fetchone()
            sql = []
            self.db.set_trace_callback(sql.append)
            markup = details.render(self.db,(family,uid))
            self.db.set_trace_callback(None)
            self.assertIn('Suivi direct et indirect',markup)
            self.assertNotIn('FROM photos', '\n'.join(sql))
            if family in ('ah_stockage','sites_terrestres'): self.assertNotIn('Parties physiques',markup)
            if family=='digues':
                length, = self.db.execute('SELECT ST_Length(geom) FROM digues WHERE id=?',(uid,)).fetchone()
                expected=details.number(length/1000)+' km' if length>=1000 else details.number(length)+' m'
                self.assertIn(expected,markup)
            if family=='ah_stockage':
                areas=self.db.execute('SELECT surface_ha,surface_m2,surface_km2 FROM ah_stockage WHERE id=?',(uid,)).fetchone()
                for area,unit in zip(areas,('ha','m²','km²')): self.assertIn(details.number(area)+' '+unit,markup)

    def test_context_uses_real_ancestors_and_autonomy(self):
        for family in details.SUPPORTS:
            uid, = self.db.execute(f'SELECT id FROM {family} LIMIT 1').fetchone()
            markup = details.context(self.db,(family,uid))
            for parent, key, _ in details.patrimoine.ancetres(self.db,(family,uid)):
                self.assertIn(f'{parent}/{key}', markup)
        for family in ('ouvrages_particuliers','equipements_mesure'):
            parents=details.SUPPORTS[family]
            query=' AND '.join(details.FORM_TARGETS[p].fk+' IS NULL' for p in parents)
            row=self.db.execute(f'SELECT id FROM {family} WHERE {query} LIMIT 1').fetchone()
            if row: self.assertEqual(details.context(self.db,(family,row[0])), 'Objet autonome')

    def test_history_chronology_latest_urgency_and_counts(self):
        uid, = self.db.execute('SELECT id FROM desordres LIMIT 1').fetchone()
        with transaction(self.db):
            for date in ('2026-10-01','2026-11-02'):
                self.db.execute('INSERT INTO observations(desordre_id,date_observation,designation) VALUES (?,?,?)',
                                (uid,date,'Observation fictive '+date))
        markup=details.history(self.db,uid)
        self.assertLess(markup.index('02/11/2026'),markup.index('01/10/2026'))
        self.assertIn('Urgence de la dernière observation',markup)
        self.assertIn('Photographies :',markup)
        self.assertNotIn('actif',markup)

    def test_gallery_empty_single_multiple_and_pagination(self):
        uid, = self.db.execute('SELECT id FROM observations ORDER BY id LIMIT 1').fetchone()
        with transaction(self.db):
            self.db.execute('DELETE FROM photos')
        self.assertEqual(records(self.db,'observations',uid,0),(0,[]))
        with transaction(self.db):
            for i in range(14):
                self.db.execute('INSERT INTO photos(observation_id,designation) VALUES (?,?)',(uid,f'Photo {i}'))
                if i == 0: self.assertEqual(len(records(self.db,'observations',uid,0)[1]),1)
        total,rows=records(self.db,'observations',uid,0)
        self.assertEqual((total,len(rows)),(14,12))
        self.assertEqual(len(records(self.db,'observations',uid,12)[1]),2)

    def test_gallery_files_and_orientation(self):
        project=self.root/'projet.qgz';project.touch()
        QgsProject.instance().setFileName(str(project))
        photos=self.root/'photos';photos.mkdir()
        self.assertEqual(thumbnail(None)[1],'Référence photographique vide')
        self.assertEqual(thumbnail('photos/absente.jpg')[1],'Photographie indisponible')
        (photos/'illisible.jpg').write_text('Fichier fictif non photographique')
        self.assertEqual(thumbnail('photos/illisible.jpg')[1],'Fichier image illisible')
        for w,h,name in [(800,400,'paysage'),(400,800,'portrait')]:
            image=QImage(w,h,QImage.Format_RGB32);image.fill(0x55aa88)
            self.assertTrue(image.save(str(photos/(name+'.png'))))
            small,error=thumbnail('photos/'+name+'.png')
            self.assertFalse(error)
            self.assertLessEqual(small.width(),250);self.assertLessEqual(small.height(),150)
            self.assertAlmostEqual(small.width()/small.height(),w/h,places=1)

    def test_prestation_native_form_is_read_only_without_python(self):
        with ZipFile(demo_directory()/'prestations_demo.qgz') as archive:
            root=ET.fromstring(archive.read(next(n for n in archive.namelist() if n.endswith('.qgs'))))
        layer=next(l for l in root.findall('projectlayers/maplayer') if QgsDataSourceUri(l.findtext('datasource')).table()=='qgis_prestations_fiches')
        form=layer.find('attributeEditorForm')
        self.assertEqual(form[0].text,PRESTATION_NOTICE)
        names={f.get('name') for f in form.findall('.//attributeEditorField')}
        self.assertTrue({'gemapi_parent_family','gemapi_parent_name','quantite','longueur_m','capture_le'}<=names)
        self.assertFalse(names & {t.fk for t in details.FORM_TARGETS.values()})
        self.assertEqual(layer.findtext('readOnly'),'1')
        self.assertFalse(layer.findtext('editforminit'))
        self.assertTrue(all(f.get('editable')=='0' for f in layer.findall('editable/field')))


if __name__ == '__main__': unittest.main()
