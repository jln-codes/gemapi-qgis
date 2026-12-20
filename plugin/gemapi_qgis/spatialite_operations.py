"""Primitives des écritures transactionnelles par UUID."""

class Conflit(ValueError):
    """L’objet a changé depuis sa lecture."""


# Une fiche possède une seule géométrie. Ces noms sont aussi les colonnes
# enregistrées dans geometry_columns pour les couches cartographiques natives.
DIMENSION_COLUMNS = ("geom_points", "geom_lignes", "geom_polygones")
GEOMETRY_COLUMNS = {
    "equipements_mesure": DIMENSION_COLUMNS[:1],
    "cheminements": DIMENSION_COLUMNS[1:2],
    "parties_physiques": DIMENSION_COLUMNS[1:],
    "structures_constitutives": DIMENSION_COLUMNS[1:],
    "ouvrages_hydrauliques": DIMENSION_COLUMNS,
    "ouvrages_particuliers": DIMENSION_COLUMNS,
    "reseaux_equipements": DIMENSION_COLUMNS,
    "vegetation": DIMENSION_COLUMNS,
    "desordres": DIMENSION_COLUMNS,
    "observations": DIMENSION_COLUMNS,
}


def physical_values(db, table, values):
    """Répartir une géométrie métier entre les colonnes exclusives de la fiche."""
    if table not in GEOMETRY_COLUMNS or "geometry" not in values:
        return values
    values = values.copy()
    shape = values.pop("geometry")
    if shape is None and table in ("desordres", "observations"):
        values.update(dict.fromkeys(DIMENSION_COLUMNS), multi_explicite=0)
        return values
    kind, dimension, multi = db.execute(
        "SELECT GeometryType(:g), ST_Dimension(:g), CastToMulti(:g)", {"g": shape}
    ).fetchone()
    if kind not in ("POINT", "LINESTRING", "POLYGON", "MULTIPOINT", "MULTILINESTRING", "MULTIPOLYGON"):
        raise ValueError("Géométrie simple ou multiple XY obligatoire.")
    column = DIMENSION_COLUMNS[dimension]
    if column not in GEOMETRY_COLUMNS[table]:
        raise ValueError("Dimension géométrique interdite pour cette famille.")
    values.update(dict.fromkeys(GEOMETRY_COLUMNS[table]))
    values[column] = multi
    values["multi_explicite"] = int(kind.startswith("MULTI"))
    return values


def insert(db, table, values):
    if not table.isidentifier() or not all(field.isidentifier() for field in values):
        raise ValueError("Identifiant de table ou de colonne incorrect")
    values = physical_values(db, table, values)
    fields = ",".join(values)
    placeholders = ",".join("?" for _ in values)
    db.execute(f"INSERT INTO {table} ({fields}) VALUES ({placeholders})", tuple(values.values()))
