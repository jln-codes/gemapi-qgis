"""Construire les deux jeux réduits et leurs projets avec le Python de QGIS 3.44."""
import argparse
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5

from osgeo import ogr, osr
from qgis.core import (Qgis, QgsApplication, QgsDefaultValue, QgsDataSourceUri, QgsEditorWidgetSetup,
                       QgsProject, QgsRelation, QgsVectorLayer, QgsCoordinateReferenceSystem)
from qgis.utils import spatialite_connect

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "audits/sqlite01"
ENGINES = {"spatialite": "sqlite", "ogr": "gpkg"}
# Sous-ensemble expérimental des liens métier. fid est propre aux fournisseurs.
EDGES = (
    ("digues", "systeme_endiguement_id", "systemes"),
    ("troncons", "digue_id", "digues"),
    ("desordres", "digue_id", "digues"),
    ("desordres", "troncon_id", "troncons"),
    ("prestations", "troncon_id", "troncons"),
    ("observations", "desordre_id", "desordres"),
    ("photos", "observation_id", "observations"),
)
TABLES = {
    "systemes": "libelle TEXT NOT NULL",
    "digues": "nom TEXT NOT NULL CHECK(trim(nom) <> '')",
    "troncons": "designation TEXT",
    "desordres": "designation TEXT",
    "prestations": "intitule TEXT",
    "observations": "designation TEXT",
    "photos": "storage_key TEXT UNIQUE",
}
GEOMETRY = {"troncons": ("geometry_reperage", "LINESTRING"), "prestations": ("geom", "POINT")}
VIEW = "systemes_fiche"


def uid(key):
    return str(uuid5(NAMESPACE_URL, "gemapi-qgis-sqlite-01/" + key))


def database(folder, provider):
    return folder / ("patrimoine." + ENGINES[provider])


def open_db(path):
    conn = spatialite_connect(str(path))
    conn.execute("PRAGMA foreign_keys=ON")
    if conn.execute("PRAGMA foreign_keys").fetchone() != (1,):
        conn.close()
        raise RuntimeError("Contrôle des clés étrangères indisponible")
    return conn


def datasource(path, provider, table):
    if provider == "ogr":
        return f"{path}|layername={table}"
    uri = QgsDataSourceUri()
    uri.setDatabase(str(path))
    uri.setDataSource("", table, GEOMETRY.get(table, ("", ""))[0], "", "fid")
    return uri.uri(False)


def guards(conn):
    """Assurer aussi les sept FK RESTRICT sur les connexions avec foreign_keys=0."""
    for child, field, parent in EDGES:
        name = f"fk_{child}_{field}"
        for event, operation, predicate, table in (
            ("insert", "INSERT", f"NEW.{field} IS NOT NULL AND NOT EXISTS "
             f"(SELECT 1 FROM {parent} WHERE id=NEW.{field})", child),
            ("update", f"UPDATE OF {field}", f"NEW.{field} IS NOT NULL AND NOT EXISTS "
             f"(SELECT 1 FROM {parent} WHERE id=NEW.{field})", child),
            ("delete", "DELETE", f"EXISTS (SELECT 1 FROM {child} WHERE {field}=OLD.id)", parent),
            ("rename", "UPDATE OF id", f"OLD.id<>NEW.id AND EXISTS "
             f"(SELECT 1 FROM {child} WHERE {field}=OLD.id)", parent),
        ):
            conn.execute(f"CREATE TRIGGER {name}_{event} BEFORE {operation} ON {table} "
                         f"WHEN {predicate} BEGIN SELECT RAISE(ABORT,'{name}'); END")


def build_database(path, provider):
    if path.exists():
        raise FileExistsError(path)
    if provider == "ogr":
        # GDAL initialise les métadonnées normatives et la définition EPSG.
        ds = ogr.GetDriverByName("GPKG").CreateDataSource(str(path))
        crs = osr.SpatialReference()
        crs.ImportFromEPSG(2154)
        ds.CreateLayer("initialisation", crs, ogr.wkbPoint)
        ds.DeleteLayer(0)
        ds = None
    with closing(open_db(path)) as db, db:
        if provider == "spatialite":
            for statement in ("SELECT InitSpatialMetadata(1,'NONE')", "SELECT InsertEpsgSrid(2154)"):
                if db.execute(statement).fetchone() != (1,):
                    raise RuntimeError(f"Initialisation spatiale impossible : {statement}")
        for table, detail in TABLES.items():
            cols = ["fid INTEGER PRIMARY KEY", """id TEXT UNIQUE NOT NULL CHECK(
                length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32
                AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*'
                AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----')""", detail]
            for child, field, parent in EDGES:
                if child == table:
                    null = "" if child in ("desordres", "prestations") else " NOT NULL"
                    cols.append(f"{field} TEXT{null} REFERENCES {parent}(id) ON DELETE RESTRICT")
            if table == "systemes":
                cols.append("version INTEGER NOT NULL DEFAULT 1 CHECK(version BETWEEN 1 AND 9007199254740991)")
            if table == "desordres":
                cols.append("CHECK((digue_id IS NOT NULL)+(troncon_id IS NOT NULL)=1)")
            geo = GEOMETRY.get(table)
            if provider == "ogr" and geo:
                cols.insert(2, f"{geo[0]} {geo[1]}")
            db.execute(f"CREATE TABLE {table} ({','.join(cols)})")
            if provider == "ogr":
                db.execute("INSERT INTO gpkg_contents(table_name,data_type,identifier,srs_id) VALUES(?,?,?,?)",
                           (table, "features" if geo else "attributes", table, 2154 if geo else None))
                if geo:
                    db.execute("INSERT INTO gpkg_geometry_columns VALUES(?,?,?,?,0,0)", (table,*geo,2154))
            elif geo:
                added = db.execute("SELECT AddGeometryColumn(?,?,2154,?,'XY')", (table, *geo))
                if added.fetchone() != (1,):
                    raise RuntimeError(f"Colonne géométrique indisponible : {table}.{geo[0]}")
        for child, field, _ in EDGES:
            db.execute(f"CREATE INDEX idx_{child}_{field} ON {child}({field})")
        db.executescript(f"""
            CREATE TRIGGER avancer_version AFTER UPDATE OF libelle ON systemes
            WHEN NEW.libelle IS NOT OLD.libelle BEGIN
              UPDATE systemes SET version=OLD.version+1 WHERE fid=OLD.fid;
            END;
            CREATE VIEW {VIEW} AS SELECT fid,id,libelle,version FROM systemes;
            CREATE TRIGGER editer_fiche INSTEAD OF UPDATE OF libelle ON {VIEW}
            BEGIN UPDATE systemes SET libelle=NEW.libelle WHERE fid=OLD.fid; END;
        """)
        if provider == "ogr":
            db.execute("INSERT INTO gpkg_contents(table_name,data_type,identifier) VALUES(?,'attributes',?)",
                       (VIEW, VIEW))
        guards(db)
        for table, field in (("systemes","libelle"), ("digues","nom"), ("troncons","designation"),
                             ("desordres","designation"), ("prestations","intitule"),
                             ("observations","designation"), ("photos","storage_key")):
            fields, values = ["id", field], [uid(table), "constats/essai.jpg" if table=="photos" else table]
            for child, fk, parent in EDGES:
                if child == table and not (child == "desordres" and parent == "digues"):
                    fields.append(fk)
                    values.append(uid(parent))
            db.execute(f"INSERT INTO {table}({','.join(fields)}) VALUES({','.join('?' for _ in fields)})",values)
        for table, wkt in (("troncons","LINESTRING(800000 6500000,800100 6500000)"),
                           ("prestations","POINT(800025 6500000)")):
            expression = "GeomFromText(?,2154)" if provider=="spatialite" else "AsGPB(GeomFromText(?,2154))"
            db.execute(f"UPDATE {table} SET {GEOMETRY[table][0]}={expression}",(wkt,))
        if db.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("Référence orpheline dans le prototype")


def build_project(folder, provider):
    path = database(folder, provider)
    project = QgsProject.instance()
    project.clear()
    project.setFileName(str(folder / "patrimoine.qgz"))
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    project.setCrs(QgsCoordinateReferenceSystem("EPSG:2154"))
    layers = {}
    for table in TABLES:
        layer = QgsVectorLayer(datasource(path,provider,table),table,provider)
        if not layer.isValid() or layer.featureCount()!=1:
            raise RuntimeError(f"Couche {table} indisponible dans {path}")
        layer.setDefaultValueDefinition(layer.fields().indexFromName("id"),
            QgsDefaultValue("lower(replace(replace(uuid(),'{',''),'}',''))"))
        if table=="systemes":
            layer.setDefaultValueDefinition(layer.fields().indexFromName("version"),QgsDefaultValue("1"))
        project.addMapLayer(layer)
        layers[table] = layer
    for child, field, parent in EDGES:
        relation = QgsRelation()
        relation.setId(f"{child}_{field}")
        relation.setName(f"{child} → {parent}")
        relation.setReferencedLayer(layers[parent].id())
        relation.setReferencingLayer(layers[child].id())
        relation.addFieldPair(field,"id")
        relation.updateRelationStatus()
        if not relation.isValid():
            raise RuntimeError(f"Relation QGIS invalide : {relation.id()}")
        project.relationManager().addRelation(relation)
        layers[child].setEditorWidgetSetup(layers[child].fields().indexFromName(field),
            QgsEditorWidgetSetup("RelationReference",{"Relation":relation.id()}))
    if not project.write(str(folder / "patrimoine.qgz")):
        raise RuntimeError(project.error())
    project.clear()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=OUTPUT / "prototypes")
    output = parser.parse_args().output.resolve()
    if output.exists():
        raise FileExistsError(f"Choisir un nouveau répertoire : {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    app = QgsApplication([], True)
    app.initQgis()
    # Publier les deux couples projet/base ensemble après fermeture de QGIS.
    with TemporaryDirectory(dir=output.parent) as temp:
        bundle = Path(temp) / "prototypes"
        try:
            for provider in ENGINES:
                folder = bundle / provider
                folder.mkdir(parents=True)
                build_database(database(folder, provider), provider)
                build_project(folder, provider)
        finally:
            QgsProject.instance().clear()
            app.exitQgis()
        bundle.rename(output)
    print(output)



if __name__=="__main__":
    main()
