"""Créer le projet cartographique de revue à côté de la base de démonstration."""
import argparse
import shutil
from pathlib import Path
from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsDataSourceUri,
                       QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol, QgsProject,
                       QgsReferencedRectangle, QgsVectorLayer)

from couches_territoire import ajouter_territoire

ROOT = Path(__file__).resolve().parents[2]
# Ordre du fond vers le premier plan.
LAYERS = [
    ("cours_eau", "geom", "Réseau hydrographique réel", "line", "#4c91ba"),
    ("sites_terrestres", "geom", "Sites terrestres", "polygon", "#a6c58e"),
    ("ah_stockage", "geom", "Zones de stockage", "polygon", "#96d0be"),
    ("ah_sections", "geom_reference", "Sections des aménagements", "line", "#007669"),
    ("ah_ouvrage", "geom", "Ouvrages des aménagements", "line", "#524837"),
    ("digues_reperes", "geom_reference", "Repères des digues", "line", "#ac5328"),
    ("troncons", "geometry", "Tronçons", "polygon", "#edbc81"),
    ("troncons", "geometry", "Tronçons", "line", "#ba7321"),
    ("troncons", "geometry_reperage", "Axes de repérage", "line", "#a42c19"),
    ("ouvrages_particuliers", "geometry", "Ouvrages particuliers", "point", "#604763"),
    ("ouvrages_hydrauliques", "geometry", "Ouvrages hydrauliques", "point", "#3c6798"),
    ("equipements_mesure", "geometry", "Équipements de mesure", "point", "#236160"),
]
FAMILIES = {"point": ("POINT", "MULTIPOINT"), "line": ("LINESTRING", "MULTILINESTRING"),
            "polygon": ("POLYGON", "MULTIPOLYGON")}


def build(directory):
    project = QgsProject.instance()
    project.clear()
    project.setFileName(str(directory / "implantations.qgz"))
    crs = QgsCoordinateReferenceSystem("EPSG:2154")
    project.setCrs(crs)
    layers = list(LAYERS)
    for table, field, title, color, families in (
        ("vegetation", "geometry", "Végétation", "#578647", ("polygon", "line")),
        ("mobilier", "geometry", "Mobilier", "#BC5A16", ("point",)),
        ("cheminements", "geometry", "Cheminements", "#9587B1", ("polygon",)),
        ("prestations_carte", "geom", "Prestations", "#5958a0", FAMILIES),
        ("desordres", "geometry", "Désordres", "#c04755", ("point",)),
    ):
        layers.extend((table, field, title, family, color) for family in families)
    for table, field, name, family, color in layers:
        singular, multi = FAMILIES[family]
        # Le fournisseur déduit le type de la première entité de la requête.
        key = "p.ROWID" if table != "prestations_carte" else "row_number() OVER (ORDER BY p.id)"
        label = {"cours_eau":"nom", "troncons":"designation", "ah_ouvrage":"nom",
                 "sites_terrestres":"nom", "ah_stockage":"nom", "desordres":"designation",
                 "prestations_carte":"intitule", "digues_reperes":"rive"}.get(table, "id")
        sql = (f"(SELECT {key} AS fid, p.id, p.{label} AS libelle, CastToMulti(p.{field}) AS geom FROM {table} p "
               f"WHERE GeometryType(p.{field}) IN ('{singular}','{multi}'))")
        uri = QgsDataSourceUri()
        uri.setDatabase(str(directory / "montagny.sqlite"))
        uri.setDataSource("", sql, "geom", "", "fid")
        layer = QgsVectorLayer(uri.uri(False), name+" · "+{"polygon":"surfaces","line":"lignes","point":"points"}[family], "spatialite")
        if not layer.isValid() or not layer.featureCount():
            raise ValueError(f"Couche de revue indisponible : {layer.name()}")
        layer.setReadOnly(True)
        if family == "point":
            symbol = QgsMarkerSymbol.createSimple({"color":color,"size":"1.7","outline_width":"0.1",
                                                   "outline_color":"#FFF1D8" if table == "mobilier" else "#232323"})
        elif family == "line":
            symbol = QgsLineSymbol.createSimple({"line_color":color,"line_width":"0.33"})
        else:
            symbol = QgsFillSymbol.createSimple({"color":color,"outline_color":"#453B60" if table == "cheminements" else "#666659","outline_width":"0.16"})
            symbol.setOpacity(.63)
        layer.renderer().setSymbol(symbol)
        project.addMapLayer(layer)
        project.layerTreeRoot().findLayer(layer.id()).setItemVisibilityChecked(table not in
            ("prestations_carte", "desordres", "mobilier", "vegetation", "cheminements"))
    territory = ajouter_territoire(project)
    extent = territory.children()[0].layer().extent()
    extent.scale(1.09)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent, crs))
    if not project.write():
        raise OSError(project.error())


if __name__ == "__main__":
    app = QgsApplication([], False)
    app.initQgis()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path, help="Nouveau dossier d’audit pour le projet et sa copie de la base")
    cli.add_argument("--base", type=Path, required=True, help="Base de travail compatible avec cet audit.")
    args = cli.parse_args()
    directory = args.destination.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(args.base, directory / "montagny.sqlite")
    build(directory)
