"""Ajouter les deux limites de la base du projet à l’arbre de consultation QGIS."""
from pathlib import Path
from qgis.core import QgsDataSourceUri, QgsDefaultValue, QgsFillSymbol, QgsVectorLayer


def ajouter_territoire(project):
    group = project.layerTreeRoot().insertGroup(0, "Territoire")
    database = Path(project.fileName()).parent / "montagny.sqlite"
    for table, title, color in (
        ("contour_administratif", "Contour administratif", "#de1414"),
        ("bassin_hydrographique", "Bassin versant", "#000000"),
    ):
        uri = QgsDataSourceUri()
        uri.setDatabase(str(database))
        uri.setDataSource("", table, "geom", "", "id")
        for pragma in ("foreign_keys=ON", "recursive_triggers=ON", "ignore_check_constraints=OFF", "busy_timeout=1000"):
            uri.setParam("pragma", pragma)
        layer = QgsVectorLayer(uri.uri(False), title, "spatialite")
        if not layer.isValid():
            raise ValueError(f"Contour indisponible dans la base du projet : {table}")
        layer.setId("montagny_" + table)
        index = layer.fields().indexOf("id")
        layer.setDefaultValueDefinition(index, QgsDefaultValue("1"))
        form = layer.editFormConfig()
        form.setReadOnly(index, True)
        layer.setEditFormConfig(form)
        layer.renderer().setSymbol(QgsFillSymbol.createSimple({
            "style": "no", "outline_style": "solid", "outline_color": color,
            "outline_width": "0.9", "joinstyle": "round",
        }))
        project.addMapLayer(layer, False)
        group.addLayer(layer).setItemVisibilityChecked(False)
    return group
