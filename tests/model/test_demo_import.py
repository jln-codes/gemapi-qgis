"""Contrôler la démonstration reconstruite et ses sources avec SpatiaLite."""
import csv
import json
from uuid import NAMESPACE_URL, uuid5
from pathlib import Path

from osgeo import ogr
from contextlib import closing
from plugin.tools.demo_reference import demo_directory
from plugin.gemapi_qgis.spatialite import EDITION, connect

from test_demo_topologie import ROOT, territories
from montagny_witnesses import check_witnesses

PARENTS = ("milieu_naturel", "ah_stockage", "ah_ouvrage", "ah_section", "digue")
FULL = EDITION == "gemapi"
if not FULL:
    PARENTS = PARENTS[1:]
PATRIMOINE = (*PARENTS, "partie_physique", "structure", "ouvrage_particulier", "reseau_equipement", "ouvrage_hydraulique",
              "equipement_mesure", "vegetation", "cheminement")
TARGETS = (*PATRIMOINE, "cours_eau")
OBSERVATIONS = (*PATRIMOINE, "desordre")


def check_database(cursor):
    check_witnesses(cursor, sqlite=True)

    def rows(statement):
        cursor.execute(statement)
        return cursor.fetchall()

    for table, expected in territories():
        keys = "insee,nom" if table == "communes" else "id"
        data = rows(f"SELECT {keys}, AsBinary(geom) FROM {table} WHERE ST_SRID(geom)=2154")
        assert {tuple(row[:-1]): bytes(row[-1]) for row in data} == expected, table

    for table, count in {"reseaux_equipements":3, "systemes":4, "digues":5, "parties_physiques":10, "structures_constitutives":3, "troncons_virtuels":5, "cours_eau":105,
                         "ah":5 if FULL else 10, "ah_stockage":5 if FULL else 10, "ah_ouvrage":6, "ah_sections":5,
                         **({"milieux_naturels":5} if FULL else {}),
                         "prestations":100, "desordres":101, "observations":166, "photos":143}.items():
        assert rows(f"SELECT count(*) FROM {table}") == [(count,)], table

    for table, targets in (("reseaux_equipements", PARENTS), ("vegetation", PARENTS), ("ouvrages_particuliers", PARENTS), ("cheminements", PARENTS),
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

    assert rows("SELECT count(geom),count(*)-count(geom),max(ST_NumGeometries(geom)) FROM systemes") == [(3, 1, 2)]
    assert rows("SELECT count(geom),count(*)-count(geom) FROM ah") == [(4 if FULL else 9, 1)]
    assert rows("SELECT count(*) FROM ah a WHERE geom IS NOT NULL AND "
                "ST_Equals(a.geom,(SELECT ST_Union(s.geom) FROM ah_stockage s WHERE s.ah_id=a.id)) IS NOT 1") == [(0,)]
    assert rows("SELECT count(*) FROM desordres WHERE date_fin IS NULL") == [(26,)]
    count = "+".join(f"({name}_id IS NOT NULL)" for name in PATRIMOINE)
    assert rows(f"SELECT count(*) FROM desordres WHERE {count}<>1") == [(0,)]
    assert rows("SELECT min(n),max(n) FROM (SELECT count(o.id) n FROM desordres d LEFT JOIN observations o "
                "ON o.desordre_id=d.id GROUP BY d.id) x") == [(0, 7)]
    assert rows("SELECT min(n),max(n) FROM (SELECT count(p.id) n FROM observations o LEFT JOIN photos p "
                "ON p.observation_id=o.id GROUP BY o.id) x") == [(0, 3)]
    assert rows("SELECT count(*) FROM observations o JOIN desordres d ON d.id=o.desordre_id "
                "WHERE o.date_observation < d.date_debut OR o.date_observation > d.date_fin") == [(0,)]
    assert rows("SELECT count(*) FROM photos p JOIN observations o ON p.observation_id=o.id "
                "WHERE p.date_photo<>o.date_observation") == [(0,)]
    common = json.loads((ROOT / "demo/data/montagny-02.json").read_text())
    for rename in common["renommages"]:
        cursor.execute("SELECT designation, type_partie_id FROM parties_physiques WHERE id=?", (rename["id"],))
        assert cursor.fetchone() == (rename["nouvelle"], rename["type_partie_id"]), rename["id"]
    for table in ("desordres", "observations"):
        for record in common[table]:
            cursor.execute(f"SELECT {','.join(record)} FROM {table} WHERE id=?", (record["id"],))
            assert cursor.fetchone() == tuple(record.values()), (table, record["id"])
    for row in common["sans_designation"]:
        family = row["famille"]
        assert family in {"observations", "prestations"}
        cursor.execute(f'SELECT designation FROM "{family}" WHERE id=?', (row["id"],))
        assert cursor.fetchone() == (None,), row["id"]
    for uid, key in rows("SELECT prestation_id,storage_key FROM photos"):
        path = demo_directory() / key
        if key in {f"photos/absente-test-pdf-{uid}-{n}.jpg" for n in (1, 2)}:
            assert not path.exists()
        else:
            assert Path(key).parent == Path("photos") and path.read_bytes().startswith(b"\xff\xd8"), key

    for table, geom in (("digues","geom"), *([("milieux_naturels","geom")] if FULL else []), ("ah_stockage","geom"),
                        ("prestations_carte","geom"), ("parties_physiques","geometry"), ("ah_ouvrage","geom")):
        assert rows(f"SELECT count(*) FROM {table} t CROSS JOIN contour_administratif c "
                    f"WHERE ST_Covers(c.geom,t.{geom})<>1 OR ST_IsValid(t.{geom})<>1") == [(0,)], table
    sites = "UNION ALL SELECT 'site', id, geom FROM milieux_naturels" if FULL else ""
    assert rows(f"""WITH surfaces AS (
                      SELECT 'stockage' AS famille, id, geom FROM ah_stockage
                      {sites})
                   SELECT count(*) FROM surfaces a JOIN surfaces b
                     ON (a.famille,a.id)<(b.famille,b.id) AND ST_Intersects(a.geom,b.geom)""") == [(0,)]
    assert rows("SELECT count(DISTINCT GeometryType(geom)),count(*) FILTER (WHERE geom IS NULL) FROM prestations") == [(7,0)]
    assert rows("SELECT count(*) FROM cours_eau WHERE valide AND direction AND section=1 AND ST_IsSimple(geom)") == [(10,)]
    assert rows("SELECT count(*) FROM ah_ouvrage o JOIN ah_stockage s USING(ah_id) "
                "WHERE ST_Distance(o.geom,ST_Boundary(s.geom)) > 0.001") == [(0,)]
    # Comparaison bilatérale, tolérance d'un micromètre sur les bornes interpolées.
    sections = rows("""WITH slices AS (
        SELECT s.id, s.geom_reference AS actual, z.geom AS storage,
               ST_LineMerge(ST_CollectionExtract(ST_Intersection(z.geom, a.ligne), 2)) AS expected
        FROM ah_sections s JOIN ah_stockage z ON z.ah_id=s.ah_id JOIN ah h ON h.id=s.ah_id JOIN _axes a ON a.id=h.cours_eau_id)
        SELECT id, GeometryType(expected), abs(ST_Length(actual)-ST_Length(expected)),
               ST_Covers(ST_Buffer(expected,0.000001),actual),
               ST_Covers(ST_Buffer(actual,0.000001),expected),
               ST_Covers(ST_Buffer(storage,0.000001),actual) FROM slices""")
    assert len(sections) == 5
    for uid, kind, delta, inside, complete, stored in sections:
        assert kind == "LINESTRING" and delta < 0.000001 and (inside,complete,stored) == (1,1,1), uid
    # Le scénario conserve les interruptions physiques aux confluences.
    assert not rows("""SELECT d.id,c.designation FROM digues d JOIN cours_eau c ON c.id<>d.cours_eau_id
                       WHERE ST_Intersects(d.geom,c.geom)""")
    assert not rows("""SELECT t.id,c.designation FROM parties_physiques t JOIN digues d ON d.id=t.digue_id
                       JOIN cours_eau c ON c.id<>d.cours_eau_id WHERE ST_Intersects(t.geometry,c.geom)""")
    ds = ogr.Open(str(ROOT / "demo/gpkg/cours_eau.gpkg"), 0)
    sources = {f["id"]: f for f in ds.GetLayerByName("cours_eau")}
    axes = {str(uid): (name, bytes(wkb)) for uid, name, wkb in rows("SELECT id, designation, AsBinary(geom) FROM cours_eau")}
    assert set(axes) == set(sources)
    with (ROOT / "demo/data/cours_eau_identites.csv").open() as stream:
        identity = {r["CdOH"]: r["id"] for r in csv.DictReader(stream)}
    with (ROOT / "demo/data/supports_montagny.csv").open() as stream:
        supports = list(csv.DictReader(stream))
    # Supports fictifs supplémentaires attendus par le scénario Montagny.
    nouveaux = {identity[code] for code in (
        "06C0000002000804693",
        "06C0000002000804719",
        "06C0000002000804708",
        "06C0000002000804332",
    )}
    assert nouveaux | {r["uuid"] for r in supports} == {uid for uid, in rows("SELECT id FROM _axes WHERE admissible")}
    assert {r["ancien_uuid"] for r in supports}.isdisjoint(axes)
    for uid, (name, wkb) in axes.items():
        f = sources[uid]
        code = f["CdOH"]
        assert uid == identity[code] == str(uuid5(NAMESPACE_URL, "https://id.eaufrance.fr/CoursEau/" + code))
        assert name == f["nom"] and wkb == bytes(f.GetGeometryRef().ExportToWkb(ogr.wkbNDR))
    assert rows("SELECT count(*) FROM digues WHERE ST_IsSimple(geom) AND ST_Length(geom)>0") == [(5,)]
    from qgis.core import QgsGeometry, QgsPointXY
    for name, work_wkb, river_wkb in rows("SELECT p.designation,AsBinary(p.geom),AsBinary(c.geom) "
                                          "FROM prestations p JOIN cours_eau c ON c.id=p.cours_eau_id "
                                          "WHERE p.designation LIKE '%rive droite' OR p.designation LIKE '%rive gauche'"):
        work = QgsGeometry()
        work.fromWkb(work_wkb)
        river = QgsGeometry()
        river.fromWkb(river_wkb)
        sides = {river.closestSegmentWithContext(QgsPointXY(p))[3] for p in work.vertices()}
        assert sides == ({-1} if name.endswith("rive gauche") else {1}), (name, sides)
    assert not rows("""SELECT v.id FROM v_bornes_troncons v JOIN digues d ON d.id=v.digue_id
                       WHERE v.debut_m<0 OR v.fin_m<=v.debut_m OR v.fin_m>ST_Length(d.geom)""")
    assert rows("SELECT count(cours_eau_id), (SELECT count(*) FROM photos WHERE prestation_id IS NOT NULL) FROM prestations") == [(38,113)]
    assert rows("SELECT count(geometry) FROM desordres") == [(100,)]
    geometry = rows("SELECT f_table_name, f_geometry_column FROM geometry_columns "
                    "WHERE f_table_name NOT IN ('_qgis_types','bassin_hydrographique','contour_administratif',"
                    "'communes','cours_eau') UNION ALL SELECT view_name,view_geometry FROM views_geometry_columns")
    for table, field in geometry:
        assert rows(f'SELECT count(*) FROM "{table}" t CROSS JOIN contour_administratif c '
                    f'WHERE t."{field}" IS NOT NULL AND '
                    f'(ST_Covers(c.geom,t."{field}") IS NOT 1 OR ST_IsValid(t."{field}") IS NOT 1)') == [(0,)], table



def test_montagny():
    with closing(connect(demo_directory() / "montagny.sqlite", "Qualification", readonly=True)) as db:
        check_database(db.cursor())


if __name__ == "__main__":
    test_montagny()
