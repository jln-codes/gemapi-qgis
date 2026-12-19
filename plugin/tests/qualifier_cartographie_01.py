"""Contrôler le rendu et la légende des trois projets distribués par édition."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import (
    Qgis, QgsApplication, QgsLayerTreeModel, QgsMapLayer, QgsMapRendererParallelJob,
    QgsMapSettings, QgsProject,
)
from qgis.gui import QgsLayerTreeView
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor

from gemapi_qgis.cartography import COMPONENTS, FAMILIES, GEOMETRY_ORDER, GROUPS, SINGLE_LAYERS, layer_family
from gemapi_qgis.form_catalog import TITLES


def check(path, output, label, terrain=False):
    with ZipFile(path) as archive:
        qgs, = [name for name in archive.namelist() if name.endswith(".qgs")]
        root = ET.fromstring(archive.read(qgs))
    project = QgsProject()
    assert project.read(str(path))
    tree = project.layerTreeRoot()
    assert not tree.hasCustomLayerOrder()
    assert all(layer.isValid() for layer in project.mapLayers().values())
    ah_group = tree.findGroup('Aménagements hydrauliques')
    expected = ('Cours d’eau AH', 'Ouvrages AH', 'Zones de stockage AH', 'Aménagements hydrauliques')
    if ah_group is not None:
        names = tuple(node.name() for node in ah_group.findLayers())
        assert names == tuple(name for name in expected if name in names), names
        if not terrain:
            assert names == expected, names
        elif label == 'terrain-complet':
            assert names == expected[:-1], names
            assert project.mapLayersByName('Aménagements hydrauliques')
    digues = tree.findGroup('Digues et tronçons')
    if digues is not None:
        names = tuple(node.name() for node in digues.findLayers())
        expected = ('Digues', 'Tronçons', 'Systèmes d’endiguement')
        assert names == tuple(name for name in expected if name in names), names
        if not terrain:
            assert names == expected, names
    components = tree.findGroup("Composants du patrimoine")
    assert [n.name() for n in components.children()] == [TITLES[f] for f in COMPONENTS]
    for family, child in zip(COMPONENTS, components.children()):
        if family in SINGLE_LAYERS:
            assert child.layer().isSpatial()
            continue
        assert not child.isExpanded()
        suffixes = ["lignes", "polygones"]
        if family not in ("parties_physiques", "structures_constitutives"):
            suffixes.insert(0, "points")
        if not terrain:
            suffixes.append("fiches")
        assert [n.name() for n in child.children()] == [f"{TITLES[family]} ({s})" for s in suffixes]
    if not terrain:
        assert project.mapLayersByName("Désordres (fiches)")
        assert project.mapLayersByName("Prestations (fiches)")
    layers = {node.findtext("id"): node for node in root.findall("./projectlayers/maplayer")}
    group_order = {name: index for index, (name, _) in enumerate(GROUPS)}
    display = []
    order = []
    rendered = []
    for layer in tree.layerOrder():
        family = layer_family(layers[layer.id()])
        if family is None:
            continue
        group, rank, color = FAMILIES[family]
        node = tree.findLayer(layer.id())
        parent = node.parent()
        if family in COMPONENTS and family not in SINGLE_LAYERS:
            assert parent.name() == TITLES[family]
            parent = parent.parent()
        assert parent.name() == group, (layer.name(), parent.name(), group)
        order.append((group_order[group], rank, GEOMETRY_ORDER.get(layers[layer.id()].get("geometry"), 3)))
        display.append({"couche": layer.name(), "famille": family, "couleur": color, "groupe": group})
        if family != "osm" and (color or node.isVisible()):
            rendered.append(layer)
        if color is None:
            continue
        renderer = layers[layer.id()].find("renderer-v2")
        if family == "troncons_virtuels":
            assert layer.labelsEnabled() and "designation" in layer.labeling().settings().fieldName
            assert layer.flags() & QgsMapLayer.Identifiable
            assert [item.layerType() for item in layer.renderer().symbol().symbolLayers()] == ["MarkerLine"] * 2
            assert {item.get("value") for item in renderer.findall(".//Option[@name='placements']")} == {
                "FirstVertex", "LastVertex"}
        for part in renderer.findall("./symbols/symbol//layer"):
            properties = {item.get("name"): item.get("value") for item in part.findall("Option/Option")}
            kind = part.get("class")
            wanted = tuple(bytes.fromhex(color[1:]))
            if kind in ("SimpleMarker", "SimpleLine", "SimpleFill"):
                property_name = {"SimpleMarker": "color", "SimpleLine": "line_color",
                                 "SimpleFill": "outline_color"}[kind]
                rgba = tuple(map(int, properties[property_name].split(",")[:4]))
                assert rgba == (*wanted, 255), (layer.name(), rgba, wanted)
            if kind == "SimpleFill":
                assert properties["style"] == "no", layer.name()
            if family == "troncons_virtuels" and kind == "SimpleMarker":
                assert properties["name"] == "line" and properties["angle"] == "0"
    assert order == sorted(order), order
    assert display[-1]["famille"] == "osm"
    if terrain:
        for record in display:
            if record["famille"] in ("contour_administratif", "communes", "bassin_hydrographique", "osm"):
                layer, = project.mapLayersByName(record["couche"])
                assert not bool(layer.flags() & QgsMapLayer.Identifiable), record
        osm, = project.mapLayersByName(display[-1]["couche"])
        node = tree.findLayer(osm.id())
        assert not node.isVisible() and node.parent().itemVisibilityChecked()
        node.setItemVisibilityChecked(True)
        assert node.isVisible()
        node.setItemVisibilityChecked(False)
        initial, present = project.readEntry("qfieldsync", "initialActiveLayer")
        assert present and project.mapLayer(initial).isSpatial()
        assert bool(project.mapLayer(initial).flags() & QgsMapLayer.Identifiable)

    viewport = project.viewSettings().defaultViewExtent()
    assert not viewport.isEmpty()
    settings = QgsMapSettings()
    settings.setDestinationCrs(project.crs())
    settings.setExtent(viewport)
    settings.setOutputSize(QSize(1100, 780))
    settings.setBackgroundColor(QColor("#ffffff"))
    settings.setLayers(rendered)
    job = QgsMapRendererParallelJob(settings)
    job.start()
    job.waitForFinished()
    assert not job.errors(), job.errors()
    picture = job.renderedImage()
    assert picture.save(str(output / (label + "-carte.png")))
    legend = QgsLayerTreeView()
    model = QgsLayerTreeModel(tree, legend)
    model.setFlag(QgsLayerTreeModel.ShowLegend)
    legend.setModel(model)
    legend.resize(500, 1010)
    legend.expandToDepth(1)
    legend.show()
    QgsApplication.processEvents()
    assert legend.grab().save(str(output / (label + "-legende.png")))
    legend.collapseAll()
    QgsApplication.processEvents()
    assert legend.grab().save(str(output / (label + "-ordre.png")))
    legend.close()
    del legend, model
    project.clear()
    return display


def main():
    demo, lot, output = (Path(arg).resolve() for arg in sys.argv[1:])
    output.mkdir()
    app = QgsApplication([], True)
    app.initQgis()
    records = {"qgis": Qgis.QGIS_VERSION, "desktop": check(demo / "prestations_demo.qgz", output, "desktop")}
    for label, zip_name in (
        ("terrain-complet", "montagny-terrain-919.zip"),
        ("terrain-selectif", "montagny-terrain-919-selectif.zip"),
    ):
        with TemporaryDirectory(dir=output) as name:
            folder = Path(name)
            with ZipFile(lot / zip_name) as archive:
                archive.extractall(folder)
            qgz, = folder.glob("*.qgz")
            records[label] = check(qgz, output, label, terrain=True)
    (output / "resultat.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
