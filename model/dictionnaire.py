"""Dictionnaire du schéma installé, y compris domaines, référentiels et vues."""
import argparse
from contextlib import closing
from pathlib import Path
import re

from .profils import GEMAPI, TITLES, identify, profile_sql, read_catalogue


def cell(value):
    return str(value).replace("|","\\|").replace("\n"," ") if value is not None else "—"


def domain(table, field, typ, geo, generated):
    if (table,field) in geo:
        return geo[table,field]
    if generated:
        if (table,field)==('ah_sections','longueur_m'):
            return 'Longueur plane virtuelle en mètres, dérivée de geom_reference dans le SCR métrique de stockage'
        if table in ('ah_stockage', 'contour_administratif', 'bassin_hydrographique') and field.startswith('surface_'):
            unit = {'surface_m2': 'm²', 'surface_ha': 'ha', 'surface_km2': 'km²'}[field]
            return f"Aire plane virtuelle en {unit}, dans le SCR métrique de stockage"
        return "Colonne calculée par la base"
    if (table, field) == ("cours_eau", "source"):
        return "Origine de la donnée, texte libre facultatif"
    if (table, field) == ("_ecriture", "reclassement"):
        return "Mandat JSON transitoire, identité et empreinte géométrique de la source"
    if field == "debut_m":
        return "Début métrique sur la digue orientée. Fin calculée dans v_bornes_troncons"
    if field == "urgence_id":
        return "RefUrgence:99 obligatoire hors désordre"
    if field=="storage_key" or field in ("photo_1","photo_2"):
        return "Clé ou chemin photographique relatif, texte non vide et non exclusivement Unicode White_Space"
    if field=="revision_validation":
        return "1 à l’insertion, +1 par revalidation explicite"
    if (table, field) == ("_ecriture", "emprises_a_controler"):
        return "Liste JSON des UUID de prestations dont l’emprise effective doit être vérifiée à la fermeture"
    if (table, field) == ("prestations", "origine_mesures"):
        return "Prestation, Patrimoine de rattachement, ou Objets associés"
    if (table, field) == ("prestations", "capture_le"):
        return "Instant d’acquisition de la géométrie propre, UTC ISO 8601, années 0001 à 9999, jusqu’à six décimales de seconde"
    if field == "contribue_emprise":
        return "0 lien informatif, 1 contributeur en mode ASSOCIATIONS. Composants et désordres peuvent contribuer ensemble"
    if field=="version":
        return "Révision entière de 1 à 9 007 199 254 740 991"
    if field=="cree_le" or field in ("date_modification","date_validation"):
        return "Horodatage avec décalage UTC"
    if field=="valide_par" or field=="modifie_par":
        return "Auteur fourni par la connexion locale"
    if field in ("date_debut","date_fin","date_observation","date_photo"):
        return "Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999"
    return typ


def document(db):
    profile, srid = identify(db)
    ddl = profile_sql(profile, srid)
    title = TITLES[profile]
    tables=sorted(re.findall(r"^CREATE TABLE (\w+) ",ddl,re.M))
    refs={table for table in re.findall(r"^INSERT INTO (\w+) ",ddl,re.M) if not table.startswith('_unicode_')}
    geometries={1:"Point",2:"LineString",3:"Polygon",4:"MultiPoint",5:"MultiLineString",6:"MultiPolygon",0:"Geometry"}
    geo={(t,c):f"{geometries[k]} XY, EPSG:{srid}" for t,c,k,srid in db.execute(
        "SELECT f_table_name,f_geometry_column,geometry_type,srid FROM geometry_columns")}
    # Les types Geometry génériques sont restreints par les CHECK installés.
    for table, field in list(geo):
        definition = db.execute("SELECT sql FROM sqlite_schema WHERE name=?", (table,)).fetchone()[0]
        match = re.search(r"CONSTRAINT " + table + r"_geometry_901 CHECK \((.*?)(?:,\n|\n\))", definition, re.S)
        if match and not field.startswith("geom_"):
            types = re.findall(r"'(POINT|MULTIPOINT|LINESTRING|MULTILINESTRING|POLYGON|MULTIPOLYGON)'", match.group(1))
            if types:
                geo[table,field] = ", ".join(dict.fromkeys(types)) + " ; valide, non vide, " + geo[table,field].split(" XY, ")[-1] + " XY"
    version = db.execute("PRAGMA user_version").fetchone()[0]
    app_id = db.execute("PRAGMA application_id").fetchone()[0]
    out=[f"# Dictionnaire SpatiaLite {title} · modèle {version}",
         f"Catalogue des {len(tables)} tables installées. Identifiant d’application {app_id}. "
         "Les identités UUID sont du texte "
         "canonique en minuscules. Les référentiels métier à clés textuelles conservent leurs codes.",
         "Les types physiques, valeurs par défaut, clés et domaines ci-dessous sont lus sur "
         "l’installation neuve. Les CHECK composés et les expressions générées figurent dans "
         "le [DDL](schema.sql). Les règles de capture, d’audit, de version et de recalcul sont "
         "dans le [schéma canonique](schema.sql). La quantité des prestations conserve sa précision décimale "
         "sous forme de texte. La base calcule les surfaces des stockages et des périmètres "
         "dans leur SCR métrique de stockage.",
         "## Tables et champs"]
    for table in tables:
        out.append(f"### `{table}`")
        fks={}
        for num,_,parent,col,dest,_,on_delete,_ in db.execute(f"PRAGMA foreign_key_list({table})"):
            fks.setdefault(col,[]).append(f"{parent}.{dest} ({on_delete})")
        lines=["| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |",
               "| --- | --- | --- | --- | --- |"]
        fields=db.execute(f"PRAGMA table_xinfo({table})").fetchall()
        for _,name,typ,required,default,pk,generated in fields:
            kind=domain(table,name,typ,geo,generated)
            if pk:
                kind="Clé primaire, "+kind
            if name in fks:
                kind+=" → "+", ".join(fks[name])
            lines.append(f"| `{name}` | {typ} | {'oui' if required or pk else 'non'} | {cell(default)} | {kind} |")
        out.append("\n".join(lines))
        keys=[]
        for _,idx,unique,origin,_ in db.execute(f"PRAGMA index_list({table})"):
            if unique and origin!="pk":
                keys.append(", ".join(r[2] for r in db.execute(f'PRAGMA index_info("{idx}")')))
        if keys:
            out.append("Unicité supplémentaire sur "+" et ".join(f"(`{k}`)" for k in sorted(keys))+".")
        if table in refs:
            label="nom" if table=="prestataires" else "libelle" if any(r[1]=="libelle" for r in fields) else "designation"
            out.append("Valeurs distribuées\n\n"+ "\n".join(f"- `{key}` — {cell(value).rstrip()}" for key,value in
                       db.execute(f"SELECT id,{label} FROM {table} ORDER BY id")))
    out.append("## Vues métier")
    for name in re.findall(r"^CREATE VIEW (\w+)\b",ddl,re.M):
        if not name.startswith(("_", "qgis_")):
            fields=", ".join(f"`{row[1]}`" for row in db.execute(f"PRAGMA table_xinfo({name})"))
            out.extend([f"### `{name}`",fields+"."])
    out.extend(["## Projections QGIS", "Les vues `qgis_*` ajoutent un FID entier issu du ROWID de "
                "la table source. La table vide `_qgis_types` fournit les types géométriques aux "
                "vues par dimension. Les UUID restent les clés métier et les champs des relations."])
    objects = re.findall(r"^CREATE (?:UNIQUE )?(?:TABLE|INDEX|TRIGGER|VIEW) (\w+)", ddl, re.M | re.I)
    out.append("## Objets techniques et règles installées")
    lines = ["| Objet | Nature | Table ou vue |", "| --- | --- | --- |"]
    for typ, name, table in db.execute("SELECT type,name,tbl_name FROM sqlite_schema ORDER BY type,name"):
        if name in objects and (typ in ("index", "trigger") or name.startswith(("_","qgis_"))):
            lines.append(f"| `{name}` | {typ} | `{table}` |")
    out.append("\n".join(lines))
    return "\n\n".join(out)+"\n"


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database",type=Path)
    cli.add_argument("sortie",type=Path)
    args=cli.parse_args()
    with closing(read_catalogue(args.database)) as db:
        if identify(db)[0] != GEMAPI and args.sortie.resolve() == Path(__file__).with_name("dictionnaire.md").resolve():
            cli.error("Choisir un fichier distinct du dictionnaire canonique.")
        args.sortie.write_text(document(db),encoding="utf-8")
