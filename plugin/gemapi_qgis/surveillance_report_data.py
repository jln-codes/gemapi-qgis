"""Instantané SQLite et périmètre métier des rapports de surveillance."""

from collections import defaultdict
from contextlib import closing
import json
import sqlite3

from .perf import measure
from .record import TARGETS
from .report_scope import STRUCTURAL, compatible_groups, ancestry_sql
from .spatialite import connect
from .suivi import OBSERVATION_ORDER, UNDEFINED_DISORDER_TYPE

DISORDER_TYPE = f"coalesce(d.type_desordre_id,'{UNDEFINED_DISORDER_TYPE}')"

FAMILIES = {key: title for key, title in STRUCTURAL.items()
            if key not in ("cours_eau", "troncons_virtuels", "milieu_naturel")}
# BEGIN GEMAPI
FAMILIES["milieux_naturels"] = "Milieux naturels"
# END GEMAPI
PARENT_LABELS = {key: target.label for key, target in TARGETS.items()}
PARENT_LABELS.update(systemes="Système d’endiguement", ah="Aménagement hydraulique")
GROUPS = {**FAMILIES, "communes": "Communes", "categories": "Catégories",
          "types": "Types de désordre", "urgences": "Urgences", "states": "États"}
FILTERS = {**GROUPS, "disorders": "Désordres"}
NEVER_OBSERVED = "jamais_observe"
STATES = {"actif": "Actif", "archive": "Archivé"}

LATEST = f"""LEFT JOIN observations o ON o.id=(
    SELECT o.id FROM observations o WHERE o.desordre_id=d.id
    ORDER BY {OBSERVATION_ORDER} LIMIT 1)"""
COMMUNES = """c.ROWID IN (SELECT ROWID FROM SpatialIndex
    WHERE f_table_name='communes' AND f_geometry_column='geom' AND search_frame=g.geometry)
    AND ST_Intersects(c.geom,g.geometry)=1"""
REFERENCES = {"categories": "categories_desordre", "urgences": "urgences"}


def group_compatibility(groups):
    # La clé de l'ancien rapport est au singulier pour les sites.
    return compatible_groups(tuple("milieu_naturel" if g == "milieux_naturels" else g for g in groups))


def options(path):
    with closing(connect(path, readonly=True, timeout=1)) as db:
        db.execute("BEGIN")
        lists = {family: db.execute(
            "SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille=? "
            "ORDER BY designation COLLATE NOCASE,objet_id", (family,)).fetchall()
                 for family in FAMILIES}
        lists.update({key: db.execute(
            f"SELECT id,coalesce(libelle,'Indéfini') FROM {table} ORDER BY 2 COLLATE NOCASE,1"
        ).fetchall() for key, table in REFERENCES.items()})
        lists["types"] = db.execute(
            "SELECT id,libelle,categorie_id FROM types_desordre ORDER BY libelle,id"
        ).fetchall()
        lists["urgences"].append((NEVER_OBSERVED, "Jamais observé"))
        lists["states"] = list(STATES.items())
        lists["communes"] = db.execute("SELECT id,nom FROM communes ORDER BY nom COLLATE NOCASE,insee").fetchall()
        lists["disorders"] = db.execute(
            "SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille='desordres' "
            "ORDER BY designation COLLATE NOCASE,objet_id").fetchall()
        return lists


def _selection(filters):
    clauses, args = [], []

    def add_values(expression, values):
        clauses.append(expression)
        args.append(json.dumps(values))

    for key, column in (("disorders", "d.id"), ("categories", "d.categorie_desordre_id"),
                        ("types", DISORDER_TYPE),
                        ("urgences", f"coalesce(o.urgence_id,'{NEVER_OBSERVED}')")):
        if values := filters.get(key):
            add_values(f"{column} IN (SELECT value FROM json_each(?))", values)
    states = set(filters.get("states", ("actif",)))
    if states == {"actif"}:
        clauses.append("d.date_fin IS NULL")
    elif states == {"archive"}:
        clauses.append("d.date_fin IS NOT NULL")
    if values := filters.get("communes"):
        add_values(f"EXISTS (SELECT 1 FROM communes c WHERE {COMMUNES} "
                   "AND c.id IN (SELECT value FROM json_each(?)))", values)

    # Chaque famille sélectionnée est indépendante. L'ancrage depuis une fiche peut
    # aussi viser un objet secondaire, à travers les mêmes filiations canoniques.
    conditions = [(key, filters[key]) for key in FAMILIES if filters.get(key)]
    if scope := filters.get("scope"):
        family, uid = scope
        if family == "desordres":
            clauses.append("d.id=?")
            args.append(uid)
        else:
            conditions.append((family, (uid,)))
    for family, ids in conditions:
        args.extend((family, json.dumps(ids)))
        clauses.append(f"""EXISTS ({ancestry_sql('desordres', 'd')}
            SELECT 1 FROM ascendants WHERE famille=? AND objet_id IN (SELECT value FROM json_each(?)))""")

    joins = LATEST if filters.get("urgences") else ""
    return f"FROM desordres d JOIN v_desordres_geometrie g ON g.id=d.id {joins} WHERE " + (" AND ".join(clauses) or "1"), args


def count(path, filters):
    with measure("surveillance_pdf.selection"), closing(connect(path, readonly=True, timeout=1)) as db:
        source, args = _selection(filters)
        return db.execute("SELECT count(*) " + source, args).fetchone()[0]


def _snapshot(db, filters, detailed, photo_mode, photo_count, include_maps=False):
    source, args = _selection(filters)
    geometry = """, AsText(g.geometry) AS own_wkt, ST_SRID(g.geometry) AS storage_srid,
        GeometryType(g.geometry) AS geometry_type, ST_NumGeometries(g.geometry) AS parts,
        ST_Length(g.geometry) AS length_m, ST_Area(g.geometry) AS area_m2,
        CASE WHEN GeometryType(g.geometry)='POINT' THEN ST_X(g.geometry) END AS x,
        CASE WHEN GeometryType(g.geometry)='POINT' THEN ST_Y(g.geometry) END AS y""" if detailed or include_maps else ""
    rows = db.execute(f"""WITH selected AS (SELECT d.id {source})
        SELECT d.id,v.designation,d.date_debut,d.date_fin,d.commentaire,
          d.categorie_desordre_id AS category_id, cat.libelle AS category,
          t.id AS type_id, t.libelle AS type, c.libelle AS cote,
          pos.libelle AS position,
          trim(coalesce(a.prenom || ' ','') || a.nom) AS author,
          trim(coalesce(m.prenom || ' ','') || m.nom) AS editor,
          coalesce(o.urgence_id,'{NEVER_OBSERVED}') AS urgency_id,
          u.libelle AS urgency,o.date_observation AS latest_date,
          ov.designation AS latest_designation,o.commentaire AS latest_commentaire,
          sa.libelle AS latest_action {geometry}
        FROM selected r JOIN desordres d ON d.id=r.id JOIN v_desordres_geometrie g ON g.id=d.id
        JOIN v_objets_patrimoine v ON v.famille='desordres' AND v.objet_id=d.id
        LEFT JOIN categories_desordre cat ON cat.id=d.categorie_desordre_id
        LEFT JOIN types_desordre t ON t.id={DISORDER_TYPE}
        LEFT JOIN cotes c ON c.id=d.cote_id LEFT JOIN positions pos ON pos.id=d.position_id
        LEFT JOIN techniciens a ON a.id=d.cree_par LEFT JOIN techniciens m ON m.id=d.modifie_par
        {LATEST} LEFT JOIN urgences u ON u.id=o.urgence_id
        LEFT JOIN suites_apporter sa ON sa.id=o.suite_apporter_id
        LEFT JOIN v_objets_patrimoine ov ON ov.famille='observations' AND ov.objet_id=o.id""", args).fetchall()
    ids = json.dumps([row["id"] for row in rows])
    parents = db.execute("""WITH RECURSIVE a(id,famille,objet_id,depth) AS (
        SELECT l.objet_id,l.parent_famille,l.parent_id,1 FROM v_liens_patrimoine l
        WHERE l.famille='desordres' AND l.objet_id IN (SELECT value FROM json_each(?))
        UNION ALL
        SELECT a.id,l.parent_famille,l.parent_id,a.depth+1 FROM a
        JOIN v_liens_patrimoine l ON l.famille=a.famille AND l.objet_id=a.objet_id
    ) SELECT a.*,o.designation FROM a JOIN v_objets_patrimoine o USING(famille,objet_id)
      ORDER BY a.id,a.depth""", (ids,)).fetchall()
    communes = db.execute(f"""SELECT d.id AS disorder,c.id,c.nom FROM desordres d JOIN v_desordres_geometrie g ON g.id=d.id JOIN communes c
        ON {COMMUNES} WHERE d.id IN (SELECT value FROM json_each(?)) ORDER BY c.nom,c.id""",
        (ids,)).fetchall()
    observations, photos = (), ()
    if detailed:
        observations = db.execute(f"""SELECT o.id,o.desordre_id,o.date_observation,v.designation,
          o.commentaire,u.libelle AS urgency,s.libelle AS action,
          trim(coalesce(a.prenom || ' ','') || a.nom) AS author,
          trim(coalesce(m.prenom || ' ','') || m.nom) AS editor
        FROM observations o JOIN urgences u ON u.id=o.urgence_id
        JOIN v_objets_patrimoine v ON v.famille='observations' AND v.objet_id=o.id
        LEFT JOIN suites_apporter s ON s.id=o.suite_apporter_id
        LEFT JOIN techniciens a ON a.id=o.cree_par LEFT JOIN techniciens m ON m.id=o.modifie_par
        WHERE o.desordre_id IN (SELECT value FROM json_each(?)) ORDER BY {OBSERVATION_ORDER}""",
            (ids,)).fetchall()
        if photo_mode != "none":
            # Le rang porte sur le désordre entier. La restitution garde chaque
            # cliché sous son observation, même si les dates de prise de vue divergent.
            photos = db.execute("""WITH ranked AS (
                SELECT f.id,f.observation_id,f.designation,f.date_photo,f.commentaire,
                    f.storage_key,trim(coalesce(a.prenom || ' ','') || a.nom) AS author,
                    trim(coalesce(m.prenom || ' ','') || m.nom) AS editor,
                    row_number() OVER (PARTITION BY o.desordre_id
                        ORDER BY coalesce(f.date_photo,o.date_observation) DESC,f.id) AS rang,
                    count(*) OVER (PARTITION BY o.desordre_id) AS effectif
                FROM observations o JOIN photos f ON f.observation_id=o.id
                LEFT JOIN techniciens a ON a.id=f.cree_par
                LEFT JOIN techniciens m ON m.id=f.modifie_par
                WHERE o.desordre_id IN (SELECT value FROM json_each(:ids)))
                SELECT id,observation_id,designation,date_photo,commentaire,storage_key,author,editor
                FROM ranked
                WHERE :mode IN ('all','balanced') OR (:mode='recent' AND rang<=:n)
                    OR (:mode='ends' AND rang IN (1,effectif))
                ORDER BY observation_id,rang""", {"ids": ids, "mode": photo_mode, "n": photo_count}).fetchall()
    parent_shapes = {}
    if detailed or include_maps:
        by_family = defaultdict(set)
        for parent in parents:
            if parent["depth"] == 1 and parent["famille"] in TARGETS:
                by_family[parent["famille"]].add(parent["objet_id"])
        for table, uids in by_family.items():
            shape = TARGETS[table].geometry
            for key, wkt in db.execute(f"""SELECT id,AsText({shape}) FROM {table}
                WHERE id IN (SELECT value FROM json_each(?))""", (json.dumps(sorted(uids)),)):
                parent_shapes[table, key] = wkt
    return rows, parents, communes, observations, photos, parent_shapes


def prepare(path, filters, *, detailed, albums=False, photo_mode=None, photo_count=2, include_maps=False):
    if photo_mode is None:
        photo_mode = "all" if albums else "none"
    if photo_mode not in ("all", "none", "recent", "ends", "balanced"):
        raise ValueError("Sélection photographique inconnue.")
    if photo_mode == "recent" and (type(photo_count) is not int or photo_count < 1):
        raise ValueError("Indiquez un nombre positif de photographies par désordre.")
    if photo_mode == "balanced" and (type(photo_count) is not int or photo_count < 2 or photo_count % 2):
        raise ValueError("Indiquez un nombre pair positif de photographies.")
    with measure("surveillance_pdf.snapshot"), closing(connect(path, readonly=True, timeout=2)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        snapshot = _snapshot(db, filters, detailed, photo_mode, photo_count, include_maps)
    with measure("surveillance_pdf.prepare"):
        records = _assemble(*snapshot)
        if photo_mode == "balanced":
            for record in records:
                select_illustrated_visits(record["observations"], photo_count)
        return records


def _assemble(rows, parents, communes, observations, photos, parent_shapes):
    records = {row["id"]: dict(row, parents=[], communes=[], observations=[]) for row in rows}
    for parent in parents:
        records[parent["id"]]["parents"].append(
            {key: parent[key] for key in ("famille", "objet_id", "designation")})
    for commune in communes:
        records[commune["disorder"]]["communes"].append((commune["id"], commune["nom"]))
    photo_index = defaultdict(list)
    for photo in photos:
        photo_index[photo["observation_id"]].append(dict(photo))
    for observation in observations:
        records[observation["desordre_id"]]["observations"].append(
            dict(observation, photos=photo_index.get(observation["id"], [])))
    for record in records.values():
        record["state_id"] = "archive" if record["date_fin"] else "actif"
        record["state"] = STATES[record["state_id"]]
        record["urgency"] = ("Jamais observé" if record["urgency_id"] == NEVER_OBSERVED
                             else record["urgency"] or "Indéfini")
        record["parent"] = ""
        if record["parents"]:
            parent = record["parents"][0]
            key = parent["famille"], parent["objet_id"]
            record["parent"] = f"{PARENT_LABELS[key[0]]} · {parent['designation']}"
            record["parent_wkt"] = parent_shapes.get(key)
    return sorted(records.values(), key=lambda row: (
        tuple(p["designation"].casefold() for p in reversed(row["parents"])),
        row["designation"].casefold(), row["id"]))


def select_illustrated_visits(observations, count):
    """Choisir les visites extrêmes et intermédiaires, puis compléter par tours."""
    visits = sorted((o for o in observations if o["photos"]),
                    key=lambda o: (o["date_observation"], o["id"]))
    selected = defaultdict(list)
    if len(visits) > count:
        indexes = [(2*i*(len(visits)-1)+(count-1))//(2*(count-1)) for i in range(count)]
        for index in indexes:
            visit = visits[index]
            selected[visit["id"]].append(visit["photos"][0])
    else:
        remaining = count
        for offset in range(max((len(v["photos"]) for v in visits), default=0)):
            for visit in sorted(visits, key=lambda o: (-int(o["date_observation"].replace("-", "")), o["id"])):
                if remaining and offset < len(visit["photos"]):
                    selected[visit["id"]].append(visit["photos"][offset])
                    remaining -= 1
            if not remaining:
                break
    for observation in observations:
        observation["photos"] = selected[observation["id"]]
