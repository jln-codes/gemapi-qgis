"""Oracle des FK physiques, puis scénarios géométriques explicitement attendus."""
from contextlib import closing
from pathlib import Path
import sys,tempfile,unittest,shutil,os,sqlite3
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from plugin.tools.demo_reference import demo_directory
from qgis.core import QgsApplication
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.report_data import build_report_query,prepare_rows,grouped_entries,normalized_filters
from gemapi_qgis.report_scope import STRUCTURAL,sector_contacts_sql
from gemapi_qgis.record import TARGETS
from model.generer import build

ROOT=Path(__file__).resolve().parents[2]


class Scope904(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication.instance() or QgsApplication([],False);cls.app.initQgis()

    def test_all_structural_objects_against_physical_fk_oracle(self):
        with closing(connect(demo_directory()/'montagny.sqlite','Recette',readonly=True)) as db:
            parents={}
            families=set(TARGETS)|{'systemes','ah','prestations'}
            for family in families:
                for fk in db.execute(f'PRAGMA foreign_key_list({family})'):
                    if fk[3]=='controle_rattachement':continue
                    if fk[2] not in families or family in ('ah','digues') and fk[3]=='cours_eau_id':continue
                    for uid,parent in db.execute(f'SELECT id,{fk[3]} FROM {family} WHERE {fk[3]} IS NOT NULL'):
                        parents[(family,uid)]=(fk[2],parent)
            ids={r[0] for r in db.execute('SELECT id FROM prestations')}
            chains={}
            for uid in ids:
                chain=[];current=('prestations',uid)
                while current in parents:
                    current=parents[current]
                    self.assertNotIn(current,chain,(uid,chain,current))
                    chain.append(current)
                chains[uid]=chain
            self.assertEqual(len(prepare_rows(db.execute(build_report_query({})).fetchall())),100)
            for family in STRUCTURAL:
                if family=='troncons_virtuels':continue
                table='milieux_naturels' if family=='milieu_naturel' else family
                for uid, in db.execute(f'SELECT id FROM {table}'):
                    expected={key for key,chain in chains.items() if (table,uid) in chain}
                    actual={r['id'] for r in prepare_rows(db.execute(build_report_query({family:[uid]})).fetchall())}
                    self.assertEqual(actual,expected,(family,uid))
                    self.assertEqual(db.execute(build_report_query({family:[uid]},count_only=True)).fetchone()[0],len(expected))
            # Intersection historique entre familles ; union à l'intérieur d'une famille.
            for table,field,parent in [('digues','systeme_endiguement_id','systemes'),('ah_stockage','ah_id','ah')]:
                for uid,owner in db.execute(f'SELECT id,{field} FROM {table}'):
                    expected={key for key,c in chains.items() if (table,uid) in c}
                    actual={r['id'] for r in prepare_rows(db.execute(build_report_query({table:[uid],parent:[owner]})).fetchall())}
                    self.assertEqual(actual,expected)
            autonomous=[uid for uid,c in chains.items() if not any(f in ('systemes','digues','ah','milieux_naturels','cours_eau') for f,_ in c)]
            allrows=prepare_rows(db.execute(build_report_query({'groups':['digues']})).fetchall())
            self.assertTrue(any('Sans unité structurante' in path[0][1] for path,_ in grouped_entries(allrows,['digues'])))

    def test_required_parent_and_secondary_prestation_are_preserved(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'audits') as folder:
            path=Path(folder)/'montagny.sqlite';shutil.copyfile(demo_directory()/'montagny.sqlite',path)
            with closing(connect(path,'Recette')) as db:
                uid,owner=db.execute('SELECT id,ouvrage_particulier_id FROM prestations WHERE ouvrage_particulier_id IS NOT NULL LIMIT 1').fetchone()
                before={r['id'] for r in prepare_rows(db.execute(build_report_query({})).fetchall())}
                # Depuis 905, un secondaire ne peut plus devenir autonome.
                # Préserver l'objectif historique : aucune prestation secondaire
                # ne disparaît du rapport non filtré, même après un essai refusé.
                with self.assertRaises(sqlite3.IntegrityError):
                    with transaction(db):
                        db.execute('UPDATE ouvrages_particuliers SET '+','.join(TARGETS[f].fk+'=NULL' for f in ('digues','ah_ouvrage','ah_sections','ah_stockage','milieux_naturels'))+' WHERE id=?',(owner,))
                rows=prepare_rows(db.execute(build_report_query({})).fetchall())
                row=next(r for r in rows if r['id']==uid)
                self.assertEqual({r['id'] for r in rows},before)
                self.assertGreater(len(row['parents']),1)
                self.assertEqual(row['parents'][0]['kind'],'ouvrages_particuliers')
                self.assertEqual(row['parents'][0]['id'],owner)

    def test_sector_geometry_and_distinct_historical_measures(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'audits') as folder:
            path=build(Path(folder)/'controle.sqlite',srid=3946)
            with closing(connect(path,'Recette')) as db:
                with transaction(db):
                    se,=db.execute("INSERT INTO systemes(date_debut,designation) VALUES('2024-01-01','SE fictif') RETURNING id").fetchone()
                    digue,=db.execute("INSERT INTO digues(date_debut,systeme_endiguement_id,designation,geom) VALUES ('2024-01-01',?,'Digue fictive',GeomFromText('LINESTRING(1700000 5200000,1701000 5200000)',3946)) RETURNING id",(se,)).fetchone()
                    other,=db.execute("INSERT INTO digues(date_debut,systeme_endiguement_id,designation,geom) VALUES ('2024-01-01',?,'Autre digue',GeomFromText('LINESTRING(1700000 5200000,1701000 5200000)',3946)) RETURNING id",(se,)).fetchone()
                    db.execute("INSERT INTO techniciens(nom) VALUES('Agent fictif')")
                    db.execute("INSERT INTO prestataires(nom) VALUES('Equipe fictive')")
                    sectors=[db.execute('INSERT INTO troncons_virtuels(digue_id,debut_m) VALUES(?,?) RETURNING id',(digue,a)).fetchone()[0] for a in (0,400,700)]
                    sql="""INSERT INTO prestations(digue_id,geom,quantite,unite,date_debut,date_fin,origine_mesures,capture_le,technicien_id,prestataire_id,type_prestation_id,statut_id)
                        SELECT ?,GeomFromText(?,3946),'320','m','2026-03-15','2026-03-15','Prestation','2026-03-15T12:00:00Z',
                        (SELECT id FROM techniciens LIMIT 1),(SELECT id FROM prestataires LIMIT 1),(SELECT id FROM types_prestations LIMIT 1),(SELECT id FROM statuts_prestations LIMIT 1) RETURNING id"""
                    geometries=[('POINT(1700200 5200000)',[0]),('POINT(1700400 5200000)',[1]),('POINT(1701000 5200000)',[2]),
                                ('LINESTRING(1700350 5200000,1700650 5200000)',[0,1]),
                                ('POLYGON((1700350 5199990,1700650 5199990,1700650 5200010,1700350 5200010,1700350 5199990))',[0,1]),
                                ('MULTIPOINT((1700200 5200000),(1700800 5200000))',[0,2]),('POINT(1700200 5200100)',[])]
                    expected={}
                    for geometry,hits in geometries:
                        uid,=db.execute(sql,(digue,geometry)).fetchone();expected[uid]=hits
                    uid,=db.execute(sql,(other,geometries[0][0])).fetchone();expected[uid]=[]
                for index,key in enumerate(sectors):
                    records=prepare_rows(db.execute(build_report_query({'troncons_virtuels':[key],'groups':['troncons_virtuels']},True)).fetchall())
                    self.assertEqual({r['id'] for r in records},{uid for uid,hits in expected.items() if index in hits})
                    self.assertTrue(all(r['quantite']=='320' for r in records))
                    line=next(uid for uid,hits in expected.items() if hits==[0,1] and db.execute('SELECT ST_Dimension(geom) FROM prestations WHERE id=?',(uid,)).fetchone()[0]==1)
                    if index<2:
                        record=next(r for r in records if r['id']==line)
                        self.assertEqual(record['own_length'],300)
                        self.assertEqual(record['sectors'][0]['longueur'],50 if index==0 else 250)
                records=prepare_rows(db.execute(build_report_query({'troncons_virtuels':sectors,'groups':['systemes','digues','troncons_virtuels']},True)).fetchall())
                self.assertEqual(len(records),6)
                self.assertGreater(len(grouped_entries(records,['troncons_virtuels'])),len(records))
                if os.environ.get('GEMAPI_REPORT_SAMPLE'):
                    destination=Path(os.environ['GEMAPI_REPORT_SAMPLE']).resolve()
                    self.assertTrue(destination.is_relative_to(ROOT/'audits'))
                    self.assertFalse(destination.exists())
                    shutil.copyfile(path,destination)
                with transaction(db):
                    db.execute('DELETE FROM troncons_virtuels')
                    for a in (0,900):db.execute('INSERT INTO troncons_virtuels(digue_id,debut_m) VALUES(?,?)',(digue,a))
                hits=prepare_rows(db.execute(build_report_query({'digues':[digue],'groups':['troncons_virtuels']},True)).fetchall())
                self.assertEqual(len(hits),7)
                self.assertEqual(sum(bool(r['sectors']) for r in hits),6)

    def test_group_contract(self):
        for groups in [('systemes','digues','troncons_virtuels'),('ah','ah_sections','type'),('provider','status','type')]:normalized_filters({'groups':groups})
        for groups in [('ah','digues'),('digues','systemes'),('ah_sections','ah_ouvrage'),('vegetation',)]:
            with self.assertRaises(ValueError):normalized_filters({'groups':groups})


if __name__=='__main__':unittest.main()
