"""Mises en page A3 natives et synchronisation des périmètres patrimoniaux."""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from xml.etree import ElementTree as ET

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QFont
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (
    Qgis, QgsCoordinateReferenceSystem, QgsDataSourceUri,
    QgsLayoutItem, QgsLayoutItemLabel, QgsLayoutItemLegend, QgsLayoutItemMap, QgsLayoutItemPage, QgsLayoutItemPicture,
    QgsLayoutItemScaleBar, QgsLayoutMeasurement, QgsLayoutPoint, QgsLayoutSize,
    QgsMapLayer, QgsMapLayerLegendUtils, QgsPathResolver, QgsPrintLayout, QgsReadWriteContext, QgsRectangle, QgsSymbolLayerUtils, QgsVectorLayer,
)

from .cartography import COMPONENTS, FAMILIES, GROUPS, sector_database
from .form_catalog import TITLES
from .project_context import layer_path
from .record import TARGETS
from .session_data import business_table
from .spatialite import EDITION, connect, installed_srid


# La filiation des racines sans géométrie est déterminée par les enfants directs.
STRUCTURING = {
    'digues': ('systemes', 'systeme_endiguement_id'),
    'ah_sections': ('ah', 'ah_id'),
    'ah_ouvrage': ('ah', 'ah_id'),
    'ah_stockage': ('ah', 'ah_id'),
    # BEGIN GEMAPI
    'milieux_naturels': (None, None),
    # END GEMAPI
}
TRIGGERS = set(STRUCTURING) | {'systemes', 'ah'}
PREFIX = 'patrimoine/layout/'
PRINT_DIKE_ID = 'patrimoine_digues_impression'
TERRITORIES = {
    'systemes': TITLES['systemes'],
    'ah': TITLES['ah'],
    'ensemble': 'Systèmes d’endiguement et aménagements hydrauliques',
}


@dataclass(frozen=True)
class Scope:
    key: str
    title: str
    bounds: tuple
    members: tuple

    def signature(self, srid, layers):
        return sha256(repr((self, srid, layers)).encode()).hexdigest()


def scopes(db):
    """Lire les seuls structurants, avec leurs emprises dans le SCR de stockage."""
    groups = defaultdict(list)
    titles = {}
    result = []
    for family, (root, parent) in STRUCTURING.items():
        field = TARGETS[family].geometry
        parent_columns = f', t.{parent}, p.designation' if root else ', NULL, NULL'
        join = f' JOIN {root} p ON p.id=t.{parent}' if root else ''
        for uid, name, xmin, ymin, xmax, ymax, parent_id, parent_name in db.execute(
                f'SELECT t.id,t.designation,MbrMinX(t.{field}),MbrMinY(t.{field}),'
                f'MbrMaxX(t.{field}),MbrMaxY(t.{field}){parent_columns}'
                f' FROM {family} t{join} ORDER BY t.id'):
            bounds = (xmin, ymin, xmax, ymax)
            if not all(v is not None and isfinite(v) for v in bounds) or xmax < xmin or ymax < ymin:
                continue
            key = f'{family}/{uid}'
            member = (key, parent_id, bounds)
            if root:
                group = f'{root}/{parent_id}'
                titles[group] = f'{TITLES[root]} — {parent_name}'
                for key in (group, f'territoire/{root}', 'territoire/ensemble'):
                    groups[key].append(member)
            else:
                result.append(Scope(key, f'{TITLES[family]} — {name}', bounds, (member,)))
    for key, title in TERRITORIES.items():
        titles[f'territoire/{key}'] = title
    for key, members in groups.items():
        bounds = [member[2] for member in members]
        union = (min(v[0] for v in bounds), min(v[1] for v in bounds),
                 max(v[2] for v in bounds), max(v[3] for v in bounds))
        result.append(Scope(key, titles[key], union, tuple(members)))
    return sorted(result, key=lambda scope: scope.key)


def family_of(layer, project, path):
    if layer.providerType() == 'wms' and 'tile.openstreetmap.org/' in layer.source():
        return 'osm'
    if layer_path(layer, project) != path:
        return None
    if layer.providerType() == 'virtual' and sector_database(layer.source()):
        return 'troncons_virtuels'
    if layer.providerType() == 'spatialite' and layer.isSpatial():
        return business_table(QgsDataSourceUri(layer.source()))
    return None


def map_layers(project, path):
    """Figer la liste et l'ordre, conserver les sources et les styles vivants."""
    order = {title: rank for rank, (title, _) in enumerate(GROUPS)}
    layers = []
    from .project_context import canonical_layer
    for layer in project.layerTreeRoot().layerOrder():
        if not layer.isValid() or not canonical_layer(layer, project, path):
            continue
        family = family_of(layer, project, path)
        if family in FAMILIES and family != 'prestations':
            group, rank, _ = FAMILIES[family]
            geometry = int(layer.geometryType()) if layer.type() == Qgis.LayerType.Vector else 3
            layers.append((order[group], rank, geometry, layer.id(), family, layer))
    return [(family, layer) for _, _, _, _, family, layer in sorted(layers)]


def printing_layers(project, path, layers):
    """La limite de visibilité de la couche Digues s'applique avant les styles
    de carte de QGIS. Une source native privée, en lecture seule, assure le
    rendu à toutes les échelles, sans modifier l'arbre des couches métier.
    """
    result = []
    for family, layer in layers:
        if family == 'digues' and layer.hasScaleBasedVisibility():
            private = project.mapLayer(PRINT_DIKE_ID)
            if private is None:
                options = QgsVectorLayer.LayerOptions()
                options.forceReadOnly = True
                private = QgsVectorLayer(f'{path}|layername=digues',
                                         'Digues (mise en page)', 'ogr', options)
                if not private.isValid():
                    raise ValueError('La couche privée de mise en page des digues est indisponible.')
                private.setId(PRINT_DIKE_ID)
                private.setReadOnly(True)
                private.setFlags(QgsMapLayer.Private)
                private.setRenderer(layer.renderer().clone())
                elevation = private.elevationProperties()
                original = layer.elevationProperties()
                elevation.setProfileLineSymbol(original.profileLineSymbol().clone())
                elevation.setProfileFillSymbol(original.profileFillSymbol().clone())
                elevation.setProfileMarkerSymbol(original.profileMarkerSymbol().clone())
                if layer.labeling() is not None:
                    private.setLabeling(layer.labeling().clone())
                    private.setLabelsEnabled(layer.labelsEnabled())
                project.addMapLayer(private, False)
            elif (not private.isValid() or private.providerType() != 'ogr'
                  or layer_path(private, project) != path or private.source().partition('|')[2] != 'layername=digues'
                  or not private.readOnly()
                  or not private.flags() & QgsMapLayer.Private):
                raise ValueError('La couche privée de mise en page ne correspond pas à la base active.')
            layer = private
        result.append((family, layer))
    return result


def managed(layout):
    """Une copie renommée est personnelle, même si elle hérite des propriétés."""
    return (layout.customProperty(PREFIX + 'edition') == EDITION and
            layout.name() == layout.customProperty(PREFIX + 'name') and
            bool(layout.customProperty(PREFIX + 'key')))


def place(layout, item, identifier, x, y, width, height):
    layout.addLayoutItem(item)
    item.setId(identifier)
    item.attemptMove(QgsLayoutPoint(x, y))
    item.attemptResize(QgsLayoutSize(width, height))
    return item


def legend_item(layout, map_item, layers, width, top, height, portrait):
    legend = QgsLayoutItemLegend(layout)
    legend.setTitle('')
    legend.setAutoUpdateModel(False)
    root = legend.model().rootGroup()
    root.removeAllChildren()
    grouped = defaultdict(list)
    for family, layer in layers:
        if family != 'osm':
            grouped[family].append(layer)
    dimensions = {Qgis.GeometryType.Point: 'Points', Qgis.GeometryType.Line: 'Lignes',
                  Qgis.GeometryType.Polygon: 'Surfaces'}
    for family, members in grouped.items():
        group = root.addGroup(TITLES.get(family, members[0].name())) if len(members) > 1 else root
        for layer in members:
            node = group.addLayer(layer)
            if layer.id() == PRINT_DIKE_ID:
                QgsMapLayerLegendUtils.setLegendNodeUserLabel(node, 0, TITLES[family])
                node.setCustomProperty("legend/title-label", TITLES[family])
            if len(members) > 1:
                node.setUseLayerName(False)
                node.setName(dimensions.get(layer.geometryType(), layer.name()))
                node.setCustomProperty("legend/title-label", node.name())
                QgsMapLayerLegendUtils.setLegendNodeUserLabel(node, 0, node.name())
    legend.setLinkedMap(map_item)
    legend.setLegendFilterByMapEnabled(True)
    legend.setColumnCount(3 if portrait else 4)
    legend.setSplitLayer(False)
    legend.setColumnSpace(5)
    legend.setEqualColumnWidth(True)
    legend.setBoxSpace(1)
    legend.setSymbolWidth(7)
    legend.setSymbolHeight(3)
    for style in (Qgis.LegendComponent.Title, Qgis.LegendComponent.Group, Qgis.LegendComponent.Subgroup,
                  Qgis.LegendComponent.Symbol, Qgis.LegendComponent.SymbolLabel):
        font = QFont('DejaVu Sans', 9)
        font.setBold(style == Qgis.LegendComponent.Group)
        legend.setStyleFont(style, font)
        legend.setStyleMargin(style, 0.6)
    # Le filtre spatial natif évolue avec les couches, y compris après création
    # d’un nouveau désordre d’une dimension encore absente du périmètre.
    legend.setResizeToContents(False)
    place(layout, legend, 'Légende', 10.5, top, width - 1, height)
    return legend


def context_styles(layers):
    # Atténuer le contexte dans cette seule carte. Les styles généraux du
    # projet et les symboles patrimoniaux restent ceux de la charte.
    overrides = {}
    for family, layer in layers:
        is_context = FAMILIES[family][2] is None or family == "cours_eau"
        if not is_context and family != "ah_sections" and not layer.hasScaleBasedVisibility():
            continue
        doc = QDomDocument()
        layer.exportNamedStyle(doc, QgsReadWriteContext(),
                               QgsMapLayer.Symbology | QgsMapLayer.Rendering | QgsMapLayer.Labeling)
        xml = ET.fromstring(doc.toString())
        if not is_context:
            xml.set("hasScaleBasedVisibilityFlag", "0")
        if family == "ah_sections" and layer.fields().indexOf("etat_reference") < 0:
            # Le modèle 923 ne possède plus l’ancien état de référence.
            # Garder le symbole familial de la charte dans la carte imprimée.
            renderer = xml.find("renderer-v2")
            if renderer is not None and renderer.get("type") == "RuleRenderer":
                renderer.set("type", "singleSymbol")
                renderer.remove(renderer.find("rules"))
                symbols = renderer.find("symbols")
                for symbol in list(symbols)[1:]:
                    symbols.remove(symbol)
        opacity = xml.find("layerOpacity")
        if is_context and opacity is not None:
            opacity.text = "0.28"
        raster = xml.find("./pipe/rasterrenderer")
        if raster is not None:
            raster.set("opacity", "0.25")
        overrides[layer.id()] = ET.tostring(xml, encoding="unicode")
    return overrides


def page_geometry(scope):
    xmin, ymin, xmax, ymax = scope.bounds
    portrait = ymax - ymin > xmax - xmin
    width, height = (277, 400) if portrait else (400, 277)
    footer = 91 if portrait else 83
    map_height = height - 23 - footer
    return portrait, width, height, map_height, footer


def framed_extent(scope):
    xmin, ymin, xmax, ymax = scope.bounds
    bounds = QgsRectangle(xmin, ymin, xmax, ymax)
    bounds.grow(max(20, 0.06 * max(xmax - xmin, ymax - ymin)))
    return bounds


def official_items(scope):
    portrait, width, height, map_height, footer = page_geometry(scope)
    return official_positions(width, map_height, footer)


def official_positions(width, map_height, footer):
    return {
        'Titre': (10.5, 10.5, width - 25, 20),
        'Carte': (10.5, 32, width - 1, map_height),
        'Nord': (10 + width - 19, 10.5, 18, 20),
        'Légende': (10.5, 49 + map_height, width - 1, footer - 28),
        'Attribution': (width - 112, 33 + map_height, 121, 8),
        'Échelle': (10.5, 33 + map_height, None, None),
    }


def update_layout(layout, scope, name, signature):
    """Recalage du cadre natif en préservant les objets graphiques personnalisés."""
    portrait, width, height, _, _ = page_geometry(scope)
    page = layout.pageCollection().pages()[0]
    old_size = page.pageSize()
    old_width, old_height = old_size.width() - 20, old_size.height() - 20
    # Une réorientation automatique ne doit pas repositionner un cadre
    # personnalisé, ni convertir une composition personnelle multipage.
    old_footer = 91 if old_height > old_width else 83
    old_positions = official_positions(old_width, old_height - 23 - old_footer, old_footer)
    def standard_frame(identifier, dimensions):
        item = layout.itemById(identifier)
        if item is None:
            return identifier == 'Attribution'
        x, y, w, h = dimensions
        position, size = item.positionWithUnits(), item.sizeWithUnits()
        return (abs(position.x() - x) < .1 and abs(position.y() - y) < .1
                and (identifier == 'Légende' or w is None or abs(size.width() - w) < .1)
                and (identifier == 'Légende' or h is None or abs(size.height() - h) < .1))

    items = [item.id() for item in layout.items() if isinstance(item, QgsLayoutItem)
             and not isinstance(item, QgsLayoutItemPage)]
    standard = (layout.pageCollection().pageCount() == 1
                and (old_width, old_height) in ((277, 400), (400, 277))
                and len(items) == len(set(items)) and set(items) <= old_positions.keys()
                and all(standard_frame(key, dimensions) for key, dimensions in old_positions.items()))
    if standard and (old_width, old_height) != (width, height):
        page.setPageSize(QgsLayoutSize(width + 20, height + 20))
        for identifier, (x, y, w, h) in official_items(scope).items():
            item = layout.itemById(identifier)
            if item is not None:
                item.attemptMove(QgsLayoutPoint(x, y))
                if w is not None:
                    item.attemptResize(QgsLayoutSize(w, h))
        legend = layout.itemById('Légende')
        if isinstance(legend, QgsLayoutItemLegend):
            legend.setColumnCount(3 if portrait else 4)
    frame = layout.itemById('Carte')
    if isinstance(frame, QgsLayoutItemMap):
        frame.zoomToExtent(framed_extent(scope))
    title = layout.itemById('Titre')
    if isinstance(title, QgsLayoutItemLabel) and title.text() == layout.customProperty(PREFIX + 'title'):
        title.setText(scope.title)
        font = title.font()
        while title.sizeForText().width() > title.sizeWithUnits().width() and font.pointSize() > 10:
            font.setPointSize(font.pointSize() - 1)
            title.setFont(font)
    layout.setName(name)
    layout.setCustomProperty(PREFIX + 'name', name)
    layout.setCustomProperty(PREFIX + 'title', scope.title)
    layout.setCustomProperty(PREFIX + 'signature', signature)
    layout.refresh()


def make_layout(project, scope, crs, layers, name, signature, overrides):
    portrait, width, height, map_height, footer = page_geometry(scope)
    positions = official_items(scope)
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(name)
    layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(width + 20, height + 20))
    for key, value in (('key', scope.key), ('name', name), ('edition', EDITION), ('signature', signature), ('title', scope.title)):
        layout.setCustomProperty(PREFIX + key, value)

    title = QgsLayoutItemLabel(layout)
    title.setText(scope.title)
    font = QFont('DejaVu Sans', 20, QFont.Bold)
    title.setFont(font)
    title.setVAlign(Qt.AlignVCenter)
    title.setMargin(0)
    place(layout, title, 'Titre', *positions['Titre'])
    while title.sizeForText().width() > width - 25 and font.pointSize() > 10:
        font.setPointSize(font.pointSize() - 1)
        title.setFont(font)

    map_item = QgsLayoutItemMap(layout)
    # Espace réservé à la légende complète, même après de nouvelles saisies.
    place(layout, map_item, 'Carte', *positions['Carte'])
    map_item.setCrs(crs)
    map_item.setLayers([layer for _, layer in layers])
    map_item.setKeepLayerSet(True)
    map_item.setLayerStyleOverrides(overrides)
    map_item.setKeepLayerStyles(True)
    map_item.zoomToExtent(framed_extent(scope))
    map_item.setFrameEnabled(True)
    map_item.setFrameStrokeWidth(QgsLayoutMeasurement(0.2))
    layout.setReferenceMap(map_item)

    north = QgsLayoutItemPicture(layout)
    place(layout, north, 'Nord', *positions['Nord'])
    north.setLinkedMap(map_item)
    north.setNorthMode(QgsLayoutItemPicture.TrueNorth)
    north.setPicturePath(QgsSymbolLayerUtils.svgSymbolNameToPath(
        'arrows/NorthArrow_04.svg', QgsPathResolver()))

    scale = QgsLayoutItemScaleBar(layout)
    scale.setLinkedMap(map_item)
    scale.applyDefaultSize()
    scale.setStyle('Single Box')
    scale.setNumberOfSegments(2)
    scale.setNumberOfSegmentsLeft(0)
    scale.setSegmentSizeMode(Qgis.ScaleBarSegmentSizeMode.FitWidth)
    scale.setMinimumBarWidth(35)
    scale.setMaximumBarWidth(70)
    scale.setFont(QFont('DejaVu Sans', 9))
    scale.setHeight(2)
    scale.setLabelBarSpace(1)
    layout.addLayoutItem(scale)
    scale.setId('Échelle')
    scale.attemptMove(QgsLayoutPoint(10.5, 33 + map_height))
    scale.attemptResize(QgsLayoutSize(90, 15))

    if any(family == 'osm' for family, _ in layers):
        credits = QgsLayoutItemLabel(layout)
        credits.setText('© les contributeurs OpenStreetMap')
        credits.setFont(QFont('DejaVu Sans', 8))
        credits.setHAlign(Qt.AlignRight)
        place(layout, credits, 'Attribution', *positions['Attribution'])
    legend_item(layout, map_item, layers, width, 49 + map_height, footer - 28, portrait)
    return layout


def refresh_content(project, path, tables):
    """Les vues effectives peuvent changer sans édition directe de leur couche."""
    if not tables.intersection(TRIGGERS | set(COMPONENTS) | {'desordres', 'observations', 'troncons_virtuels'}):
        return
    for layer in project.mapLayers().values():
        family = family_of(layer, project, path)
        if family in ('desordres', 'troncons_virtuels') or layer.id() == PRINT_DIKE_ID:
            if not layer.isEditable():
                layer.reload()
                layer.updateExtents(True)
                layer.triggerRepaint()


def synchronize(project, path, *, restore=False):
    """Comparer les périmètres validés, remplacer uniquement les cartes concernées."""
    with closing(connect(path, readonly=True)) as db:
        db.execute('BEGIN')
        wanted = scopes(db)
        srid = installed_srid(db)
    layers = map_layers(project, path)
    crs = QgsCoordinateReferenceSystem.fromEpsgId(srid)
    manager = project.layoutManager()
    existing = {layout.customProperty(PREFIX + 'key'): layout
                for layout in manager.printLayouts() if managed(layout)}
    if not restore and not existing and any(project.layerIsEmbedded(layer.id()) for _, layer in layers):
        return
    if wanted:
        layers = printing_layers(project, path, layers)
    keys = {scope.key for scope in wanted}
    for key in existing.keys() - keys:
        manager.removeLayout(existing[key])
        project.setDirty(True)
    layer_ids = tuple(layer.id() for _, layer in layers)
    overrides = None
    for scope in wanted:
        old = existing.get(scope.key)
        signature = scope.signature(srid, layer_ids)
        if old is not None and not restore and old.customProperty(PREFIX + 'signature') == signature:
            continue
        name = scope.title
        suffix = 2
        while (other := manager.layoutByName(name)) is not None and other is not old:
            name = f'{scope.title} ({suffix})'
            suffix += 1
        if old is not None and not restore:
            update_layout(old, scope, name, signature)
            project.setDirty(True)
            continue
        if overrides is None:
            overrides = context_styles(layers)
        replacement = make_layout(project, scope, crs, layers, name, signature, overrides)
        if old is not None:
            manager.removeLayout(old)
        if not manager.addLayout(replacement):
            raise ValueError(f'Impossible d’ajouter la mise en page {name}.')
