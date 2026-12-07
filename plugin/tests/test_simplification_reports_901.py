"""Multiparties : fiches, bornes, recouvrements et invariance au redécoupage."""
from contextlib import closing
from pathlib import Path
import sys,tempfile,unittest
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'plugin'),str(ROOT/'tests/model')]
from model.generer import build
from gemapi_qgis.spatialite import connect,transaction
from gemapi_qgis.spatialite_operations import insert
from gemapi_qgis.report_analytics import sector_balances
from gemapi_qgis.report_data import build_report_query,prepare_rows,own_totals,distinct_records
from test_simplification_901 import seed,geometry,SHAPES

class Multiparties901(unittest.TestCase):
    def test_intersections_and_historical_capture(self):
        output=ROOT/'audits/GEMAPI-SIMPLIFICATION-01';output.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output) as temp:
            path=build(Path(temp)/'test.sqlite',srid=3946)
            with closing(connect(path,'Recette')) as db,closing(connect(path,'Lecteur',readonly=True)) as reader:
                values=seed(db,3946);digue=values['parties_physiques']['digue_id']
                def prestation(wkt,quantity='7',**parent):
                    row=dict(values['prestations'],id=str(uuid4()),geom=geometry(db,wkt,3946),quantite=quantity,unite='u')
                    if parent:row.pop('digue_id');row.update(parent)
                    insert(db,'prestations',row);return row['id']
                with transaction(db):
                    # Deux parties superposées d'une même fiche : intersection réunie = 10 m.
                    first=prestation('MULTILINESTRING((0 0,7 0),(3 0,10 0))')
                    # Intervention distincte au même endroit : reste une deuxième fiche.
                    second=prestation('LINESTRING(0 0,10 0)','11')
                    point=prestation('MULTIPOINT((5 0),(10 0))','2')
                def cut(bounds):
                    with transaction(db):
                        db.execute('DELETE FROM troncons_virtuels')
                        for start,end in bounds:insert(db,'troncons_virtuels',dict(id=str(uuid4()),digue_id=digue,debut_m=start,fin_m=end))
                    result,=sector_balances(reader)
                    sectors=result.pop('secteurs');return result,sectors
                baseline,sectors=cut([(0,5),(5,10)])
                self.assertEqual((baseline['count'],baseline['parties'],baseline['points'],baseline['longueur'],baseline['quantites']),
                                 (3,5,2,24,{'u':'20'}))
                self.assertEqual([(s['count'],s['points'],s['longueur']) for s in sectors],[(2,0,10),(3,2,10)])
                other,sectors=cut([(0,3),(3,7),(7,10)])
                self.assertEqual(other,baseline)
                self.assertEqual(sum(s['longueur'] for s in sectors),20)
                self.assertEqual(sum(s['points'] for s in sectors),2)
                other,sectors=cut([(0,5)])
                self.assertEqual(other,baseline)
                self.assertEqual(sectors[0]['points'],1) # Fin isolée incluse.
                with transaction(db):
                    parent=str(uuid4())
                    insert(db,'parties_physiques',dict(values['parties_physiques'],id=parent,geometry=geometry(db,SHAPES['MULTIPOLYGON'],3946)))
                    copied=dict(values['prestations']);copied.pop('digue_id')
                    uid=str(uuid4())
                    insert(db,'prestations',dict(copied,id=uid,partie_physique_id=parent,geom=geometry(db,SHAPES['MULTIPOLYGON'],3946),
                                                origine_mesures='Patrimoine de rattachement',quantite='13',unite='u'))
                snapshot=reader.execute('SELECT geom,capture_le,origine_mesures,surface_m2 FROM prestations WHERE id=?',(uid,)).fetchone()
                with transaction(db):
                    db.execute('UPDATE parties_physiques SET geom_lignes=?,geom_polygones=NULL WHERE id=?',(geometry(db,SHAPES['MULTILINESTRING'],3946),parent))
                self.assertEqual(snapshot,reader.execute('SELECT geom,capture_le,origine_mesures,surface_m2 FROM prestations WHERE id=?',(uid,)).fetchone())
                records=prepare_rows(reader.execute(build_report_query({})).fetchall())
                self.assertEqual(len(records),4)
                self.assertEqual(len(distinct_records(records+records)),4)
                self.assertEqual(own_totals(records+records),(24,200))
                result,=sector_balances(reader)
                self.assertEqual(result['quantites'],{'u':'33'})
                self.assertEqual(result['count'],4)
                # Une prestation simple sur site terrestre est autorisée.
                with transaction(db):
                    site=str(uuid4());insert(db,'sites_terrestres',dict(id=site,nom='Site test',geom=geometry(db,SHAPES['MULTIPOLYGON'],3946)))
                    prestation('POINT(1 1)',site_terrestre_id=site)
                self.assertEqual(len(prepare_rows(reader.execute(build_report_query({})).fetchall())),5)

if __name__=='__main__':unittest.main()
