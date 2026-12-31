"""Non-régression des garanties 912 conservées par le modèle courant."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from model.generer import build
from plugin.gemapi_qgis.record import FIELDS, delete_prestation, insert_prestation, update_prestation
from plugin.gemapi_qgis.spatialite import EDITION, connect, create_technician, transaction

DAY = '2026-02-01'
CAPTURE = DAY + 'T09:00:00+00:00'
NEW_CAPTURE = DAY + 'T10:00:00+00:00'
POLYGON = 'POLYGON((0 0,10 0,10 10,0 10,0 0))'


def uid():
    return str(uuid4())


class Fixture:
    def __init__(self, path, srid=2154):
        build(path, srid=srid)
        self.path, self.srid = path, srid
        with closing(connect(path)) as db:
            self.actor = create_technician(db, 'Technicien fictif')
        self.db = connect(path, self.actor)
        self.seed()

    def reader(self):
        return connect(self.path, readonly=True)

    def seed(self, *, site=EDITION == "gemapi"):
        srid = self.srid
        with transaction(self.db):
            self.prestataire, self.digue, self.autre, self.site = [uid() for _ in range(4)]
            self.db.execute("INSERT INTO prestataires(id,nom) VALUES(?,'Fictif')", (self.prestataire,))
            se = uid()
            self.db.execute("INSERT INTO systemes(date_debut,id,designation) VALUES('2024-01-01',?,'SE fictif')", (se,))
            for index, key in enumerate((self.digue, self.autre), 1):
                self.db.execute("""INSERT INTO digues(date_debut,id,systeme_endiguement_id,designation,geom)
                    VALUES('2024-01-01',?,?,?,GeomFromText('LINESTRING(0 0,10 0)',?))""",
                                (key, se, f'Digue fictive {index}', srid))
            if site:
                self.db.execute("INSERT INTO milieux_naturels(date_debut,id,designation,geom) VALUES('2024-01-01',?,'Site',CastToMultiPolygon(GeomFromText(?,?)))",
                                (self.site, POLYGON, srid))

    def prestation(self, wkt=POLYGON, *, parent=None, fk='digue_id', origine='Prestation'):
        key = uid()
        self.db.execute(f"""INSERT INTO prestations(id,{fk},type_prestation_id,prestataire_id,statut_id,
            date_debut,date_fin,geom,technicien_id,origine_mesures,capture_le,quantite)
            SELECT ?,?,t.id,?,s.id,?,?,GeomFromText(?,?),?,?,?,'1.25'
            FROM types_prestations t, statuts_prestations s ORDER BY t.id,s.id LIMIT 1""",
            (key, parent or self.digue, self.prestataire, DAY, DAY, wkt, self.srid, self.actor, origine, CAPTURE))
        return key

    def objet(self, table, wkt, parent=None, parent_fk='digue_id'):
        key = uid()
        types = {'equipements_mesure': ('type_id', 'ECH'),
                 'cheminements': ('type_cheminement_id', 'VAC')}
        if 'POLYGON' in wkt:
            column, cast = 'geom_polygones', 'CastToMultiPolygon'
        elif 'LINESTRING' in wkt:
            column, cast = 'geom_lignes', 'CastToMultiLinestring'
        else:
            column, cast = 'geom_points', 'CastToMultiPoint'
        fields = ['id',parent_fk,'designation','multi_explicite']
        args = [key,parent or self.digue,'Objet fictif',int(wkt.startswith('MULTI'))]
        fields.append('date_debut')
        args.append('2025-01-01')
        if table in types:
            field,value = types[table]
            fields.append(field)
            args.append(value)
        self.db.execute(f"""INSERT INTO {table}({','.join(fields)},{column})
            VALUES({','.join('?' for _ in fields)},{cast}(GeomFromText(?,?)))""", (*args,wkt,self.srid))
        return key

    def link(self, p, obj, fk='equipement_mesure_id', *, key=None, replace=False, contribute=1):
        table = 'prestations_objets'
        key = key or uid()
        verb = 'INSERT OR REPLACE' if replace else 'INSERT'
        self.db.execute(f"""{verb} INTO {table}(id,prestation_id,{fk},cree_par,cree_le,contribue_emprise)
            SELECT ?,?,?,auteur,instant,? FROM _ecriture WHERE id=1""", (key, p, obj, contribute))
        return key

    def capture(self, prestation, when=NEW_CAPTURE):
        self.db.execute("""UPDATE prestations SET (geom,origine_mesures)=(
            SELECT geom,origine_mesures FROM v_emprises_associations WHERE prestation_id=?),
            capture_le=? WHERE id=?""", (prestation, when, prestation))

    def row(self, p):
        with closing(self.reader()) as independent:
            return independent.execute("""SELECT GeometryType(geom),ST_Srid(geom),nombre_points,longueur_m,
                surface_m2,quantite,CASE mode WHEN 'PARENT' THEN 'Patrimoine de rattachement' WHEN 'ASSOCIATIONS' THEN 'Objets associés' ELSE origine_mesures END,capture_le,hex(geom)
                FROM prestations_carte WHERE id=?""", (p,)).fetchone()


class Contract(unittest.TestCase):
    def setUp(self):
        self.temp = self.enterContext(TemporaryDirectory())
        self.f = Fixture(Path(self.temp) / 'modele.sqlite')
        self.addCleanup(self.f.db.close)
        self.db = self.f.db

    def test_direct_and_parent_capture(self):
        f = self.f
        with transaction(self.db):
            direct = f.prestation()
            inherit = f.prestation('LINESTRING(0 0,10 0)', origine='Patrimoine de rattachement')
        self.assertEqual(f.row(direct)[:8], ('POLYGON',2154,None,None,100,'1.25','Prestation',CAPTURE))
        self.assertEqual(f.row(inherit)[:8], ('LINESTRING',2154,None,10,None,'1.25','Patrimoine de rattachement',CAPTURE))
        with transaction(self.db):
            distinct = f.prestation('POINT(0 0)', origine='Patrimoine de rattachement')
        self.assertEqual(f.row(distinct)[0], 'POINT')
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            self.db.execute("UPDATE prestations SET mode='PARENT' WHERE id=?",(inherit,))

    def test_union_dimension_and_measure(self):
        cases = (
            ('equipements_mesure','equipement_mesure_id','POINT(1 1)','MULTIPOINT(1 1,3 3)',
             'MULTIPOINT', 2, None, None),
            ('cheminements','cheminement_id','LINESTRING(0 0,2 0)','MULTILINESTRING((4 0,6 0),(9 0,10 0))',
             'MULTILINESTRING', None, 5, None),
            ('ouvrages_particuliers','ouvrage_particulier_id',POLYGON,'MULTIPOLYGON(((5 0,15 0,15 10,5 10,5 0)))',
             'POLYGON', None, None, 150),
            ('desordres','desordre_id','POINT(1 1)','MULTIPOINT(1 1,9 9)',
             'MULTIPOINT', 2, None, None),
        )
        for table, fk, first, second, kind, points, length, area in cases:
            with self.subTest(table=table), transaction(self.db):
                p = self.f.prestation()
                self.f.link(p, self.f.objet(table, first), fk)
                self.f.link(p, self.f.objet(table, second), fk)
                self.f.capture(p, CAPTURE)
                independent = self.f.row(p)
                self.assertIsNone(independent)
            self.assertEqual(self.f.row(p)[:6], (kind,2154,points,length,area,'1.25'))
        with closing(self.f.reader()) as db:
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
            self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
            self.assertEqual(db.execute('SELECT DISTINCT nombre_objets FROM v_emprises_associations').fetchall(), [(2,)])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM v_liens_patrimoine WHERE famille='prestations'").fetchone(), (4,))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM v_prestations_objets').fetchone(), (8,))

    def test_admission_recapture_and_atomic_rollback(self):
        f = self.f
        with transaction(self.db):
            p = f.prestation()
            a = f.objet('equipements_mesure','POINT(1 1)')
            b = f.objet('ouvrages_particuliers','POINT(1 1)')
            c = f.objet('equipements_mesure','POINT(1 1)',f.autre)
            d = f.objet('desordres','POINT(1 1)')
            e = f.objet('desordres','LINESTRING(0 0,1 0)')
            f.link(p, a)
            f.capture(p)
        original = f.row(p)
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            f.link(p,c)
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            f.link(p,a,replace=True)
        with transaction(self.db):
            f.link(p,d,'desordre_id')
            f.link(p,e,'desordre_id')
        self.assertEqual(f.row(p),original)
        with transaction(self.db):
            self.db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(p,))
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE prestation_id=?',(p,))
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            other = f.prestation(parent=a,fk='equipement_mesure_id')
            f.link(other,a)
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            other = f.prestation(parent=a,fk='equipement_mesure_id')
            f.link(other,d,'desordre_id')
        with transaction(self.db):
            other = f.prestation(parent=a,fk='equipement_mesure_id')
            direct = f.objet('desordres','POINT(1 1)',a,'equipement_mesure_id')
            f.link(other,direct,'desordre_id')
            f.capture(other)

    def test_transfer_removal_and_deletions(self):
        f = self.f
        with transaction(self.db):
            p = f.prestation()
            c = f.objet('equipements_mesure','POINT(1 1)')
            key = f.link(p,c)
            f.capture(p)
        original = f.row(p)
        for command, args in (
            ('DELETE FROM prestations WHERE id=?', (p,)),
            ('DELETE FROM equipements_mesure WHERE id=?', (c,)),
            ('UPDATE prestations_objets SET prestation_id=? WHERE id=?', (uid(),key)),
            ('UPDATE prestations SET digue_id=? WHERE id=?', (f.autre,p)),
        ):
            with self.subTest(command=command), self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
                self.db.execute(command,args)
        with transaction(self.db):
            self.db.execute("UPDATE equipements_mesure SET digue_id=?,geom_points=CastToMultiPoint(GeomFromText('POINT(2 2)',2154)) WHERE id=?",
                            (f.autre,c))
        self.assertEqual(f.row(p),original)
        with transaction(self.db):
            self.db.execute('DELETE FROM prestations_objets WHERE id=?',(key,))
            self.db.execute("""UPDATE prestations SET digue_id=?,origine_mesures='Patrimoine de rattachement',
                geom=(SELECT geom FROM digues WHERE id=?),capture_le=? WHERE id=?""",
                (f.autre,f.autre,CAPTURE,p))
        self.assertEqual(f.row(p)[6:8],('Patrimoine de rattachement',CAPTURE))
        with transaction(self.db):
            f.link(p,c)
            f.capture(p)
            self.db.execute('DELETE FROM prestations_objets WHERE prestation_id=?',(p,))
            self.db.execute('DELETE FROM prestations WHERE id=?',(p,))
        self.assertIsNone(f.row(p))

    def test_native_sql_cannot_skip_closure_or_forge_capture(self):
        f = self.f
        with transaction(self.db):
            a = f.objet('equipements_mesure','POINT(1 1)')
            p = f.prestation()
        with closing(sqlite3.connect(f.path,isolation_level=None)) as native:
            native.enable_load_extension(True)
            native.load_extension('mod_spatialite')
            native.executescript('PRAGMA foreign_keys=ON; PRAGMA recursive_triggers=ON; BEGIN IMMEDIATE;')
            native.execute('INSERT INTO _ecriture(id,auteur,instant) VALUES (1,?,?)',
                           (f.actor,'2026-02-01T10:00:00.000000+00:00'))
            native.execute('PRAGMA defer_foreign_keys=ON')
            with self.assertRaises(sqlite3.IntegrityError):
                native.execute("""INSERT INTO prestations_objets(prestation_id,equipement_mesure_id,cree_par,cree_le,contribue_emprise)
                    SELECT ?,?,auteur,instant,1 FROM _ecriture""", (p,a))
            native.execute('PRAGMA defer_foreign_keys=OFF')
            native.execute("""INSERT INTO prestations_objets(prestation_id,equipement_mesure_id,cree_par,cree_le,contribue_emprise)
                SELECT ?,?,auteur,instant,1 FROM _ecriture""", (p,a))
            native.execute("UPDATE prestations SET mode='PARENT',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(p,))
            for sql in ("UPDATE _ecriture SET emprises_a_controler='[]'",
                        "DELETE FROM _ecriture",
                        "COMMIT"):
                with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                    native.execute(sql)
            native.rollback()
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            f.link(p,a)
            self.db.execute("UPDATE prestations SET mode='ASSOCIATIONS' WHERE id=?",(p,))
        self.assertEqual(f.row(p)[6], 'Prestation')

    def test_supported_storage_crs(self):
        for srid in (2154,*range(3942,3951)):
            with self.subTest(srid=srid):
                f = Fixture(Path(self.temp) / f'{srid}.sqlite', srid)
                with closing(f.db), transaction(f.db):
                    p = f.prestation()
                    one = f.objet('ouvrages_particuliers',POLYGON)
                    two = f.objet('ouvrages_particuliers','POLYGON((5 0,15 0,15 10,5 10,5 0))')
                    f.link(p,one,'ouvrage_particulier_id')
                    f.link(p,two,'ouvrage_particulier_id')
                    f.capture(p)
                self.assertEqual(f.row(p)[:6],('POLYGON',srid,None,None,150,'1.25'))

    def test_desktop_preserves_associated_capture(self):
        f = self.f
        with transaction(self.db):
            p = f.prestation()
            obj = f.objet('equipements_mesure','POINT(1 1)')
            key = f.link(p,obj)
            f.capture(p)
        snapshot = f.row(p)
        values = dict(zip(FIELDS, self.db.execute(
            f"SELECT {','.join(FIELDS)} FROM prestations WHERE id=?", (p,)).fetchone()))
        links = [('digues',f.digue)]
        revision, = self.db.execute('SELECT date_modification FROM prestations WHERE id=?',(p,)).fetchone()
        with self.assertRaisesRegex(ValueError, 'réservée'):
            insert_prestation(self.db,values,links,'POINT(1 1)',srid=2154,disorder_ids=(uid(),))
        with self.assertRaisesRegex(ValueError, 'réservée'):
            update_prestation(self.db,p,revision,values,values,links,links,'POINT(1 1)','POINT(1 1)',
                              srid=2154,disorder_edits=({}, (uid(),)))
        with self.assertRaisesRegex(ValueError, 'composants'):
            delete_prestation(self.db,p,revision)
        self.assertTrue(update_prestation(self.db,p,revision,values,dict(values,description='Modifiée'),links,links,
                                          'POINT(1 1)','POINT(1 1)',srid=2154))
        self.assertEqual(f.row(p),snapshot)
        with closing(connect(f.path,readonly=True)) as db:
            self.assertEqual(db.execute('SELECT description FROM prestations WHERE id=?',(p,)).fetchone(),('Modifiée',))
            self.assertEqual(db.execute('SELECT id FROM prestations_objets WHERE prestation_id=?',(p,)).fetchone(),(key,))


if __name__ == '__main__':
    unittest.main()
