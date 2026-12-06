"""Parents et opérations transactionnelles des trois familles d’objets liés."""
from datetime import date
from sqlite3 import IntegrityError
from uuid import uuid4

from .record import TARGETS
from .spatialite import transaction
from .spatialite_operations import Conflit, insert
from .watercourse_labels import section_label_sql

PARENT_JOINS = """
LEFT JOIN sites_terrestres site ON site.id=o.site_terrestre_id
LEFT JOIN troncons troncon ON troncon.id=o.troncon_id
LEFT JOIN ah_ouvrage ouvrage ON ouvrage.id=o.ah_ouvrage_id
LEFT JOIN ah_stockage stockage ON stockage.id=o.ah_stockage_id
LEFT JOIN ah_sections section ON section.id=o.ah_section_id
LEFT JOIN cours_eau axe ON axe.id=section.cours_eau_id
LEFT JOIN ah amenagement ON amenagement.id=section.ah_id
"""
PARENT_KIND = """CASE WHEN site.id IS NOT NULL THEN 'site_terrestre'
WHEN troncon.id IS NOT NULL THEN 'troncons' WHEN ouvrage.id IS NOT NULL THEN 'ah_ouvrage'
WHEN stockage.id IS NOT NULL THEN 'ah_stockage' ELSE 'ah_sections' END"""
PARENT_ID = "coalesce(site.id,troncon.id,ouvrage.id,stockage.id,section.id)"
PARENT_NAME = f"""CASE WHEN site.id IS NOT NULL THEN site.nom
WHEN troncon.id IS NOT NULL THEN coalesce(troncon.designation,'Tronçon sans nom')
WHEN ouvrage.id IS NOT NULL THEN coalesce(ouvrage.nom,'Ouvrage AH sans nom')
WHEN stockage.id IS NOT NULL THEN stockage.nom
ELSE {section_label_sql('section', 'axe', 'amenagement')} END"""


def parent_query(table):
    """UUID enfant, type, UUID et nom du parent. Table issue du catalogue interne."""
    return f"SELECT o.id,{PARENT_KIND},{PARENT_ID},{PARENT_NAME} FROM {table} o {PARENT_JOINS}"


# Les colonnes et noms de tables interpolés dans les commandes viennent de ce catalogue.
CLASSIFICATION = {
    "mobilier": ("type_id", "types_mobilier"),
    "cheminements": ("type_cheminement_id", "types_cheminement"),
    "vegetation": ("famille_vegetation", "familles_vegetation"),
}
PARENTS = ("sites_terrestres", "troncons", "ah_ouvrage", "ah_stockage", "ah_sections")


def linked_record(db, table, uid):
    type_field, _ = CLASSIFICATION[table]
    columns = ["id", "designation", type_field, "commentaire", "date_debut", "date_fin", "valid",
               "version", "modifie_par", "date_modification", *(TARGETS[p].fk for p in PARENTS)]
    row = db.execute(f"SELECT {','.join(columns)},AsBinary(geometry) FROM {table} WHERE id=?",
                     (uid,)).fetchone()
    if row is None:
        raise ValueError("L’objet a été supprimé. Rouvrez sa couche.")
    return dict(zip([*columns, "wkb"], row))


def save_linked(db, table, uid, version, *, designation, type_id, commentaire, date_debut,
                date_fin, valid, parent, parent_id, geometry_wkb, srid):
    type_field, _ = CLASSIFICATION[table]
    if parent not in PARENTS or not parent_id:
        raise ValueError("Choisissez un parent pour cet objet.")
    if not designation.strip() or not type_id:
        raise ValueError("Renseignez la désignation et le type.")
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
    if creating and not geometry_wkb:
        raise ValueError("Dessinez une géométrie avant d’enregistrer.")
    values = {"designation": designation.strip(), type_field: type_id, "commentaire": commentaire,
              "date_debut": date_debut, "date_fin": date_fin, "valid": int(valid)}
    values.update({TARGETS[p].fk: parent_id if p == parent else None for p in PARENTS})
    with transaction(db):
        if geometry_wkb is not None:
            values["geometry"], = db.execute("SELECT GeomFromWKB(?,?)", (geometry_wkb, srid)).fetchone()
        if creating:
            uid = str(uuid4())
            insert(db, table, dict(id=uid, **values))
        else:
            assignments = ", ".join(f"{key}=?" for key in values)
            result = db.execute(f"UPDATE {table} SET {assignments} WHERE id=? AND version=?",
                                (*values.values(), uid, version))
            if result.rowcount != 1:
                raise Conflit("Cet objet a changé ou a été supprimé. Rouvrez sa fiche.")
    return uid


def delete_linked(db, table, uid, version):
    if table not in CLASSIFICATION:
        raise ValueError("Famille inconnue.")
    try:
        with transaction(db):
            result = db.execute(f"DELETE FROM {table} WHERE id=? AND version=?", (uid, version))
            if result.rowcount != 1:
                raise Conflit("Cet objet a changé ou a été supprimé. Rouvrez sa fiche.")
    except IntegrityError as error:
        if "FOREIGN KEY" in str(error):
            raise ValueError("Suppression refusée. Des enregistrements se réfèrent encore à cet objet.") from error
        raise
