"""Recette sans serveur, à lancer avec le Python QGIS 3.44 sous Linux et Windows."""
from contextlib import closing
from pathlib import Path
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from uuid import NAMESPACE_URL, uuid4, uuid5

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from plugin.tools.demo_reference import demo_directory
from plugin.gemapi_qgis.spatialite import connect, transaction
from model.generer import export_sql
from plugin.gemapi_qgis.spatialite_operations import Conflit, digue_enregistrer, digue_supprimer, section_enregistrer

DEMO = Path(os.environ["GEMAPI_RECETTE_BASE"]) if "GEMAPI_RECETTE_BASE" in os.environ else demo_directory() / "montagny.sqlite"


def qgis_probe(path):
    from qgis.core import Qgis, QgsApplication, QgsDataSourceUri, QgsVectorLayer
    from qgis.utils import spatialite_connect
    os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
    app = QgsApplication([],True)
    app.initQgis()
    def probe():
        with closing(spatialite_connect(str(path))) as native:
            print(sys.platform, Qgis.QGIS_VERSION, sqlite3.sqlite_version,
                  native.execute("SELECT spatialite_version(), geos_version(), proj4_version()").fetchone())
            if native.execute("SELECT ST_Length(ST_Line_Substring(GeomFromText('LINESTRING(0 0,100 0)',2154),0.2,0.7))").fetchone() != (50.0,):
                raise AssertionError("Fonctions spatiales indisponibles")
        for table, geom, count in (("parties_physiques","geometry",10),("parties_physiques","geometry_reperage",10),
                                   ("prestations","geom",100),("photos","",5)):
            uri = QgsDataSourceUri()
            uri.setDatabase(str(path))
            uri.setDataSource("",table,geom,"","ROWID")
            layer = QgsVectorLayer(uri.uri(False),table,"spatialite")
            assert layer.isValid() and len(list(layer.getFeatures())) == count,(table,geom)
            if table=="photos":
                feature=next(layer.getFeatures())
                assert layer.startEditing()
                assert layer.changeAttributeValue(feature.id(),layer.fields().indexFromName("designation"),"native")
                assert not layer.commitChanges(), "Écriture sans contexte d’auteur acceptée"
                layer.rollBack()
    try:
        probe()
    finally:
        app.exitQgis()


class Montagny(unittest.TestCase):
    def setUp(self):
        output=ROOT/"audits/sqlite02"
        output.mkdir(exist_ok=True,parents=True)
        tmp=tempfile.TemporaryDirectory(dir=output)
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"Base déplacée avec espaces.sqlite"
        shutil.copyfile(DEMO,self.path)
        self.db=connect(self.path,"recette")
        self.addCleanup(self.db.close)

    def one(self,sql,params=()):
        return self.db.execute(sql,params).fetchone()[0]

    def write(self, sql, params=()):
        if self.db.in_transaction:
            return self.db.execute(sql,params)
        with transaction(self.db):
            return self.db.execute(sql,params)

    def test_connexion(self):
        for identifier, name in self.db.execute("SELECT id,nom FROM prestataires"):
            self.assertEqual(identifier, str(uuid5(NAMESPACE_URL,
                "https://example.invalid/gemapi-qgis/demo/prestataire/" + name)))
        self.assertEqual(self.one("PRAGMA foreign_keys"),1)
        self.assertEqual(self.one("PRAGMA integrity_check"),"ok")
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])
        for pragma in ("foreign_keys=OFF","recursive_triggers=OFF","defer_foreign_keys=OFF",
                       "ignore_check_constraints=ON","user_version=1"):
            with self.assertRaises(sqlite3.DatabaseError):
                self.db.execute("PRAGMA "+pragma)
        other=self.path.with_name("autre.sqlite")
        with closing(sqlite3.connect(other)) as db:
            db.execute("CREATE TABLE autre(id INTEGER)")
        with self.assertRaises(ValueError):
            connect(other,"recette")
        with self.assertRaises(ValueError):
            connect(self.path,"")

    def test_ecritures_directes_replace(self):
        key=self.one("SELECT id FROM systemes LIMIT 1")
        with closing(sqlite3.connect(self.path)) as raw:
            raw.enable_load_extension(True)
            raw.load_extension("mod_spatialite")
            raw.enable_load_extension(False)
            for fk in (0,1):
                raw.execute(f"PRAGMA foreign_keys={fk}")
                with self.assertRaises(sqlite3.DatabaseError):
                    raw.execute("INSERT OR REPLACE INTO systemes(id,libelle) VALUES(?,'remplacement')",(key,))
                raw.rollback()
            # Même si un tiers configure un auteur, des FK désactivées refusent le DELETE.
            raw.execute("PRAGMA recursive_triggers=ON")
            raw.execute("PRAGMA foreign_keys=OFF")
            raw.execute("INSERT INTO _ecriture(id,auteur,instant) VALUES(1,'tiers','2026-03-01T10:00:00.000000+00:00')")
            with self.assertRaisesRegex(sqlite3.IntegrityError,"Connexion GEMAPI"):
                raw.execute("DELETE FROM photos")
        fid=self.one("SELECT rowid FROM systemes WHERE id=?",(key,))
        for stmt,params in (("INSERT OR REPLACE INTO systemes(id,libelle) VALUES(?,'x')",(key,)),
                            ("INSERT OR REPLACE INTO systemes(rowid,id,libelle) VALUES(?,?,'x')",(fid,str(uuid4()))),
                            ("UPDATE OR REPLACE systemes SET id=? WHERE id<>?",(key,key))):
            with self.assertRaises(sqlite3.IntegrityError):
                self.write(stmt,params)
        self.assertEqual(self.one("SELECT count(*) FROM digues"),5)
        with self.assertRaises(sqlite3.IntegrityError):
            self.write("INSERT OR REPLACE INTO types_prestations(categorie_id,code,libelle,actif) "
                       "SELECT id,'TEST','Test',NULL FROM prestations_categorie LIMIT 1")

    def test_session_sql_native(self):
        # Aucun rappel Python enregistré sur cette connexion SQLite.
        with closing(sqlite3.connect(self.path,isolation_level=None)) as raw:
            raw.enable_load_extension(True)
            raw.load_extension("mod_spatialite")
            raw.enable_load_extension(False)
            raw.execute("PRAGMA foreign_keys=ON")
            raw.execute("PRAGMA recursive_triggers=ON")
            raw.execute("BEGIN IMMEDIATE")
            raw.execute("INSERT INTO _ecriture(id,auteur,instant) VALUES(1,'native','2026-04-04T10:00:00.000000+00:00')")
            raw.execute("UPDATE systemes SET commentaire='SQL natif'")
            for statement in ("UPDATE prestations SET nombre_points=-123",
                              "UPDATE systemes SET version=version+4"):
                with self.assertRaises(sqlite3.IntegrityError):
                    raw.execute(statement)
            with self.assertRaises(sqlite3.IntegrityError):
                raw.commit()
            raw.execute("DELETE FROM _ecriture")
            raw.commit()
            self.assertEqual(self.one("SELECT count(*) FROM systemes WHERE modifie_par='native'"),4)
            self.assertEqual(self.one("SELECT count(*) FROM _ecriture"),0)

    def test_installation_sql(self):
        script = export_sql(self.path.parent/"installation.sql").read_text(encoding="utf-8")
        with closing(sqlite3.connect(":memory:")) as db:
            db.enable_load_extension(True)
            db.load_extension("mod_spatialite")
            db.enable_load_extension(False)
            db.executescript(script)
            catalogue = "SELECT type,name,sql FROM sqlite_schema ORDER BY type,name"
            self.assertEqual(db.execute(catalogue).fetchall(),self.db.execute(catalogue).fetchall())
            self.assertEqual(db.execute("PRAGMA user_version").fetchone(),(900,))
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(),[])
            self.assertEqual(db.execute("SELECT count(*) FROM types_desordre").fetchone(),(74,))
            self.assertEqual(db.execute("SELECT count(*) FROM prestations").fetchone(),(0,))

    def test_rattachement_differe(self):
        uid, parent = self.db.execute("SELECT id,cours_eau_id FROM prestations WHERE cours_eau_id IS NOT NULL LIMIT 1").fetchone()
        with self.assertRaises(sqlite3.IntegrityError):
            self.write("UPDATE prestations SET cours_eau_id=NULL WHERE id=?",(uid,))
        with transaction(self.db):
            self.db.execute("UPDATE prestations SET cours_eau_id=NULL WHERE id=?",(uid,))
            self.db.execute("UPDATE prestations SET cours_eau_id=? WHERE id=?",(parent,uid))
        self.assertEqual(self.one("SELECT cours_eau_id FROM prestations WHERE id=?", (uid,)), parent)

    def test_domaines_et_parents(self):
        cases=[
            ("UPDATE photos SET storage_key=(SELECT storage_key FROM photos ORDER BY id LIMIT 1)",()),
            ("UPDATE photos SET storage_key=x'CAFE'",()),
            ("UPDATE digues SET systeme_endiguement_id=?", (str(uuid4()),)),
            ("UPDATE digues SET nom=' '",()),
            ("UPDATE systemes SET id='invalide'",()),
            ("UPDATE systemes SET valid=9",()),
            ("UPDATE desordres SET date_debut='2026-02-31'",()),
            ("UPDATE observations SET date_observation=NULL",()),
            ("UPDATE observations SET desordre_id=NULL WHERE desordre_id IS NOT NULL",()),
            ("UPDATE desordres SET partie_physique_id=(SELECT id FROM parties_physiques LIMIT 1) WHERE digue_id IS NOT NULL",()),
            ("UPDATE prestations SET quantite='pas un nombre'",()),
            ("UPDATE systemes SET cree_le='2020-01-01T00:00:00+00:00'",()),
            ("UPDATE prestations SET cours_eau_id=(SELECT id FROM cours_eau LIMIT 1) WHERE digue_id IS NOT NULL",()),
        ]
        for sql,params in cases:
            with self.subTest(sql=sql),self.assertRaises(sqlite3.IntegrityError):
                self.write(sql,params)
        with self.assertRaises(sqlite3.DatabaseError):
            self.write("UPDATE systemes SET version=500")
        key=self.one("SELECT id FROM prestations WHERE cours_eau_id IS NOT NULL LIMIT 1")
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.write("UPDATE prestations SET cours_eau_id=NULL WHERE id=?",(key,))
        self.assertFalse(self.db.in_transaction)
        with transaction(self.db):
            axis=self.one("SELECT cours_eau_id FROM prestations WHERE id=?",(key,))
            self.write("UPDATE prestations SET cours_eau_id=NULL WHERE id=?",(key,))
            self.write("UPDATE prestations SET cours_eau_id=? WHERE id=?",(axis,key))
        with transaction(self.db):
            self.write("INSERT INTO digues(nom,systeme_endiguement_id) SELECT 'Sans repère',id FROM systemes LIMIT 1")
        self.assertEqual(self.one("SELECT count(*) FROM digues WHERE nom='Sans repère' AND geom IS NULL"), 1)

    def test_geometries_et_mesures(self):
        for sql in ("UPDATE contour_administratif SET geom=GeomFromText('POINT(0 0)',2154)",
                    "UPDATE communes SET geom=SetSRID(geom,4326)",
                    "UPDATE sites_terrestres SET geom=GeomFromText('POLYGON((0 0,1 0,1 1,0 0))',2154)",
                    "UPDATE parties_physiques SET geometry_reperage=GeomFromText('LINESTRING(0 0,0 0)',2154)"):
            with self.subTest(sql=sql),self.assertRaises(sqlite3.IntegrityError):
                self.write(sql)
        p, parent = self.db.execute("SELECT id,ah_stockage_id FROM prestations WHERE ah_stockage_id IS NOT NULL LIMIT 1").fetchone()
        with self.assertRaises(sqlite3.IntegrityError):
            self.write("UPDATE prestations SET geom=NULL WHERE id=?", (p,))
        measure = "SELECT geom,surface_m2,surface_ha,origine_mesures,date_modification FROM prestations WHERE id=?"
        before = self.db.execute(measure,(p,)).fetchone()
        self.write("UPDATE ah_stockage SET geom=GeomFromText('POLYGON((0 0,10 0,10 10,0 10,0 0))',2154) WHERE id=?",(parent,))
        self.assertEqual(self.db.execute(measure,(p,)).fetchone(), before)
        self.write("UPDATE prestations SET geom=GeomFromText('LINESTRING(0 0,3 4)',2154), "
                   "origine_mesures='Prestation',capture_le=(SELECT instant FROM _ecriture) WHERE id=?",(p,))
        self.assertEqual(self.db.execute("SELECT longueur_m,surface_m2,origine_mesures FROM prestations WHERE id=?",(p,)).fetchone(),
                         (5,None,"Prestation"))

    def test_sections_et_digues(self):
        ah,axis,start,end,signature = self.db.execute("""SELECT ah_id,cours_eau_id,debut_fraction,
            fin_fraction,geom_cours_eau_signature FROM ah_sections LIMIT 1""").fetchone()
        sid=section_enregistrer(self.db,ah,axis,.121,.137,signature)
        self.assertEqual(self.one("SELECT etat_reference FROM ah_sections_carte WHERE id=?",(sid,)),"CONFORME")
        with self.assertRaises(sqlite3.IntegrityError):
            self.write("UPDATE ah_sections SET debut_fraction=.12 WHERE id=?",(sid,))
        with self.assertRaises(Conflit):
            section_enregistrer(self.db,ah,axis,.12,.15,signature,identifiant=sid,revision=0)
        section_enregistrer(self.db,ah,axis,.12,.15,signature,identifiant=sid,revision=1)
        self.assertEqual(self.one("SELECT revision_validation FROM ah_sections WHERE id=?",(sid,)),2)
        args=dict(systeme=self.one("SELECT id FROM systemes LIMIT 1"),nom="test",riviere=axis,
                  rive="G",debut=.1,fin=.5,signature=signature)
        rep= digue_enregistrer(self.db,**args)
        digue, token = self.db.execute("""SELECT d.id,d.date_modification FROM digues d
            JOIN digues_reperes r ON r.digue_id=d.id WHERE r.id=?""",(rep,)).fetchone()
        digue_enregistrer(self.db,**args,digue=digue,repere=rep,revision=1,modification=token)
        with self.assertRaises(Conflit):
            digue_supprimer(self.db,digue,rep,1,token)
        digue_supprimer(self.db,digue,rep,2,token)
        self.assertEqual(self.one("SELECT count(*) FROM digues"),5)
        original=self.one("SELECT AsBinary(geom_reference) FROM ah_sections WHERE id=?",(sid,))
        self.write("UPDATE cours_eau SET geom=ST_Translate(geom,1,0,0) WHERE id=?",(axis,))
        self.assertIsNone(self.one("SELECT direction FROM cours_eau WHERE id=?",(axis,)))
        self.assertEqual(self.one("SELECT etat_reference FROM ah_sections_carte WHERE id=?",(sid,)),"REFERENTIEL_MODIFIE")
        self.assertEqual(self.one("SELECT AsBinary(geom_reference) FROM ah_sections WHERE id=?",(sid,)),original)
        with self.assertRaises(Conflit):
            section_enregistrer(self.db,ah,axis,start,end,signature,identifiant=sid,revision=2)
        with self.assertRaises(sqlite3.IntegrityError):
            self.write("""UPDATE prestations SET ah_section_id=? WHERE ah_section_id IS NOT NULL AND id=(
                SELECT id FROM prestations WHERE ah_section_id IS NOT NULL LIMIT 1)""",(sid,))

    def test_concurrence_et_rollback(self):
        key,version=self.db.execute("SELECT id,version FROM systemes LIMIT 1").fetchone()
        with closing(connect(self.path,"second",timeout=0.1)) as second:
            with transaction(self.db):
                self.write("UPDATE systemes SET commentaire='essai' WHERE id=?",(key,))
                self.assertEqual(second.execute("SELECT version FROM systemes WHERE id=?",(key,)).fetchone()[0],version)
                with self.assertRaisesRegex(sqlite3.OperationalError,"locked"), transaction(second):
                    pass
            with transaction(second):
                row=second.execute("UPDATE systemes SET libelle='périmé' WHERE id=? AND version=?",(key,version))
                self.assertEqual(row.rowcount,0)
        with self.assertRaises(sqlite3.IntegrityError),transaction(self.db):
            self.write("UPDATE systemes SET commentaire='annuler' WHERE id=?",(key,))
            self.db.execute("DELETE FROM systemes WHERE id=?",(key,))
        self.assertEqual(self.db.execute("SELECT version,commentaire,modifie_par FROM systemes WHERE id=?",(key,)).fetchone(),
                         (version+1,"essai","recette"))

    def test_qgis_et_photos(self):
        shutil.copytree(DEMO.parent/"photos",self.path.parent/"photos")
        subprocess.run([sys.executable,__file__,"--probe",str(self.path)],check=True)
        from plugin.tools.build_plugin import photo_names
        for key in photo_names(self.path):
            self.assertTrue((self.path.parent/key).is_file(), key)



if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--probe":
        qgis_probe(Path(sys.argv[2]))
    else:
        unittest.main()
