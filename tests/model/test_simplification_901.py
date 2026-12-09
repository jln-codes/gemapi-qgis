"""Épreuves indépendantes du modèle 901 dans les dix SCR de stockage."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.generer import build
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.spatialite_operations import insert

# Matrice attendue écrite indépendamment du catalogue SQL.
SHAPES = {
    'POINT': 'POINT(0 0)', 'MULTIPOINT': 'MULTIPOINT((0 0),(10 0))',
    'LINESTRING': 'LINESTRING(0 0,10 0)',
    'MULTILINESTRING': 'MULTILINESTRING((0 0,10 0),(10 1,20 1))',
    'POLYGON': 'POLYGON((0 0,10 0,10 10,0 10,0 0))',
    'MULTIPOLYGON': 'MULTIPOLYGON(((0 0,10 0,10 10,0 10,0 0)),((20 0,30 0,30 10,20 10,20 0)))',
}
ALL = set(SHAPES)
CONTRACT = {
    'digues': ('geom', {'LINESTRING'}), 'ah_sections': ('geom_reference', {'LINESTRING'}),
    'ah_ouvrage': ('geom', {'LINESTRING'}), 'ah_stockage': ('geom', {'POLYGON'}),
    'sites_terrestres': ('geom', {'MULTIPOLYGON'}),
    'parties_physiques': ('geometry', {'LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'}),
    'structures_constitutives': ('geometry', {'LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'}),
    'equipements_mesure': ('geometry', {'POINT','MULTIPOINT'}),
    'cheminements': ('geometry', {'LINESTRING','MULTILINESTRING'}),
    **{t: ('geometry', ALL) for t in ('ouvrages_hydrauliques','ouvrages_particuliers','vegetation','desordres')},
    'prestations': ('geom', ALL),
}


def geometry(db, wkt, srid):
    return db.execute('SELECT GeomFromText(?,?)', (wkt, srid)).fetchone()[0]


def seed(db, srid):
    system, ah, digue, tech, supplier = [str(uuid4()) for _ in range(5)]
    with transaction(db):
        insert(db, 'systemes', dict(id=system, libelle='Système fictif'))
        insert(db, 'ah', dict(id=ah, nom='AH fictif'))
        insert(db, 'digues', dict(id=digue, systeme_endiguement_id=system, nom='Digue fictive',
                                  geom=geometry(db, SHAPES['LINESTRING'], srid)))
        insert(db, 'techniciens', dict(id=tech, nom='Agent fictif'))
        insert(db, 'prestataires', dict(id=supplier, nom='Équipe fictive'))
    first = lambda table: db.execute('SELECT id FROM '+table+' ORDER BY id LIMIT 1').fetchone()[0]
    return {
        'digues': dict(systeme_endiguement_id=system, nom='Essai'),
        'ah_sections': dict(ah_id=ah, valide_par='Recette', date_validation='2026-01-01T00:00:00Z'),
        'ah_ouvrage': dict(ah_id=ah), 'ah_stockage': dict(ah_id=ah, nom='Stockage fictif'),
        'sites_terrestres': dict(nom='Site fictif'),
        'parties_physiques': dict(digue_id=digue, type_partie_id='RISBERME', valid=1),
        'structures_constitutives': dict(digue_id=digue, type_structure_id=first('types_structure')),
        'equipements_mesure': dict(type_id=first('types_equipement_mesure')),
        'ouvrages_hydrauliques': dict(digue_id=digue), 'ouvrages_particuliers': {},
        'cheminements': dict(digue_id=digue, designation='Chemin fictif',type_cheminement_id=first('types_cheminement')),
        'vegetation': dict(digue_id=digue,designation='Végétation fictive',famille_vegetation=first('familles_vegetation')),
        'desordres': dict(digue_id=digue),
        'prestations': dict(digue_id=digue, technicien_id=tech,prestataire_id=supplier,
            type_prestation_id=first('types_prestations'),statut_id=first('statuts_prestations'),
            date_debut='2026-01-01',date_fin='2026-01-01',origine_mesures='Prestation',capture_le='2026-01-01T00:00:00Z'),
    }


class Simplification901(unittest.TestCase):
    def test_ten_catalogues_and_three_business_crs(self):
        output = ROOT/'audits/GEMAPI-SIMPLIFICATION-01'
        output.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output) as temp:
            for srid in (2154, *range(3942,3951)):
                with self.subTest(srid=srid):
                    path = build(Path(temp)/f'{srid}.sqlite',srid=srid)
                    with closing(connect(path,'Recette')) as db:
                        self.assertEqual(db.execute('PRAGMA user_version').fetchone(),(903,))
                        self.assertEqual(db.execute('SELECT DISTINCT srid FROM geometry_columns').fetchall(),[(srid,)])
                        self.assertIsNone(db.execute("SELECT 1 FROM sqlite_schema WHERE name='digues_reperes'").fetchone())
                        self.assertNotIn('geometry_reperage',[c[1] for c in db.execute('PRAGMA table_info(parties_physiques)')])
                        for table,count in [('types_cheminement',9),('types_ouvrage_particulier',14),('types_ouvrage_hydraulique',23)]:
                            self.assertEqual(db.execute('SELECT count(*) FROM '+table).fetchone(),(count,))
                        for table, in db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND sql LIKE '%STRICT%'").fetchall():
                            fields=[c[1] for c in db.execute('PRAGMA table_xinfo('+table+')') if not c[6] and c[1] not in {'version','modifie_par','date_modification','nombre_points','longueur_m','surface_m2','type_geometrie','type_geometrie_postgis'}]
                            for sql in [f'INSERT INTO {table} DEFAULT VALUES',f'DELETE FROM {table}',f'UPDATE {table} SET '+','.join(f'{c}={c}' for c in fields)]:
                                db.execute('EXPLAIN '+sql).fetchall()
                        if srid in (2154,3946,3950):
                            self.exercise(db,path,srid)
                        self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
                        self.assertEqual(db.execute('PRAGMA integrity_check').fetchall(),[('ok',)])

    def exercise(self,db,path,srid):
        values=seed(db,srid)
        with closing(connect(path,'Lecteur indépendant',readonly=True)) as reader:
            for table,(column,allowed) in CONTRACT.items():
                for kind,wkt in SHAPES.items():
                    with self.subTest(table=table,kind=kind,srid=srid):
                        uid=str(uuid4()); shape=geometry(db,wkt,srid)
                        if kind in allowed:
                            with transaction(db):insert(db,table,dict(values[table],id=uid,**{column:shape}))
                            self.assertEqual(reader.execute(f'SELECT GeometryType({column}) FROM {table} WHERE id=?',(uid,)).fetchone(),(kind,))
                        else:
                            with self.assertRaises(sqlite3.IntegrityError):
                                with transaction(db):
                                    physical = next(c[0] for c in db.execute("SELECT f_geometry_column FROM geometry_columns WHERE f_table_name=?",(table,))) if column=='geometry' else column
                                    insert(db,table,dict(values[table],id=uid,**{physical:shape}))
                invalid=[None,b'invalid blob',geometry(db,'POLYGON((0 0,10 10,0 10,10 0,0 0))',srid),
                         geometry(db,'GEOMETRYCOLLECTION(POINT(0 0))',srid),
                         geometry(db,SHAPES[sorted(allowed)[0]],3946 if srid==2154 else 2154),
                         geometry(db,'LINESTRING EMPTY',srid),geometry(db,'POINT Z(0 0 1)',srid)]
                physical = next(c[0] for c in db.execute("SELECT f_geometry_column FROM geometry_columns WHERE f_table_name=?",(table,))) if column=='geometry' else column
                for shape in invalid:
                    with self.subTest(table=table,invalid=True,srid=srid):
                        with self.assertRaises(sqlite3.IntegrityError):
                            with transaction(db):insert(db,table,dict(values[table],id=str(uuid4()),**{physical:shape}))
                        uid=db.execute(f'SELECT id FROM {table} WHERE {physical} IS NOT NULL LIMIT 1').fetchone()[0]
                        with self.assertRaises(sqlite3.IntegrityError):
                            with transaction(db):db.execute(f'UPDATE {table} SET {physical}=? WHERE id=?',(shape,uid))
            # Une FK hydrographique descriptive n'impose ni proximité ni orientation.
            with transaction(db):
                river=str(uuid4())
                insert(db,'cours_eau',dict(id=river,nom='Cours fictif éloigné',source='Recette',
                                         geom=geometry(db,'MULTILINESTRING((1000 1000,2000 1000))',srid)))
                db.execute('UPDATE digues SET cours_eau_id=?',(river,));db.execute('UPDATE ah SET cours_eau_id=?',(river,))
            before=db.execute('SELECT id,geom FROM digues ORDER BY id').fetchall()
            sections=db.execute('SELECT id,geom_reference,version FROM ah_sections ORDER BY id').fetchall()
            with transaction(db):
                db.execute("UPDATE cours_eau SET geom=GeomFromText('MULTILINESTRING((3000 1000,4000 1000))',?) WHERE id=?",(srid,river))
            self.assertEqual(before,reader.execute('SELECT id,geom FROM digues ORDER BY id').fetchall())
            self.assertEqual(sections,reader.execute('SELECT id,geom_reference,version FROM ah_sections ORDER BY id').fetchall())
            with self.assertRaises(sqlite3.IntegrityError):
                with transaction(db):db.execute('UPDATE ah SET cours_eau_id=?',(str(uuid4()),))
            with transaction(db):db.execute('UPDATE ah SET cours_eau_id=NULL')
            # Une modification attributaire incrémente la révision générale de section.
            uid,_,version=sections[0]
            with transaction(db):db.execute("UPDATE ah_sections SET commentaire='Suivi général' WHERE id=?",(uid,))
            self.assertEqual(reader.execute('SELECT version FROM ah_sections WHERE id=?',(uid,)).fetchone(),(version+1,))
            with transaction(db):
                self.assertEqual(db.execute("UPDATE ah_sections SET commentaire='Périmé' WHERE id=? AND version=?",(uid,version)).rowcount,0)


if __name__=='__main__':unittest.main()
