"""Contrôler la démonstration reconstruite et ses sources avec SpatiaLite."""
import csv
from uuid import NAMESPACE_URL, uuid5
from pathlib import Path

from osgeo import ogr
from contextlib import closing
from plugin.gemapi_qgis.spatialite import connect

from test_demo_topologie import ROOT, territories

PARENTS = ("site_terrestre", "ah_stockage", "ah_ouvrage", "ah_section", "digue")
PATRIMOINE = (*PARENTS, "partie_physique", "structure", "ouvrage_particulier", "ouvrage_hydraulique",
              "equipement_mesure", "vegetation", "cheminement")
TARGETS = (*PATRIMOINE, "cours_eau")
OBSERVATIONS = (*PATRIMOINE, "desordre")


def check_database(cursor):
    def rows(statement):
        cursor.execute(statement)
        return cursor.fetchall()

    for table, expected in territories():
        keys = "insee,nom" if table == "communes" else "id"
        data = rows(f"SELECT {keys}, AsBinary(geom) FROM {table} WHERE ST_SRID(geom)=2154")
        assert {tuple(row[:-1]): bytes(row[-1]) for row in data} == expected, table

    for table, count in {"systemes":4, "digues":5, "digues_reperes":5, "parties_physiques":10, "structures_constitutives":3, "troncons_virtuels":5, "cours_eau":105,
                         "ah":5, "ah_stockage":5, "ah_ouvrage":6, "ah_sections":5, "sites_terrestres":5,
                         "prestations":100, "desordres":100, "observations":161, "photos":5}.items():
        assert rows(f"SELECT count(*) FROM {table}") == [(count,)], table

    for table, targets in (("vegetation", PARENTS), ("ouvrages_particuliers", PARENTS), ("cheminements", PARENTS),
                           ("observations", OBSERVATIONS), ("prestations", TARGETS)):
        columns = [name + "_id" for name in targets]
        checks = ",".join(f"count({col})" for col in columns)
        # Les structures introduites pour 08B n’ont aucun suivi historique à inventer.
        counts = dict(zip(targets, rows(f"SELECT {checks} FROM {table}")[0]))
        if table == "prestations":
            assert counts["cours_eau"] == 38 and counts["structure"] == 0
        if table == "observations":
            assert counts["desordre"] and counts["ouvrage_particulier"]
        count = "+".join(f"({col} IS NOT NULL)" for col in columns)
        assert rows(f"SELECT count(*) FROM {table} WHERE {count}<>1") == [(0,)], table

    assert rows("SELECT count(*) FROM desordres WHERE date_fin IS NULL") == [(25,)]
    count = "+".join(f"({name}_id IS NOT NULL)" for name in PATRIMOINE)
    assert rows(f"SELECT count(*) FROM desordres WHERE {count}<>1") == [(0,)]
    assert rows("SELECT min(n),max(n) FROM (SELECT count(o.id) n FROM desordres d LEFT JOIN observations o "
                "ON o.desordre_id=d.id GROUP BY d.id) x") == [(1, 2)]
    assert rows("SELECT min(n),max(n) FROM (SELECT count(p.id) n FROM observations o LEFT JOIN photos p "
                "ON p.observation_id=o.id GROUP BY o.id) x") == [(0, 2)]
    assert rows("SELECT count(*) FROM observations o JOIN desordres d ON d.id=o.desordre_id "
                "WHERE o.date_observation < d.date_debut OR o.date_observation > d.date_fin") == [(0,)]
    assert rows("SELECT count(*) FROM photos p JOIN observations o ON p.observation_id=o.id "
                "WHERE p.date_photo<>o.date_observation") == [(0,)]
    for uid, slot, key in rows("""SELECT id,0,storage_key FROM photos
            UNION ALL SELECT id,1,photo_1 FROM prestations WHERE photo_1 IS NOT NULL
            UNION ALL SELECT id,2,photo_2 FROM prestations WHERE photo_2 IS NOT NULL"""):
        path = ROOT / "dist" / key
        if slot and key == f"photos/absente-test-pdf-{uid}-{slot}.jpg":
            assert not path.exists()
        else:
            assert Path(key).parent == Path("photos") and path.read_bytes().startswith(b"\xff\xd8"), key

    for table in ("digues_carte", "ah_sections_carte"):
        field = "etat_referentiel" if table == "digues_carte" else "etat_reference"
        assert rows(f"SELECT DISTINCT {field} FROM {table}") == [("CONFORME",)]
    for table, geom in (("digues_carte","geom"), ("sites_terrestres","geom"), ("ah_stockage","geom"),
                        ("prestations_carte","geom"), ("parties_physiques","geometry"), ("ah_ouvrage","geom")):
        assert rows(f"SELECT count(*) FROM {table} t CROSS JOIN contour_administratif c "
                    f"WHERE ST_Covers(c.geom,t.{geom})<>1 OR ST_IsValid(t.{geom})<>1") == [(0,)], table
    assert rows("""WITH surfaces AS (
                      SELECT 'stockage' AS famille, id, geom FROM ah_stockage
                      UNION ALL SELECT 'site', id, geom FROM sites_terrestres)
                   SELECT count(*) FROM surfaces a JOIN surfaces b
                     ON (a.famille,a.id)<(b.famille,b.id) AND ST_Intersects(a.geom,b.geom)""") == [(0,)]
    assert rows("SELECT count(DISTINCT GeometryType(geom)),count(*) FILTER (WHERE geom IS NULL) FROM prestations") == [(6,0)]
    assert rows("SELECT count(*) FROM cours_eau WHERE valide AND direction AND section=1 AND ST_IsSimple(geom)") == [(10,)]
    assert rows("SELECT count(*) FROM ah_ouvrage o JOIN ah_stockage s USING(ah_id) "
                "WHERE ST_Distance(o.geom,ST_Boundary(s.geom)) > 0.001") == [(0,)]
    # Comparaison bilatérale, tolérance d'un micromètre sur les bornes interpolées.
    sections = rows("""WITH slices AS (
        SELECT s.id, s.geom_reference AS actual, z.geom AS storage,
               ST_LineMerge(ST_CollectionExtract(ST_Intersection(z.geom, a.ligne), 2)) AS expected
        FROM ah_sections s JOIN ah_stockage z ON z.ah_id=s.ah_id JOIN _axes a ON a.id=s.cours_eau_id)
        SELECT id, GeometryType(expected), abs(ST_Length(actual)-ST_Length(expected)),
               ST_Covers(ST_Buffer(expected,0.000001),actual),
               ST_Covers(ST_Buffer(actual,0.000001),expected),
               ST_Covers(ST_Buffer(storage,0.000001),actual) FROM slices""")
    assert len(sections) == 5
    for uid, kind, delta, inside, complete, stored in sections:
        assert kind == "LINESTRING" and delta < 0.000001 and (inside,complete,stored) == (1,1,1), uid
    # Toutes les formes physiques et tous les axes de bornage doivent laisser les affluents libres.
    assert not rows("""SELECT t.id,c.nom FROM parties_physiques t JOIN digues_reperes r USING(digue_id)
                       JOIN cours_eau c ON c.id<>r.riviere_id WHERE ST_Intersects(t.geometry,c.geom)
                       OR ST_Intersects(t.geometry_reperage,c.geom)""")
    ds = ogr.Open(str(ROOT / "demo/gpkg/cours_eau.gpkg"), 0)
    sources = {f["id"]: f for f in ds.GetLayerByName("cours_eau")}
    axes = {str(uid): (name, bytes(wkb)) for uid, name, wkb in rows("SELECT id, nom, AsBinary(geom) FROM cours_eau")}
    assert set(axes) == set(sources)
    with (ROOT / "demo/data/cours_eau_identites.csv").open() as stream:
        identity = {r["CdOH"]: r["id"] for r in csv.DictReader(stream)}
    with (ROOT / "demo/data/supports_montagny.csv").open() as stream:
        supports = list(csv.DictReader(stream))
    with (ROOT / "docs/historique/montagny/hydro-03/scenario_objets.csv").open() as stream:
        nouveaux = {identity[r["CdOH"]] for r in csv.DictReader(stream) if r["code"] in ("D4","D5","A4","A5")}
    assert nouveaux | {r["uuid"] for r in supports} == {uid for uid, in rows("SELECT id FROM _axes WHERE admissible")}
    assert {r["ancien_uuid"] for r in supports}.isdisjoint(axes)
    for uid, (name, wkb) in axes.items():
        f = sources[uid]
        code = f["CdOH"]
        assert uid == identity[code] == str(uuid5(NAMESPACE_URL, "https://id.eaufrance.fr/CoursEau/" + code))
        assert name == f["nom"] and wkb == bytes(f.GetGeometryRef().ExportToWkb(ogr.wkbNDR))
    assert rows("SELECT count(*) FROM parties_physiques WHERE ST_IsSimple(geometry_reperage)=1 "
                "AND ST_Length(geometry_reperage)>0") == [(10,)]
    # Le signe du produit vectoriel est pris dans le sens amont–aval du support entier.
    # Un axe de bornage en rive opposée peut rester intégralement dans le territoire.
    from qgis.core import QgsGeometry, QgsPointXY
    for bank, river_wkb, axis_wkb in rows("SELECT r.rive, AsBinary(a.ligne), AsBinary(t.geometry_reperage) "
                                          "FROM parties_physiques t JOIN digues_reperes r USING(digue_id) "
                                          "JOIN _axes a ON a.id=r.riviere_id"):
        river = QgsGeometry()
        river.fromWkb(river_wkb)
        axis = QgsGeometry()
        axis.fromWkb(axis_wkb)
        for fraction in (0.15, 0.35, 0.55, 0.75, 0.9):
            point = axis.interpolate(axis.length()*fraction)
            station = river.lineLocatePoint(point)
            start = river.interpolate(station-0.05).asPoint()
            end = river.interpolate(station+0.05).asPoint()
            p = point.asPoint()
            cross = (end.x()-start.x())*(p.y()-start.y())-(end.y()-start.y())*(p.x()-start.x())
            assert cross > 0 if bank == "G" else cross < 0
    for name, work_wkb, river_wkb in rows("SELECT p.intitule,AsBinary(p.geom),AsBinary(c.geom) "
                                          "FROM prestations p JOIN cours_eau c ON c.id=p.cours_eau_id "
                                          "WHERE p.intitule LIKE '%rive droite' OR p.intitule LIKE '%rive gauche'"):
        work = QgsGeometry()
        work.fromWkb(work_wkb)
        river = QgsGeometry()
        river.fromWkb(river_wkb)
        sides = {river.closestSegmentWithContext(QgsPointXY(p))[3] for p in work.vertices()}
        assert sides == ({-1} if name.endswith("rive gauche") else {1}), (name, sides)
    for table in ("digues_reperes", "ah_sections"):
        field = "riviere_id" if table == "digues_reperes" else "cours_eau_id"
        for a,b,start,end in rows(f"SELECT r.debut_fraction,r.fin_fraction,"
                                  f"ST_Line_Locate_Point(s.ligne,ST_StartPoint(r.geom_reference)),"
                                  f"ST_Line_Locate_Point(s.ligne,ST_EndPoint(r.geom_reference)) "
                                  f"FROM {table} r JOIN _axes s ON s.id=r.{field}"):
            assert abs(a-start)<1e-10 and abs(b-end)<1e-10
    assert rows("SELECT count(cours_eau_id), count(photo_1)+count(photo_2) FROM prestations") == [(38,105)]
    assert rows("SELECT count(geometry) FROM desordres") == [(98,)]
    geometry = rows("SELECT f_table_name, f_geometry_column FROM geometry_columns "
                    "WHERE f_table_name NOT IN ('_qgis_types','bassin_hydrographique','contour_administratif',"
                    "'communes','cours_eau') UNION ALL SELECT view_name,view_geometry FROM views_geometry_columns")
    for table, field in geometry:
        assert rows(f'SELECT count(*) FROM "{table}" t CROSS JOIN contour_administratif c '
                    f'WHERE t."{field}" IS NOT NULL AND '
                    f'(ST_Covers(c.geom,t."{field}") IS NOT 1 OR ST_IsValid(t."{field}") IS NOT 1)') == [(0,)], table



def test_montagny():
    with closing(connect(ROOT / "dist/montagny.sqlite", "Qualification", readonly=True)) as db:
        check_database(db.cursor())


if __name__ == "__main__":
    test_montagny()
