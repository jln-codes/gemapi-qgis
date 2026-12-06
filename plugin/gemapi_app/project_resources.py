"""Chemins des trois ressources de construction dans les sources et dans le ZIP."""
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
SOURCES = {
    "schema.sql": "model/schema.sql",
    "project.qgs.in": "demo/projet/montagny.qgs.in",
    "styles.db": "demo/projet/styles.db",
}


def resource_path(name):
    source = SOURCES[name]
    packaged = PACKAGE / "resources"
    if packaged.is_dir() or PACKAGE.parent.name != "plugin":
        return packaged / name
    return PACKAGE.parents[1] / source
