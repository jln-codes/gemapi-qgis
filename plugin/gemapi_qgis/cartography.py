"""Charte des couches spatiales dans les projets Desktop et terrain."""
from copy import deepcopy
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QUrl
from qgis.core import Qgis, QgsDataSourceUri, QgsVirtualLayerDefinition

from .form_catalog import TITLES
from .project_resources import resource_path


GROUPS = (
    ("Suivi du patrimoine", (("desordres", "#D13531"), ("observations", "#5253B8"))),
    ("Prestations", (("prestations", "#8C43B5"),)),
    ("Composants du patrimoine", (
        ("vegetation", "#3D8751"),
        ("parties_physiques", "#BC9769"),
        ("structures_constitutives", "#866F60"),
        ("ouvrages_particuliers", "#D49529"),
        ("reseaux_equipements", "#007F70"),
        ("ouvrages_hydrauliques", "#176F82"),
        ("equipements_mesure", "#C9529E"),
        ("cheminements", "#6E7078"),
    )),
    ("Digues et tronçons", (("digues", "#AF621F"), ("troncons_virtuels", "#AF621F"), ("systemes", "#995D26"))),
    ("Aménagements hydrauliques", (
        ("ah_sections", "#718BB6"), ("ah_ouvrage", "#344D85"), ("ah_stockage", "#169DA5"), ("ah", "#345886"),
    )),
    # BEGIN GEMAPI
    ("Milieux naturels", (("milieux_naturels", "#B2DF8A"),)),
    # END GEMAPI
    ("Cours d’eau", (("cours_eau", "#1F78B4"),)),
    ("Territoire", (
        ("contour_administratif", None), ("communes", None),
        # BEGIN GEMAPI
        ("bassin_hydrographique", None),
        # END GEMAPI
    )),
    ("Fonds de carte", (("osm", None),)),
)
FAMILIES = {family: (group, index, color) for group, members in GROUPS
            for index, (family, color) in enumerate(members)}
COMPONENTS = dict(GROUPS[2][1])
SINGLE_LAYERS = {"equipements_mesure", "cheminements"}
ROOT_EXTENTS = ("systemes", "ah")
GEOMETRY_ORDER = {"Point": 0, "Line": 1, "Polygon": 2}
GROUP_NAMES = {"Digues et tronçons": "Digues", "Prestations": "Prestations terrain"}
STATUS_PATTERNS = ("solid", "dash", "dot", "dash dot")
STATUS_MARKERS = ("circle", "square", "diamond", "triangle")
TERRAIN_PRESTATIONS = re.compile(r"interventions_(points|lignes|polygones)$")


SECTOR_VIEW = "qgis_troncons_virtuels_carte"


def sector_database(source):
    """Chemin SQLite de la couche de consultation des tronçons."""
    if SECTOR_VIEW not in source:
        return None
    sources = QgsVirtualLayerDefinition.fromUrl(QUrl(source)).sourceLayers()
    if len(sources) == 1 and sources[0].provider() == "ogr":
        path, _, name = sources[0].source().partition("|layername=")
        if name == SECTOR_VIEW:
            return path


def sector_source(database, srid):
    definition = QgsVirtualLayerDefinition()
    definition.addSource("troncons", database + "|layername=" + SECTOR_VIEW, "ogr")
    definition.setQuery("SELECT * FROM troncons")
    definition.setUid("qgis_fid")
    definition.setGeometryField("geometry")
    definition.setGeometryWkbType(Qgis.WkbType.LineString)
    definition.setGeometrySrid(srid)
    return definition.toString()


def sector_map_source(root, database=None):
    # Le RTree de la vue SpatiaLite indexe les digues, pas les qgis_fid des
    # tronçons. Filtrer les géométries calculées dans la couche elle-même.
    # Le type et le SCR explicites permettent aussi d’ouvrir une base vide.
    for layer in root.findall("./projectlayers/maplayer"):
        if layer.findtext("provider") != "spatialite":
            continue
        uri = QgsDataSourceUri(layer.findtext("datasource"))
        if uri.table() != SECTOR_VIEW:
            continue
        source = sector_source(database or uri.database(), int(layer.findtext("srs/spatialrefsys/srid")))
        layer.find("datasource").text = source
        layer.find("provider").text = "virtual"
        layer.set("readOnly", "1")
        for extent in layer.findall("extent") + layer.findall("wgs84extent"):
            layer.remove(extent)
        for node in root.iter("layer-tree-layer"):
            if node.get("id") == layer.findtext("id"):
                node.set("providerKey", "virtual")
                node.set("source", source)


def layer_family(layer):
    if layer.findtext("flags/Private") == "1":
        return None
    source = layer.findtext("datasource", "")
    provider = layer.findtext("provider")
    if provider == "virtual" and sector_database(source):
        return "troncons_virtuels"
    if provider == "wms" and "tile.openstreetmap.org/" in source:
        return "osm"
    if layer.get("geometry") not in GEOMETRY_ORDER:
        return None
    if provider == "spatialite":
        table = QgsDataSourceUri(source).table()
        if table.startswith("(SELECT "):
            match = re.search(r"\bFROM ([a-z_]+)\b", table)
            table = match[1] if match else ""
    elif provider == "ogr":
        table = source.partition("|layername=")[2].split("|", 1)[0]
    else:
        return None
    if table.startswith(("qgis_desordres_effectifs_", "suivi_")):
        return "desordres"
    if table.startswith("visites_"):
        return "observations"
    if table.startswith("qgis_prestations_carte") or TERRAIN_PRESTATIONS.fullmatch(table):
        return "prestations"
    if table == "qgis_troncons_virtuels_carte":
        return "troncons_virtuels"
    table = re.sub(r"^p_(.+)_[1-6]$", r"\1", table).removeprefix("carte_")
    return table if table in FAMILIES else None


def _properties(layer, values):
    properties = {node.get("name"): node for node in layer.findall("./Option/Option")}
    for name, value in values.items():
        node = properties.get(name)
        if node is None:
            node = ET.SubElement(layer.find("Option"), "Option", name=name, type="QString")
        node.set("value", value)


def component_title(family, dimension):
    if family in SINGLE_LAYERS:
        return TITLES[family]
    return f"{TITLES[family]} ({('points', 'lignes', 'polygones', 'fiches')[dimension]})"


def _sector_style(layer, renderer, rgba, terrain):
    # Ne pas découper le symbole au cadre de la carte : une limite de vue
    # n’est pas une borne du tronçon.
    renderer.clear()
    renderer.set("type", "singleSymbol")
    symbol = ET.SubElement(ET.SubElement(renderer, "symbols"), "symbol",
                           type="line", name="0", alpha="1", clip_to_extent="0")
    for index, end in enumerate(("FirstVertex", "LastVertex")):
        line = ET.SubElement(symbol, "layer", {"class": "MarkerLine", "enabled": "1"})
        ET.SubElement(line, "Option", type="Map")
        _properties(line, {"placements": end, "rotate": "1"})
        marker = ET.SubElement(line, "symbol", type="marker", name=f"@0@{index}", alpha="1")
        part = ET.SubElement(marker, "layer", {"class": "SimpleMarker", "enabled": "1"})
        ET.SubElement(part, "Option", type="Map")
        _properties(part, {"name": "line", "size": "4", "size_unit": "MM",
                           "color": rgba, "outline_color": rgba, "outline_width": "0.55",
                           "outline_width_unit": "MM", "angle": "0"})
    layer.set("labelsEnabled", "1")
    for old in layer.findall("labeling"):
        layer.remove(old)
    settings = ET.SubElement(ET.SubElement(layer, "labeling", type="simple"), "settings")
    # Même graisse demi-grasse sous Qt 5 (QGIS Desktop) et Qt 6 (QField).
    style = ET.SubElement(settings, "text-style", fieldName="designation", isExpression="0",
                          fontSize="9", fontSizeUnit="Point", fontWeight="600" if terrain else "63", textColor=rgba)
    ET.SubElement(style, "text-buffer", bufferDraw="1", bufferSize="0.8",
                  bufferSizeUnits="MM", bufferColor="255,255,255,255")
    ET.SubElement(settings, "placement", placement="2", placementFlags="12", dist="1.5", distUnits="MM")
    ET.SubElement(settings, "rendering", scaleVisibility="1", scaleMax="25000", scaleMin="0")


def polygon_fill(color):
    """Couleur familiale opaque au contour et semi-transparente au remplissage."""
    rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
    return {"color": rgb + ",128", "outline_color": rgb + ",255", "style": "solid"}


def _restyle(layer, family, color, terrain):
    rgba = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5)) + ",255"
    renderer = layer.find("renderer-v2")
    if renderer is None:
        return
    if family == "troncons_virtuels":
        _sector_style(layer, renderer, rgba, terrain)
        return
    symbols = renderer.findall("./symbols/symbol")
    status = {category.get("symbol"): index for index, category in
              enumerate(renderer.findall("./categories/category"))}
    for number, symbol in enumerate(symbols):
        index = status.get(symbol.get("name"))
        categorized = family == "prestations" and index is not None
        section = family == "ah_sections" and renderer.get("type") == "RuleRenderer"
        for part in symbol.findall(".//layer"):
            if part.get("class") == "SimpleMarker":
                values = {"color": rgba}
                if terrain:
                    values.update(name="circle", size="2.7", outline_color="255,255,255,255",
                                  outline_width="0.25")
                if family == "observations":
                    values.update(name="diamond", outline_color="255,255,255,255", outline_width="0.25")
                if categorized:
                    values["name"] = STATUS_MARKERS[index % len(STATUS_MARKERS)]
            elif part.get("class") == "SimpleLine":
                values = {"line_color": rgba}
                if terrain:
                    values["line_width"] = "1.15" if family == "prestations" else "0.65"
                if categorized or section:
                    values["line_style"] = STATUS_PATTERNS[(index if categorized else number) % len(STATUS_PATTERNS)]
            elif part.get("class") == "SimpleFill":
                values = polygon_fill(color)
                if family in ROOT_EXTENTS:
                    values.update(style="no", outline_width="0.5", outline_style="dash")
                if terrain:
                    values["outline_width"] = "0.45"
                if categorized:
                    values["outline_style"] = STATUS_PATTERNS[index % len(STATUS_PATTERNS)]
            else:
                continue
            _properties(part, values)
        symbol.set("alpha", "1")


def spatialize_roots(root):
    """Spatialiser les deux couches racines en conservant leurs identifiants."""
    layers = root.findall("./projectlayers/maplayer")
    template = ET.parse(resource_path("project.qgs.in")).getroot()
    canonical = {layer.findtext("id"): QgsDataSourceUri(layer.findtext("datasource")).table()
                 for layer in template.findall("./projectlayers/maplayer")
                 if layer.findtext("provider") == "spatialite"}
    expected = {key: family for key, family in canonical.items() if family in ROOT_EXTENTS}
    if len(expected) != len(ROOT_EXTENTS) or not set(expected).issubset({layer.findtext("id") for layer in layers}):
        raise ValueError("Couches racines du projet de référence introuvables.")
    sources = {}
    for layer in layers:
        identifier = layer.findtext("id")
        if identifier not in expected:
            continue
        uri = QgsDataSourceUri(layer.findtext("datasource"))
        if layer.findtext("provider") != "spatialite" or uri.table() != expected[identifier]:
            raise ValueError("Source de couche racine du projet inattendue.")
        if uri.geometryColumn() == "geom":
            continue
        if uri.geometryColumn():
            raise ValueError("Colonne géométrique de la couche racine inattendue.")
        spatial = next((candidate for candidate in layers
                        if candidate.findtext("id") in canonical
                        and candidate.findtext("provider") == "spatialite"
                        and QgsDataSourceUri(candidate.findtext("datasource")).database() == uri.database()
                        and QgsDataSourceUri(candidate.findtext("datasource")).geometryColumn()), None)
        if spatial is None:
            raise ValueError("SCR de stockage introuvable pour la couche racine.")
        layer.set("geometry", "Polygon")
        layer.set("wkbType", "MultiPolygon")
        previous_srs = layer.find("srs")
        if previous_srs is not None:
            layer.remove(previous_srs)
        layer.insert(3, deepcopy(spatial.find("srs")))
        source = re.sub(r'(\btable="(?:systemes|ah)")(?=\s|$)', r'\1 (geom)',
                        layer.findtext("datasource"), count=1)
        if QgsDataSourceUri(source).geometryColumn() != "geom":
            raise ValueError("Source de couche racine inattendue.")
        layer.find("datasource").text = source
        sources[layer.findtext("id")] = source
        old = layer.find("renderer-v2")
        if old is not None:
            layer.remove(old)
        renderer = ET.SubElement(layer, "renderer-v2", type="singleSymbol", symbollevels="0")
        symbol = ET.SubElement(ET.SubElement(renderer, "symbols"), "symbol",
                               alpha="1", name="0", type="fill", clip_to_extent="1")
        part = ET.SubElement(symbol, "layer", {"class": "SimpleFill", "enabled": "1"})
        ET.SubElement(part, "Option", type="Map")
        _restyle(layer, uri.table(), FAMILIES[uri.table()][2], False)
    for node in root.iter("layer-tree-layer"):
        if node.get("id") in sources:
            node.set("source", sources[node.get("id")])


def apply_charter(root, *, terrain=False):
    """Réordonner les couches métier tout en gardant les sources et les formulaires."""
    tree = root.find("layer-tree-group")
    layers = {}
    titles = {}
    for layer in root.findall("./projectlayers/maplayer"):
        key = layer.findtext("id")
        family = layer_family(layer)
        dimension = GEOMETRY_ORDER.get(layer.get("geometry"), 3)
        if not terrain and dimension == 3 and layer.findtext("provider") == "spatialite":
            table = QgsDataSourceUri(layer.findtext("datasource")).table()
            if table.startswith("qgis_desordres_effectifs_"):
                table = "desordres"
            if table == "qgis_prestations_fiches":
                titles[key] = "Prestations (fiches)"
            elif table == "desordres":
                titles[key] = component_title(table, dimension)
            elif table in COMPONENTS and table not in SINGLE_LAYERS:
                family = table
        if family in COMPONENTS:
            titles[key] = component_title(family, dimension)
        if key in titles:
            layer.find("layername").text = titles[key]
        if family is not None:
            layers[key] = family, layer
            if dimension != 3 and (color := FAMILIES[family][2]) is not None:
                _restyle(layer, family, color, terrain)
    if not layers:
        raise ValueError("Aucune couche de la charte cartographique dans le projet.")

    nodes = {}
    parents = {child: parent for parent in tree.iter("layer-tree-group") for child in parent}
    for parent in tuple(tree.iter("layer-tree-group")):
        for node in list(parent.findall("layer-tree-layer")):
            if node.get("id") in titles:
                node.set("name", titles[node.get("id")])
            if node.get("id") in layers:
                nodes[node.get("id")] = node
                ancestor = parent
                while ancestor is not None:
                    if ancestor.get("checked") == "Qt::Unchecked":
                        node.set("checked", "Qt::Unchecked")
                        break
                    ancestor = parents.get(ancestor)
                parent.remove(node)

    position = 1
    for name, _ in GROUPS:
        ids = [key for key, (family, layer) in layers.items()
               if key in nodes and FAMILIES[family][0] == name]
        if not ids:
            continue
        group = next((node for node in tree.findall("layer-tree-group")
                      if node.get("name") in (name, GROUP_NAMES.get(name))), None)
        # Dans un projet Desktop dont le groupe est personnalisé, conserver
        # le catalogue des systèmes avec la couche SQL des digues.
        if group is None and not terrain and name == FAMILIES["digues"][0]:
            group = next((parents[nodes[key]] for key in ids if layers[key][0] == "digues"
                          and parents[nodes[key]] in tree.findall("layer-tree-group")), None)
        if group is None:
            group = ET.Element("layer-tree-group", expanded="1", checked="Qt::Checked", name=name)
        else:
            tree.remove(group)
        # Les tables et référentiels gardent leur groupe au-dessus du fond.
        if name == GROUPS[-1][0]:
            custom_order = tree.find("custom-order")
            if custom_order is None:
                tree.append(group)
            else:
                tree.insert(list(tree).index(custom_order), group)
        else:
            tree.insert(position, group)
            position += 1
        group.set("name", name)
        group.set("checked", "Qt::Checked")
        ids.sort(key=lambda key: (FAMILIES[layers[key][0]][1],
                                  GEOMETRY_ORDER.get(layers[key][1].get("geometry"), 3)))
        subgroups = {}
        position_in_group = 0
        for key in ids:
            node = nodes[key]
            if terrain and layers[key][0] == "osm":
                node.set("checked", "Qt::Unchecked")
            family = layers[key][0]
            if family in COMPONENTS and family not in SINGLE_LAYERS:
                if family not in subgroups:
                    child = ET.Element("layer-tree-group", name=TITLES[family],
                                       checked="Qt::Checked", expanded="0")
                    group.insert(position_in_group, child)
                    position_in_group += 1
                    subgroups[family] = child
                subgroups[family].append(node)
            else:
                group.insert(position_in_group, node)
                position_in_group += 1

    for parent in reversed(tuple(tree.iter("layer-tree-group"))):
        for group in parent.findall("layer-tree-group"):
            if not group.findall(".//layer-tree-layer"):
                parent.remove(group)
    if terrain:
        raster_group = tree.find("layer-tree-group[@name='Rasters complémentaires']")
        background_group = tree.find("layer-tree-group[@name='Fonds de carte']")
        if raster_group is not None and background_group is not None:
            tree.remove(raster_group)
            tree.insert(list(tree).index(background_group), raster_group)
    order = tree.find("custom-order")
    if order is None:
        order = ET.SubElement(tree, "custom-order")
    order.clear()
    order.set("enabled", "0")
    for layer in tree.iter("layer-tree-layer"):
        ET.SubElement(order, "item").text = layer.get("id")

    if terrain:
        settings = root.find("properties/qfieldsync")
        if settings is None:
            settings = ET.SubElement(root.find("properties"), "qfieldsync")
        if settings.find("initialActiveLayer") is None:
            # La légende QField 4.4.1 assimile un raster sans couche vectorielle
            # active à la couche active et ignore alors le clic sur son œil.
            active = next((node.get("id") for node in tree.iter("layer-tree-layer")
                           if node.get("checked") == "Qt::Checked"
                           and node.get("id") in layers and layers[node.get("id")][0] != "osm"), None)
            if active is not None:
                ET.SubElement(settings, "initialActiveLayer", type="QString").text = active


def charter_archive(source, destination, *, terrain=False, roots_only=False):
    """Écrire un nouveau QGZ en conservant tous les membres autres que le QGS."""
    with ZipFile(source) as archive:
        members = archive.infolist()
        document, = [info for info in members if Path(info.filename).suffix == ".qgs"]
        xml = archive.read(document)
        root = ET.fromstring(xml)
        if roots_only:
            spatialize_roots(root)
        else:
            apply_charter(root, terrain=terrain)
            if not terrain:
                sector_map_source(root)
        with destination.open("xb") as stream, ZipFile(stream, "w") as output:
            output.comment = archive.comment
            for info in members:
                data = (xml.split(b"<qgis", 1)[0] + ET.tostring(root, encoding="utf-8")
                        if info is document else archive.read(info))
                output.writestr(info, data)
