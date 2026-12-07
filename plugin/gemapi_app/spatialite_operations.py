"""Primitives des écritures transactionnelles par UUID."""

class Conflit(ValueError):
    """L’objet a changé depuis sa lecture."""


def insert(db, table, values):
    if not table.isidentifier() or not all(field.isidentifier() for field in values):
        raise ValueError("Identifiant de table ou de colonne incorrect")
    fields = ",".join(values)
    placeholders = ",".join("?" for _ in values)
    db.execute(f"INSERT INTO {table} ({fields}) VALUES ({placeholders})", tuple(values.values()))
