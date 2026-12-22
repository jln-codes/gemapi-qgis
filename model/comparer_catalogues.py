"""Comparer deux catalogues installés sans modifier les bases."""
import argparse,re,sqlite3
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri

def catalogue(path):
    with sqlite3.connect(sqlite_uri(path.resolve()),uri=True) as db:
        objects={(kind,name):(table,sql or '') for kind,name,table,sql in db.execute('SELECT type,name,tbl_name,sql FROM sqlite_schema')}
        tables={name for kind,name in objects if kind=='table' and 'STRICT' in objects[kind,name][1]}
        columns={(table,col[1]) for table in tables for col in db.execute('PRAGMA table_xinfo('+table+')')}
        constraints={(table,name) for table in tables for name in re.findall(r'CONSTRAINT\s+(\w+)',objects['table',table][1],re.I)}
        return objects,tables,columns,constraints

def listed(items):
    return '\n'.join('- '+chr(96)+x+chr(96) for x in sorted(items)) or 'Aucun.'

def compare(before,after):
    old,ot,oc,ok=catalogue(before);new,nt,nc,nk=catalogue(after)
    out=['# Catalogue 901 — différences avec le modèle 900',
         'Inventaire lu sur les catalogues SQLite installés. Les index internes et les objets SpatiaLite associés aux géométries supprimées sont inclus. Les contraintes anonymes disparaissent avec leurs colonnes ou leur table ; les contraintes nommées sont détaillées ci-dessous.']
    for title,items in [('Tables supprimées',ot-nt),('Colonnes supprimées',{t+'.'+c for t,c in oc-nc}),('Contraintes nommées supprimées',{t+'.'+c for t,c in ok-nk}),('Contraintes nommées ajoutées',{t+'.'+c for t,c in nk-ok})]:
        out.extend(['## '+title,listed(items)])
    for kind in ('index','trigger','view','table'):
        items=[name for k,name in old.keys()-new.keys() if k==kind and (kind!='table' or name not in ot)]
        out.extend(['## Objets supprimés : '+kind,listed(items)])
    out.extend(['## Colonnes ajoutées',listed({t+'.'+c for t,c in nc-oc})])
    return '\n\n'.join(out)+'\n'

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('avant',type=Path);p.add_argument('apres',type=Path);p.add_argument('sortie',type=Path);a=p.parse_args()
    a.sortie.write_text(compare(a.avant,a.apres),encoding='utf8')
