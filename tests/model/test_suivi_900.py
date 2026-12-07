"""Matrice 08B et conservation des clichés, vérifiées sur trois bases vierges."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from model.generer import build
from plugin.gemapi_qgis.record import TARGETS, insert_prestation, update_prestation
from plugin.gemapi_qgis.spatialite import connect, transaction
from plugin.gemapi_qgis.spatialite_operations import Conflit, reference


class Suivi(unittest.TestCase):
    def test_supports_et_emprises(self):
        for srid, x, y in ((2154, 840000, 6500000), (3946, 1700000, 5200000), (3950, 1700000, 9200000)):
            with self.subTest(srid=srid), TemporaryDirectory() as folder:
                path = build(Path(folder) / 'territoire.sqlite', srid=srid)
                with closing(connect(path,'Auteur')) as db, closing(connect(path,'Lecteur',readonly=True)) as reader:
                    self.exercise(db, reader, srid, x, y)

    def exercise(self, db, reader, srid, x, y):
        def add(table, **fields):
            query = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join('?' for _ in fields)}) RETURNING id"
            return db.execute(query, tuple(fields.values())).fetchone()[0]

        def shape(wkt):
            return db.execute('SELECT GeomFromText(?,?)',(wkt,srid)).fetchone()[0]

        def first(table):
            return db.execute(f'SELECT id FROM {table} ORDER BY id').fetchone()[0]

        line = shape(f'LINESTRING({x} {y},{x+100} {y})')
        points = f'{x} {y},{x+20} {y},{x} {y+10},{x} {y}'
        polygon = shape(f'POLYGON(({points}))')
        objects = {}
        with transaction(db):
            se = add('systemes',libelle='S')
            digue = objects['digues'] = add('digues',nom='D',systeme_endiguement_id=se,geom=line)
            ah = add('ah',nom='AH')
            objects['sites_terrestres'] = add('sites_terrestres',nom='Site',geom=shape(f'MULTIPOLYGON((({points})))'))
            ouvrage = objects['ah_ouvrage'] = add('ah_ouvrage',ah_id=ah,geom=line)
            stock = objects['ah_stockage'] = add('ah_stockage',ah_id=ah,nom='A',geom=polygon)
            add('ah_stockage',ah_id=ah,nom='B',geom=polygon)
            river = objects['cours_eau'] = add('cours_eau',nom='Cours',source='fictif',direction=1,
                                               geom=shape(f'MULTILINESTRING(({x} {y},{x+100} {y}))'))
            section = objects['ah_sections'] = add('ah_sections',ah_id=ah,**reference(db,'ah_sections',
                dict(cours_eau_id=river,debut_fraction=0.1,fin_fraction=0.7)))
            carriers = dict(digue_id=digue,ah_ouvrage_id=ouvrage,ah_section_id=section)
            for table, catalog, field in [('parties_physiques','types_partie_physique','type_partie_id'),
                                          ('structures_constitutives','types_structure','type_structure_id')]:
                if table == 'structures_constitutives':
                    carriers['ah_stockage_id'] = stock
                for role, parent in carriers.items():
                    for (code,) in db.execute(f'SELECT id FROM {catalog}'):
                        objects[table] = add(table,geometry=line,**{field:code,role:parent})
            objects['ouvrages_particuliers'] = add('ouvrages_particuliers',geometry=line)
            objects['ouvrages_hydrauliques'] = add('ouvrages_hydrauliques',digue_id=digue,geometry=line)
            objects['equipements_mesure'] = add('equipements_mesure',type_id=first('types_equipement_mesure'),geometry=line)
            objects['cheminements'] = add('cheminements',designation='Voie',type_cheminement_id='ESC',ah_section_id=section,geometry=line)
            objects['vegetation'] = add('vegetation',designation='Végétation',famille_vegetation=first('familles_vegetation'),
                                        site_terrestre_id=objects['sites_terrestres'],geometry=line)
            for family,uid in objects.items():
                if family != 'cours_eau':
                    fk = TARGETS[family].fk
                    defect = add('desordres', **{fk:uid})
                    for target in [{fk:uid},{'desordre_id':defect}]:
                        add('observations',date_observation='2026-01-02',**target)
            values = dict(prestataire_id=add('prestataires',nom='P'),technicien_id=add('techniciens',nom='T'),
                          type_prestation_id=first('types_prestations'),statut_id=first('statuts_prestations'),
                          date_debut='2026-01-01',date_fin='2026-01-02',quantite='320.50',unite='m')
        invalid = shape(f'POLYGON(({x} {y},{x+10} {y+10},{x+10} {y},{x} {y+10},{x} {y}))')
        for family in objects:
            if TARGETS[family].geometry == 'geometry':
                with self.subTest(family=family), self.assertRaises(sqlite3.IntegrityError), transaction(db):
                    db.execute(f'UPDATE {family} SET geometry=? WHERE id=?',(invalid,objects[family]))
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            add('desordres',digue_id=digue,geometry=invalid)
        self.assertEqual(len(objects),13)
        for family,parent in objects.items():
            uid = insert_prestation(db,values,[(family,parent)],None,srid=srid)
            self.assertEqual(reader.execute('SELECT origine_mesures,ST_SRID(geom),quantite FROM prestations WHERE id=?',(uid,)).fetchone(),
                             ('Patrimoine de rattachement',srid,'320.50'))
        links = [('digues',digue)]
        uid = insert_prestation(db,values,links,None,srid=srid)
        def saved():
            return reader.execute('SELECT geom, capture_le, longueur_m, date_modification FROM prestations WHERE id=?',(uid,)).fetchone()
        original = saved()
        with transaction(db):
            db.execute('UPDATE digues SET geom=ST_Reverse(geom) WHERE id=?',(digue,))
        self.assertEqual(saved(),original)
        revised = dict(values,intitule='Nouvelle description')
        update_prestation(db,uid,original[3],values,revised,links,links,None,None,srid=srid)
        self.assertEqual(saved()[:3],original[:3])
        with self.assertRaises(Conflit):
            update_prestation(db,uid,original[3],values,revised,links,links,None,None,srid=srid)
        update_prestation(db,uid,saved()[3],revised,revised,links,links,None,None,srid=srid,recapture=True)
        self.assertNotEqual(saved()[0],original[0])
        self.assertGreater(saved()[1],original[1])
        with self.assertRaisesRegex(sqlite3.IntegrityError,'capturée diffère'), transaction(db):
            db.execute('UPDATE prestations SET geom=? WHERE id=?',(original[0],uid))
        self.assertEqual(reader.execute('SELECT count(*) FROM observations').fetchone(),(24,))
        self.assertEqual(reader.execute('PRAGMA foreign_key_check').fetchall(),[])
