"""Charte des couches spatiales dans les projets Desktop et terrain."""
from copy import deepcopy
from pathlib import Path
import re
import json
from uuid import NAMESPACE_URL, uuid5
from hashlib import sha256
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (Qgis, QgsDataSourceUri, QgsVirtualLayerDefinition, QgsReadWriteContext,
                       QgsMarkerSymbol, QgsLineSymbol, QgsFillSymbol, QgsSingleSymbolRenderer,
                       QgsCategorizedSymbolRenderer, QgsRendererCategory, QgsSymbol, QgsProperty)

from .form_catalog import TITLES
from .project_resources import resource_path
from .spatialite import EDITION


# La copie locale est contrôlée avant utilisation, sans accès au dépôt commun.
def _load_charter():
    for line in resource_path("charter.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256(resource_path(name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Empreinte cartographique incorrecte : {name}")
    return json.loads(resource_path("charter.json").read_text())


CHARTER = _load_charter()
STYLES = {family["id"]: family for family in CHARTER["families"] if EDITION in family["editions"]}


def first_part(family, geometry=None):
    styles = STYLES[family]["styles"]
    style = styles[geometry] if geometry else next(iter(styles.values()))
    return next(iter(style["symbols"].values()))["parts"][0]


def family_color(family):
    part = first_part(family)
    if part["kind"] == "markers_along_line":
        part = part["symbol"]["parts"][0]
    return (part.get("fill") or part["stroke"])["rgb"] if part["kind"] == "marker" else part["stroke"]["rgb"]


GROUPS = tuple((group["label"], tuple((family, None if group["label"] == "Contexte territorial"
                                     else family_color(family))
                                    for family in group["families"] if family in STYLES)
               or (("osm", None),)) for group in CHARTER["legend"]["groups"])
FAMILIES = {family: (group, index, color) for group, members in GROUPS
            for index, (family, color) in enumerate(members)}
COMPONENTS = dict(GROUPS[2][1])
SINGLE_LAYERS = {"equipements_mesure", "cheminements"}
ROOT_EXTENTS = ("systemes", "ah")
GEOMETRY_ORDER = {"Point": 0, "Line": 1, "Polygon": 2}
RENDER_ORDER = {(family, level["geometry"]): index
                for index, level in enumerate(reversed(CHARTER["render_order"]["levels"]))
                for family in level.get("families", ()) if family in STYLES}
GROUP_NAMES = {"Patrimoine secondaire": "Composants du patrimoine", "Patrimoine structurant": "Digues",
               "Contexte territorial": "Territoire", "Fonds cartographiques": "Fonds de carte",
               "Prestations": "Prestations terrain"}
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


def _rgba(color):
    return ",".join(str(int(color["rgb"][i:i + 2], 16)) for i in (1, 3, 5)) + "," + str(round(color["alpha"] * 255))


def charter_symbol(family, geometry, part, *, dark=False, urgency=None):
    stroke = urgency["line"] if urgency else _rgba(part["stroke"])
    backgrounds = CHARTER["backgrounds"]
    if family in backgrounds["dark_context"]:
        stroke = backgrounds["dark_context" if dark else "light_context"][family]
    if geometry == "Point":
        return QgsMarkerSymbol.createSimple({"name": part["shape"], "size": str(part["size"]["value"]),
            "color": urgency["fill"] if urgency else _rgba(part["fill"]),
            "outline_color": urgency["stroke"] if urgency else _rgba(part["stroke"]),
            "outline_width": str(part["stroke_width"]["value"]), "joinstyle": "round"})
    width = part["stroke_width"]["value"]
    pattern = part["pattern"]
    if geometry == "Line":
        props = {"line_color": stroke, "line_width": str(width), "line_style": pattern,
                 "capstyle": "round", "joinstyle": "round"}
        symbol = QgsLineSymbol.createSimple(props)
        halo = backgrounds["halo"]
        if family in halo["for_families"]:
            casing = QgsLineSymbol.createSimple(dict(props, line_color=halo["dark" if dark else "light"],
                                                      line_width=str(width + halo["line_mm"])))
            symbol.insertSymbolLayer(0, casing.symbolLayer(0).clone())
        return symbol
    fill = part.get("fill")
    if fill and urgency:
        fill = dict(fill, rgb=urgency["fill"])
    props = {"color": _rgba(fill) if fill else "0,0,0,0", "style": "solid" if fill else "no",
             "outline_color": stroke, "outline_width": str(width), "outline_style": pattern, "joinstyle": "round"}
    symbol = QgsFillSymbol.createSimple(props)
    halo = backgrounds["dark_polygon_halo"]
    if dark and family in halo["families"]:
        casing = QgsFillSymbol.createSimple(dict(props, style="no", outline_color=halo["color"],
                                                  outline_width=str(width + halo["width_mm"])))
        symbol.insertSymbolLayer(0, casing.symbolLayer(0).clone())
    return symbol


def _renderer(family, geometry, *, dark=False, urgency_expression=None, status_expression=None, terrain=False):
    style = STYLES[family]["styles"][geometry]
    def symbol(part, urgency=None):
        result = charter_symbol(family, geometry, part, dark=dark, urgency=urgency)
        if terrain and family == "prestations":
            result.setDataDefinedProperty(QgsSymbol.Property.Opacity,
                QgsProperty.fromExpression('CASE WHEN "verrou" IS NULL THEN 100 ELSE 55 END'))
        return result
    if urgency_expression:
        categories = [QgsRendererCategory(state["id"], symbol(first_part(family, geometry), state), state["label"])
                      for state in CHARTER["urgency"]["states"]]
        renderer = QgsCategorizedSymbolRenderer(urgency_expression, categories)
    elif style["classification"]["categories"]:
        categories = [QgsRendererCategory(category["value"], symbol(style["symbols"][category["symbol"]]["parts"][0]),
                                          category["label"]) for category in style["classification"]["categories"]]
        renderer = QgsCategorizedSymbolRenderer(status_expression or style["classification"]["field"], categories)
    else:
        renderer = QgsSingleSymbolRenderer(symbol(first_part(family, geometry)))
    document = QDomDocument()
    document.appendChild(renderer.save(document, QgsReadWriteContext()))
    xml = ET.fromstring(document.toString())
    # QGIS attribue des UUID aléatoires aux couches de symboles. Ils ne sont
    # référencés par aucun autre objet dans ces symboles simples.
    for part in xml.iter("layer"):
        part.attrib.pop("id", None)
    for category in xml.findall("categories/category"):
        key = f"gemapi-cartography/{family}/{geometry}/{dark}/{category.get('value')}"
        category.set("uuid", "{" + str(uuid5(NAMESPACE_URL, key)) + "}")
    # Qt ordonne les attributs des QDomElement par hachage : stabiliser leur
    # sérialisation pour que les deux constructions produisent le même TAR.
    for node in xml.iter():
        node.attrib = dict(sorted(node.attrib.items()))
    return xml


def _replace(layer, element):
    old = layer.find(element.tag)
    if old is not None:
        layer.remove(old)
    layer.append(element)


def _style_variant(manager, layer, name, renderer, *, dark=False, label_color=None):
    entry = ET.SubElement(manager, "map-layer-style", name=name)
    style = ET.SubElement(entry, "qgis", styleCategories="Symbology|Labeling", labelsEnabled=layer.get("labelsEnabled", "0"))
    style.append(renderer)
    labels = layer.find("labeling")
    if labels is not None:
        labels = deepcopy(labels)
        if dark:
            if label_color is None:
                for text in labels.iter("text-style"):
                    text.set("textColor", "255,255,255,255")
            channels = [int(label_color[index:index + 2], 16) for index in (1, 3, 5)] if label_color else []
            dark_label = channels and sum(channel * weight for channel, weight in zip(channels, (.21, .72, .07))) < 92
            for buffer in labels.iter("text-buffer"):
                buffer.set("bufferColor", "255,255,255,255" if dark_label else "38,50,56,255")
        style.append(labels)


def _labels(layer, spec):
    layer.set("labelsEnabled", str(int(spec["enabled"])))
    if not spec["enabled"]:
        for old in layer.findall("labeling"):
            layer.remove(old)
        return
    labeling = layer.find("labeling")
    if labeling is None or labeling.find("settings") is None:
        labeling = ET.Element("labeling", type="simple")
        ET.SubElement(labeling, "settings")
        _replace(layer, labeling)
    settings = labeling.find("settings")
    text = settings.find("text-style")
    if text is None:
        text = ET.SubElement(settings, "text-style")
    text.attrib.update(fieldName=spec["field_or_expression"], isExpression=str(int(spec["expression"])),
                       fontSize=spec["font_size"], fontSizeUnit=spec["font_unit"])
    if "font_family" in spec:
        text.attrib.update(fontFamily=spec["font_family"], fontWeight=str(spec["font_weight"]), namedStyle="")
        families = ET.Element("families")
        for fallback in spec["font_fallbacks"]:
            ET.SubElement(families, "family", name=fallback)
        _replace(text, families)
    if "color" in spec:
        text.set("textColor", _rgba(dict(rgb=spec["color"], alpha=1)))
    buffer = text.find("text-buffer")
    if buffer is None:
        buffer = ET.SubElement(text, "text-buffer")
    buffer.attrib.update(spec["buffer"])
    rendering = settings.find("rendering")
    if rendering is None:
        rendering = ET.SubElement(settings, "rendering")
    rendering.attrib.update(spec["scale_visibility"])
    if "placement" in spec:
        placement = settings.find("placement")
        if placement is None:
            placement = ET.SubElement(settings, "placement")
        values = {"around_point": Qgis.LabelPlacement.OrderedPositionsAroundPoint,
                  "line": Qgis.LabelPlacement.Line, "polygon": Qgis.LabelPlacement.Horizontal}
        placement.set("placement", str(int(values[spec["placement"]])))


def _restyle(layer, family, color, terrain, *, urgency_expression=None, status_expression=None):
    geometry = layer.get("geometry")
    if geometry not in STYLES[family]["styles"]:
        return
    style = STYLES[family]["styles"][geometry]
    if family == "troncons_virtuels":
        _sector_style(layer, layer.find("renderer-v2"), _rgba(dict(rgb=color, alpha=1)), terrain)
        return
    if family == "contour_administratif":
        return  # Le rouge et les caractéristiques natives sont validés.
    layer.set("hasScaleBasedVisibilityFlag", str(int(style["scale_visibility"])))
    layer.set("minScale", style["min_scale"])
    layer.set("maxScale", style["max_scale"])
    _labels(layer, style["labels"])
    opacity = ET.Element("layerOpacity")
    opacity.text = str(style["opacity"])
    _replace(layer, opacity)
    generic = _renderer(family, geometry, status_expression=status_expression, terrain=terrain)
    thematic_default = terrain and urgency_expression is not None
    default_name = "Par urgence" if thematic_default else "Standard"
    if terrain and family == "desordres" and urgency_expression is None:
        default_name = "Standard — historique potentiellement partiel"
    current = (_renderer(family, geometry, urgency_expression=urgency_expression, terrain=True)
               if thematic_default else generic)
    _replace(layer, current)
    manager = ET.Element("map-layer-style-manager", current=default_name)
    ET.SubElement(manager, "map-layer-style", name=default_name)
    _style_variant(manager, layer, "Carte sombre", _renderer(family, geometry, dark=True,
                   status_expression=status_expression, terrain=terrain), dark=True,
                   label_color=style["labels"].get("color"))
    if thematic_default:
        _style_variant(manager, layer, "Standard", generic)
    if urgency_expression:
        if not thematic_default:
            _style_variant(manager, layer, "Par urgence", _renderer(family, geometry,
                           urgency_expression=urgency_expression, terrain=terrain))
        _style_variant(manager, layer, "Par urgence — carte sombre", _renderer(family, geometry, dark=True,
                       urgency_expression=urgency_expression, terrain=terrain), dark=True)
    _replace(layer, manager)


def _layer_id(root, table, terrain):
    for layer in root.findall("projectlayers/maplayer"):
        source = layer.findtext("datasource", "")
        if terrain and source.partition("|layername=")[2].split("|", 1)[0] == table:
            return layer.findtext("id")
        if not terrain and layer.findtext("provider") == "spatialite" and QgsDataSourceUri(source).table() == table:
            return layer.findtext("id")
    raise ValueError(f"Source de classification cartographique manquante : {table}")


def _urgency_expression(layer_id, terrain):
    filter_expression = ('"famille"=\'desordres\' AND "parent_id"' if terrain else '"desordre_id"')
    # L'ordre lexicographique du jour inversé puis de l'UUID reproduit l'ordre SQL canonique.
    return (f"coalesce(array_first(aggregate(layer:='{layer_id}', aggregate:='array_agg', "
            f'expression:="urgence_id", filter:={filter_expression}=attribute(@parent, \'id\'), '
            'order_by:=lpad(to_string(99999999-to_int(replace("date_observation", \'-\', \'\'))),8,\'0\') || "id")), '
            "'sans-observation')")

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


def apply_charter(root, *, terrain=False, complete_history=False):
    """Réordonner les couches métier tout en gardant les sources et les formulaires."""
    tree = root.find("layer-tree-group")
    urgency = (_urgency_expression(_layer_id(root, "p_observations_100" if terrain else "observations", terrain), terrain)
               if not terrain or complete_history else None)
    status = (f"attribute(get_feature('{_layer_id(root, 'collecte_prestations', True)}', 'id', \"id\"), 'statut_id')"
              if terrain else None)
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
            if dimension != 3:
                _restyle(layer, family, FAMILIES[family][2], terrain,
                         urgency_expression=urgency if family == "desordres" else None,
                         status_expression=status if family == "prestations" else None)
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
        background_group = tree.find("layer-tree-group[@name='Fonds cartographiques']")
        if raster_group is not None and background_group is not None:
            tree.remove(raster_group)
            tree.insert(list(tree).index(background_group), raster_group)
    order = tree.find("custom-order")
    if order is None:
        order = ET.SubElement(tree, "custom-order")
    order.clear()
    ids = [node.get("id") for node in tree.iter("layer-tree-layer")]
    managed = {key: RENDER_ORDER[(family, layer.get("geometry"))]
               for key, (family, layer) in layers.items() if (family, layer.get("geometry")) in RENDER_ORDER}
    # La légende est normalement l'ordre de rendu. Une éventuelle exception
    # déclarée dans le contrat modifie uniquement l'ordre des couches gérées.
    ranked = [key for key in ids if key in managed]
    ordered = sorted(ranked, key=managed.__getitem__)
    order.set("enabled", str(int(ranked != ordered)))
    replacement = iter(ordered)
    for key in ids:
        ET.SubElement(order, "item").text = next(replacement) if key in managed else key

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


def charter_archive(source, destination, *, terrain=False, roots_only=False, complete_history=False):
    """Écrire un nouveau QGZ en conservant tous les membres autres que le QGS."""
    with ZipFile(source) as archive:
        members = archive.infolist()
        document, = [info for info in members if Path(info.filename).suffix == ".qgs"]
        xml = archive.read(document)
        root = ET.fromstring(xml)
        if roots_only:
            spatialize_roots(root)
        else:
            apply_charter(root, terrain=terrain, complete_history=complete_history)
            if not terrain:
                sector_map_source(root)
        with destination.open("xb") as stream, ZipFile(stream, "w") as output:
            output.comment = archive.comment
            for info in members:
                data = (xml.split(b"<qgis", 1)[0] + ET.tostring(root, encoding="utf-8")
                        if info is document else archive.read(info))
                output.writestr(info, data)
