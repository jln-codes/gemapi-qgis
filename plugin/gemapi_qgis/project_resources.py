"""Chemins des trois ressources de construction dans les sources et dans le ZIP."""
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
SOURCES = {
    "schema.sql": "model/schema.sql",
    "NOTICE": "NOTICE",
    "project.qgs.in": "demo/projet/montagny.qgs.in",
    "styles.db": "demo/projet/styles.db",
    "plan-ign-epure.xml": "demo/projet/plan-ign-epure.xml",
    "charter.json": "plugin/charter/charter.json",
    "charter.schema.json": "plugin/charter/charter.schema.json",
    "charter.sha256": "plugin/charter/charter.sha256",
    "legacy-cartography.json": "plugin/charter/legacy-cartography.json",
}


def resource_path(name):
    source = SOURCES[name]
    packaged = PACKAGE / "resources"
    if packaged.is_dir() or PACKAGE.parent.name != "plugin":
        return packaged / name
    return PACKAGE.parents[1] / source
