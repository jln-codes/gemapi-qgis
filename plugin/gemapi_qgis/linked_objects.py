"""Composants du patrimoine 08B, leurs supports et leurs écritures par UUID."""
from datetime import date
from sqlite3 import IntegrityError
from uuid import uuid4

from .record import TARGETS
from .spatialite import transaction
from .spatialite_operations import Conflit, insert, physical_values
from .watercourse_labels import section_label_sql


CLASSIFICATION = {
    "parties_physiques": ("type_partie_id", "types_partie_physique"),
    "structures_constitutives": ("type_structure_id", "types_structure"),
    "ouvrages_hydrauliques": ("type_id", "types_ouvrage_hydraulique"),
    "ouvrages_particuliers": ("type_id", "types_ouvrage_particulier"),
    "equipements_mesure": ("type_id", "types_equipement_mesure"),
    "cheminements": ("type_cheminement_id", "types_cheminement"),
    "vegetation": ("famille_vegetation", "familles_vegetation"),
}
PARENTS = ("digues", "ah_ouvrage", "ah_stockage", "ah_sections", "sites_terrestres")
SUPPORTS = {
    "parties_physiques": ("digues", "ah_ouvrage", "ah_sections"),
    "structures_constitutives": PARENTS[:4],
    "ouvrages_hydrauliques": PARENTS[:4],
    "ouvrages_particuliers": PARENTS,
    "equipements_mesure": PARENTS[:4],
    "cheminements": PARENTS,
    "vegetation": PARENTS,
}
AUTONOMOUS = {"ouvrages_particuliers", "equipements_mesure"}
REQUIRED_GEOMETRY = set(CLASSIFICATION)
ALLOWED_KINDS = {
    "parties_physiques": ("line", "polygon"),
    "structures_constitutives": ("line", "polygon"),
    "equipements_mesure": ("point",),
    "cheminements": ("line",),
}
OPTIONAL_TYPE = {"ouvrages_particuliers", "ouvrages_hydrauliques"}
EXTRA_FIELDS = {
    "parties_physiques": ("type_rive_id", "typologie_troncon_id", "cote_id", "position_id", "source_id"),
    "structures_constitutives": ("fonction_id", "materiau_id", "cote_id", "position_id", "source_id"),
    "equipements_mesure": ("dimension_horizontale", "dimension_verticale", "cote_id", "position_id", "source_id"),
    "ouvrages_hydrauliques": ("longueur", "largeur_max", "hauteur", "annee_construction"),
}
REFERENCE_FIELDS = {
    "type_rive_id": ("Rive", "rives"),
    "typologie_troncon_id": ("Typologie", "typologies_troncon"),
    "cote_id": ("Côté", "cotes"),
    "position_id": ("Position", "positions"),
    "source_id": ("Source", "sources_information"),
    "fonction_id": ("Fonction", "fonctions_structure"),
    "materiau_id": ("Matériau", "materiaux_structure"),
}


def parent_columns(table):
    kinds, ids, names, joins = [], [], [], []
    for key in SUPPORTS[table]:
        parent_id = f"o.{TARGETS[key].fk}"
        alias = "p_" + key
        joins.append(f"LEFT JOIN {key} {alias} ON {alias}.id={parent_id}")
        if key == "ah_sections":
            joins.append(f"LEFT JOIN ah amenagement ON amenagement.id={alias}.ah_id")
            name = section_label_sql(alias, "axe", "amenagement")
        else:
            name = f"COALESCE({alias}.nom, {alias}.id)"
        kind = "site_terrestre" if key == "sites_terrestres" else key
        kinds.append(f"WHEN {parent_id} IS NOT NULL THEN '{kind}'")
        names.append(f"WHEN {parent_id} IS NOT NULL THEN {name}")
        ids.append(parent_id)
    return ("CASE " + " ".join(kinds) + " END", "coalesce(" + ",".join(ids) + ")",
            "CASE " + " ".join(names) + " END", " ".join(joins))


def parent_query(table):
    kind, parent_id, name, joins = parent_columns(table)
    return f"SELECT o.id,{kind},{parent_id},{name} FROM {table} o {joins}"


def revision_field(table):
    # Seul l’ouvrage hydraulique emploie l’horodatage monotone comme jeton de concurrence.
    return "date_modification" if table == "ouvrages_hydrauliques" else "version"


def parent_values(table, record):
    return next(((family, record[TARGETS[family].fk]) for family in SUPPORTS[table]
                 if record[TARGETS[family].fk] is not None), None)


def free_objects(db, table):
    if table not in AUTONOMOUS:
        return []
    where = ' AND '.join(f'{TARGETS[family].fk} IS NULL' for family in SUPPORTS[table])
    return db.execute(f"""SELECT id,coalesce(nullif(trim(designation),''),'Sans désignation')
                          FROM {table} WHERE {where} ORDER BY 2,1""").fetchall()


def change_parent(db, table, uid, version, current, proposed):
    """Appliquer uniquement les FK du parent, avec contrôle du mode et de la révision."""
    if table not in SUPPORTS or proposed[0] not in SUPPORTS[table] or not proposed[1]:
        raise ValueError("Ce patrimoine est incompatible avec cette famille d’objet.")
    if current is None and table not in AUTONOMOUS:
        raise ValueError("Cette famille exige un rattachement permanent.")
    revision = revision_field(table)
    keys = [TARGETS[family].fk for family in SUPPORTS[table]]

    def check_current():
        row = db.execute(f"SELECT {revision},{','.join(keys)} FROM {table} WHERE id=?", (uid,)).fetchone()
        if row is None or row[0] != version or parent_values(table, dict(zip(keys, row[1:]))) != current:
            raise Conflit("Le rattachement ou la révision a changé. Rouvrez la fiche.")

    if current == proposed:
        check_current()
        return False
    with transaction(db):
        check_current()
        family, identifier = proposed
        if db.execute(f"SELECT 1 FROM {family} WHERE id=?", (identifier,)).fetchone() is None:
            raise ValueError("Le patrimoine proposé n’existe plus.")
        values = [identifier if candidate == family else None for candidate in SUPPORTS[table]]
        assignments = ','.join(f'{key}=?' for key in keys)
        db.execute(f"UPDATE {table} SET {assignments} WHERE id=?", (*values, uid))
    return True


def linked_record(db, table, uid):
    type_field, _ = CLASSIFICATION[table]
    columns = ["id", "designation", type_field, "commentaire", "date_debut", "date_fin", "valid",
               "modifie_par", "date_modification", *EXTRA_FIELDS.get(table, ()),
               *(TARGETS[p].fk for p in SUPPORTS[table])]
    if revision_field(table) == "version":
        columns.append("version")
    fields = [*columns, "AsBinary(geometry)"]
    names = [*columns, "wkb"]
    row = db.execute(f"SELECT {','.join(fields)} FROM {table} WHERE id=?", (uid,)).fetchone()
    if row is None:
        raise ValueError("L’objet a été supprimé. Rouvrez sa couche.")
    record = dict(zip(names, row))
    record["revision"] = record[revision_field(table)]
    return record


def checked_geometry(db, wkb, srid, *, table=None):
    geom, valid, empty, kind = db.execute("""
        WITH input(g) AS (SELECT GeomFromWKB(?,?))
        SELECT g,ST_IsValid(g),ST_IsEmpty(g),GeometryType(g) FROM input
    """, (wkb, srid)).fetchone()
    if valid != 1 or empty != 0:
        raise ValueError("La géométrie doit être valide et non vide.")
    allowed = ALLOWED_KINDS.get(table, ("point", "line", "polygon"))
    dimension = {"POINT": "point", "MULTIPOINT": "point", "LINESTRING": "line",
                 "MULTILINESTRING": "line", "POLYGON": "polygon", "MULTIPOLYGON": "polygon"}
    if table == "digues" and kind != "LINESTRING":
        raise ValueError("La digue exige une ligne simple.")
    if dimension.get(kind) not in allowed:
        raise ValueError("Type de géométrie interdit pour cette famille.")
    return geom


def save_linked(db, table, uid, version, *, designation, type_id, commentaire, date_debut,
                date_fin, valid, parent, parent_id, geometry_wkb, srid, fields=None,
                clear_geometry=False):
    type_field, _ = CLASSIFICATION[table]
    if parent is None and table in AUTONOMOUS and parent_id is None:
        pass
    elif parent not in SUPPORTS[table] or not parent_id:
        raise ValueError("Choisissez un parent autorisé pour cet objet.")
    if not type_id and table not in OPTIONAL_TYPE:
        raise ValueError("Renseignez le type.")
    name = designation.strip() if designation else None
    if table in ("cheminements", "vegetation") and not name:
        raise ValueError("Renseignez la désignation.")
    for value in (date_debut, date_fin):
        if value:
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                raise ValueError("Date attendue au format AAAA-MM-JJ.") from None
            if parsed.isoformat() != value:
                raise ValueError("Date attendue au format AAAA-MM-JJ.")
    if date_debut and date_fin and date_fin < date_debut:
        raise ValueError("La fin précède le début.")
    creating = uid is None
    if table in REQUIRED_GEOMETRY and (clear_geometry or (creating and geometry_wkb is None)):
        raise ValueError("Dessinez une géométrie avant d’enregistrer.")
    fields = fields or {}
    if fields.keys() - set(EXTRA_FIELDS.get(table, ())):
        raise ValueError("Attribut inconnu pour cette famille.")
    values = {"designation": name, type_field: type_id, "commentaire": commentaire,
              "date_debut": date_debut, "date_fin": date_fin, "valid": valid, **fields}
    values.update({TARGETS[p].fk: parent_id if p == parent else None for p in SUPPORTS[table]})
    with transaction(db):
        if clear_geometry:
            values["geometry"] = None
        elif geometry_wkb is not None:
            values["geometry"] = checked_geometry(db, geometry_wkb, srid, table=table)
        if creating:
            uid = str(uuid4())
            insert(db, table, dict(id=uid, **values))
        else:
            values = physical_values(db, table, values)
            assignments = ", ".join(f"{key}=?" for key in values)
            result = db.execute(f"UPDATE {table} SET {assignments} WHERE id=? AND {revision_field(table)}=?",
                                (*values.values(), uid, version))
            if result.rowcount != 1:
                raise Conflit("Cet objet a changé ou a été supprimé. Rouvrez sa fiche.")
    return uid


def delete_linked(db, table, uid, version):
    if table not in CLASSIFICATION:
        raise ValueError("Famille inconnue.")
    try:
        with transaction(db):
            result = db.execute(f"DELETE FROM {table} WHERE id=? AND {revision_field(table)}=?", (uid, version))
            if result.rowcount != 1:
                raise Conflit("Cet objet a changé ou a été supprimé. Rouvrez sa fiche.")
    except IntegrityError as error:
        if "FOREIGN KEY" in str(error):
            raise ValueError("Suppression refusée. Des enregistrements se réfèrent encore à cet objet.") from error
        raise
