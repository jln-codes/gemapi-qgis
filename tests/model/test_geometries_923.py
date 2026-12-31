"""Qualification SQL des géométries effectives du modèle 925."""
from pathlib import Path
import unittest
from contextlib import closing
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sqlite3
from model.profils import profile_sql, APPLICATIONS
from plugin.gemapi_qgis import spatialite as sp, reclassification as rc
from plugin.gemapi_qgis.database_builder import install_schema
from tests.model.test_prestations_objets_912 import Fixture, uid, CAPTURE
from plugin.gemapi_qgis.spatialite import transaction
from plugin.gemapi_qgis.linked_objects import CLASSIFICATION, DIMENSION_CHANGE, change_dimension, linked_record
from plugin.gemapi_qgis.spatialite_operations import insert
from plugin.gemapi_qgis.record import TARGETS

def open_db(path,profile,actor=None):
    with patch.object(sp,'APPLICATION_ID',APPLICATIONS[profile]):
        return sp.connect(path,actor)

def bench(path,profile,srid):
    schema=path.with_suffix('.sql')
    schema.write_text(profile_sql("gemapi" if sp.EDITION == "seah-suivi" else profile,srid))
    with closing(sp.connect(path,create=True)) as db:
        install_schema(db,srid,schema=schema)
    f=Fixture.__new__(Fixture)
    f.srid,f.path=srid,path
    with closing(open_db(path,profile)) as db:
        f.actor=sp.create_technician(db,'Essai fictif')
    with closing(open_db(path,profile,f.actor)) as db:
        f.db=db
        f.seed(site=profile=='gemapi')
        q=db.execute
        one=lambda s,*a:q(s,a).fetchone()
        print(profile,srid,one('select sqlite_version(),spatialite_version()'),flush=True)
        refused=[]
        def reject(label,fn,expected=''):
            try:
                with transaction(db):
                    fn()
            except sqlite3.IntegrityError as e:
                assert expected in str(e),(label,e)
                refused.append(label)
            else: raise AssertionError(label)
        # Une session QGIS conserve le même instant d'écriture entre plusieurs gestes.
        watercourse = uid()
        with transaction(db):
            q("""INSERT INTO cours_eau(id,designation,direction,geom)
                 VALUES(?,'Cours d’eau fictif',1,GeomFromText('MULTILINESTRING((0 0,10 10))',?))""",
              (watercourse, srid))
            state = "SELECT direction, date_modification, modifie_par FROM cours_eau WHERE id=?"
            previous = one(state, watercourse)[1]
            q("UPDATE cours_eau SET geom=geom WHERE id=?", (watercourse,))
            assert one(state, watercourse)[0] == 1
            for trace in ("MULTILINESTRING((0 0,8 9,10 10))",
                          "MULTILINESTRING((0 0,7 8,10 10))",
                          "MULTILINESTRING((0 0,9 10))"):
                q("UPDATE cours_eau SET geom=GeomFromText(?,?) WHERE id=?", (trace, srid, watercourse))
                direction, stamp, author = one(state, watercourse)
                assert direction is None and stamp > previous and author == f.actor
                previous = stamp
        # Les emprises racines sont indépendantes des géométries et rattachements des enfants.
        se, = one('SELECT id FROM systemes')
        ah = uid()
        polygon = 'MULTIPOLYGON(((0 0,10 0,10 10,0 10,0 0)),((20 20,30 20,30 30,20 30,20 20)))'
        with transaction(db):
            q("INSERT INTO ah(id,designation,date_debut) VALUES(?,'AH fictif','2024-01-01')", (ah,))
        for table, root in (('systemes', se), ('ah', ah)):
            assert one(f'SELECT geom FROM {table} WHERE id=?', root) == (None,)
            before = one(f'SELECT date_modification FROM {table} WHERE id=?', root)
            child = one('SELECT geom FROM digues WHERE id=?', f.digue)
            with transaction(db):
                q(f'UPDATE {table} SET geom=GeomFromText(?,?) WHERE id=?', (polygon, srid, root))
            assert one(f'SELECT GeometryType(geom), ST_NumGeometries(geom), ST_SRID(geom), modifie_par FROM {table} WHERE id=?', root) == ('MULTIPOLYGON', 2, srid, f.actor)
            assert one(f'SELECT date_modification FROM {table} WHERE id=?', root) != before
            assert one('SELECT geom FROM digues WHERE id=?', f.digue) == child
            saved = one(f'SELECT geom FROM {table} WHERE id=?', root)
            for label, expr in (('type', f"GeomFromText('POLYGON((0 0,10 0,10 10,0 0))',{srid})"),
                                ('invalide', f"GeomFromText('MULTIPOLYGON(((0 0,10 10,0 10,10 0,0 0)))',{srid})"),
                                ('SCR', f"GeomFromText('{polygon}',4326)"), ('BLOB', "X'010203'")):
                reject(f'emprise {table} {label}', lambda: q(f'UPDATE {table} SET geom={expr} WHERE id=?', (root,)))
                assert one(f'SELECT geom FROM {table} WHERE id=?', root) == saved
            with transaction(db):
                q(f'UPDATE {table} SET geom=NULL WHERE id=?', (root,))
            assert one(f'SELECT geom FROM {table} WHERE id=?', root) == (None,)
        def service(mode,blob=None,origin=None):
            k=uid()
            q("""INSERT INTO prestations(id,digue_id,type_prestation_id,prestataire_id,statut_id,
            date_debut,date_fin,geom,technicien_id,mode,origine_mesures,capture_le,quantite,unite)
            SELECT ?,?,t.id,?,s.id,'2026-03-01','2026-03-01',?,?,?,?,?,'17.50','u'
            FROM types_prestations t, statuts_prestations s ORDER BY t.id,s.id LIMIT 1""",
            (k,f.digue,f.prestataire,blob,f.actor,mode,origin,CAPTURE if origin else None))
            return k
        def obs(key,field='digue_id',wkt=None):
            k=uid()
            q(f"""INSERT INTO observations(id,{field},date_observation,geom_points)
            VALUES(?,?,'2026-02-01',CastToMultiPoint(GeomFromText(?,?)))""",(k,key,wkt,srid))
            return k
        def metrics(k):
            return one('select nombre_points,longueur_m,surface_m2,type_geometrie from v_mesures_prestations where id=?',k)
        def val(t,k):
            return one('select '+('geom' if t=='p' else 'geometry')+' from '+{'d':'v_desordres_geometrie','o':'v_observations_geometrie','p':'v_prestations_geometrie'}[t]+' where id=?',k)[0]
        def identity(k):
            return one('select id,mode,geom,date_modification,quantite,unite from prestations where id=?',k)
        def role(k):
            return one('select id,prestation_id,cree_par,cree_le,contribue_emprise from prestations_objets where id=?',k)
        with transaction(db):
            d=uid()
            q("insert into desordres(id,digue_id,date_debut) values(?,?,'2025-01-01')",(d,f.digue))
            direct=f.objet('desordres','POINT(1 1)')
            a=obs(f.digue)
            b=obs(d,'desordre_id')
            c=obs(f.digue,wkt='POINT(4 6)')
            x=obs(direct,'desordre_id')
            point=f.objet('equipements_mesure','POINT(1 1)')
            line=f.objet('cheminements','LINESTRING(5 0,15 0)')
            poly=f.objet('ouvrages_particuliers','POLYGON((0 0,10 0,10 10,0 10,0 0))')
            poly2=f.objet('ouvrages_particuliers','POLYGON((5 0,15 0,15 10,5 10,5 0))')
            info=f.objet('equipements_mesure','POINT(88 88)')
            parent=service('PARENT')
            mixed=service('ASSOCIATIONS')
            single=service('ASSOCIATIONS')
            only=f.link(single,d,'desordre_id')
            f.link(mixed,d,'desordre_id')
            source=f.link(mixed,direct,'desordre_id')
            q('UPDATE desordres SET digue_id=? WHERE id=?',(f.autre,direct))
            sensor=f.link(mixed,point)
            f.link(mixed,info,contribute=0)
            f.link(mixed,line,'cheminement_id')
            for z in (poly,poly2): f.link(mixed,z,'ouvrage_particulier_id')
        assert val('p',parent)==val('o',a)==val('d',d)==val('o',b)==val('p',single)
        assert val('o',x)==val('d',direct)
        assert metrics(mixed)==(1,15,150,'Mixte'),metrics(mixed)
        assert metrics(single)==(None,10,None,'Ligne')
        assert one('select longueur_m from digues where id=?',f.digue)==(10,)
        saved=val('p',mixed)
        with transaction(db):
            frozen=service('PROPRE',saved,'Objets associés')
            own=service('PROPRE',saved,'Prestation')
            pinned=service('PROPRE',val('d',d),'Patrimoine de rattachement')
        assert metrics(own)==metrics(frozen)==metrics(mixed)
        def snapshot():
            return [identity(i) for i in (mixed,parent,single)], [val(t,k) for t,k in [('d',direct),('o',c),('p',own),('p',pinned),('p',frozen)]]
        start=snapshot()
        def bad():
            q("update prestations set quantite='100' where id=?",(single,))
            q('delete from prestations_objets where id=?',(only,))
        reject('dernier',bad,'Emprise effective')
        assert identity(single)[4:]==('17.50','u') and role(only)[-1]==1
        reject('demotion',lambda:q('update prestations_objets set contribue_emprise=0 where id=?',(only,)),'Emprise effective')
        reject('vide',lambda:service('ASSOCIATIONS'),'Emprise effective')
        reject('parent+dessin',lambda:service('PARENT',saved),'CHECK')
        reject('propre vide',lambda:service('PROPRE',None,'Prestation'),'CHECK')
        reject('parent avec lien actif',lambda:f.link(parent,point),'Rôle')
        reject('double lien',lambda:f.link(mixed,point))
        reject('suppression',lambda:q('delete from equipements_mesure where id=?',(point,)))
        reject('observation dessinée sur D',lambda:obs(d,'desordre_id','POINT(1 2)'),'CHECK')
        reject('parent absent',lambda:q('update prestations set digue_id=null where id=?',(parent,)))
        reject('hors SCR',lambda:q('update desordres set geom_points=GeomFromText(?,4326) where id=?',('MULTIPOINT(0 1)',d)))
        # Modification du support, après acquisition de l'état de départ.
        with closing(open_db(path,profile,f.actor)) as bureau,transaction(bureau):
            bureau.execute("update digues set geom=GeomFromText('LINESTRING(0 0,20 0)',?) where id=?",(srid,f.digue))
        assert start==snapshot()
        assert val('p',parent)==val('o',a)==val('d',d)==val('o',b)==val('p',single)
        assert val('p',parent)!=val('p',pinned)
        assert metrics(mixed)==(1,20,150,'Mixte')
        assert one('select longueur_m from digues where id=?',f.digue)==(20,)
        # Modification du contributeur, archivage et transfert hors branche.
        before=role(sensor)
        with transaction(db):
            q("update equipements_mesure set geom_points=GeomFromText('MULTIPOINT(3 3)',?), date_fin='2026-01-01',digue_id=? where id=?",(srid,f.autre,point))
        assert role(sensor)==before and metrics(mixed)==(2,20,150,'Mixte') and start==snapshot()
        reject('nouveau hors parent',lambda:f.link(single,point))
        prev=role(source)
        before=val('p',mixed)
        plan=rc.preview(db,'desordres',direct,'reseaux_equipements',('digues',f.autre))
        rc.reclassify(db,plan,'Borne',dict(nature_id='BOR',implantation_id='IND',service_id='IND'),append_note=True,tracking_start='2026-03-01')
        assert role(source)==prev and val('p',mixed)==before and val('o',x)==start[1][0]
        assert one('select reseau_equipement_id from prestations_objets where id=?',source)==(direct,)
        assert rc.preview(db,'desordres',d,'reseaux_equipements',('digues',f.digue)).blockers
        with transaction(db):
            q('delete from prestations_objets where id=?',(only,))
            q("update prestations set mode='PARENT' where id=?",(single,))
        assert not role(only) and metrics(single)==(None,20,None,'Ligne')
        assert metrics(frozen)==(1,15,150,'Mixte') and val('p',frozen)==saved
        print('refus',len(refused),flush=True)
    with closing(open_db(path,profile)) as other:
        assert not other.execute('pragma foreign_key_check').fetchall()
        assert other.execute('pragma integrity_check').fetchall()==[('ok',)]
        assert not other.execute('select * from _ecriture').fetchall()



class Geometries(unittest.TestCase):
    def test_changement_dimension_patrimoine(self):
        shapes = {'point': 'POINT(1 1)', 'line': 'LINESTRING(1 1,3 4)',
                  'polygon': 'MULTIPOLYGON(((1 1,2 2,2 1,1 1)),((4 4,5 5,6 4,4 4)))'}
        with TemporaryDirectory() as tmp:
            fixture = Fixture(Path(tmp) / 'dimensions.sqlite')
            with closing(fixture.db) as db:
                for family, kinds in DIMENSION_CHANGE.items():
                    with self.subTest(family=family):
                        with transaction(db):
                            key = uid()
                            field, reference = CLASSIFICATION[family]
                            type_id, = db.execute(f'SELECT id FROM {reference} ORDER BY id LIMIT 1').fetchone()
                            shape, = db.execute('SELECT GeomFromText(?,2154)', (shapes[kinds[0]],)).fetchone()
                            insert(db, family, {field: type_id, 'id': key, 'digue_id': fixture.digue,
                                                'date_debut': '2025-01-01', 'geometry': shape})
                            obs = uid()
                            fk = TARGETS[family].fk
                            db.execute(f"INSERT INTO observations(id,{fk},date_observation) VALUES(?,?,'2025-01-03')",
                                       (obs, key))
                            prestation = fixture.prestation()
                            link = fixture.link(prestation, key, fk)
                            initial = db.execute(f'SELECT rowid,designation,digue_id,cree_le '
                                                 f'FROM {family} WHERE id=?', (key,)).fetchone()
                            db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,"
                                       "capture_le=NULL WHERE id=?", (prestation,))
                            frozen = fixture.prestation()
                            frozen_blob = db.execute('SELECT geom,capture_le FROM prestations WHERE id=?',
                                                     (frozen,)).fetchone()
                            fixture.link(frozen, key, fk, contribute=0)
                        for index in (*range(1, len(kinds)), 0):
                            record = linked_record(db, family, key)
                            kind = kinds[index]
                            wkb, = db.execute('SELECT AsBinary(GeomFromText(?,2154))', (shapes[kind],)).fetchone()
                            column = change_dimension(db, family, key, record['revision'], wkb)
                            found = db.execute(f'SELECT AsBinary(geometry), ST_SRID({column}) FROM {family} WHERE id=?',
                                               (key,)).fetchone()
                            self.assertEqual(found, (wkb, 2154))
                            self.assertEqual(db.execute(f'SELECT rowid,designation,digue_id,cree_le FROM {family} '
                                                        'WHERE id=?', (key,)).fetchone(), initial)
                            self.assertEqual(db.execute('SELECT AsBinary(geometry) FROM v_observations_geometrie WHERE id=?',
                                                        (obs,)).fetchone(), (wkb,))
                            self.assertEqual(db.execute(f'SELECT {fk},contribue_emprise FROM prestations_objets WHERE id=?',
                                                        (link,)).fetchone(), (key, 1))
                            self.assertEqual(db.execute('SELECT ST_Dimension(geom) FROM v_prestations_geometrie WHERE id=?',
                                                        (prestation,)).fetchone(),
                                             ({'point': 0, 'line': 1, 'polygon': 2}[kind],))
                            self.assertEqual(db.execute('SELECT geom,capture_le FROM prestations WHERE id=?',
                                                        (frozen,)).fetchone(), frozen_blob)
                            with self.assertRaisesRegex(ValueError, 'changé'):
                                change_dimension(db, family, key, record['revision'], wkb)
                            with self.assertRaisesRegex(ValueError, 'différente'):
                                change_dimension(db, family, key, linked_record(db, family, key)['revision'], wkb)
                        self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_modes(self):
        for srid in (2154,*range(3942,3951)):
            for profile in (APPLICATIONS if sp.EDITION == "gemapi" else (sp.EDITION,)):
                with self.subTest(profile=profile,srid=srid), TemporaryDirectory() as td:
                    bench(Path(td)/'modele.sqlite',profile,srid)
