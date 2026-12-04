"""Tester les fournisseurs QGIS et la fabrique de connexions du plugin sur des copies."""
import argparse
from contextlib import closing
import gc
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
from uuid import UUID

from osgeo import gdal, ogr
from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsVectorLayerUtils, QgsGeometry, QgsProject,
                       QgsProviderRegistry, QgsTransaction, QgsVectorLayer)
from qgis.gui import QgsGui
from prototype import (EDGES, ENGINES, GEOMETRY, OUTPUT, ROOT, TABLES, VIEW, database,
                       datasource, open_db, uid)
sys.path.insert(0,str(ROOT/"plugin"))
from gemapi_app.perf import connect


def scalar(path, sql, args=()):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql,args).fetchone()[0]


def sql_connection(path, provider):
    uri = QgsDataSourceUri()
    uri.setDatabase(str(path))
    address = uri.connectionInfo() if provider=="spatialite" else str(path)
    return connect(QgsProviderRegistry.instance().providerMetadata(provider).createConnection, address, {})


def sql_attempt(conn, sql):
    try:
        return conn.executeSql(sql), ""
    except Exception as exc:
        return [], str(exc)


def feature_edit(layer, attrs, operation="insert", fid=None):
    assert layer.startEditing(), layer.name()
    if operation=="insert":
        feat = QgsVectorLayerUtils.createFeature(layer)
        for field,value in attrs.items():
            feat[field] = value
        edited = layer.addFeature(feat)
    elif operation=="delete":
        edited = layer.deleteFeature(fid)
    else:
        edited = all(layer.changeAttributeValue(fid,layer.fields().indexFromName(k),v) for k,v in attrs.items())
    ok = edited and layer.commitChanges()
    if not ok:
        layer.rollBack()
    return ok


def write_case(path, layers, conn, channel, table, attrs):
    before = scalar(path,f"SELECT count(*) FROM {table}")
    if channel=="couche":
        ok = feature_edit(layers[table],attrs)
    else:
        # Ces valeurs de fixture contrôlées restent encodées comme littéraux.
        values = ",".join("NULL" if v is None else "'"+str(v).replace("'","''")+"'" for v in attrs.values())
        _,error = sql_attempt(conn,f"INSERT INTO {table}({','.join(attrs)}) VALUES({values})")
        ok = not error
    delta = scalar(path,f"SELECT count(*) FROM {table}")-before
    assert delta in (0,1)
    if channel=="couche":
        assert ok == bool(delta), (table,attrs,ok,delta)
    return bool(delta)


def constraints(path, layers, conn, protected):
    results = {}
    for channel in ("executeSql","couche"):
        marker = uid(channel)
        tests = [
            ("positif","systemes",{"id":marker,"libelle":"essai"},True),
            ("uuid_duplique","systemes",{"id":marker,"libelle":"autre"},False),
            ("uuid_invalide","systemes",{"id":"invalide","libelle":"essai"},False),
            ("not_null","systemes",{"id":uid(channel+"nul"),"libelle":None},False),
            ("check","digues",{"id":uid(channel+"vide"),"nom":" ","systeme_endiguement_id":uid("systemes")},False),
            ("sans_parent","desordres",{"id":uid(channel+"sans")},False),
            ("deux_parents","desordres",{"id":uid(channel+"deux"),"digue_id":uid("digues"),"troncon_id":uid("troncons")},False),
            ("unique_photo","photos",{"id":uid(channel+"photo"),"observation_id":uid("observations"),"storage_key":scalar(path,"SELECT storage_key FROM photos WHERE fid=1")},False),
            ("fk_orpheline","digues",{"id":uid(channel+"orphelin"),"nom":"orpheline","systeme_endiguement_id":uid("absent")},False),
        ]
        for name,table,attrs,expected in tests:
            written = write_case(path,layers,conn,channel,table,attrs)
            results[channel+"/"+name] = written
            if name!="fk_orpheline" or protected:
                assert written==expected,(channel,name,expected,written)
        if protected:
            fid = scalar(path,"SELECT fid FROM systemes WHERE id=?",(uid("systemes"),))
            if channel=="couche":
                assert not feature_edit(layers["systemes"],{},"delete",fid)
                assert not feature_edit(layers["systemes"],{"id":uid("nouveau")},"update",fid)
                assert not feature_edit(layers["digues"],{"systeme_endiguement_id":uid("absent")},"update",
                                        scalar(path,"SELECT fid FROM digues WHERE id=?",(uid("digues"),)))
            else:
                for query in (f"DELETE FROM systemes WHERE fid={fid}",
                              f"UPDATE systemes SET id='{uid('nouveau')}' WHERE fid={fid}",
                              f"UPDATE digues SET systeme_endiguement_id='{uid('absent')}' WHERE id='{uid('digues')}'"):
                    sql_attempt(conn,query)
            assert scalar(path,"SELECT count(*) FROM systemes WHERE id=?",(uid("systemes"),))==1
            assert scalar(path,"SELECT systeme_endiguement_id FROM digues WHERE id=?",(uid("digues"),))==uid("systemes")
    return results


def project_test(path,provider):
    project=QgsProject.instance()
    assert project.read(str(path.parent/"patrimoine.qgz")),project.error()
    layers={l.name():l for l in project.mapLayers().values()}
    assert set(layers)==set(TABLES)
    for table,layer in layers.items():
        assert layer.isValid() and layer.providerType()==provider and layer.featureCount()==1,table
        actual=QgsDataSourceUri(layer.source()).database() if provider=="spatialite" else layer.source().split("|")[0]
        assert Path(actual).resolve()==path.resolve(),actual
        feature=next(layer.getFeatures())
        assert feature["id"]==uid(table)
        if table in GEOMETRY:
            assert not feature.geometry().isEmpty() and layer.crs().authid()=="EPSG:2154"
    for table,layer in layers.items():
        feature=next(layer.getFeatures())
        field=TABLES[table].split()[0]
        changed=feature[field]+"-essai"
        assert feature_edit(layer,{field:changed},"update",feature.id()),table
        assert scalar(path,f"SELECT {field} FROM {table} WHERE id=?",(uid(table),))==changed
    fresh=QgsVectorLayerUtils.createFeature(layers["systemes"])
    assert str(UUID(fresh["id"]))==fresh["id"]
    assert feature_edit(layers["systemes"],{"libelle":"UUID formulaire"})
    assert scalar(path,"SELECT length(id) FROM systemes WHERE libelle='UUID formulaire'")==36
    rels=project.relationManager().relations()
    assert len(rels)==len(EDGES)
    for child,field,parent in EDGES:
        relation=rels[f"{child}_{field}"]
        assert relation.isValid()
        index=layers[child].fields().indexFromName(field)
        setup=layers[child].editorWidgetSetup(index)
        assert setup.type()=="RelationReference" and setup.config()["Relation"]==relation.id()
        wrapper=QgsGui.editorWidgetRegistry().create(setup.type(),layers[child],index,setup.config(),None,None)
        assert wrapper and wrapper.widget()
        if child=="desordres" and parent=="digues":
            assert not list(relation.getRelatedFeatures(next(layers[parent].getFeatures())))
        else:
            assert len(list(relation.getRelatedFeatures(next(layers[parent].getFeatures()))))==1
        del wrapper
    layer=layers["prestations"]
    assert layer.startEditing()
    fid=next(layer.getFeatures()).id()
    geom=QgsGeometry.fromWkt("POINT(800030 6500000)")
    assert layer.changeGeometry(fid,geom) and layer.commitChanges()
    assert next(layer.getFeatures()).geometry().equals(geom)
    assert layer.startEditing() and layer.changeGeometry(fid,QgsGeometry.fromWkt("POINT(0 0)"))
    assert layer.rollBack() and next(layer.getFeatures()).geometry().equals(geom)
    return layers


def transactions(path,layers,conn):
    start=scalar(path,"SELECT version FROM systemes WHERE fid=1")
    query="UPDATE systemes SET libelle='transaction' WHERE fid=1"
    bad="INSERT INTO digues(id,nom,systeme_endiguement_id) VALUES('non uuid','','absent')"
    tx=QgsTransaction.create([layers["systemes"],layers["digues"]])
    grouped=tx is not None
    if tx is None:
        provider=layers["digues"].providerType()
        uri=QgsDataSourceUri()
        uri.setDatabase(str(path))
        tx=QgsTransaction.create(uri.connectionInfo() if provider=="spatialite" else str(path),provider)
    native=False
    if tx is not None:
        assert tx.begin()[0] and tx.executeSql(query)[0]
        ok,_=tx.executeSql(bad)
        assert not ok and tx.rollback()[0]
        assert scalar(path,"SELECT version FROM systemes WHERE fid=1")==start
        assert tx.begin()[0] and tx.executeSql(query)[0]
        assert tx.executeSql("UPDATE digues SET nom='transaction QGIS' WHERE fid=1")[0] and tx.commit()[0]
        assert scalar(path,"SELECT nom FROM digues WHERE fid=1")=="transaction QGIS"
        assert scalar(path,"SELECT version FROM systemes WHERE fid=1")==start+1
        native=True
    # Une fabrique executeSql peut rouvrir SQLite à chaque instruction.
    marker=uid("visibilite")
    sql_attempt(conn,"BEGIN")
    _,insert_error=sql_attempt(conn,f"INSERT INTO systemes(id,libelle) VALUES('{marker}','transaction')")
    visible=scalar(path,"SELECT count(*) FROM systemes WHERE id=?",(marker,))
    sql_attempt(conn,"ROLLBACK")
    end=scalar(path,"SELECT count(*) FROM systemes WHERE id=?",(marker,))
    with closing(open_db(path)) as pinned:
        original=pinned.execute("SELECT version FROM systemes WHERE fid=1").fetchone()[0]
        try:
            with pinned:
                pinned.execute("UPDATE systemes SET libelle='rollback python' WHERE fid=1")
                pinned.execute(bad)
        except sqlite3.IntegrityError:
            pass
        assert scalar(path,"SELECT version FROM systemes WHERE fid=1")==original
        with pinned:
            pinned.execute("UPDATE systemes SET libelle='commit python' WHERE fid=1")
            pinned.execute("UPDATE digues SET nom='commit conjoint' WHERE fid=1")
        assert scalar(path,"SELECT version FROM systemes WHERE fid=1")==original+1
        assert scalar(path,"SELECT nom FROM digues WHERE fid=1")=="commit conjoint"
    gdal_tx=None
    if path.suffix==".gpkg":
        ds=ogr.Open(str(path),1)
        assert ds and ds.StartTransaction()==ogr.OGRERR_NONE
        ds.ExecuteSQL("UPDATE systemes SET libelle='essai GDAL' WHERE fid=1")
        gdal.ErrorReset()
        try:
            ds.ExecuteSQL(bad)
        except RuntimeError:
            pass
        assert gdal.GetLastErrorType()>=gdal.CE_Failure
        assert ds.RollbackTransaction()==ogr.OGRERR_NONE
        assert scalar(path,"SELECT libelle FROM systemes WHERE fid=1")=="commit python"
        assert ds.StartTransaction()==ogr.OGRERR_NONE
        ds.ExecuteSQL("UPDATE systemes SET libelle='commit GDAL' WHERE fid=1")
        ds.ExecuteSQL("UPDATE digues SET nom='commit GDAL' WHERE fid=1")
        assert ds.CommitTransaction()==ogr.OGRERR_NONE
        ds=None
        assert scalar(path,"SELECT libelle FROM systemes WHERE fid=1")=="commit GDAL"
        assert scalar(path,"SELECT nom FROM digues WHERE fid=1")=="commit GDAL"
        gdal_tx=True
    return {"GDAL_GPKG":gdal_tx,"QgsTransaction_groupe":grouped,"QgsTransaction":native,"executeSql_insert":not bool(insert_error),"visible_avant_rollback":visible,
            "reste_apres_rollback":end,"connexion_dediee_commit_rollback":True}


def views_linear(path,provider,conn):
    expected=scalar(path,"SELECT version FROM systemes WHERE fid=1")+1
    sql_attempt(conn,f"UPDATE {VIEW} SET libelle='via vue SQL' WHERE fid=1")
    db_view=scalar(path,"SELECT libelle FROM systemes WHERE fid=1")=="via vue SQL"
    assert db_view and scalar(path,"SELECT version FROM systemes WHERE fid=1")==expected
    layer=QgsVectorLayer(datasource(path,provider,VIEW),VIEW,provider)
    feature=next(layer.getFeatures(),None) if layer.isValid() else None
    readable=feature is not None
    updated=False
    if readable and layer.startEditing():
        updated=layer.changeAttributeValue(feature.id(),layer.fields().indexFromName("libelle"),"via vue couche") and layer.commitChanges()
        if layer.isEditable():
            layer.rollBack()
    persisted=scalar(path,"SELECT libelle FROM systemes WHERE fid=1")=="via vue couche"
    # Une vue peut annoncer un succès sans avoir atteint la ligne source.
    expr="""SELECT ST_Length(geometry_reperage),
        ST_Line_Locate_Point(geometry_reperage,GeomFromText('POINT(800025 6500000)',2154)),
        ST_Length(ST_Line_Substring(geometry_reperage,0.2,0.7)) FROM troncons"""
    rows,error=sql_attempt(conn,expr)
    with closing(open_db(path)) as db:
        pinned=db.execute(expr).fetchone()
        assert tuple(round(float(x),6) for x in pinned)==(100,0.25,50),pinned
    sql_ok=bool(rows and all(v is not None for v in rows[0]) and
                [round(float(v),6) for v in rows[0]]==[100,0.25,50])
    adapted=expr.replace("geometry_reperage","GeomFromGPB(geometry_reperage)") if provider=="ogr" else expr
    adapted_rows,adapted_error=sql_attempt(conn,adapted)
    with closing(open_db(path)) as db:
        if provider=="spatialite":
            second=db.execute("SELECT AddGeometryColumn('troncons','geometry',2154,'GEOMETRY','XY')").fetchone()==(1,)
            db.execute("UPDATE troncons SET geometry=geometry_reperage")
            db.commit()
            uri=QgsDataSourceUri()
            uri.setDatabase(str(path))
            uri.setDataSource("","troncons","geometry","","fid")
            other=QgsVectorLayer(uri.uri(False),"Géométrie propre",provider)
            assert other.isValid() and next(other.getFeatures()).geometry().length()==100
            del other
        else:
            db.execute("ALTER TABLE troncons ADD COLUMN geometry GEOMETRY")
            try:
                db.execute("INSERT INTO gpkg_geometry_columns VALUES('troncons','geometry','GEOMETRY',2154,0,0)")
                second=True
            except sqlite3.IntegrityError:
                second=False
            db.rollback()
        assert second==(provider=="spatialite")
    return {"seconde_geometrie":second,"lineaire_adapte":str(adapted_rows) if not adapted_error else adapted_error,
            "vue_SQL":db_view,"vue_commit_annonce":bool(updated),"vue_fid":feature.id() if readable else None,"vue_couche_lisible":bool(readable),"vue_couche_modifiable":persisted,
            "lineaire_executeSql":sql_ok,"valeurs_executeSql":str(rows) if not error else error,
            "lineaire_connexion_dediee":pinned}


def qualify(src, work, provider, protected):
    first=work/"avant"
    shutil.copytree(src,first)
    moved=work/"déplacé sur un autre chemin"
    first.rename(moved)
    path=database(moved,provider)
    if not protected:
        with closing(open_db(path)) as db,db:
            names=db.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND name GLOB 'fk_*'").fetchall()
            assert len(names)==4*len(EDGES)
            for name, in names:
                db.execute(f'DROP TRIGGER "{name}"')
    layers=project_test(path,provider)
    conn=sql_connection(path,provider)
    assert conn.executeSql("SELECT count(*) FROM digues")==[[1]]
    pragma=sql_attempt(conn,"PRAGMA foreign_keys")
    with closing(open_db(path)) as pinned:
        try:
            pinned.execute("INSERT INTO digues(id,nom,systeme_endiguement_id) VALUES(?,?,?)",
                           (uid("fk-test"),"inconnue",uid("inconnu")))
        except sqlite3.IntegrityError:
            pinned.rollback()
        else:
            raise AssertionError("La connexion dédiée a accepté un orphelin")
    result={"pragma":pragma,"fk_connexion_dediee":True}
    if protected:
        result.update(views_linear(path,provider,conn))
        result["transactions"]=transactions(path,layers,conn)
    result["contraintes"]=constraints(path,layers,conn,protected)
    if protected:
        assert scalar(path,"SELECT count(*) FROM pragma_foreign_key_check")==0
        # Un remplacement SQLite supprime implicitement la ligne en conflit.
        # Mesurer cet angle mort sur une copie sans modifier le fichier testé.
        with closing(sqlite3.connect(":memory:")) as sandbox, closing(sqlite3.connect(path)) as disk:
            disk.backup(sandbox)
            sandbox.execute("PRAGMA foreign_keys=OFF")
            sandbox.execute("PRAGMA recursive_triggers=OFF")
            sandbox.execute("INSERT OR REPLACE INTO systemes(fid,id,libelle) VALUES(1,?,'remplacement')",
                            (uid("autre-identite"),))
            result["orphelins_apres_replace_fk_off"]=len(sandbox.execute("PRAGMA foreign_key_check").fetchall())
    QgsProject.instance().clear()
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototypes",type=Path,default=Path(__file__).parent/"prototypes")
    parser.add_argument("--provider",choices=ENGINES)
    args=parser.parse_args()
    OUTPUT.mkdir(exist_ok=True,parents=True)
    app=QgsApplication([],True)
    app.initQgis()
    QgsGui.editorWidgetRegistry().initEditors()
    print(Qgis.QGIS_VERSION,gdal.VersionInfo("--version"),sqlite3.sqlite_version,flush=True)
    for provider in ([args.provider] if args.provider else ENGINES):
        for protected in (False,True):
            with tempfile.TemporaryDirectory(dir=OUTPUT) as work:
                row=qualify(args.prototypes.resolve()/provider,Path(work),provider,protected)
                print(provider,"gardes" if protected else "FK seules",json.dumps(row,ensure_ascii=False),flush=True)
                gc.collect()
    app.exitQgis()


if __name__=="__main__":
    main()
