"""Écritures et médias vérifiés depuis une connexion indépendante, sur copies."""
from contextlib import closing
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
from uuid import uuid4
import shutil
import tempfile
import unittest
import sqlite3
import subprocess
import sys

from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsApplication, QgsGeometry, QgsProject
from gemapi_qgis.spatialite import EDITION, connect, transaction
from gemapi_qgis.spatialite_operations import Conflit
from gemapi_qgis.surveillance_data import save, PARENTS, read_record, save_photo, delete_record
from gemapi_qgis.photo_paths import patrimonial_directory
from gemapi_qgis.surveillance_media import MediaBatch, pending, recover
from gemapi_qgis.surveillance_widgets import ParentSelector, Attributes, PendingPhotos

ROOT=Path(__file__).resolve().parents[2]
OBS={'date_observation':'2026-12-10','urgence_id':'RefUrgence:99','valid':0,'designation':'Visite fictive'}
POINT=QgsGeometry.fromWkt('POINT(850000 6500000)')


class Surveillance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance() or QgsApplication([],False);cls.app.initQgis()

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'audits',prefix='surveillance-')
        self.root=Path(self.tmp.name);self.path=self.root/'montagny.sqlite'
        shutil.copyfile(demo_directory()/'montagny.sqlite',self.path)
        with closing(connect(self.path, readonly=True)) as reader:
            actor, = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
        self.db = connect(self.path, actor)
        self.parent=('digues',self.db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0])
        self.external=self.root/'exterieur';self.external.mkdir()
        self.images=[]
        for source in sorted((demo_directory()/'photos').glob('*.jpg'))[:2]:
            target=self.external/source.name;shutil.copyfile(source,target);self.images.append(str(target))
        assert len(self.images)==2

    def tearDown(self):
        self.db.close();self.tmp.cleanup()

    def photo_items(self):
        return [{'source':name,'values':{'designation':'Illustration fictive','commentaire':f'Vue {i}','valid':0}} for i,name in enumerate(self.images)]

    def test_undefined_type_and_initial_disorder_name(self):
        for n, type_id in enumerate((None, 'RefTypeDesordre:99'), start=1):
            form = Attributes(self.db, 'desordres', {'date_debut':'2025-01-01', 'type_desordre_id': type_id})
            combo = form.fields['type_desordre_id']
            self.assertEqual(combo.currentData(), type_id)
            self.assertEqual(combo.currentText(), 'Indéfini')
            self.assertEqual([combo.itemText(i) for i in range(combo.count())
                              if combo.itemText(i).startswith(('Indéfini', 'Sans type'))], ['Indéfini'])
            self.assertEqual(form.values()['type_desordre_id'], type_id)
            category = form.fields['categorie_desordre_id']
            for index in range(category.count()):
                category.setCurrentIndex(index)
                labels = [combo.itemText(i) for i in range(combo.count())]
                self.assertEqual(labels.count('Indéfini'), 1)
                self.assertNotIn('NULL', labels)
                self.assertEqual(combo.currentText(), 'Indéfini')
            category.setCurrentIndex(1)
            uid, _ = save(self.db, 'desordres', form.values(), self.parent, geometry=POINT)
            with closing(connect(self.path, readonly=True)) as check:
                row = read_record(check, 'desordres', uid)
                self.assertEqual(row['designation'], f'IND-{n}')
                self.assertEqual(row['categorie_desordre_id'], category.currentData())
                self.assertEqual(row['type_desordre_id'], type_id)
                correction = Attributes(self.db, 'desordres', row)
                correction.fields['type_desordre_id'].setCurrentIndex(1)
                save(self.db, 'desordres', correction.values(), self.parent, uid=uid, revision=row['version'])
                self.assertEqual(read_record(check, 'desordres', uid)['designation'], row['designation'])

    def test_localisation_facultative(self):
        uid, _ = save(self.db, 'observations', OBS, self.parent, geometry=POINT)
        def record():
            return read_record(self.db, 'observations', uid)
        first = record()
        self.assertIsNotNone(first['geometry'])
        save(self.db, 'observations', dict(OBS, commentaire='Détail'), self.parent,
             uid=uid, revision=first['version'])
        self.assertEqual(record()['geometry'], first['geometry'])
        save(self.db, 'observations', OBS, self.parent, uid=uid,
             revision=record()['version'], remove_geometry=True)
        self.assertIsNone(record()['geometry'])

    def test_validation_des_creations_bureau(self):
        for table in ('desordres', 'observations', 'photos'):
            form = Attributes(self.db, table)
            self.assertEqual(form.fields['valid'].currentData(), 1)
            form.deleteLater()

        for expected in (1, 0, None):
            form = Attributes(self.db, 'desordres', {'date_debut':'2025-01-01'})
            field = form.fields['valid']
            if expected != 1:
                field.setCurrentIndex(field.findData(expected))
            disorder, visit = save(self.db, 'desordres', form.values(), self.parent,
                                    geometry=POINT, initial={'date_observation': OBS['date_observation'],
                                                            'urgence_id': OBS['urgence_id']})
            row = read_record(self.db, 'desordres', disorder)
            self.assertEqual(row['valid'], expected)
            self.assertEqual(read_record(self.db, 'observations', visit)['valid'], 1)
            correction = Attributes(self.db, 'desordres', row)
            correction.fields['commentaire'].setPlainText('Précision')
            save(self.db, 'desordres', correction.values(), self.parent,
                 uid=disorder, revision=row['version'])
            self.assertEqual(read_record(self.db, 'desordres', disorder)['valid'], expected)
            form.deleteLater()
            correction.deleteLater()

        attributes = Attributes(self.db, 'observations')
        attributes.fields['valid'].setCurrentIndex(attributes.fields['valid'].findData(0))
        photos = PendingPhotos(self.db)
        photos.add_files(self.images)
        self.assertEqual([item['values']['valid'] for item in photos.values()], [1, 1])
        visit, _ = save(self.db, 'observations', attributes.values(), self.parent, photos=photos.values())
        self.assertEqual(read_record(self.db, 'observations', visit)['valid'], 0)
        self.assertEqual(self.db.execute('SELECT DISTINCT valid FROM photos WHERE observation_id=?',
                                         (visit,)).fetchall(), [(1,)])
        photos.load(self.db, 'observations', visit)
        photos.select(0)
        original = photos.original[0]
        photos.replace_file(self.images[1])
        self.assertEqual(photos.items[0]['values']['valid'], 0)
        save(self.db, 'observations', {'commentaire': 'Visite corrigée', **attributes.values()},
             self.parent, uid=visit, revision=read_record(self.db, 'observations', visit)['version'],
             photo_edits=photos.edits())
        self.assertEqual(read_record(self.db, 'photos', original['id'])['valid'], 0)
        self.assertEqual(read_record(self.db, 'observations', visit)['valid'], 0)
        photos.deleteLater()
        attributes.deleteLater()

    def test_observation_comment_preserves_follow_up(self):
        form = Attributes(self.db, 'observations', OBS)
        form.fields['commentaire'].setPlainText("Évolution constatée\nAction à suivre")
        form.fields['suite_apporter_id'].setCurrentIndex(1)
        values = form.values()
        uid, _ = save(self.db, 'observations', values, self.parent)
        with closing(connect(self.path, readonly=True)) as check:
            row = read_record(check, 'observations', uid)
            self.assertEqual(row['commentaire'], values['commentaire'])
            self.assertTrue(row['suite_apporter_id'])
            self.assertEqual(row['suite_apporter_id'], values['suite_apporter_id'])

    def test_physical_fk_contracts(self):
        for table in ('desordres','observations'):
            fks={row[2]:row[3] for row in self.db.execute(f'PRAGMA foreign_key_list({table})') if row[2] in (*PARENTS,'desordres')}
            parents = 13 if EDITION == 'gemapi' else 12
            self.assertEqual(len(fks), parents + (table == 'observations'))
            self.assertEqual(set(fks), set(PARENTS) | ({'desordres'} if table == 'observations' else set()))
            for family,field in fks.items():
                parent=(family,self.db.execute(f'SELECT id FROM {family} LIMIT 1').fetchone()[0])
                uid,_=save(self.db,table,{'date_debut':'2025-01-01'} if table=='desordres' else OBS,parent,geometry=POINT if table=='desordres' else None)
                with closing(connect(self.path,'Contrôle indépendant',readonly=True)) as check:
                    result=check.execute(f'SELECT '+','.join(fks.values())+f' FROM {table} WHERE id=?',(uid,)).fetchone()
                    self.assertEqual(sum(value is not None for value in result),1)
                    self.assertEqual(result[list(fks).index(family)],parent[1])

    def test_six_geometries_and_attribute_edit_preserves_geometry(self):
        wkts=['POINT(850000 6500000)','MULTIPOINT((850000 6500000),(850001 6500001))',
              'LINESTRING(850000 6500000,850010 6500010)',
              'MULTILINESTRING((850000 6500000,850010 6500010),(850020 6500020,850030 6500030))',
              'POLYGON((850000 6500000,850010 6500000,850010 6500010,850000 6500000))',
              'MULTIPOLYGON(((850000 6500000,850010 6500000,850010 6500010,850000 6500000)))']
        for wkt in wkts:
            uid,_=save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=QgsGeometry.fromWkt(wkt))
            before=self.db.execute('SELECT geometry,version,GeometryType(geometry) FROM desordres WHERE id=?',(uid,)).fetchone()
            self.assertEqual(before[2],wkt.split('(')[0])
            save(self.db,'desordres',{'designation':'Corrigé'},self.parent,uid=uid,revision=before[1])
            with closing(connect(self.path,'Contrôle',readonly=True)) as check:
                after=check.execute('SELECT geometry,version,designation FROM desordres WHERE id=?',(uid,)).fetchone()
                self.assertEqual(before[0],after[0]);self.assertGreater(after[1],before[1]);self.assertEqual(after[2],'Corrigé')

    def test_combined_and_successive_observations(self):
        hashes={name:sha256(Path(name).read_bytes()).hexdigest() for name in self.images}
        uid,obs=save(self.db,'desordres',{'date_debut':'2025-01-01','designation':'Érosion fictive'},self.parent,geometry=POINT,initial=OBS,photos=self.photo_items())
        next_obs,_=save(self.db,'observations',{**OBS,'designation':'Deuxième passage'},('desordres',uid))
        version=self.db.execute('SELECT version FROM observations WHERE id=?',(obs,)).fetchone()[0]
        save(self.db,'observations',{**OBS,'designation':'Correction du premier passage'},('desordres',uid),uid=obs,revision=version)
        with closing(connect(self.path,'Contrôle',readonly=True)) as check:
            self.assertEqual(check.execute('SELECT count(*) FROM observations WHERE desordre_id=?',(uid,)).fetchone()[0],2)
            records=check.execute('SELECT storage_key,commentaire FROM photos WHERE observation_id=? ORDER BY commentaire',(obs,)).fetchall()
            self.assertEqual([r[1] for r in records],['Vue 0','Vue 1'])
            for ref,_ in records:self.assertTrue((self.root/ref).is_file());self.assertFalse(Path(ref).is_absolute())
            self.assertFalse(check.execute('PRAGMA foreign_key_check').fetchall())
            self.assertEqual(check.execute('SELECT count(*) FROM _ecriture').fetchone()[0],0)
        self.assertEqual(hashes,{name:sha256(Path(name).read_bytes()).hexdigest() for name in self.images})
        self.assertFalse(pending(self.root))

    def test_metadata_and_explicit_deletions_keep_files(self):
        disorder,observation=save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=POINT,initial=OBS,photos=self.photo_items())
        photo=read_record(self.db,'photos',self.db.execute('SELECT id FROM photos WHERE observation_id=?',(observation,)).fetchone()[0])
        original=(self.root/photo['storage_key']).read_bytes()
        save_photo(self.db,photo['id'],photo['version'],{'designation':'Photographie corrigée','commentaire':'Commentaire corrigé','valid':1})
        with closing(connect(self.path,'Contrôle indépendant',readonly=True)) as check:
            changed=read_record(check,'photos',photo['id'])
            self.assertEqual(changed['designation'],'Photographie corrigée')
            self.assertEqual(changed['storage_key'],photo['storage_key']);self.assertEqual(changed['observation_id'],observation)
            self.assertEqual((self.root/photo['storage_key']).read_bytes(),original)
        with self.assertRaises(Conflit):save_photo(self.db,photo['id'],photo['version'],{'designation':'Révision ancienne'})
        with self.assertRaises(ValueError):save_photo(self.db,photo['id'],changed['version'],{'storage_key':'photos/autre.jpg'})
        for table,uid in [('desordres',disorder),('observations',observation)]:
            with self.assertRaisesRegex(ValueError,'Suppression refusée'):
                delete_record(self.db,table,uid,read_record(self.db,table,uid)['version'])
        for key, in self.db.execute('SELECT id FROM photos WHERE observation_id=?',(observation,)).fetchall():
            delete_record(self.db,'photos',key,read_record(self.db,'photos',key)['version'])
        self.assertEqual((self.root/photo['storage_key']).read_bytes(),original)
        delete_record(self.db,'observations',observation,read_record(self.db,'observations',observation)['version'])
        delete_record(self.db,'desordres',disorder,read_record(self.db,'desordres',disorder)['version'])
        with closing(connect(self.path,'Contrôle indépendant',readonly=True)) as check:
            self.assertFalse(check.execute('SELECT id FROM desordres WHERE id=?',(disorder,)).fetchall())
            self.assertFalse(check.execute('PRAGMA foreign_key_check').fetchall())

    def test_photo_metadata_failure_and_delete_failure_are_atomic(self):
        _,observation=save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=POINT,initial=OBS,photos=self.photo_items())
        uid=self.db.execute('SELECT id FROM photos WHERE observation_id=?',(observation,)).fetchone()[0]
        before=read_record(self.db,'photos',uid)
        with self.assertRaises((ValueError,sqlite3.IntegrityError)):
            save_photo(self.db,uid,before['version'],{'date_photo':'pas une date'})
        self.assertEqual(read_record(self.db,'photos',uid),before)
        with self.assertRaises(Conflit):delete_record(self.db,'photos',uid,before['version']+1)
        self.assertEqual(read_record(self.db,'photos',uid),before)
        self.assertEqual(self.db.execute('SELECT count(*) FROM _ecriture').fetchone()[0],0)

    def test_replace_image_keeps_photo_identity_and_original(self):
        disorder, observation = save(self.db, 'desordres', {'date_debut':'2025-01-01',}, self.parent, geometry=POINT,
                                     initial=OBS, photos=self.photo_items()[:1])
        photos = PendingPhotos(self.db)
        photos.load(self.db, 'observations', observation)
        original, = photos.original
        photos.select(0)
        photos.replace_file(self.images[1])
        save(self.db, 'observations', OBS, ('desordres', disorder), uid=observation,
             revision=read_record(self.db, 'observations', observation)['version'], photo_edits=photos.edits())
        with closing(connect(self.path, readonly=True)) as check:
            current, = check.execute('SELECT id,storage_key,commentaire FROM photos WHERE observation_id=?',
                                     (observation,)).fetchall()
            self.assertEqual(current[0], original['id'])
            self.assertEqual(current[2], original['commentaire'])
            self.assertTrue(current[1].startswith(patrimonial_directory(self.db, self.parent) + '/'))
            self.assertNotEqual(current[1], original['storage_key'])
        self.assertEqual((self.root / original['storage_key']).read_bytes(), Path(self.images[0]).read_bytes())
        self.assertEqual((self.root / current[1]).read_bytes(), Path(self.images[1]).read_bytes())
        photos.deleteLater()

    def test_reparent_geometry_change_and_concurrency(self):
        uid,obs=save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=POINT,initial=OBS)
        other=('ah_stockage',self.db.execute('SELECT id FROM ah_stockage LIMIT 1').fetchone()[0])
        save(self.db,'desordres',{},other,uid=uid,revision=read_record(self.db,'desordres',uid)['version'],geometry=QgsGeometry.fromWkt('LINESTRING(850000 6500000,850010 6500010)'))
        with closing(connect(self.path,'Contrôle',readonly=True)) as check:
            row=check.execute('SELECT digue_id,ah_stockage_id,GeometryType(geometry) FROM desordres WHERE id=?',(uid,)).fetchone()
            self.assertEqual(row,(None,other[1],'LINESTRING'))
        with self.assertRaises(Conflit):save(self.db,'desordres',{},self.parent,uid=uid,revision=1)
        version=read_record(self.db,'observations',obs)['version']
        save(self.db,'observations',OBS,other,uid=obs,revision=version)
        with self.assertRaises(Conflit):save(self.db,'observations',OBS,self.parent,uid=obs,revision=version,photos=self.photo_items())
        self.assertFalse(list((self.root/'medias').glob('import-*')))

    def test_imported_photos_after_project_relocation(self):
        from gemapi_qgis.photo_paths import resolve_photo
        from gemapi_qgis.photo_gallery import thumbnail
        uid,_=save(self.db,'observations',OBS,self.parent,photos=self.photo_items())
        relocated=self.root/'Projet déplacé';relocated.mkdir()
        shutil.copyfile(self.path,relocated/'montagny.sqlite')
        shutil.copyfile(demo_directory()/'prestations_demo.qgz',relocated/'prestations_demo.qgz')
        shutil.copytree(self.root/'medias',relocated/'medias')
        project=QgsProject.instance();previous=project.fileName()
        project.setFileName(str(relocated/'prestations_demo.qgz'))
        try:
            with closing(connect(relocated/'montagny.sqlite','Contrôle déplacé',readonly=True)) as check:
                refs=check.execute('SELECT storage_key FROM photos WHERE observation_id=?',(uid,)).fetchall()
                self.assertEqual(len(refs),2)
                for (ref,) in refs:
                    self.assertTrue(ref.startswith(patrimonial_directory(self.db, self.parent) + '/'))
                    self.assertEqual(resolve_photo(ref),relocated/ref)
                    self.assertEqual(sha256((relocated/ref).read_bytes()).digest(),sha256((self.root/ref).read_bytes()).digest())
                    picture,message=thumbnail(ref)
                    self.assertIsNotNone(picture,message)
        finally:
            project.setFileName(previous)

    def test_combined_sql_failure_rolls_back_rows_and_files(self):
        counts=[self.db.execute(f'SELECT count(*) FROM {table}').fetchone()[0] for table in ('desordres','observations','photos')]
        with self.assertRaises(sqlite3.IntegrityError):
            save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=POINT,initial={**OBS,'urgence_id':'inconnue'},photos=self.photo_items())
        self.assertEqual(counts,[self.db.execute(f'SELECT count(*) FROM {table}').fetchone()[0] for table in ('desordres','observations','photos')])
        self.assertFalse(list((self.root/'medias').glob('import-*')))
        with patch('gemapi_qgis.surveillance_media.shutil.copyfileobj',side_effect=OSError('Disque indisponible')):
            with self.assertRaises(OSError):save(self.db,'observations',OBS,self.parent,photos=self.photo_items())
        self.assertFalse(list((self.root/'medias').glob('import-*')))

    def test_invalid_deleted_parent_missing_geometry_and_urgency(self):
        for parent in [('cours_eau',str(uuid4())),('digues',str(uuid4())),None]:
            with self.assertRaises((ValueError,sqlite3.IntegrityError)):save(self.db,'observations',OBS,parent)
        with self.assertRaises(ValueError):save(self.db,'desordres',{},self.parent)
        with self.assertRaises(ValueError):save(self.db,'observations',{**OBS,'urgence_id':None},self.parent)
        with self.assertRaises(ValueError):save(self.db,'desordres',{'date_debut':'2025-01-01'},self.parent,geometry=QgsGeometry.fromWkt('POINT EMPTY'))
        with closing(connect(self.path,'Lecture seule',readonly=True)) as reader:
            with self.assertRaises(ValueError):save(reader,'observations',OBS,self.parent,photos=self.photo_items())
        self.assertFalse((self.root/'medias').exists())

    def test_media_missing_invalid_collision_and_recovery(self):
        items=self.photo_items();items[1]['source']=str(self.root/'absent.jpg')
        with self.assertRaises(OSError):save(self.db,'observations',OBS,self.parent,photos=items)
        invalid=self.external/'invalid.jpg';invalid.write_text('pas une image')
        with self.assertRaises(ValueError):save(self.db,'observations',OBS,self.parent,photos=[{'source':str(invalid)}])
        collision=uuid4();folder=self.root/'medias'/('import-'+str(collision));folder.mkdir(parents=True)
        user=folder/'utilisateur.txt';user.write_text('conserver')
        with patch('gemapi_qgis.surveillance_media.uuid4',return_value=collision):
            with self.assertRaises(FileExistsError):save(self.db,'observations',OBS,self.parent,photos=self.photo_items())
        self.assertEqual(user.read_text(),'conserver')
        batch=MediaBatch(self.root,self.photo_items(),directory=patrimonial_directory(self.db, self.parent));batch.prepare() # interruption simulée avant SQL
        journal=batch.directory/'pending.json'
        self.assertEqual(recover(self.db,self.root,journal),2);self.assertFalse(batch.directory.exists())

    def test_recovery_keeps_referenced_and_modified_files(self):
        batch=MediaBatch(self.root,self.photo_items(),directory=patrimonial_directory(self.db, self.parent));batch.prepare()
        from gemapi_qgis.spatialite_operations import insert
        obs,_=save(self.db,'observations',OBS,self.parent)
        with transaction(self.db):insert(self.db,'photos',{'observation_id':obs,'storage_key':batch.records[0]['values']['storage_key']})
        second=batch.created[1][0];second.write_bytes(b'changed')
        with self.assertRaises(ValueError):recover(self.db,self.root,batch.directory/'pending.json')
        self.assertTrue(batch.created[0][0].exists());self.assertTrue(second.exists())
        # Une interruption après commit conserve les fichiers référencés.
        second.write_bytes(Path(self.images[1]).read_bytes())
        self.assertEqual(recover(self.db,self.root,batch.directory/'pending.json'),1)
        self.assertTrue(batch.created[0][0].is_file())

    def test_widgets_switch_clear_and_cancel_without_copy(self):
        selector=ParentSelector(self.db,disorders=True);self.assertIsNone(selector.value())
        prior = None
        for family in (*PARENTS,'desordres'):
            uid=self.db.execute(f'SELECT id FROM {family} LIMIT 1').fetchone()[0]
            selector.family.setCurrentIndex(selector.family.findData(family))
            self.assertEqual(selector.value(), prior)
            prior = (family, uid)
            selector.set_parent(prior);self.assertEqual(selector.value(), prior)
        selector.set_parent(self.parent);self.assertEqual(selector.value(),self.parent)
        selector.family.setCurrentIndex(selector.family.findData('ah_ouvrage'));self.assertEqual(selector.value(),self.parent)
        selector.set_parent(None);self.assertIsNone(selector.value())
        fields=Attributes(self.db,'observations');self.assertEqual(fields.values()['urgence_id'],'RefUrgence:99')
        photos=PendingPhotos(self.db);photos.add_files(self.images)
        self.assertEqual(len(photos.values()),2);photos.remove_current();self.assertEqual(len(photos.values()),1)
        self.assertFalse((self.root/'medias').exists())
        for widget in (selector,fields,photos):widget.deleteLater()

    def test_patrimony_picker_filters_and_pages_without_choosing(self):
        from qgis.PyQt.QtCore import Qt
        from qgis.PyQt.QtTest import QTest
        from qgis.PyQt.QtWidgets import QLineEdit
        from gemapi_qgis.patrimony_picker import MORE_ROLE, PatrimonyResults

        search = QLineEdit()
        labels = {str(i): f'Saule {i:03d}' for i in range(125)}
        picker = PatrimonyResults(search,
            lambda _, text, limit: [(uid, name) for uid, name in labels.items() if text.casefold() in name.casefold()][:limit],
            lambda _, uid: labels.get(uid))
        choices = []
        picker.chosen.connect(choices.append)
        picker.set_family('vegetation', '124')
        self.assertEqual(picker.currentData(), '124')
        command = picker.count() - 1
        self.assertTrue(picker.itemData(command, MORE_ROLE))
        self.assertIsNone(picker.itemData(command))
        picker.setCurrentIndex(command)
        picker.activate(command)
        self.assertEqual(picker.currentData(), '124')
        self.assertEqual(picker.count(), 126)
        self.assertEqual(choices, [])
        picker.hidePopup()
        search.setText('introuvable')
        QTest.keyClick(search, Qt.Key_Return)
        self.assertEqual(picker.count(), 2)
        self.assertEqual(picker.itemText(0), 'Aucun résultat')
        self.assertEqual(picker.currentData(), '124')
        search.setText('sAuLe 00')
        QTest.qWait(250)
        self.assertEqual(picker.count(), 12)
        search.clear()
        self.assertEqual(picker.family, 'vegetation')
        self.assertEqual(picker.limit, 100)
        self.assertEqual(picker.currentData(), '124')
        picker.setCurrentIndex(picker.findData('0'))
        self.assertEqual(choices, ['0'])
        picker.deleteLater()
        search.deleteLater()

    def test_proximity_observation_parent_candidates(self):
        from gemapi_qgis.patrimony_spatial import candidate_query
        uid, wkt = self.db.execute('SELECT id,AsText(ST_PointOnSurface(geometry)) FROM vegetation '
                                   'WHERE geometry IS NOT NULL LIMIT 1').fetchone()
        families = (*PARENTS, 'desordres')
        rows = self.db.execute(candidate_query(wkt, 500, families=families, details=True)).fetchall()
        self.assertTrue(any(row[:2] == ('vegetation', uid) for row in rows))
        self.assertFalse(self.db.execute(candidate_query('POINT(0 0)', 1, families=families, details=True)).fetchall())
        self.assertFalse(self.db.execute(candidate_query(wkt, 0, families=(), details=True)).fetchall())

    def test_native_form_cancels_pending_sizing_on_close(self):
        from qgis.PyQt.QtWidgets import QWidget
        from gemapi_qgis.patrimony_forms import FormSizing
        form = QWidget()
        controller = FormSizing(form)
        form.installEventFilter(controller)
        form.show()
        self.assertTrue(controller.timer.isActive())
        form.close()
        self.assertFalse(controller.timer.isActive())

    def test_proximity_geometry_variants_and_inheritance_in_cc50(self):
        from tests.model.test_prestations_objets_912 import Fixture
        from gemapi_qgis.patrimony_spatial import candidate_query
        from gemapi_qgis.spatialite import transaction
        fixture = Fixture(self.root / 'cc50.sqlite', 3950)
        with closing(fixture.db) as db:
            with transaction(db):
                shapes = (('geom_points', 'MULTIPOINT((5 0))'), ('geom_lignes', 'MULTILINESTRING((4 0,7 0))'),
                          ('geom_polygones', 'MULTIPOLYGON(((4 -1,7 -1,7 1,4 -1)))'))
                assets = []
                for column, shape in shapes:
                    uid = str(uuid4())
                    db.execute(f"""INSERT INTO vegetation(id, digue_id, designation, date_debut,
                                    famille_vegetation, {column})
                                    SELECT ?, ?, 'Végétation fictive', '2025-01-01', id, GeomFromText(?, 3950)
                                    FROM familles_vegetation ORDER BY id LIMIT 1""", (uid, fixture.digue, shape))
                    assets.append(uid)
            inherited, _ = save(db, 'desordres', {'date_debut':'2025-01-01'}, ('vegetation', assets[2]))
            own, _ = save(db, 'desordres', {'date_debut':'2025-01-01'}, ('digues', fixture.digue),
                          geometry=QgsGeometry.fromWkt('LINESTRING(4 0,7 0)'))
            query = candidate_query('POINT(5 0)', 1, families=(*PARENTS, 'desordres'), details=True)
            with closing(fixture.reader()) as reader:
                rows = {(family, uid) for family, uid, _, _ in reader.execute(query)}
                self.assertTrue({('vegetation', uid) for uid in assets} <= rows)
                self.assertTrue({('desordres', inherited), ('desordres', own)} <= rows)
                prestation_scope = reader.execute(candidate_query('POINT(5 0)', 1)).fetchall()
                self.assertIn(('vegetation', assets[0]), prestation_scope)

    def test_interrupted_process_leaves_recoverable_batch(self):
        code=('import sys,os; from qgis.core import QgsApplication; app=QgsApplication([],False); app.initQgis(); '
              'from gemapi_qgis.surveillance_media import MediaBatch; '
              'MediaBatch(sys.argv[1],[{"source":sys.argv[2]}],directory=sys.argv[3]).prepare(); os._exit(23)')
        result=subprocess.run([sys.executable,'-c',code,str(self.root),self.images[0],patrimonial_directory(self.db, self.parent)],timeout=30,capture_output=True)
        self.assertEqual(result.returncode,23,result.stderr)
        journals=pending(self.root);self.assertEqual(len(journals),1)
        self.assertEqual(recover(self.db,self.root,journals[0]),1)

    def test_categories_and_shared_media_aliases(self):
        category,kind=self.db.execute('SELECT categorie_id,id FROM types_desordre WHERE categorie_id IS NOT NULL LIMIT 1').fetchone()
        other=self.db.execute('SELECT id FROM categories_desordre WHERE id<>? LIMIT 1',(category,)).fetchone()[0]
        with self.assertRaises(ValueError):
            save(self.db,'desordres',{'date_debut':'2025-01-01','categorie_desordre_id':other,'type_desordre_id':kind},self.parent,geometry=POINT)
        fields=Attributes(self.db,'desordres');fields.fields['categorie_desordre_id'].setCurrentIndex(fields.fields['categorie_desordre_id'].findData(category))
        self.assertGreaterEqual(fields.fields['type_desordre_id'].findData(kind),0)
        fields.fields['categorie_desordre_id'].setCurrentIndex(fields.fields['categorie_desordre_id'].findData(other))
        self.assertEqual(fields.fields['type_desordre_id'].findData(kind),-1)
        item, = self.photo_items()[:1]
        batch = MediaBatch(self.root, [{**item, "reference": f"photos/digues/{uuid4()}.jpg"}])
        batch.prepare()
        ref=batch.records[0]['values']['storage_key']
        uid=self.db.execute('SELECT id FROM prestations LIMIT 1').fetchone()[0]
        with transaction(self.db):self.db.execute('INSERT INTO photos(prestation_id,storage_key) VALUES(?,?)',(uid,ref.removeprefix('photos/')))
        self.assertEqual(recover(self.db,self.root,batch.directory/'pending.json'),0)
        self.assertTrue(batch.created[0][0].is_file());fields.deleteLater()


if __name__=='__main__':unittest.main()
