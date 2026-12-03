"""Inventaire TSV du catalogue installé, des accès SQL et du projet qualifié."""
import argparse
import ast
import csv
from collections import Counter
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import psycopg2

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"model"), str(ROOT/"plugin/tests")]
from install import install
from local_postgis import LocalPostgres

ROWS = []
FUNCTION_PYTHON = {
    "digue_enregistrer", "digue_supprimer", "assert_digue_repere", "digue_repere_complete",
    "assert_prestation_relations", "prestation_relations_complete",
}
SQL = re.compile(r"\b(SELECT\s+(?!and prepare)|INSERT\s+INTO|UPDATE\s+gemapi|DELETE\s+FROM|RETURNING\s+[a-z*]|JOIN\s+(?:gemapi|pg_|\{)|pg_catalog|"
                 r"gemapi\.(?!app\b)[a-z_]+|st_[a-z_]+|current_user|session_user|postgres|"
                 r"array_agg|unnest|jsonb\w*|has_table_privilege|ilike|lateral)\b|::[a-z]",re.I)
OBSOLETE = {"has_table_privilege","has_schema_privilege","has_function_privilege","has_any_column_privilege",
            "pg_has_role","pg_advisory_xact_lock","aclexplode","acldefault","set_config","current_setting",
            "hashtextextended","to_regprocedure"}

def literal_text(node):
    if isinstance(node,ast.JoinedStr):
        return "".join(part.value if isinstance(part,ast.Constant) else "{}" for part in node.values)
    return node.value

CALL = re.compile(r"\b([a-z_]\w*)\s*\(", re.I)


def add(kind, key, category, detail):
    ROWS.append((kind, key, category, " ".join(str(detail).split())))


def sql_class(definition):
    if re.search(r'\bDEFERRABLE\b.*\bUNIQUE\b|\bUNIQUE\b.*\bDEFERRABLE\b',definition,re.I):
        return 3
    if re.search(r'\b(CHECK|gist|WHERE|uuid|numeric|geometry|timestamp|boolean|date|smallint|bigint)\b|::',
                 definition,re.I):
        return 2
    return 1


def catalog(cur):
    def rows(statement):
        cur.execute(statement)
        return cur.fetchall()
    for table, in rows("SELECT tablename FROM pg_tables WHERE schemaname='gemapi' ORDER BY 1"):
        add("table",table,1,"Territoire" if table in ("contour_administratif","bassin_hydrographique") else "Patrimoine")
    for table,col,typ,required,generated,default in rows("""
        SELECT c.relname,a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,a.attgenerated,
               coalesce(pg_get_expr(d.adbin,d.adrelid),'')
        FROM pg_class c JOIN pg_attribute a ON c.oid=a.attrelid
        LEFT JOIN pg_attrdef d ON d.adrelid=c.oid AND d.adnum=a.attnum
        WHERE c.relnamespace='gemapi'::regnamespace AND c.relkind='r' AND a.attnum>0 AND NOT a.attisdropped
        ORDER BY c.relname,a.attnum"""):
        desc = typ + (" NOT NULL" if required else " NULL") + (" GENERATED " if generated else " DEFAULT " if default else "") + default
        add("colonne",f"{table}.{col}",sql_class(desc),desc)
    for table,name,kind,definition in rows("""
        SELECT conrelid::regclass::text,conname,contype,pg_get_constraintdef(oid)
        FROM pg_constraint WHERE connamespace='gemapi'::regnamespace ORDER BY 1,2"""):
        category = sql_class(definition)
        if kind=="t":
            category = 3
        if kind=="c" and not re.search(r"::|st_|btrim|num_nonnulls|array|~|ANY|ALL|geometrytype|date_part",definition,re.I):
            category = 1
        add("contrainte/"+kind,table+"."+name,category,definition)
    for table,name,definition in rows("SELECT tablename,indexname,indexdef FROM pg_indexes WHERE schemaname='gemapi' ORDER BY 1,2"):
        add("index",f"{table}.{name}",2 if re.search(r"gist|\blower\(|WHERE|::|_ops\b",definition,re.I) else 1,definition)
    for view,definition,up,ins in rows("""
        SELECT table_name,view_definition,is_updatable,is_insertable_into FROM information_schema.views
        WHERE table_schema='gemapi' ORDER BY 1"""):
        add("vue",view,2,f"UPDATE={up} INSERT={ins} | {definition}")
    for name,args,lang,ret,security in rows("""
        SELECT proname,pg_get_function_identity_arguments(p.oid),l.lanname,pg_get_function_result(p.oid),prosecdef
        FROM pg_proc p JOIN pg_language l ON p.prolang=l.oid WHERE pronamespace='gemapi'::regnamespace ORDER BY 1"""):
        add("routine métier",name,3 if name in FUNCTION_PYTHON else 2,
            f"({args}) RETURNS {ret} | {lang} | SECURITY {'DEFINER' if security else 'INVOKER'}")
    for table,name,routine,definition in rows("""
        SELECT c.relname,t.tgname,p.proname,pg_get_triggerdef(t.oid)
        FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_proc p ON p.oid=t.tgfoid
        WHERE c.relnamespace='gemapi'::regnamespace AND NOT t.tgisinternal ORDER BY 1,2"""):
        add("déclencheur",table+"."+name,3 if routine in FUNCTION_PYTHON else 2,definition)
    return dict(rows("""SELECT lower(proname),CASE WHEN bool_or(pronamespace='pg_catalog'::regnamespace)
                     THEN 'PostgreSQL' ELSE 'PostGIS' END FROM pg_proc WHERE pronamespace='pg_catalog'::regnamespace
                     OR oid IN (SELECT objid FROM pg_depend WHERE classid='pg_proc'::regclass AND deptype='e'
                     AND refobjid=(SELECT oid FROM pg_extension WHERE extname='postgis')) GROUP BY 1"""))


def plugin(file):
    source = file.read_text(encoding="utf-8")
    tree = ast.parse(source)
    parents = {child:parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    before = len(ROWS)
    for node in ast.walk(tree):
        parent = parents.get(node)
        text = ""
        if isinstance(node, ast.JoinedStr) or (isinstance(node, ast.Constant) and isinstance(node.value,str)
                                               and not isinstance(parent,ast.JoinedStr)):
            candidate = node.value if isinstance(node,ast.Constant) else ast.unparse(node)
            if not isinstance(parent,ast.Expr) and SQL.search(literal_text(node)):
                text = candidate
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr in (
                "executeSql","createConnection","providerMetadata","connectionInfo","providerType","setConnection"):
            text = ast.unparse(node)
        if not text:
            continue
        owner = parent
        while owner and not isinstance(owner,(ast.FunctionDef,ast.ClassDef)):
            owner = parents.get(owner)
        key = f"{file.name}:{node.lineno} {owner.name if owner else '<module>'}"
        category = 3 if re.search(r'executeSql|createConnection|providerMetadata|connectionInfo|providerType|setConnection|FOR UPDATE',text,re.I) else 2
        if re.search(r'\b(has_table_privilege|has_schema_privilege|pg_has_role)\b',text,re.I):
            category = 4
        add("plugin SQL/API",key,category,text)
    add("module",file.name,3 if len(ROWS)>before else 1,
        f"{len(ROWS)-before} expressions SQL, appels fournisseur ou marqueurs de dépendance")


def project():
    with ZipFile(ROOT/"demo/prestations_demo.qgz") as z:
        root = ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith(".qgs"))))
    for layer in root.findall("./projectlayers/maplayer"):
        key = layer.findtext("id")
        pg = layer.findtext("provider")=="postgres"
        add("couche QGZ",key,3 if pg else 1,layer.findtext("datasource"))
        for direction in ("referencingLayers","referencedLayers"):
            for rel in layer.findall(f"./{direction}/relation"):
                if rel.get("providerKey")=="postgres":
                    add("source relation en cache",key+"."+direction+"."+rel.get("id",""),3,rel.attrib)
        for field in layer.findall("./fieldConfiguration/field"):
            w = field.find("editWidget")
            if w is None:
                continue
            opts = [(o.get("name"),o.get("value")) for o in w.iter("Option") if o.get("name") and o.get("value")]
            add("widget",key+"."+field.get("name"),3 if any("postgres" in str(v) or "service=" in str(v) for _,v in opts) else 1,
                f"{w.get('type')} {opts}")
        for path,kind in (("./attributeactions/actionsetting","action"),("./defaults/default","défaut formulaire"),
                          ("./constraintExpressions/constraint","contrainte formulaire"),(".//attributeEditorRelation","relation formulaire"),
                          ("./editforminit","initialisation formulaire"),("./previewExpression","expression affichage")):
            for node in layer.findall(path):
                expression = node.get("expression") or node.get("exp") or node.get("action") or node.text
                if kind=="relation formulaire":
                    expression = node.get("relation") or node.get("name")
                if expression and expression.strip():
                    add(kind,key+"."+str(node.get("field") or node.get("name") or ""),3 if kind=="action" else 1,expression)
    for node in root.iter("layer-tree-layer"):
        if node.get("providerKey")=="postgres":
            add("source arbre QGZ",node.get("id"),3,node.get("source"))
    gps=root.find("ProjectGpsSettings")
    if gps is not None and gps.get("destinationLayerProvider")=="postgres":
        add("destination GPS",gps.get("destinationLayer",""),3,gps.get("destinationLayerSource"))
    for r in root.findall("./relations/relation"):
        add("relation QGZ",r.get("id"),1, f"{r.get('referencingLayer')} → {r.get('referencedLayer')} "
            +str([f.attrib for f in r.findall('fieldRef')]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    target = parser.parse_args().output
    cluster = LocalPostgres()
    try:
        conn = psycopg2.connect(host=cluster.host,port=5432,user="postgres",dbname="postgres")
        with conn, conn.cursor() as cur:
            cur.execute("CREATE EXTENSION postgis")
            cur.execute(install("gemapi",2154))
            routines = catalog(cur)
        conn.close()
    finally:
        cluster.close()
    files = sorted((ROOT/"plugin/gemapi_app").glob("*.py"))
    for file in files + [ROOT/"plugin/tools/projet_qgis.py"]:
        plugin(file)
    sources = [ROOT/"model"/f for f in ("schema.sql","roles.sql","territoires.sql","territoires_roles.sql","install.py")]
    for file in sources + files + [ROOT/"plugin/tools/projet_qgis.py"]:
        hits = {}
        source = file.read_text(encoding="utf-8")
        if file.suffix==".sql":
            fragments=enumerate((ln.split("--",1)[0] for ln in source.splitlines()),1)
        else:
            tree=ast.parse(source)
            nested={part for node in ast.walk(tree) if isinstance(node,ast.JoinedStr) for part in node.values}
            fragments=((node.lineno+i,line) for node in ast.walk(tree)
                       if isinstance(node,ast.JoinedStr) or (isinstance(node,ast.Constant) and
                           isinstance(node.value,str) and node not in nested)
                       for i,line in enumerate(literal_text(node).splitlines()))
        for line,value in fragments:
            for name in set(CALL.findall(value.lower())) | set(re.findall(r"\bst_[a-z0-9_]+\b",value.lower())):
                if name in routines:
                    hits.setdefault(name,[]).append(str(line))
        for name,lines in sorted(hits.items()):
            obsolete = name in OBSOLETE
            add("appel "+routines[name],f"{file.relative_to(ROOT)} / {name}",4 if obsolete else 1 if name in {"count","lower","round"} else 2,", ".join(lines))
    for name,category,detail in (
        ("BEGIN / COMMIT / ROLLBACK",1,"Une connexion par unité de travail ; tester la visibilité depuis une autre connexion."),
        ("SAVEPOINT",1,"Annulation locale et RELEASE sur la même connexion."),
        ("SELECT FOR UPDATE / FOR SHARE",3,"Réserver l’écriture, vérifier version et signature dans la transaction."),
        ("DO / EXECUTE format / PL/pgSQL",2,"DDL au générateur ; règles de ligne dans des déclencheurs SQLite."),
        ("SET CONSTRAINTS / constraint triggers",3,"FK différables disponibles ; traiter les invariants de fin de transaction."),
        ("UNIQUE DEFERRABLE",3,"Unicité immédiate ; ordonner les remplacements de repères dans la transaction."),
        ("GRANT / REVOKE / SECURITY DEFINER / search_path",4,"ACL du serveur et séparation des schémas."),
        ("session_user / current_user",4,"Identité du serveur supprimée ; attribution métier à redéfinir séparément."),
        ("modifie_par / valide_par",3,"Fournir un auteur explicite si une attribution est requise."),
        ("RETURNING / CTE de modification",3,"RETURNING simple selon version SQLite ; séquencer les CTE d’écriture."),
        ("DISTINCT ON / LATERAL / FILTER / agrégations",2,"Sous-requêtes, fenêtrage et groupements déterministes."),
        ("COALESCE / NULLIF / CASE / EXISTS",1,"Conserver la sémantique SQL des valeurs nulles."),
        ("LEAST / GREATEST / ANY / casts ::",2,"Revoir NULL, affinités et comparaisons de listes."),
        ("pg_catalog / information_schema / Find_SRID",2,"PRAGMA table_xinfo, foreign_key_list et catalogue spatial local."),
        ("EWKB / md5(encode(...))",3,"Convenir des octets canoniques et recalculer la signature lors du contrôle de version."),
    ):
        add("mécanisme",name,category,detail)
    project()
    counts = Counter(r[0] for r in ROWS)
    assert (counts["table"],counts["colonne"],counts["contrainte/f"],counts["vue"],counts["routine métier"],
            counts["couche QGZ"],counts["relation QGZ"]) == (48,445,107,6,17,34,71), counts
    with target.open("w",encoding="utf-8",newline="") as out:
        writer=csv.writer(out,delimiter="\t",lineterminator="\n")
        writer.writerow(("famille","objet","classe","définition / références"))
        writer.writerows(sorted(ROWS))
    print(dict(sorted(counts.items())))


if __name__=="__main__":
    main()
