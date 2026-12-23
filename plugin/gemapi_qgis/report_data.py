"""Read-only SQL and result preparation for prestation reports.

All UUIDs and years are validated before interpolation. SQL identifiers are
fixed by this module; user text is escaped through ``literal``.
"""

import json
import re
from uuid import UUID

from .measure_display import format_length, sql_length
from .date_display import display_date, display_timestamp
from .report_scope import STRUCTURAL, compatible_groups, selection_sql, parents_sql, sectors_json_sql
from .watercourse_labels import label_sql, labels_query_sql, section_label_sql
from .linked_objects import SUPPORTS, parent_columns
from .spatialite import STORAGE_SRID_SQL
from .record import LINKED_OBJECTS, TARGETS, literal


PATRIMONY = {key: (target.label, "prestations", target.fk, key)
             for key, target in TARGETS.items()}
MULTI_FILTERS = ("years", "technicians", "communes", "types", "statuses", "providers",
                 "ah", "milieu_naturel", "systemes", "troncons_virtuels", *PATRIMONY)
# The report editor filters by business objects; child relations remain in the
# SQL relation set so a selected parent includes all of its prestations.
REPORT_FILTERS = ("years", "technicians", "communes", "types", "statuses", "providers", *STRUCTURAL)
MANAGEMENT_FILTERS = MULTI_FILTERS
GROUPS = {
    "cours_eau": "Cours d'eau", "digues": "Digues",
    "year": "Année", "commune": "Commune", "ah": "Aménagement hydraulique", "milieu_naturel": "Milieu naturel", "type": "Type de prestation",
    "technician": "Technicien", "provider": "Prestataire", "status": "Statut",
}
OBJECT_GROUPS = ("ah_stockage", "ah_ouvrage", "ah_sections")
GROUPS.update({key: TARGETS[key].label for key in OBJECT_GROUPS})
GROUPS.update(STRUCTURAL)
PATRIMONY_GROUPS = frozenset(STRUCTURAL)
COMPLETION = {"all", "completed", "incomplete"}
COMPLETED_PREDICATE = "s.code = 'TERMINE'"
INCOMPLETE_PREDICATE = "s.code IN ('PLANIFIE','EN_COURS','ANNULE')"
ROW_FIELDS = (
    "id", "designation", "date_debut", "date_fin", "type", "technician",
    "provider", "statut", "description", "quantite", "unite", "own_length",
    "own_area", "has_geometry", "objects", "communes", "parents",
    "photos",
    "own_wkt", "reference_geometries", "cote", "position", "rive", "own_points", "storage_srid", "origine_mesures", "capture_le", "geometry_parts", "sectors",
    "nb_desordres", "nb_composants", "nb_sources_associees", "mode",
)


def business_label(value):
    """Retirer les suffixes techniques produits par v_objets_patrimoine."""
    label = re.sub(r" \[[0-9a-f]{8}\]", "", str(value), flags=re.IGNORECASE)
    return re.sub(r"(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w-])",
                  lambda match: display_date(match.group()), label)


def normalized_filters(filters):
    """Accept only expected values; completion never depends on date_fin."""
    if set(filters) - (set(MANAGEMENT_FILTERS) | {"completion", "groups"}):
        raise ValueError("Critère de sélection inconnu.")
    result = {key: () for key in MANAGEMENT_FILTERS}
    for key in MANAGEMENT_FILTERS:
        values = filters.get(key, ())
        if key == "years":
            years = {int(value) for value in values}
            if any(year < 1000 or year > 9999 for year in years):
                raise ValueError("Année hors limites.")
            result[key] = tuple(sorted(years))
        else:
            result[key] = tuple(sorted({str(UUID(str(value))) for value in values}))
    result["completion"] = filters.get("completion", "all")
    groups = tuple(value for value in filters.get("groups", ()) if value not in (None, "none"))
    if (result["completion"] not in COMPLETION or len(groups) > 3 or
            len(groups) != len(set(groups)) or any(group not in GROUPS for group in groups) or
            not compatible_groups(groups)):
        raise ValueError("État ou regroupement de rapport inconnu.")
    result["groups"] = groups
    return result


def report_context(records, filters):
    """Human-readable scope and grouping, based only on applied restrictions."""
    selected = normalized_filters(filters)
    count = len({str(record["id"]) for record in records})
    completion = selected["completion"]
    scope = {"all": "Prestations", "completed": "Prestations terminées",
             "incomplete": "Prestations non terminées"}[completion]
    restrictions = []
    years = selected["years"]
    if years:
        restrictions.append(("année " if len(years) == 1 else "années ") +
                            ", ".join(map(str, years)))
    for key, singular, plural in (
            ("statuses", "statut sélectionné", "statuts sélectionnés"),
            ("technicians", "technicien sélectionné", "techniciens sélectionnés"),
            ("providers", "prestataire sélectionné", "prestataires sélectionnés"),
            ("types", "type sélectionné", "types sélectionnés"),
            ("communes", "commune sélectionnée", "communes sélectionnées"),
            ("ah", "aménagement hydraulique sélectionné", "aménagements hydrauliques sélectionnés"),
            # BEGIN GEMAPI
            ("milieu_naturel", "milieu naturel sélectionné", "milieux naturels sélectionnés"),
            # END GEMAPI
            ("ah_stockage", "zone de stockage AH sélectionnée", "zones de stockage AH sélectionnées"),
            ("ah_ouvrage", "ouvrage AH sélectionné", "ouvrages AH sélectionnés"),
            ("ah_sections", "cours d’eau AH sélectionné", "cours d’eau AH sélectionnés"),
            ("cours_eau", "cours d'eau sélectionné", "cours d'eau sélectionnés"),
            ("digues", "digue sélectionnée", "digues sélectionnées"),
            ("systemes", "système sélectionné", "systèmes sélectionnés"),
            ("troncons_virtuels", "tronçon sélectionné", "tronçons sélectionnés"),
            *((key, TARGETS[key].label + " sélectionné(e)", "objets sélectionnés") for key in LINKED_OBJECTS)):
        if selected[key]:
            restrictions.append(singular if len(selected[key]) == 1 else plural)
    if completion == "all" and not restrictions:
        scope = "Toutes les prestations"
    elif restrictions:
        scope += " — " + "; ".join(restrictions)
    scope += f" — {count} intervention" + ("" if count == 1 else "s")
    group_names = {"year": "année", "commune": "commune",
                   "cours_eau": "cours d'eau", "digues": "digue",
                   "type": "type de prestation", "technician": "technicien",
                   "provider": "prestataire", "status": "statut",
                   "ah": "aménagement hydraulique",
                   "milieu_naturel": "milieu naturel"}
    group_names.update({key: label.lower() for key,label in STRUCTURAL.items()})
    groups = selected["groups"]
    organization = ("Organisation : " + " → ".join(group_names[group] for group in groups)
                    if groups else "Organisation : sans regroupement")
    return "Périmètre : " + scope, organization


def resolve_report_editor(connection):
    """Nom du technicien actif pour les rapports de cette base."""
    from .spatialite import technician_name
    return technician_name(connection, connection.actor, active=True)


def _relations_sql(include_indirect=False):
    """Direct patrimony; optional report-only AH recognition without fan-out."""
    parts = []
    for key, (_, link_table, link_id, object_table) in PATRIMONY.items():
        if key == "ah_sections":
            parts.append(
                "SELECT l.id AS prestation_id,'ah_sections' AS famille,o.id AS objet_id,"
                f"{section_label_sql()} AS nom,o.geom_reference AS geom,true AS direct,"
                "'ah' AS parent_kind,a.id AS parent_id,a.designation AS parent_nom,"
                "json_array(o.id) AS section_ids FROM prestations l "
                "JOIN ah_sections o ON o.id=l.ah_section_id "
                "JOIN ah a ON a.id=o.ah_id LEFT JOIN cours_eau r ON r.id=a.cours_eau_id")
            # A second, non-direct metadata row represents the recorded section's
            # course. It does not create a second direct attachment or quantity.
            parts.append(
                "SELECT l.id,'ah_sections',o.id,"
                f"{section_label_sql()},NULL,false,"
                f"'cours_eau',r.id,{label_sql('r')},json_array(o.id) "
                "FROM prestations l JOIN ah_sections o ON o.id=l.ah_section_id "
                "JOIN ah a ON a.id=o.ah_id LEFT JOIN cours_eau r ON r.id=a.cours_eau_id")
            continue
        if key == "digues":
            parts.append(
                "SELECT l.id AS prestation_id, 'digues' AS famille, d.id AS objet_id, "
                "d.designation, d.geom AS geom, true AS direct, "
                "'digues' AS parent_kind, d.id AS parent_id, "
                "d.designation AS parent_nom, '[]' AS section_ids FROM prestations l "
                "JOIN digues d ON d.id=l.digue_id "
            )
            continue
        if key in ("ah_stockage", "ah_ouvrage"):
            parent = "JOIN ah parent ON parent.id=o.ah_id"
            parent_cols = "'ah' AS parent_kind, parent.id AS parent_id, parent.designation AS parent_nom"
        elif key in LINKED_OBJECTS:
            kind, parent_id, parent_name, parent = parent_columns(key)
            parent_cols = f"{kind} AS parent_kind, {parent_id} AS parent_id, {parent_name} AS parent_nom"
            for support in SUPPORTS[key]:
                if support in ("ah_ouvrage", "ah_stockage", "ah_sections"):
                    parts.append(
                        f"SELECT l.id,'{key}',o.id,o.designation,NULL,false,'ah',a.id,a.designation,'[]' "
                        f"FROM prestations l JOIN {key} o ON o.id=l.{link_id} "
                        f"JOIN {support} support ON support.id=o.{TARGETS[support].fk} "
                        "JOIN ah a ON a.id=support.ah_id")

        # BEGIN GEMAPI
        elif key == "milieux_naturels":
            parent = ""
            parent_cols = "'milieu_naturel' AS parent_kind, o.id AS parent_id, o.designation AS parent_nom"
        # END GEMAPI
        elif key == "cours_eau":
            parent = ""
            parent_cols = "'cours_eau' AS parent_kind, o.id AS parent_id, o.designation AS parent_nom"
        else:
            parent = ""
            parent_cols = "NULL AS parent_kind, NULL AS parent_id, NULL AS parent_nom"
        name = label_sql("o") if key == "cours_eau" else f"o.{TARGETS[key].name}"
        if key == "cours_eau":
            parent_cols = f"'cours_eau' AS parent_kind, o.id AS parent_id, {name} AS parent_nom"
        parts.append(
            f"SELECT l.id AS prestation_id, {literal(key)} AS famille, o.id AS objet_id, "
            f"{name} AS nom, o.{TARGETS[key].geometry} AS geom, true AS direct, {parent_cols}, '[]' AS section_ids FROM {link_table} l "
            f"JOIN {object_table} o ON o.id = l.{link_id} {parent}"
        )
    # Les regroupements hydrographiques suivent uniquement les FK descriptives.
    parts.append(
        "SELECT l.id,'digues',d.id,d.designation,NULL,false,'cours_eau',r.id,r.designation,'[]' "
        "FROM prestations l JOIN digues d ON d.id=l.digue_id "
        "JOIN cours_eau r ON r.id=d.cours_eau_id")
    for key in ("ah_stockage", "ah_ouvrage", *LINKED_OBJECTS):
        if key in LINKED_OBJECTS:
            for support in SUPPORTS[key]:
                # BEGIN GEMAPI
                if support == "milieux_naturels":
                    continue
                # END GEMAPI
                parent = ("JOIN digues a ON a.id=o.digue_id" if support == "digues" else
                          f"JOIN {support} s ON s.id=o.{TARGETS[support].fk} JOIN ah a ON a.id=s.ah_id")
                parts.append(
                    f"SELECT l.id,'{key}',o.id,o.designation,NULL,false,'cours_eau',r.id,r.designation,'[]' "
                    f"FROM prestations l JOIN {key} o ON o.id=l.{TARGETS[key].fk} {parent} "
                    "JOIN cours_eau r ON r.id=a.cours_eau_id")
        else:
            parts.append(
                f"SELECT l.id,'{key}',o.id,o.designation,NULL,false,'cours_eau',r.id,r.designation,'[]' "
                f"FROM prestations l JOIN {key} o ON o.id=l.{TARGETS[key].fk} "
                "JOIN ah a ON a.id=o.ah_id JOIN cours_eau r ON r.id=a.cours_eau_id")
    return " UNION ALL ".join(parts)


def _object_names_sql():
    return (
        "(SELECT group_concat(r.famille || ' : ' || "
        "CASE WHEN r.famille<>'ah_sections' AND r.parent_kind IN ('ah','milieu_naturel','digues','ah_stockage','ah_ouvrage','ah_sections') AND r.parent_id<>r.objet_id "
        "AND nullif(trim(r.nom),'') IS NOT NULL "
        "THEN COALESCE(r.parent_nom,'Sans désignation') || ' — ' || v.designation "
        "ELSE v.designation END, "
        "'; ' ORDER BY r.famille,v.designation,r.objet_id) FROM ("
        "SELECT DISTINCT famille,objet_id,nom,parent_kind,parent_id,parent_nom FROM relations "
        "WHERE prestation_id=p.id AND direct ORDER BY famille,objet_id,nom) r "
        "JOIN titres v USING (famille,objet_id))"
    )


def filter_option_queries(include_statuses=False, include_providers=False):
    queries = {
        "years": "WITH RECURSIVE annees(annee,fin) AS ("
                 "SELECT CAST(strftime('%Y',p.date_debut) AS INTEGER), "
                 "CAST(strftime('%Y',CASE WHEN s.code='TERMINE' THEN p.date_fin ELSE p.date_debut END) AS INTEGER) "
                 "FROM prestations_carte p JOIN statuts_prestations s ON s.id=p.statut_id "
                 "UNION SELECT annee+1,fin FROM annees WHERE annee<fin) "
                 "SELECT DISTINCT annee FROM annees ORDER BY annee DESC",
        "technicians": "SELECT id,concat_ws(' ',prenom,nom) FROM techniciens ORDER BY nom,prenom",
        "communes": "SELECT id,nom FROM communes ORDER BY nom",
        "types": "SELECT t.id,t.libelle,c.id,c.libelle FROM types_prestations t "
                 "JOIN prestations_categorie c ON c.id=t.categorie_id ORDER BY c.ordre,c.id,t.libelle,t.id",
        "ah": "SELECT id,designation FROM ah ORDER BY designation,id",
        # BEGIN GEMAPI
        "milieu_naturel": "SELECT id,designation FROM milieux_naturels ORDER BY designation,id",
        # END GEMAPI
    }
    if include_providers:
        queries["providers"] = "SELECT id,nom FROM prestataires ORDER BY nom,id"
    if include_statuses:
        queries["statuses"] = (
            "SELECT id,libelle FROM statuts_prestations "
            "ORDER BY CASE code WHEN 'PLANIFIE' THEN 1 WHEN 'EN_COURS' THEN 2 "
            "WHEN 'TERMINE' THEN 3 WHEN 'ANNULE' THEN 4 END"
        )
    for key, (_, _, _, table) in PATRIMONY.items():
        if key in ("ah_stockage", "ah_ouvrage"):
            queries[key] = (f"SELECT o.id,a.designation || ' — ' || COALESCE(o.designation,'Sans désignation') "
                            f"FROM {table} o JOIN ah a ON a.id=o.ah_id ORDER BY 2,1")
        elif key == "ah_sections":
            queries[key] = (f"SELECT o.id,{section_label_sql()} FROM ah_sections o "
                            "JOIN ah a ON a.id=o.ah_id ORDER BY 2,1")
        elif key == "cours_eau":
            queries[key] = labels_query_sql()
        elif key in LINKED_OBJECTS:
            _, _, parent_name, joins = parent_columns(key)
            queries[key] = (f"SELECT o.id,CASE WHEN nullif(trim(o.designation),'') IS NULL "
                            f"THEN v.designation ELSE coalesce(({parent_name}) || ' — ','') || "
                            f"v.designation END FROM {table} o {joins} JOIN v_objets_patrimoine v "
                            f"ON v.famille='{key}' AND v.objet_id=o.id ORDER BY 2,1")
        else:
            queries[key] = (f"SELECT id,COALESCE({TARGETS[key].name},'Sans désignation') "
                            f"FROM {table} ORDER BY 2,1")
    queries['systemes']="SELECT id,designation FROM systemes ORDER BY designation,id"
    queries['troncons_virtuels'] = f"SELECT t.id,coalesce(nullif(trim(t.designation),''),d.designation || ' — ' || {sql_length('t.debut_m')} || ' à ' || {sql_length('t.fin_m')} || ' m') FROM v_bornes_troncons t JOIN digues d ON d.id=t.digue_id ORDER BY d.designation,t.debut_m,t.id"
    return queries


def _selection_conditions(filters, management=False):
    conditions = []
    completed, incomplete = COMPLETED_PREDICATE, INCOMPLETE_PREDICATE
    if filters["completion"] == "completed":
        conditions.append(completed)
    elif filters["completion"] == "incomplete":
        conditions.append(incomplete)
    if filters["years"]:
        years = ", ".join(map(str, filters["years"]))
        overlap = " OR ".join(
            f"(p.date_debut<='{year}-12-31' AND "
            f"p.date_fin>='{year}-01-01')" for year in filters["years"])
        conditions.append(f"(({completed} AND ({overlap})) OR "
                          f"({incomplete} AND CAST(strftime('%Y',p.date_debut) AS INTEGER) IN ({years})))")
    for key, column in (("technicians", "p.technicien_id"), ("statuses", "p.statut_id"),
                        ("providers", "p.prestataire_id"), ("types", "p.type_prestation_id")):
        if filters[key]:
            ids = ", ".join(literal(value) for value in filters[key])
            conditions.append(f"{column} IN ({ids})")
    if filters["communes"]:
        ids = ", ".join(literal(value) for value in filters["communes"])
        conditions.append(
            "EXISTS (SELECT 1 FROM communes selected_c WHERE selected_c.id IN ("
            + ids + ") AND ST_Intersects(selected_c.geom," + _effective_geometry_sql() + ")=1)")
    for key, parent_kind in (("ah", "ah"), ("milieu_naturel", "milieu_naturel")):
        if filters[key]:
            ids = ", ".join(literal(value) for value in filters[key])
            conditions.append(
                "EXISTS (SELECT 1 FROM relations chosen_r WHERE chosen_r.prestation_id=p.id "
                f"AND chosen_r.parent_kind={literal(parent_kind)} "
                f"AND chosen_r.parent_id IN ({ids}))")
    # Management presents AH storage and works as one family, with individual
    # children selected. Their choices are alternatives, like multiple objects
    # within any other family; report filters keep their existing semantics.
    ah_children = ("ah_stockage", "ah_ouvrage", "ah_sections")
    selected_ah_children = management and sum(bool(filters[key]) for key in ah_children)>1
    if selected_ah_children:
        alternatives = []
        for key in ah_children:
            if not filters[key]:
                continue
            ids = ", ".join(literal(value) for value in filters[key])
            alternatives.append(f"(chosen_r.direct AND ((chosen_r.famille={literal(key)} AND chosen_r.objet_id IN ({ids})) "
                                f"OR (chosen_r.parent_kind={literal(key)} AND chosen_r.parent_id IN ({ids}))))")
        conditions.append("EXISTS (SELECT 1 FROM relations chosen_r WHERE "
                          "chosen_r.prestation_id=p.id AND (" + " OR ".join(alternatives) + "))")
    for key in PATRIMONY:
        if selected_ah_children and key in ah_children:
            continue
        if filters[key]:
            ids = ", ".join(literal(value) for value in filters[key])
            if key == "cours_eau":
                predicate = (f"(chosen_r.direct AND chosen_r.famille='cours_eau' AND chosen_r.objet_id IN ({ids})) "
                             f"OR (chosen_r.parent_kind='cours_eau' AND chosen_r.parent_id IN ({ids}))")
            else:
                predicate = (f"chosen_r.direct AND ((chosen_r.famille={literal(key)} AND chosen_r.objet_id IN ({ids})) "
                             f"OR (chosen_r.parent_kind={literal(key)} AND chosen_r.parent_id IN ({ids})))")
            conditions.append(
                "EXISTS (SELECT 1 FROM relations chosen_r WHERE chosen_r.prestation_id=p.id "
                f"AND ({predicate}))")
    return conditions


def build_management_query(filters, search_text=""):
    filters = normalized_filters(filters)
    conditions = _selection_conditions(filters, management=True)
    search_text = str(search_text).strip()
    if len(search_text) > 200:
        raise ValueError("Recherche trop longue (200 caractères maximum).")
    if search_text:
        haystack = ("concat_ws(' ',v.designation,tp.libelle,pr.nom,s.libelle,"
                    "t.prenom,t.nom,strftime('%d/%m/%Y',p.date_debut))")
        conditions.append(f"instr(casefold({haystack}),casefold({literal(search_text)}))>0")
    relations = ("WITH relations AS (" + _relations_sql() + ") "
                 if any(filters[key] for key in (*PATRIMONY, "ah", "milieu_naturel")) else "")
    return (
        relations + "SELECT p.id AS id, "
        "v.designation AS titre,p.date_modification AS version "
        "FROM prestations_carte p JOIN v_objets_patrimoine v ON v.famille='prestations' AND v.objet_id=p.id "
        "JOIN statuts_prestations s ON s.id=p.statut_id "
        "JOIN types_prestations tp ON tp.id=p.type_prestation_id "
        "JOIN prestataires pr ON pr.id=p.prestataire_id "
        "LEFT JOIN techniciens t ON t.id=p.technicien_id "
        + "WHERE " + (" AND ".join(conditions) if conditions else "true") +
        " ORDER BY p.date_debut DESC,p.id")


def _effective_geometry_sql():
    return "p.geom"


def _report_photos_sql(photo_count):
    # Le plafond porte sur les références, y compris les fichiers indisponibles.
    # None signifie toutes les références admissibles, 0 aucun chargement.
    if photo_count is None:
        limit = ""
    elif type(photo_count) is int and photo_count >= 0:
        limit = f" LIMIT {photo_count}"
    else:
        raise ValueError("Nombre de photographies invalide.")
    if photo_count == 0:
        return "'[]'"
    return ("(SELECT coalesce(json_group_array(json_object("
            "'id',id,'storage_key',storage_key,'designation',designation,"
            "'commentaire',commentaire,'date_photo',date_photo)), '[]') FROM "
            "(SELECT f.id,f.storage_key,f.designation,f.commentaire,f.date_photo "
            "FROM photos f JOIN prestations owner ON owner.id=f.prestation_id "
            "WHERE f.prestation_id=p.id ORDER BY coalesce(f.date_photo,owner.date_fin) DESC,f.id"
            + limit + "))")


def build_report_query(filters, include_geometry=False, count_only=False, *, include_associations=False, photo_count=2):
    filters = normalized_filters(filters)
    if any(filters[family] for family in LINKED_OBJECTS):
        raise ValueError('Choisissez une unité structurante pour le rapport.')
    business = dict(filters)
    for family in (*PATRIMONY,'ah','milieu_naturel'): business[family]=()
    where = " AND ".join(_selection_conditions(business)+selection_sql(filters)) or "true"
    relations = "WITH relations AS (" + _relations_sql(include_indirect=True) + ") "
    if count_only:
        return (relations + "SELECT count(DISTINCT p.id) FROM prestations_carte p "
                "JOIN statuts_prestations s ON s.id=p.statut_id WHERE " + where)
    # Les mêmes libellés, y compris les homonymes, alimentent les liens,
    # les ascendants et la fiche elle-même dans un seul instantané.
    relations += ", titres AS MATERIALIZED (SELECT * FROM v_objets_patrimoine) "
    own_wkt = "AsWKT(p.geom,17)" if include_geometry else "NULL"
    reference_wkt = (
        "(SELECT COALESCE(json_group_array(json_object('famille',r.famille,"
        "'objet_id',r.objet_id,'nom',r.nom,'direct',json(CASE WHEN r.direct THEN 'true' ELSE 'false' END),"
        "'wkt',AsWKT(r.geom,17)) ORDER BY r.famille,r.objet_id),'[]') "
        "FROM (SELECT DISTINCT famille,objet_id,nom,geom,direct "
        "FROM relations WHERE prestation_id=p.id AND direct ORDER BY famille,objet_id) r)"
        if include_geometry else "'[]'")
    component_date = "CASE a.famille " + " ".join(
        f"WHEN '{family}' THEN (SELECT date_debut FROM {family} WHERE id=a.objet_id)"
        for family in LINKED_OBJECTS) + " END"
    associations = (f""", (SELECT json_group_array(json_object(
            'objet_id',d.id,'designation', v.designation,
            'date',d.date_debut,'parent',(SELECT t.designation FROM v_liens_patrimoine l
                JOIN titres t ON t.famille=l.parent_famille AND t.objet_id=l.parent_id
                WHERE l.famille='desordres' AND l.objet_id=d.id LIMIT 1),
            'contribue_emprise',a.contribue_emprise,
            'statut', CASE WHEN d.date_fin IS NULL THEN 'Actif' ELSE 'Archivé' END)
            ORDER BY d.date_debut DESC,d.id)
        FROM prestations_objets a JOIN desordres d ON d.id=a.desordre_id
        JOIN titres v ON v.famille='desordres' AND v.objet_id=d.id
        WHERE a.prestation_id=p.id), (SELECT json_group_array(json_object(
            'famille',a.famille,'objet_id',a.objet_id,'designation',o.designation,
            'contribue_emprise',a.contribue_emprise,'date',{component_date},
            'parent',(SELECT t.designation FROM v_liens_patrimoine l
                JOIN titres t ON t.famille=l.parent_famille AND t.objet_id=l.parent_id
                WHERE l.famille=a.famille AND l.objet_id=a.objet_id LIMIT 1))
            ORDER BY a.famille,o.designation,a.objet_id)
        FROM v_prestations_objets a JOIN titres o USING(famille,objet_id)
        WHERE a.famille<>'desordres' AND a.prestation_id=p.id)""" if include_associations else "")
    return (
        relations + "SELECT p.id,titre.designation,p.date_debut,p.date_fin,"
        "COALESCE(tp.libelle,'Non renseigné'),"
        "COALESCE(NULLIF(concat_ws(' ',t.prenom,t.nom),''),'Non renseigné'),"
        "COALESCE(pr.nom,'Non renseigné'),s.libelle,COALESCE(p.description,''),"
        "p.quantite,COALESCE(p.unite,''),"
        "p.longueur_m,"
        "p.surface_m2,"
        "(p.geom IS NOT NULL),"
        + _object_names_sql() + ","
        "(SELECT group_concat(c.nom,'; ' ORDER BY c.nom) FROM communes c "
        "WHERE ST_Intersects(c.geom," + _effective_geometry_sql() + ")=1),"
        + parents_sql() + ","
        + _report_photos_sql(photo_count) + ","
        f"{own_wkt},{reference_wkt},(SELECT libelle FROM cotes WHERE id=p.cote_id),(SELECT libelle FROM positions WHERE id=p.position_id),(SELECT libelle FROM rives WHERE id=p.rive_id),"
        "p.nombre_points, "
        f"{STORAGE_SRID_SQL},p.origine_mesures,p.capture_le,ST_NumGeometries(p.geom),"
        + (sectors_json_sql(filters["troncons_virtuels"]) if "troncons_virtuels" in filters["groups"] else "'[]'")
        # Une seule ligne par prestation, y compris pour les contributions mixtes.
        + """, (SELECT count(desordre_id) FROM prestations_objets WHERE prestation_id=p.id),
            (SELECT count(*) FROM prestations_objets WHERE prestation_id=p.id AND desordre_id IS NULL),
            (SELECT count(*) FROM prestations_objets WHERE prestation_id=p.id AND contribue_emprise=1),p.mode""" + associations + " "
        "FROM prestations_carte p JOIN statuts_prestations s ON s.id=p.statut_id "
        "JOIN titres titre ON titre.famille='prestations' AND titre.objet_id=p.id "
        "LEFT JOIN types_prestations tp ON tp.id=p.type_prestation_id "
        "LEFT JOIN techniciens t ON t.id=p.technicien_id "
        "LEFT JOIN prestataires pr ON pr.id=p.prestataire_id "
        "WHERE " + where + " ORDER BY p.date_debut,p.designation,p.id")


def prepare_rows(raw_rows):
    records = {}
    for row in raw_rows:
        fields = ((*ROW_FIELDS, "desordres_associes", "composants_associes") if len(row) == len(ROW_FIELDS) + 2
                  else (*ROW_FIELDS, "desordres_associes") if len(row) == len(ROW_FIELDS) + 1 else ROW_FIELDS)
        if len(row) != len(fields):
            raise ValueError("Réponse SpatiaLite inattendue pour le rapport.")
        values = (None if value is None or
                  (hasattr(value, "isNull") and value.isNull()) else
                  value.value() if hasattr(value, "value") else value for value in row)
        record = dict(zip(fields, values))
        if "desordres_associes" in record:
            record["desordres_associes"] = json.loads(record["desordres_associes"] or "[]")
        if "composants_associes" in record:
            record["composants_associes"] = json.loads(record["composants_associes"] or "[]")
        record["photos"] = json.loads(record["photos"] or "[]")
        # Les bancs de rapports et contrôles d'absence utilisent aussi les
        # deux premiers emplacements; ils sont dérivés de l'album sélectionné.
        for index in (1, 2):
            photo = record["photos"][index-1] if index <= len(record["photos"]) else {}
            key = f"photo_{index}"
            record[key] = (photo.get("storage_key") or "") if photo else None
            record[key + "_commentaire"] = photo.get("commentaire")
            record[key + "_date"] = photo.get("date_photo")
            if photo and not photo.get("storage_key"):
                record[key + "_missing"] = True
        key = str(UUID(str(record["id"])))
        if key in records:
            continue
        for field in ("own_length", "own_area"):
            record[field] = float(record[field]) if record[field] is not None else None
        if record["own_points"] is not None:
            record["own_points"] = int(record["own_points"])
        record["has_geometry"] = record["has_geometry"] in (True, "t", "true", 1)
        for field in ("parents", "reference_geometries", "sectors"):
            record[field] = json.loads(record[field] or "[]")
        records[key] = record
    return list(records.values())


def distinct_records(records):
    """One principal row per UUID before tables, totals and maps.

    SQL already aggregates section proofs per parent; duplicate transport rows
    must not turn multiple memberships into multiple prestations.
    """
    result = {}
    for record in records:
        # Anonymous measurement dictionaries are also used by callers.
        key = str(record["id"]) if record.get("id") is not None else id(record)
        result.setdefault(key, record)
    return list(result.values())


def group_label(criterion, value):
    """Display a business name while leaving the UUID grouping key untouched."""
    if criterion in PATRIMONY_GROUPS and value.endswith("]"):
        return business_label(value.rsplit(" [", 1)[0])
    return value


def direct_attachment_label(record):
    value = str(record.get("objects") or "")
    family, separator, name = value.partition(" : ")
    labels = {"cours_eau": "cours d’eau", "digues": "digue",
              "ah_stockage": "zone de stockage AH", "ah_ouvrage": "ouvrage AH", "ah_sections": "cours d’eau AH",
              "milieux_naturels": "milieu naturel", **{key: TARGETS[key].label.lower() for key in LINKED_OBJECTS}}
    return f"{name} ({labels[family]})" if separator and family in labels else value


def ah_recognition_lines(record, explain=False):
    return ["Aménagement de rattachement : " + str(parent.get("nom") or "Sans désignation") +
            " — filiation patrimoniale."
            for parent in record.get("parents") or []
            if parent["kind"] == "ah" and parent.get("direct") is False
            and parent.get("in_scope", True)]


def own_totals(records):
    records = distinct_records(records)
    return (sum(r.get("own_length") or 0 for r in records),
            sum(r.get("own_area") or 0 for r in records))


def format_measure(value):
    return f"{float(value):,.1f}".replace(",", " ").replace(".", ",")


def _count_label(count, label):
    return f"{count} {label}" + ("s" if count > 1 else "")


def _footprint(record):
    mode = record.get("mode")
    origin = record.get("origine_mesures")
    if mode == "PROPRE":
        return "Géométrie propre" + (f" · provenance {origin}" if origin else "")
    if mode == "PARENT":
        return "Héritage du patrimoine principal"
    if mode == "ASSOCIATIONS":
        return "Héritage des objets contributeurs"
    if origin == "Prestation":
        return "Localisation saisie"
    if origin == "Patrimoine de rattachement":
        return "Ensemble du patrimoine principal"
    sources = record.get("nb_sources_associees")
    if not sources:
        return origin
    category = "objet"
    if sources == 1:
        return f"Géométrie d’un {category} sélectionné"
    return f"Géométrie de {sources} objets sélectionnés"


def measure_lines(record, include_quantity=True):
    lines = []
    if record.get("geometry_parts") is not None:
        lines.append(f"Parties géométriques : {record['geometry_parts']}")
    if record.get("own_length") is not None:
        lines.append("Longueur cartographiée : " + format_length(record["own_length"]) + " m")
    if record.get("own_area") is not None:
        lines.append("Surface cartographiée : " + format_measure(record["own_area"]) + " m²")
    if record.get("own_points") is not None:
        lines.append(f"Nombre de points cartographiés : {record['own_points']}")
    if record.get("has_geometry") and not lines:
        lines.append("Géométrie ponctuelle")
    if record.get("mode") or record.get("origine_mesures"):
        lines.append("Emprise : " + _footprint(record))
    links = [_count_label(record[key], label)
             for key, label in (("nb_desordres", "désordre"), ("nb_composants", "composant"))
             if key in record and record[key] is not None]
    if links:
        lines.append("Objets associés : " + ", ".join(links))
    if record.get("capture_le"):
        lines.append("Capture : " + display_timestamp(record["capture_le"]))
    if include_quantity and record.get("quantite") is not None:
        lines.append("Quantité déclarée : " + str(record["quantite"]) +
                     (" " + str(record["unite"]) if record.get("unite") else ""))
    return lines or ["Aucune mesure"]


def declared_quantity(record):
    value = record.get("quantite")
    if value is None:
        return ""
    return str(value).replace(".", ",") + (" " + str(record["unite"]) if record.get("unite") else "")


def editorial_measures(record, include_quantity=True):
    """Mesures métier utiles, sans métadonnées de création ou de stockage."""
    lines = []
    if include_quantity and record.get("quantite") is not None:
        lines.append("Quantité déclarée : " + declared_quantity(record))
    if record.get("own_points"):
        lines.append(f"Nombre de points cartographiés : {record['own_points']}")
    for field, label, unit in (("own_length", "Longueur cartographiée", "m"),
                               ("own_area", "Surface cartographiée", "m²")):
        if record.get(field) is not None:
            formatter = format_length if field == "own_length" else format_measure
            lines.append(f"{label} : {formatter(record[field])} {unit}")
    return lines


def association_counts(record):
    return ", ".join(_count_label(record[key], label)
                     for key, label in (("nb_desordres", "désordre"), ("nb_composants", "composant"))
                     if record.get(key))

def report_warnings(records, filters, other_statuses=()):
    warnings = []
    if sum(r.get("own_length") is not None for r in records) > 1 or sum(
            r.get("own_area") is not None for r in records) > 1:
        warnings.append("Sommes des mesures cartographiées par prestation ; les recouvrements éventuels ne sont pas déduits.")
    if any(r.get("communes") and "; " in r["communes"] for r in records):
        warnings.append("Certaines prestations touchent plusieurs communes : aucune mesure n'est répartie entre elles.")
    if filters.get("years"):
        warnings.append("Le filtre annuel n'effectue aucune ventilation des travaux ou des mesures entre années.")
    groups = normalized_filters(filters)["groups"]
    if "year" in groups:
        warnings.append("Regroupement annuel : année de début seulement ; les dates de fin et mesures ne sont pas ventilées entre années.")
    if "commune" in groups and any(r.get("communes") and "; " in r["communes"] for r in records):
        warnings.append("Les groupes communaux se recouvrent : une prestation peut figurer dans plusieurs groupes. Le total général compte chaque prestation une seule fois ; les sous-totaux ne s’additionnent pas.")
    if "ah" in groups and any(len(group_values(r, "ah")) > 1 for r in records):
        warnings.append("Les groupes AH se recouvrent : une prestation peut concerner plusieurs AH. "
                        "Le total général compte chaque prestation une seule fois ; "
                        "les sous-totaux ne s’additionnent pas et les quantités déclarées ne sont pas réparties.")
    if "troncons_virtuels" in groups:
        warnings.append("Groupes de tronçons : une prestation peut contribuer à plusieurs groupes. Le total général est distinct ; les sous-totaux ne s’additionnent pas. Les mesures historiques et les quantités déclarées restent celles de la prestation entière, sans répartition. Les intersections indiquent seulement les contacts avec le tracé.")
    if other_statuses:
        warnings.append("Autres statuts présents en base (nomenclature à valider) : "
                        + ", ".join(other_statuses) + ".")
    return warnings


def group_name(record, group):
    if group == "type":
        return record["type"]
    if group == "technician":
        return record["technician"]
    if group == "commune":
        names = record.get("communes") or ""
        return "Plusieurs communes" if "; " in names else (names or "Commune non déterminée")
    return "Toutes les prestations"


def group_values(record, criterion):
    if criterion == "year":
        return (str(record.get("date_debut") or "")[:4] or "Année non déterminée",)
    if criterion == "commune":
        names = tuple(dict.fromkeys(n.strip() for n in
                      str(record.get("communes") or "").split(";") if n.strip()))
        return names or ("Commune non déterminée",)
    if criterion in PATRIMONY_GROUPS:
        names = []
        for parent in (record.get("sectors", []) if criterion == "troncons_virtuels" else record.get("parents", [])):
            if parent["kind"] != criterion or not parent.get("in_scope", True):
                continue
            label = parent["nom"] or "Sans désignation"
            if business_label(label) != label and parent.get("parent_nom"):
                label = business_label(label) + " · " + business_label(parent["parent_nom"])
            names.append(f"{label} [{parent['id']}]")
        names = tuple(dict.fromkeys(names))
        return names or (("Aucun tronçon rencontré" if criterion=='troncons_virtuels' else "Sans unité structurante de ce type"),)
    field = {"type":"type","technician":"technician","provider":"provider",
             "status":"statut"}[criterion]
    return (str(record.get(field) or "Non renseigné"),)


def grouped_entries(records, groups):
    records = distinct_records(records)
    groups = tuple(groups)
    if not groups:
        return [((), r) for r in records]
    entries = []
    def visit(items, depth, path):
        if depth == len(groups):
            entries.extend((path, r) for r in sorted(
                items, key=lambda r: (r.get("date_debut") or "",r.get("type") or "",str(r["id"]))))
            return
        buckets = {}
        for record in items:
            for value in group_values(record, groups[depth]):
                buckets.setdefault(value,{})[str(record["id"])] = record
        for value in sorted(buckets, key=lambda n:(n.casefold(),n)):
            distinct = list(buckets[value].values())
            length, area = own_totals(distinct)
            visit(distinct, depth+1,
                  path+((groups[depth],value,len(distinct),length,area),))
    visit(list({str(r["id"]):r for r in records}.values()),0,())
    return entries

