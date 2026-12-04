"""Comparer toutes les valeurs de Montagny à une installation PostgreSQL privée."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import date, datetime
from decimal import Decimal
import math
from pathlib import Path
import sys

import psycopg2
from psycopg2 import sql

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/"tests/model"), str(ROOT/"demo/data")]
from plugin.gemapi_app.spatialite import connect
from model.spatialite.generer import FIXTURE_TIME
from import_demo import FILES, SQL, install
from local_postgis import LocalPostgres
from plugin.gemapi_app.spatialite_operations import sections_candidates


def compare(pg, db):
    counts = Counter()
    pg.execute("SET search_path=gemapi,public,pg_catalog")
    pg.execute("""SELECT c.relname,c.relkind,a.attname,t.typname
        FROM pg_class c JOIN pg_attribute a ON c.oid=a.attrelid JOIN pg_type t ON t.oid=a.atttypid
        WHERE c.relnamespace='gemapi'::regnamespace AND c.relkind IN ('r','v')
        AND a.attnum>0 AND NOT a.attisdropped ORDER BY c.relname,a.attnum""")
    relations = {}
    for table, kind, field, typ in pg.fetchall():
        relations.setdefault((table,kind),{})[field]=typ
    local_catalog = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type IN ('view','table')")}
    pg.execute("""SELECT c.relname,con.contype,con.confrelid::regclass::text,
            ARRAY(SELECT a.attname FROM unnest(con.conkey) WITH ORDINALITY AS k(num,ord)
                  JOIN pg_attribute a ON a.attrelid=c.oid AND a.attnum=k.num ORDER BY k.ord),
            ARRAY(SELECT a.attname FROM unnest(con.confkey) WITH ORDINALITY AS k(num,ord)
                  JOIN pg_attribute a ON a.attrelid=con.confrelid AND a.attnum=k.num ORDER BY k.ord),
            con.confdeltype FROM pg_constraint con JOIN pg_class c ON c.oid=con.conrelid
            WHERE c.relnamespace='gemapi'::regnamespace AND con.contype IN ('f','p','u')""")
    for table,kind,parent,cols,refs,on_delete in pg.fetchall():
        if kind=="f":
            groups={}
            for num,_,target,source,dest,_,action,_ in db.execute(f"PRAGMA foreign_key_list({table})"):
                groups.setdefault(num,[]).append((source,target,dest,action))
            expected=[(k,parent,v,"RESTRICT" if on_delete=="r" else "NO ACTION") for k,v in zip(cols,refs,strict=True)]
            assert expected in groups.values(),(table,expected)
        elif kind=="p":
            assert cols==[r[1] for r in db.execute(f"PRAGMA table_xinfo({table})") if r[5]]
        else:
            unique=[[r[2] for r in db.execute(f'PRAGMA index_info("{idx}")')]
                    for _,idx,is_unique,*_ in db.execute(f"PRAGMA index_list({table})") if is_unique]
            assert cols in unique,(table,cols)
        counts[{"p":"PK","f":"FK","u":"UNIQUE"}[kind]]+=1
    pg.execute("""SELECT c.relname,a.attname FROM pg_class c JOIN pg_attribute a ON c.oid=a.attrelid
        WHERE c.relnamespace='gemapi'::regnamespace AND c.relkind='r' AND a.attnum>0 AND a.attnotnull""")
    for table,col in pg.fetchall():
        assert any(r[1]==col and (r[3] or r[5]) for r in db.execute(f"PRAGMA table_xinfo({table})")),(table,col)
        counts["NOT_NULL"]+=1
    for (table, kind), fields in relations.items():
        assert table in local_catalog
        actual = {r[1] for r in db.execute(f"PRAGMA table_xinfo({table})")}
        assert actual == set(fields) | ({"controle_rattachement"} if table=="prestations" else set()),table
        pg_cols = [sql.SQL("encode(ST_AsBinary({},'NDR'),'hex')").format(sql.Identifier(f))
                   if typ=="geometry" else sql.Identifier(f) for f,typ in fields.items()]
        local_cols = [f"lower(hex(AsBinary({f})))" if typ=="geometry" else f for f,typ in fields.items()]
        pg.execute(sql.SQL("SELECT {} FROM {} ORDER BY id COLLATE \"C\"").format(
            sql.SQL(",").join(pg_cols),sql.Identifier(table))
            if fields['id']=='text' else sql.SQL("SELECT {} FROM {} ORDER BY id").format(
            sql.SQL(",").join(pg_cols),sql.Identifier(table)))
        expected = pg.fetchall()
        rows = db.execute(f"SELECT {','.join(local_cols)} FROM {table} ORDER BY id").fetchall()
        assert len(rows)==len(expected),table
        counts["tables" if kind=="r" else "vues"]+=1
        counts["lignes_tables" if kind=="r" else "lignes_vues"]+=len(rows)
        if kind=="r":
            counts["colonnes"]+=len(fields)
        for ref, row in zip(expected,rows,strict=True):
            for (name,typ),a,b in zip(fields.items(),ref,row,strict=True):
                key=(table,ref[list(fields).index('id')],name)
                if typ=="geometry":
                    b=b or None
                    if a is not None:
                        counts["géométries_lues"]+=1
                    if a!=b and a and b and (table in ("ah_sections","digues_reperes","ah_sections_carte","digues_carte")):
                        # Pour une sous-ligne interpolée, contrôler type, sommets et écart métrique.
                        geom1,geom2=bytes.fromhex(a),bytes.fromhex(b)
                        metrics=db.execute("""SELECT GeometryType(x)=GeometryType(y),ST_NPoints(x)=ST_NPoints(y),
                              ST_HausdorffDistance(x,y),ST_Distance(ST_StartPoint(x),ST_StartPoint(y)),
                              ST_Distance(ST_EndPoint(x),ST_EndPoint(y))
                              FROM (SELECT GeomFromWKB(?,2154) x,GeomFromWKB(?,2154) y)""",(geom1,geom2)).fetchone()
                        assert metrics[:2]==(1,1) and max(metrics[2:])<1e-8,(key,metrics)
                        counts["interpolations_tolérées"]+=1
                        continue
                elif isinstance(a,datetime):
                    assert a.utcoffset() is not None and b==FIXTURE_TIME,(key,a,b)
                    counts["horodatages_de_construction"]+=1
                    continue
                elif isinstance(a,date):
                    a=a.isoformat()
                elif isinstance(a,Decimal):
                    b=Decimal(b)
                elif isinstance(a,float):
                    assert b is not None and math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-12),(key,a,b)
                    counts["réels_comparés"]+=1
                    continue
                assert a==b,(key,a,b)
                counts["valeurs_exactes"]+=1
    assert (counts["tables"],counts["colonnes"],counts["vues"])==(48,445,6)
    pg.execute("SELECT id FROM ah ORDER BY id")
    for ah, in pg.fetchall():
        pg.execute("""SELECT cours_eau_id,debut_fraction,fin_fraction,geom_cours_eau_signature,
            encode(ST_AsBinary(geom_reference,'NDR'),'hex')
            FROM ah_sections_candidates(%s) ORDER BY 1,2,3""",(ah,))
        reference=pg.fetchall()
        local=sections_candidates(db,ah)
        assert len(local)==len(reference),(ah,len(local),len(reference))
        for (rid,start,end,geom,signature),ref in zip(local,reference,strict=True):
            assert (rid,signature)==(ref[0],ref[3]) and abs(start-ref[1])+abs(end-ref[2])<1e-12
            assert db.execute("SELECT lower(hex(AsBinary(?)))",(geom,)).fetchone()[0]==ref[4]
            counts["candidats_AH"]+=1
    print(dict(counts))


def main(path):
    cluster = LocalPostgres()
    try:
        with closing(psycopg2.connect(host=cluster.host,port=5432,user="postgres",dbname="postgres")) as conn:
            with conn,conn.cursor() as cur:
                cur.execute("CREATE EXTENSION postgis")
                cur.execute(install("gemapi",2154))
                for file in FILES:
                    cur.execute((SQL/file).read_text(encoding="utf-8"))
            with conn.cursor() as cur, closing(connect(path,"recette")) as db:
                compare(cur,db)
    finally:
        cluster.close()


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database",nargs="?",type=Path,default=ROOT/"demo/montagny.sqlite")
    main(cli.parse_args().database)
