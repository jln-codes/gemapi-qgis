"""Validation et commandes transactionnelles des prestations."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID, uuid4

from .spatialite import transaction
from .spatialite_operations import Conflit


@dataclass(frozen=True)
class Target:
    label: str
    fk: str
    name: str = "nom"
    geometry: str = "geom"


TARGETS = {
    "ah_sections": Target("Section AH", "ah_section_id", geometry="geom_reference"),
    "ah_stockage": Target("Stockage AH", "ah_stockage_id"),
    "ah_ouvrage": Target("Ouvrage AH", "ah_ouvrage_id"),
    "cours_eau": Target("Cours d'eau", "cours_eau_id"),
    "digues": Target("Digue", "digue_id"),
    "sites_terrestres": Target("Site terrestre", "site_terrestre_id"),
    "parties_physiques": Target("Partie physique", "partie_physique_id", "designation", "geometry"),
    "structures_constitutives": Target("Structure constitutive", "structure_id", "designation", "geometry"),
    "ouvrages_hydrauliques": Target("Ouvrage hydraulique", "ouvrage_hydraulique_id", "designation", "geometry"),
    "ouvrages_particuliers": Target("Ouvrage particulier", "ouvrage_particulier_id", "designation", "geometry"),
    "equipements_mesure": Target("Équipement de mesure", "equipement_mesure_id", "designation", "geometry"),
    "cheminements": Target("Cheminement", "cheminement_id", "designation", "geometry"),
    "vegetation": Target("Végétation", "vegetation_id", "designation", "geometry"),
}
LINKED_OBJECTS = tuple(table for table, target in TARGETS.items() if target.geometry == "geometry")
LINKS = {table: ("prestations", target.fk) for table, target in TARGETS.items()}
CATEGORIES = tuple((target.label, table) for table, target in TARGETS.items())
POSITIONS = (
    "Indéfini", "Berge", "Talus côté rivière / stockage",
    "Crête", "Talus côté terre",
)
RIVES = ("Indéfinie", "Gauche", "Droite", "Les deux")
FIELDS = (
    "intitule", "type_prestation_id", "prestataire_id", "statut_id",
    "technicien_id",
    "date_debut", "date_fin", "quantite", "unite", "description", "position", "rive",
    "photo_1", "photo_1_commentaire", "photo_2", "photo_2_commentaire",
)


def validate(values, associations, geometry_wkt=None, *, existing_quantity=None):
    values = {key: (values.get(key) or "").strip() for key in FIELDS}
    if any("\x00" in value for value in values.values()):
        raise ValueError("Un champ contient un caractère non valide.")
    values["position"] = values["position"] or "Indéfini"
    values["rive"] = values["rive"] or "Indéfinie"
    if values["position"] not in POSITIONS:
        raise ValueError("Position inconnue.")
    if values["rive"] not in RIVES:
        raise ValueError("Rive inconnue.")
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
    if values["position"] != "Indéfini" and not families.intersection(("cours_eau", "digues", "ah_sections", "ah_ouvrage")):
        raise ValueError("Cette position nécessite un cours d'eau, une digue, une section AH ou un ouvrage hydraulique.")
    if values["rive"] != "Indéfinie" and not families.intersection(("cours_eau", "digues", "ah_sections", "ah_ouvrage")):
        raise ValueError("Cette rive nécessite un cours d'eau, une digue, une section AH ou un ouvrage hydraulique.")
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


def _capture(connection, family, parent, wkt, srid):
    if wkt:
        shape = _geometry(connection, wkt, srid)
        origin = "Prestation"
    else:
        target = TARGETS[family]
        row = connection.execute(
            f"SELECT {target.geometry} FROM {family} WHERE id=?", (parent,)
        ).fetchone()
        if row is None or row[0] is None:
            raise ValueError("Le patrimoine sélectionné ne fournit aucune géométrie. Dessinez l’emprise de la prestation.")
        shape = row[0]
        origin = "Patrimoine de rattachement"
    captured, = connection.execute("SELECT instant FROM _ecriture WHERE id=1").fetchone()
    return shape, origin, captured


def insert_prestation(connection, values, associations, geometry_wkt, *, srid, check_attachment=None):
    values, associations = validate(values, associations, geometry_wkt)
    family, parent = associations[0]
    foreign_key = LINKS[family][1]
    identifier = str(uuid4())
    fields = (*FIELDS, "id", foreign_key)
    parameters = [values[key] or None for key in FIELDS] + [identifier, parent]
    with transaction(connection):
        if check_attachment is not None:
            check_attachment(associations, geometry_wkt)
        connection.execute(
            f"INSERT INTO prestations ({', '.join(fields)},geom,origine_mesures,capture_le) "
            f"VALUES ({', '.join('?' for _ in fields)},?,?,?)",
            (*parameters, *_capture(connection, family, parent, geometry_wkt, srid)))
    return identifier


class PrestationAbsente(ValueError):
    """La prestation a disparu depuis sa lecture."""


def _check_revision(connection, identifier, revision, previous_links=None):
    columns = [foreign_key for _, foreign_key in LINKS.values()]
    row = connection.execute(
        f"SELECT date_modification,origine_mesures,{','.join(columns)} FROM prestations WHERE id=?", (identifier,)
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
                      geometry_wkt, *, srid, check_attachment=None, recapture=False):
    identifier = str(UUID(str(prestation_id)))
    previous_quantity = previous_values.get("quantite")
    existing = previous_quantity if previous_quantity in ("NaN", "Infinity", "-Infinity") else None
    old_values, old_links = validate(previous_values, previous_associations, previous_geometry_wkt,
                                     existing_quantity=existing)
    new_values, new_links = validate(values, associations, geometry_wkt, existing_quantity=existing)
    changes = {key: new_values[key] or None for key in FIELDS if old_values[key] != new_values[key]}
    if old_links != new_links:
        old_family, _ = old_links[0]
        new_family, parent = new_links[0]
        changes[LINKS[old_family][1]] = None
        changes[LINKS[new_family][1]] = parent
    assignments = [f"{key}=?" for key in changes]
    parameters = list(changes.values())
    drawing_changed = previous_geometry_wkt != geometry_wkt
    if not assignments and not drawing_changed and not recapture:
        return False
    with transaction(connection):
        previous_origin = _check_revision(connection, identifier, revision, old_links)
        copy_parent = recapture or (old_links != new_links and not drawing_changed
                                    and previous_origin == "Patrimoine de rattachement")
        effective_wkt = None if copy_parent else geometry_wkt
        if check_attachment is not None and (drawing_changed or old_links != new_links or recapture):
            check_attachment(new_links, effective_wkt)
        if drawing_changed or copy_parent:
            assignments.extend(("geom=?", "origine_mesures=?", "capture_le=?"))
            parameters.extend(_capture(connection, *new_links[0], effective_wkt, srid))
        connection.execute(f"UPDATE prestations SET {', '.join(assignments)} WHERE id=?",
                           (*parameters, identifier))
    return True


def delete_prestation(connection, prestation_id, revision):
    identifier = str(UUID(str(prestation_id)))
    with transaction(connection):
        _check_revision(connection, identifier, revision)
        connection.execute("DELETE FROM prestations WHERE id=?", (identifier,))
