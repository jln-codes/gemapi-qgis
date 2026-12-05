"""Contrôler le modèle et les opérations du plugin sur une copie de la démonstration."""
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import unittest
from uuid import NAMESPACE_URL, uuid4, uuid5

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plugin'))
from gemapi_app.record import FIELDS, LINKS, delete_prestation, insert_prestation, update_prestation
from gemapi_app.report_data import build_report_query, prepare_rows
from gemapi_app.spatialite import APPLICATION_ID, connect, transaction
from gemapi_app.spatialite_operations import Conflit, digue_enregistrer, digue_supprimer


class ModeleHistorique(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'avec espace.sqlite'
        shutil.copyfile(ROOT / 'demo/legacy.sqlite', self.path)
        self.db = connect(self.path, 'Recette historique', profile='patrimoine')
        self.addCleanup(self.db.close)

    def test_identite_catalogue(self):
        for identifier, name in self.db.execute("SELECT id,nom FROM prestataires"):
            self.assertEqual(identifier, str(uuid5(NAMESPACE_URL,
                "https://example.invalid/gemapi-qgis/demo/prestataire/" + name)))
        self.assertEqual(self.db.execute('PRAGMA application_id').fetchone()[0], APPLICATION_ID)
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 1)
        self.assertEqual(self.db.execute('SELECT DISTINCT srid FROM geometry_columns').fetchall(), [(3950,)])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
        self.assertFalse(self.db.execute('PRAGMA foreign_key_check').fetchall())
        tables = ['ah','ah_ouvrage','ah_sections','ah_stockage','communes','cours_eau','digues','digues_reperes',
                  'prestataires','prestations','prestations_categorie','sites_terrestres','sites_zones',
                  'statuts_prestations','techniciens','types_prestations']
        expected = [10,13,1,10,100,58,3,3,6,100,4,12,25,4,4,9]
        self.assertEqual([self.db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in tables],expected)

    def test_rattachement_differe_et_retour_arriere(self):
        row = self.db.execute('SELECT id,site_zone_id FROM prestations WHERE site_zone_id IS NOT NULL LIMIT 1').fetchone()
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            self.db.execute('UPDATE prestations SET site_zone_id=NULL WHERE id=?', (row[0],))
        with closing(connect(self.path,'lecteur',readonly=True)) as other:
            self.assertEqual(other.execute('SELECT id,site_zone_id FROM prestations WHERE id=?',(row[0],)).fetchone(),row)
        with transaction(self.db):
            self.db.execute('UPDATE prestations SET site_zone_id=NULL WHERE id=?',(row[0],))
            self.db.execute('UPDATE prestations SET site_zone_id=? WHERE id=?',(row[1],row[0]))

    def test_position_et_geometrie_zone(self):
        for clause in ("rive='Gauche'", "geom=MakePoint(0,0,3950)"):
            with self.subTest(clause=clause), self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
                self.db.execute('UPDATE prestations SET '+clause+' WHERE site_zone_id IS NOT NULL')

    def test_digue_sans_repere_refusee(self):
        identifier = str(uuid4())
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            self.db.execute('INSERT INTO digues(id,nom) VALUES(?,?)',(identifier,'Test'))
        self.assertIsNone(self.db.execute('SELECT id FROM digues WHERE id=?',(identifier,)).fetchone())

    def test_controle_repere_en_sql_direct(self):
        uid = self.db.execute('SELECT id FROM digues LIMIT 1').fetchone()[0]
        for sql in ('DELETE FROM _controle_reperes WHERE digue_id=?',
                    'UPDATE _controle_reperes SET nombre=99 WHERE digue_id=?'):
            with self.subTest(sql=sql), self.assertRaises(sqlite3.DatabaseError), transaction(self.db):
                self.db.execute(sql, (uid,))

    def test_reperage_et_revision(self):
        axis, signature = self.db.execute('SELECT id,signature FROM _axes WHERE admissible=1 LIMIT 1').fetchone()
        repere = digue_enregistrer(self.db,nom='Essai',riviere=axis,rive='G',debut=0.1,fin=0.3,signature=signature)
        digue, modification = self.db.execute('SELECT d.id,d.date_modification FROM digues d JOIN digues_reperes r ON d.id=r.digue_id WHERE r.id=?',(repere,)).fetchone()
        with self.assertRaises(Conflit):
            digue_supprimer(self.db,digue,repere,2,modification)
        digue_supprimer(self.db,digue,repere,1,modification)
        self.assertFalse(self.db.execute('SELECT 1 FROM digues WHERE id=?',(digue,)).fetchall())

    def test_auteur_et_concurrence(self):
        uid = self.db.execute('SELECT id FROM prestations LIMIT 1').fetchone()[0]
        with closing(connect(self.path,'autre',timeout=0,profile='patrimoine')) as other:
            with transaction(self.db):
                self.db.execute("UPDATE prestations SET description='Essai' WHERE id=?",(uid,))
                with self.assertRaises(sqlite3.OperationalError), transaction(other):
                    other.execute("UPDATE prestations SET description='Deuxième' WHERE id=?",(uid,))
            self.assertEqual(other.execute('SELECT modifie_par FROM prestations WHERE id=?',(uid,)).fetchone()[0],'Recette historique')
            with self.assertRaises(Conflit):
                delete_prestation(other,uid,'ancienne révision')

    def test_cycle_des_sept_rattachements(self):
        record = self.db.execute('SELECT '+','.join(FIELDS)+' FROM prestations ORDER BY id LIMIT 1').fetchone()
        values = {f:str(v) if v is not None else '' for f,v in zip(FIELDS,record)}
        values.update(position='Indéfini',rive='Indéfinie',intitule="Test de l’édition")
        with closing(connect(self.path,'Prestations',profile='prestations')) as db:
            for family, (_, fk) in LINKS.items():
                with self.subTest(family=family):
                    parent = db.execute(f'SELECT id FROM {family} ORDER BY id LIMIT 1').fetchone()[0]
                    geom = None if family in ('ah_stockage','ah_ouvrage','sites_zones') else 'MULTIPOINT((1650000 9200000))'
                    links = [(family,parent)]
                    uid = insert_prestation(db,values,links,geom,srid=3950)
                    rev, actual = db.execute(f'SELECT date_modification,{fk} FROM prestations WHERE id=?',(uid,)).fetchone()
                    self.assertEqual(actual,parent)
                    changed = dict(values,intitule='Modification')
                    self.assertTrue(update_prestation(db,uid,rev,values,changed,links,links,geom,geom,srid=3950))
                    with self.assertRaises(Conflit):
                        delete_prestation(db,uid,rev)
                    rev = db.execute('SELECT date_modification FROM prestations WHERE id=?',(uid,)).fetchone()[0]
                    delete_prestation(db,uid,rev)
                    self.assertIsNone(self.db.execute('SELECT id FROM prestations WHERE id=?',(uid,)).fetchone())

    def test_profils_locaux(self):
        for profile in ('consultation','prestations','patrimoine'):
            with self.subTest(profile=profile), closing(connect(self.path,'Agent',profile=profile)) as db:
                for table, field in [('prestations','description'),('digues','commentaire'),('prestataires','nom')]:
                    sql = f'UPDATE {table} SET {field}={field} WHERE rowid=(SELECT min(rowid) FROM {table})'
                    allowed = (table == 'prestations' and profile != 'consultation' or
                               table == 'digues' and profile == 'patrimoine')
                    if allowed:
                        with transaction(db):
                            db.execute(sql)
                    else:
                        with self.assertRaises(sqlite3.DatabaseError), transaction(db):
                            db.execute(sql)
        with closing(connect(self.path,'Agent',profile='patrimoine',readonly=True)) as db:
            self.assertTrue(db.readonly)
            with self.assertRaises(sqlite3.DatabaseError), transaction(db):
                db.execute("UPDATE digues SET nom='refus'")

    def test_rapport_avec_et_sans_carte(self):
        for geo in (False,True):
            rows = prepare_rows(self.db.executeSql(build_report_query({},include_geometry=geo)))
            self.assertEqual(len({r['id'] for r in rows}),100)
        self.assertEqual(len(LINKS),7)


if __name__ == '__main__':
    unittest.main()
