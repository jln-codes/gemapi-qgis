"""Contrat 913 : captures, dimensions, familles et protections transactionnelles."""
from contextlib import closing
import sqlite3
import unittest

from tests.model import test_prestations_objets_912 as legacy
from tests.model.test_prestations_objets_912 import Fixture, POLYGON, CAPTURE, NEW_CAPTURE
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.report_analytics import sector_balances
from plugin.gemapi_qgis.report_scope import sector_contacts_sql


class Mixed(legacy.Contract):
    fixture = Fixture

    def mixed(self, f=None, *, disorders=False):
        f = f or self.f
        p = f.prestation()
        objects = []
        for table, fk, wkt in (
            ('equipements_mesure','equipement_mesure_id','MULTIPOINT(1 0,1 0,2 0)'),
            ('equipements_mesure','equipement_mesure_id','POINT(1 0)'),
            ('cheminements','cheminement_id','LINESTRING(0 0,8 0)'),
            ('cheminements','cheminement_id','MULTILINESTRING((4 0,10 0),(12 0,14 0))'),
            ('ouvrages_particuliers','ouvrage_particulier_id',POLYGON),
            ('ouvrages_particuliers','ouvrage_particulier_id','POLYGON((5 0,15 0,15 10,5 10,5 0))'),
        ):
            if disorders:
                table, fk = 'desordres', 'desordre_id'
            obj = f.objet(table,wkt)
            objects.append((obj, fk, f.link(p,obj,fk)))
        f.capture(p)
        return p, objects

    def test_three_dimensions_and_sources(self):
        for disorders in (False,True):
            with self.subTest(disorders=disorders), transaction(self.db):
                p, objects = self.mixed(disorders=disorders)
            self.assertEqual(self.f.row(p)[:6],('GEOMETRYCOLLECTION',2154,2,12,150,'1.25'))
            self.assertEqual(self.db.execute('SELECT type_geometrie,type_geometrie_postgis,surface_ha FROM prestations WHERE id=?',(p,)).fetchone(),('Mixte','ST_GeometryCollection',.015))
            self.assertEqual(self.db.execute('SELECT nombre_objets FROM v_emprises_associations WHERE prestation_id=?',(p,)).fetchone(),(6,))
            for name, kind in (('points','MULTIPOINT'),('lignes','MULTILINESTRING'),('polygones','MULTIPOLYGON')):
                self.assertEqual(self.db.execute(f'SELECT id,GeometryType(geom),qgis_fid FROM qgis_prestations_carte_{name} WHERE id=?',(p,)).fetchone(),
                                 (p,kind,self.db.execute('SELECT rowid FROM prestations WHERE id=?',(p,)).fetchone()[0]))
            self.assertEqual(self.db.execute("SELECT CheckSpatialIndex('prestations','geom')").fetchone(),(1,))

    def test_single_source_exact_and_null_dimensions(self):
        for wkt in ('POINT(1 1)','MULTIPOINT(1 1)','MULTIPOINT(1 1,1 1)',
                    'LINESTRING(0 0,4 0)','MULTILINESTRING((0 0,4 0))',POLYGON):
            with self.subTest(wkt=wkt), transaction(self.db):
                p=self.f.prestation()
                obj=self.f.objet('ouvrages_particuliers',wkt)
                self.f.link(p,obj,'ouvrage_particulier_id');self.f.capture(p)
                self.assertEqual(self.db.execute('SELECT p.geom=o.geometry FROM prestations p,ouvrages_particuliers o WHERE p.id=? AND o.id=?',(p,obj)).fetchone(),(1,))

    def test_two_dimensions_and_same_dimension_multifamily(self):
        for second, fk, shape, expected in (
            ('ouvrages_particuliers','ouvrage_particulier_id','POINT(5 5)',('MULTIPOINT',2,None,None)),
            ('cheminements','cheminement_id','LINESTRING(0 0,10 0)',('GEOMETRYCOLLECTION',1,10,None)),
            ('ouvrages_particuliers','ouvrage_particulier_id',POLYGON,('GEOMETRYCOLLECTION',1,None,100)),
        ):
            with transaction(self.db):
                p=self.f.prestation()
                self.f.link(p,self.f.objet('equipements_mesure','POINT(1 1)'))
                self.f.link(p,self.f.objet(second,shape),fk);self.f.capture(p)
            row=self.f.row(p)
            self.assertEqual((row[0],*row[2:5]),expected)

    def test_historical_capture_and_explicit_reassociation(self):
        with transaction(self.db):
            p,objects=self.mixed()
        saved=self.f.row(p)
        obj,fk,link=objects[0]
        with transaction(self.db):
            self.db.execute("UPDATE equipements_mesure SET geom_points=GeomFromText('MULTIPOINT(3 0)',2154) WHERE id=?",(obj,))
        self.assertEqual(self.f.row(p),saved)
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?',(link,))
        with transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?',(link,))
            self.f.link(p,obj,fk);self.f.capture(p,CAPTURE)
        self.assertNotEqual(self.f.row(p)[-1],saved[-1])
        self.assertEqual(self.f.row(p)[7],CAPTURE)

    def test_invalid_shapes_and_forged_mixed_capture(self):
        for shape in ('GEOMETRYCOLLECTION(POINT(1 1),LINESTRING(0 0,1 0))','POINT EMPTY','POINT Z(1 1 1)'):
            with self.subTest(shape=shape),self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
                self.f.prestation(shape)
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.f.objet('equipements_mesure','POINT EMPTY')
        with transaction(self.db): p,objects=self.mixed()
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.db.execute('UPDATE prestations SET geom=ST_UnaryUnion(geom) WHERE id=?',(p,))
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.db.execute("UPDATE prestations SET origine_mesures='Prestation' WHERE id=?",(p,))

    def test_wkb_stability_and_sector_contacts(self):
        with transaction(self.db):
            p,objects=self.mixed()
            self.db.execute('INSERT INTO troncons_virtuels(digue_id,debut_m,fin_m) VALUES(?,0,10)',(self.f.digue,))
        query='SELECT AsBinary(geom) FROM v_emprises_associations WHERE prestation_id=?'
        expected=self.db.execute(query,(p,)).fetchone()
        with closing(connect(self.f.path,readonly=True)) as other:
            for _ in range(5): self.assertEqual(other.execute(query,(p,)).fetchone(),expected)
        result=sector_balances(self.db)
        total=next(r for r in result if r['id']==self.f.digue)
        self.assertEqual((total['count'],total['points'],total['longueur'],total['surface']),(1,2,12,150))
        self.assertEqual(total['quantites'],{'sans unité':'1.25'})
        self.assertEqual((total['secteurs'][0]['count'],total['secteurs'][0]['points'],total['secteurs'][0]['longueur']),(1,2,10))
        # Correlated scope and analytical balance must agree.
        rows=self.db.execute('SELECT ('+'SELECT points FROM ('+sector_contacts_sql()+')) FROM prestations p WHERE id=?',(p,)).fetchall()
        self.assertEqual(rows,[(2,)])

    def test_mixed_desktop_attributes_preserve_blob(self):
        from plugin.gemapi_qgis.record import FIELDS,update_prestation
        with transaction(self.db): p,_=self.mixed()
        saved=self.f.row(p)
        values=dict(zip(FIELDS,self.db.execute(f"SELECT {','.join(FIELDS)} FROM prestations WHERE id=?",(p,)).fetchone()))
        revision,wkt=self.db.execute('SELECT date_modification,AsWKT(geom,17) FROM prestations WHERE id=?',(p,)).fetchone()
        parents=[('digues',self.f.digue)]
        self.assertTrue(update_prestation(self.db,p,revision,values,dict(values,description='Inventaire vérifié'),parents,parents,wkt,wkt,srid=2154))
        self.assertEqual(self.f.row(p),saved)

    def test_mixed_ten_storage_crs(self):
        from pathlib import Path
        for srid in (2154,*range(3942,3951)):
            with self.subTest(srid=srid):
                f=self.fixture(Path(self.temp)/f'mixed-{srid}.sqlite',srid)
                with closing(f.db),transaction(f.db): p,_=self.mixed(f)
                self.assertEqual(f.row(p)[:6],('GEOMETRYCOLLECTION',srid,2,12,150,'1.25'))


if __name__=='__main__': unittest.main()
