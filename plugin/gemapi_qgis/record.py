"""Validation et commandes transactionnelles des prestations."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID, uuid4

from .spatialite import transaction
from .photo_records import apply_photos
from .photo_paths import patrimonial_directory
from .surveillance_media import photo_batch
from .spatialite_operations import Conflit


@dataclass(frozen=True)
class Target:
    label: str
    fk: str
    name: str = "designation"
    geometry: str = "geom"


TARGETS = {
    "ah_sections": Target("Cours d’eau AH", "ah_section_id", geometry="geom_reference"),
    "ah_stockage": Target("Zones de stockage AH", "ah_stockage_id"),
    "ah_ouvrage": Target("Ouvrages AH", "ah_ouvrage_id"),
    "cours_eau": Target("Cours d'eau", "cours_eau_id"),
    "digues": Target("Digues", "digue_id"),
    # BEGIN GEMAPI
    "milieux_naturels": Target("Milieu naturel", "milieu_naturel_id"),
    # END GEMAPI
    "parties_physiques": Target("Partie physique", "partie_physique_id", "designation", "geometry"),
    "structures_constitutives": Target("Structure constitutive", "structure_id", "designation", "geometry"),
    "ouvrages_hydrauliques": Target("Ouvrages hydrauliques", "ouvrage_hydraulique_id", "designation", "geometry"),
    "ouvrages_particuliers": Target("Ouvrage particulier", "ouvrage_particulier_id", "designation", "geometry"),
    "reseaux_equipements": Target("Réseaux et équipements", "reseau_equipement_id", "designation", "geometry"),
    "equipements_mesure": Target("Équipement de mesure", "equipement_mesure_id", "designation", "geometry"),
    "cheminements": Target("Cheminement", "cheminement_id", "designation", "geometry"),
    "vegetation": Target("Végétation", "vegetation_id", "designation", "geometry"),
}
LINKED_OBJECTS = tuple(table for table, target in TARGETS.items() if target.geometry == "geometry")
LINKS = {table: ("prestations", target.fk) for table, target in TARGETS.items()}
CATEGORIES = tuple((target.label, table) for table, target in TARGETS.items())
LOCATION_DEFAULTS = {"cote_id": "RefCote:99", "position_id": "RefPosition:99", "rive_id": "RefRive:99"}
FIELDS = (
    "designation", "type_prestation_id", "prestataire_id", "statut_id",
    "technicien_id",
    "date_debut", "date_fin", "quantite", "unite", "description", "cote_id", "position_id", "rive_id",
)


def validate(values, associations, geometry_wkt=None, *, existing_quantity=None):
    values = {key: (values.get(key) or "").strip() for key in FIELDS}
    if any("\x00" in value for value in values.values()):
        raise ValueError("Un champ contient un caractère non valide.")
    for field, default in LOCATION_DEFAULTS.items():
        values[field] = values[field] or default
    if not values["type_prestation_id"]:
        raise ValueError("Le type de prestation est obligatoire.")
    if not values["prestataire_id"]:
        raise ValueError("Le prestataire est obligatoire.")
    if not values["statut_id"]:
        raise ValueError("Le statut est obligatoire.")
    if not values["technicien_id"]:
        raise ValueError("Le technicien responsable est obligatoire.")
    if not values["date_debut"] or not values["date_fin"]:
        raise ValueError("Les dates de début et de fin sont obligatoires.")
    for key in ("prestataire_id", "type_prestation_id", "statut_id", "technicien_id"):
        if values[key]:
            values[key] = str(UUID(values[key]))
    for key in ("date_debut", "date_fin"):
        if values[key]:
            values[key] = date.fromisoformat(values[key]).isoformat()
    if values["date_debut"] and values["date_fin"] and values["date_fin"] < values["date_debut"]:
        raise ValueError("La date de fin doit suivre la date de début.")
    if values["quantite"] and values["quantite"] != existing_quantity:
        try:
            quantity = Decimal(values["quantite"].replace(",", "."))
        except InvalidOperation as error:
            raise ValueError("La quantité doit être un nombre.") from error
        if not quantity.is_finite():
            raise ValueError("La quantité doit être un nombre fini.")
        values["quantite"] = str(quantity)
    normalized = set()
    for table, object_id in associations:
        if table not in LINKS:
            raise ValueError("Catégorie patrimoniale inconnue.")
        normalized.add((table, str(UUID(str(object_id)))))
    families = {table for table, _ in normalized}
    if not families:
        raise ValueError("Sélectionnez au moins un rattachement patrimonial.")
    if len(families) > 1:
        raise ValueError("Une seule catégorie patrimoniale est autorisée par prestation.")
    if len(normalized) > 1:
        raise ValueError("Une prestation doit avoir un seul rattachement patrimonial.")
    if values["rive_id"] != LOCATION_DEFAULTS["rive_id"] and families != {"cours_eau"}:
        raise ValueError("La rive se renseigne uniquement sur un cours d’eau.")
    return values, sorted(normalized)


def literal(value):
    """Quote a text literal for read queries that build a list of filters."""
    if value is None:
        return "NULL"
    if "\x00" in value:
        raise ValueError("Un champ contient un caractère non valide.")
    return "'" + value.replace("'", "''") + "'"


def _geometry(connection, wkt, srid):
    if not wkt:
        return None
    geometry, = connection.execute("SELECT GeomFromText(?,?)", (wkt, srid)).fetchone()
    if geometry is None:
        raise ValueError("Le texte de la géométrie est invalide.")
    return geometry


def _geometry_storage(connection, geometry_wkt, srid, mode):
    if mode != "PROPRE":
        return None, None, None, mode
    shape = _geometry(connection, geometry_wkt, srid)
    if shape is None:
        raise ValueError("Dessinez ou reprenez explicitement une géométrie propre.")
    instant, = connection.execute("SELECT instant FROM _ecriture WHERE id=1").fetchone()
    return shape, "Prestation", instant, mode


def insert_prestation(connection, values, associations, geometry_wkt, *, srid, check_attachment=None,
                      photos=(), media_root=None, disorder_ids=(), draft=None, preview=False, valid=True):
    if disorder_ids:
        raise ValueError("La création de liens est réservée aux sélections avec contrôle des révisions.")
    values, associations = validate(values, associations, geometry_wkt)
    family, parent = associations[0]
    foreign_key = LINKS[family][1]
    identifier = str(uuid4())
    fields = (*FIELDS, "id", foreign_key)
    parameters = [values[key] or None for key in FIELDS] + [identifier, parent]
    directory = patrimonial_directory(connection, associations[0], 'prestations') if photos else None
    with photo_batch(connection, media_root, photos, directory=directory) as imported, transaction(connection):
        if photos and patrimonial_directory(connection, associations[0], 'prestations') != directory:
            raise Conflit("La filiation a changé avant l’enregistrement des photos.")
        if draft is not None:
            draft.check(connection, None, (family, parent))
        if check_attachment is not None:
            check_attachment(associations, geometry_wkt)
        mode = ("ASSOCIATIONS" if draft and draft.contributors and draft.replacement != "drawing"
                else "PROPRE" if geometry_wkt else "PARENT")
        storage = _geometry_storage(connection, geometry_wkt, srid, mode)
        connection.execute(
            f"INSERT INTO prestations ({', '.join(fields)},geom,origine_mesures,capture_le,mode,valid) "
            f"VALUES ({', '.join('?' for _ in fields)},?,?,?,?,?)",
            (*parameters, *storage, valid))
        if draft and draft.selected:
            draft.apply_links(connection, identifier)
        if preview:
            raise CapturePreview(connection, identifier)
        if imported:
            apply_photos(connection, "prestations", identifier, imported)
    return identifier


class CapturePreview(Exception):
    """Sortie volontaire par rollback. Aucun média n'est préparé par le formulaire en aperçu."""

    def __init__(self, db, uid):
        self.row = db.execute("""SELECT AsBinary(geom),type_geometrie,nombre_points,longueur_m,surface_m2
                                 FROM prestations_carte WHERE id=?""", (uid,)).fetchone()
        super().__init__("Aperçu sans enregistrement")


class PrestationAbsente(ValueError):
    """La prestation a disparu depuis sa lecture."""


def _check_revision(connection, identifier, revision, previous_links=None):
    columns = [foreign_key for _, foreign_key in LINKS.values()]
    row = connection.execute(
        f"SELECT date_modification,mode,{','.join(columns)} FROM prestations WHERE id=?", (identifier,)
    ).fetchone()
    if row is None:
        raise PrestationAbsente("Cette prestation n’existe plus.")
    if row[0] != revision:
        raise Conflit("La prestation a changé.")
    if previous_links is not None:
        actual = {(family, value) for family, value in zip(LINKS, row[2:]) if value is not None}
        if actual != set(previous_links):
            raise Conflit("Le rattachement de la prestation a changé.")
    return row[1]


def update_prestation(connection, prestation_id, revision, previous_values, values,
                      previous_associations, associations, previous_geometry_wkt,
                      geometry_wkt, *, srid, check_attachment=None, recapture=False, photo_edits=None,
                      media_root=None, disorder_edits=None, draft=None, preview=False):
    identifier = str(UUID(str(prestation_id)))
    previous_quantity = previous_values.get("quantite")
    existing = previous_quantity if previous_quantity in ("NaN", "Infinity", "-Infinity") else None
    old_values, old_links = validate(previous_values, previous_associations, previous_geometry_wkt,
                                     existing_quantity=existing)
    new_values, new_links = validate(values, associations, geometry_wkt, existing_quantity=existing)
    changes = {key: new_values[key] or None for key in FIELDS if old_values[key] != new_values[key]}
    if "valid" in values and previous_values.get("valid") != values["valid"]:
        changes["valid"] = values["valid"]
    if old_links != new_links:
        old_family, _ = old_links[0]
        new_family, parent = new_links[0]
        changes[LINKS[old_family][1]] = None
        changes[LINKS[new_family][1]] = parent
    assignments = [f"{key}=?" for key in changes]
    parameters = list(changes.values())
    drawing_changed = previous_geometry_wkt != geometry_wkt
    if disorder_edits is not None:
        raise ValueError("La modification de liens est réservée aux sélections avec contrôle des révisions.")
    delta = draft is not None and draft.changed
    if not (assignments or drawing_changed or recapture or photo_edits is not None or delta or preview or draft is not None):
        return False
    photos = [item for item in photo_edits[1] if "source" in item] if photo_edits else ()
    directory = patrimonial_directory(connection, new_links[0], 'prestations') if photos else None
    with photo_batch(connection, media_root, photos, directory=directory) as imported, transaction(connection):
        if photos and patrimonial_directory(connection, new_links[0], 'prestations') != directory:
            raise Conflit("La filiation a changé avant l’enregistrement des photos.")
        previous_mode = _check_revision(connection, identifier, revision, old_links)
        if draft is not None:
            draft.check(connection, identifier, new_links[0], old_links[0])
        mode = previous_mode
        if draft is not None:
            if draft.replacement == "drawing":
                mode = "PROPRE"
            elif draft.replacement == "parent":
                mode = "PARENT"
            elif draft.replacement == "associations":
                mode = "ASSOCIATIONS"
        elif drawing_changed or recapture:
            mode = "PROPRE" if geometry_wkt and not recapture else "PARENT"
        if delta:
            draft.remove_links(connection)
        if mode != previous_mode or (mode == "PROPRE" and drawing_changed):
            if check_attachment is not None:
                check_attachment(new_links, geometry_wkt if mode == "PROPRE" else None)
            assignments.extend(("geom=?", "origine_mesures=?", "capture_le=?", "mode=?"))
            parameters.extend(_geometry_storage(connection, geometry_wkt, srid, mode))
        if delta and not assignments:
            assignments.append("designation=designation")
        if assignments:
            connection.execute(f"UPDATE prestations SET {', '.join(assignments)} WHERE id=?",
                               (*parameters, identifier))
        if delta:
            draft.apply_links(connection, identifier)
        if not assignments and not delta and not preview and photo_edits is None:
            return False
        if preview:
            raise CapturePreview(connection, identifier)
        if photo_edits is not None:
            apply_photos(connection, "prestations", identifier, imported, photo_edits)
    return True


def delete_prestation(connection, prestation_id, revision):
    identifier = str(UUID(str(prestation_id)))
    with transaction(connection):
        _check_revision(connection, identifier, revision)
        if connection.execute("SELECT 1 FROM prestations_objets WHERE desordre_id IS NOT NULL AND prestation_id=? LIMIT 1", (identifier,)).fetchone():
            raise ValueError("Retirez d’abord les associations aux désordres de cette prestation.")
        if connection.execute("SELECT 1 FROM prestations_objets WHERE prestation_id=? LIMIT 1", (identifier,)).fetchone():
            raise ValueError("Retirez d’abord les associations aux composants de cette prestation.")
        if connection.execute("SELECT 1 FROM photos WHERE prestation_id=? LIMIT 1", (identifier,)).fetchone():
            raise ValueError("Retirez d’abord les références photographiques de cette prestation.")
        connection.execute("DELETE FROM prestations WHERE id=?", (identifier,))
