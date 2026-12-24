"""Isolated QGIS layout maps for prestation locations (no project edits)."""

import json
import hashlib
from time import perf_counter
from urllib.request import urlopen
from .perf import measure
from .crs import EPSG_2154, qualified_business_crs
from .record import TARGETS
from .cartography import FAMILIES, GROUPS, GEOMETRY_ORDER, polygon_fill, STYLES, first_part, RENDER_ORDER
from .report_data import business_label
from .report_orientation import optimize

from qgis.PyQt.QtGui import QColor
from qgis.core import (
    QgsCoordinateReferenceSystem, QgsDataSourceUri,
    QgsFeature, QgsFillSymbol, QgsGeometry, QgsLineSymbol, QgsMapBoxGlStyleConverter,
    QgsMarkerSymbol, QgsRasterLayer, QgsRectangle, QgsSingleSymbolRenderer,
    QgsVectorLayer, QgsVectorTileLayer, QgsWkbTypes, QgsNetworkAccessManager,
)


MARGIN_METERS = 75
MAP_WIDTH_MM = 277
MAP_HEIGHT_MM = 60
MIN_REPORT_MAP_SCALE_DENOMINATOR = 7500
# Les clichés JSON antérieurs à 0.8.14 proviennent exclusivement du modèle Lambert-93.
def record_srid(record):
    return qualified_business_crs(record.get("storage_srid", EPSG_2154.srid)).srid


IGN_STYLE = "https://data.geopf.fr/annexes/ressources/vectorTiles/styles/PLAN.IGN/epure.json"
IGN_TILES = "https://data.geopf.fr/tms/1.0.0/PLAN.IGN/{z}/{x}/{y}.pbf"
IGN_WMS = "https://data.geopf.fr/wms-r"


class IgnNetworkProbe:
    """Count QGIS IGN requests during PDF export without logging their URLs."""

    def __init__(self):
        self.manager = None
        self.pending = {}
        self.durations = []
        self.started = 0
        self.request_fingerprints = set()
        self.repeated = 0

    def __enter__(self):
        self.manager = QgsNetworkAccessManager.instance()
        self.manager.requestCreated.connect(self._created)
        self.manager.finished.connect(self._finished)
        return self

    def __exit__(self, *_):
        self.manager.requestCreated.disconnect(self._created)
        self.manager.finished.disconnect(self._finished)
        from .perf import _log
        _log(f"pdf.ign.qgis_requests started={self.started} finished={len(self.durations)} "
             f"pending={len(self.pending)} unique={len(self.request_fingerprints)} "
             f"repeated={self.repeated} summed_ms={sum(self.durations):.2f}")

    def _created(self, params):
        if params.request().url().host().lower() == "data.geopf.fr":
            self.started += 1
            self.pending[params.requestId()] = perf_counter()
            fingerprint = hashlib.sha256(
                params.request().url().toString().encode("utf-8")).digest()
            if fingerprint in self.request_fingerprints:
                self.repeated += 1
            self.request_fingerprints.add(fingerprint)

    def _finished(self, reply):
        started = self.pending.pop(reply.requestId(), None)
        if started is not None:
            self.durations.append((perf_counter() - started) * 1000)


def fit_extent(rect, ratio=MAP_WIDTH_MM / MAP_HEIGHT_MM):
    """Expand a rectangle to the map aspect ratio without cropping it."""
    width = max(rect.width(), 1)
    height = max(rect.height(), 1)
    x, y = rect.center().x(), rect.center().y()
    if width / height < ratio:
        width = height * ratio
    else:
        height = width / ratio
    return QgsRectangle(x - width / 2, y - height / 2,
                        x + width / 2, y + height / 2)


def apply_minimum_report_scale(map_item):
    """Widen overly detailed views around their center without changing the map frame."""
    if map_item.scale() < MIN_REPORT_MAP_SCALE_DENOMINATOR:
        map_item.setScale(MIN_REPORT_MAP_SCALE_DENOMINATOR)


def background(kind):
    """Create a standalone IGN layer once per export; failure means no basemap."""
    try:
        if kind == "epure":
            with measure("pdf.ign.style_fetch"):
                with urlopen(IGN_STYLE, timeout=6) as response:
                    style = json.load(response)
            uri = QgsDataSourceUri()
            uri.setParam("type", "xyz")
            uri.setParam("url", IGN_TILES)
            layer = QgsVectorTileLayer(bytes(uri.encodedUri()).decode(), "IGN Plan Épuré")
            converter = QgsMapBoxGlStyleConverter()
            if not layer.isValid() or converter.convert(style) != QgsMapBoxGlStyleConverter.Success:
                return None
            layer.setRenderer(converter.renderer())
            if converter.labeling():
                layer.setLabeling(converter.labeling())
            return layer
        if kind == "ortho":
            check = IGN_WMS + "?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities"
            with measure("pdf.ign.capabilities_fetch"):
                with urlopen(check, timeout=6) as response:
                    response.read(1)
            uri = ("crs=EPSG:3857&format=image/jpeg&layers=ORTHOIMAGERY.ORTHOPHOTOS"
                   "&styles=normal&url=" + IGN_WMS)
            layer = QgsRasterLayer(uri, "IGN Orthophotographies", "wms")
            return layer if layer.isValid() else None
    except Exception:
        return None
    return None


def location(record):
    """Conserver l’emprise enregistrée et les rattachements visibles dans son cadrage."""
    references = record.get("reference_geometries") or []
    own = record.get("own_wkt")
    own_extent = QgsGeometry.fromWkt(own).boundingBox() if own else None
    if own_extent is not None:
        own_extent.grow(MARGIN_METERS)
    seen = set()
    result = [(own, "propre", "Emprise enregistrée", "prestations")] if own else []
    for reference in references:
        family = reference["famille"]
        if not reference.get("direct", True) or family not in TARGETS:
            continue
        key = (family, reference.get("objet_id"))
        wkt = reference.get("wkt")
        if key in seen or not wkt:
            continue
        seen.add(key)
        if own_extent is not None and not QgsGeometry.fromWkt(wkt).boundingBox().intersects(own_extent):
            continue
        result.append((wkt, "reference", business_label(reference.get("nom") or TARGETS[family].label), family))
    return result


def dimensional_sources(sources):
    """Décomposer les collections sans union ni perte de géométrie."""
    def parts(geometry):
        if QgsWkbTypes.flatType(geometry.wkbType()) == QgsWkbTypes.GeometryCollection:
            for child in geometry.asGeometryCollection():
                yield from parts(child)
        else:
            yield geometry
    for wkt, kind, label, family in sources:
        for geometry in parts(QgsGeometry.fromWkt(wkt)):
            yield geometry.asWkt(), kind, label, family


def overlay_layer(shapes, family, own, srid, label):
    wkb = shapes[0].wkbType()
    layer = QgsVectorLayer(QgsWkbTypes.displayString(wkb) + f"?crs=EPSG:{srid}", label, "memory")
    if not layer.isValid():
        raise ValueError("Couche cartographique temporaire invalide.")
    features = []
    for shape in shapes:
        feature = QgsFeature()
        feature.setGeometry(shape)
        features.append(feature)
    if not layer.dataProvider().addFeatures(features)[0]:
        raise RuntimeError("Géométrie non ajoutée à la carte.")
    color = FAMILIES[family][2]
    kind = QgsWkbTypes.geometryType(wkb)
    if kind == QgsWkbTypes.PointGeometry:
        symbol = QgsMarkerSymbol.createSimple({
            "name": (first_part(family, "Point")["shape"] if "Point" in STYLES[family]["styles"] else "circle"),
            "color": color, "outline_color": "white",
            "outline_width": "0.5", "size": "4.5" if own else "3"})
    elif kind == QgsWkbTypes.LineGeometry:
        pattern = (first_part(family, "Line").get("pattern", "solid")
                   if "Line" in STYLES[family]["styles"] else "solid")
        symbol = QgsLineSymbol.createSimple({
            "line_color": color, "line_width": "1.1" if own else "0.65",
            "line_style": "dash" if family == "troncons_virtuels" else pattern})
    else:
        properties = polygon_fill(color)
        pattern = "solid"
        if "Polygon" in STYLES[family]["styles"]:
            part = first_part(family, "Polygon")
            pattern = part["pattern"]
            fill = part.get("fill")
            if fill is None:
                properties["style"] = "no"
            else:
                properties["color"] = properties["color"].rsplit(",", 1)[0] + "," + str(round(fill["alpha"] * 255))
        symbol = QgsFillSymbol.createSimple({
            **properties,
            "outline_width": "0.9" if own else "0.55",
            "outline_style": pattern})
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.setCustomProperty("report/family", family)
    return layer


def layer_order(layer):
    group, rank, _color = FAMILIES[layer.customProperty("report/family")]
    geometry = QgsWkbTypes.geometryDisplayString(layer.geometryType())
    # Le rang de famille reste une solution pour un dessin de contexte exceptionnel.
    return (next(i for i, (name, _) in enumerate(GROUPS) if name == group), rank,
            RENDER_ORDER.get((layer.customProperty("report/family"), geometry), GEOMETRY_ORDER[geometry]))


def map_legend(layers):
    """Symboles et libellés des familles réellement présentes sur la carte."""
    rows = {}
    glyphs = {"Point": "●", "Line": "━", "Polygon": "□"}
    for layer in layers:
        family = layer.customProperty("report/family")
        name = {"prestations": "Prestations", "desordres": "Désordres"}.get(family)
        if name is None:
            name = TARGETS[family].label
        color = FAMILIES[family][2]
        glyph = glyphs[QgsWkbTypes.geometryDisplayString(layer.geometryType())]
        entry = rows.setdefault(family, (name, color, []))
        if glyph not in entry[2]:
            entry[2].append(glyph)
    return list(rows.values())


def location_layers(record, map_ratio=MAP_WIDTH_MM / MAP_HEIGHT_MM, *, sources=None,
                    frame_own_geometry=False):
    """Construire les couches temporaires dans l’ordre canonique."""
    if sources is None:
        sources = location(record)
        frame_own_geometry = bool(record.get("own_wkt"))
    if not sources:
        return [], None, "Aucune géométrie localisable."
    layers = []
    extent_data = None
    for wkt, kind, label, family in dimensional_sources(sources):
        geometry = QgsGeometry.fromWkt(wkt)
        if geometry.isNull() or geometry.isEmpty():
            continue
        bounds = geometry.boundingBox()
        if extent_data is None:
            extent_data = QgsRectangle(bounds)
        elif not frame_own_geometry or kind == "propre":
            extent_data.combineExtentWith(bounds)
        layers.append(overlay_layer([geometry], family, kind == "propre",
                                    record_srid(record), label))
    if not layers or extent_data is None:
        return [], None, "Aucune géométrie localisable."
    extent_data.grow(MARGIN_METERS)
    layers.sort(key=layer_order)
    return layers, fit_extent(extent_data, map_ratio), "; ".join(label for _, _, label, _ in sources)


def target_points(records, *, disorder=False):
    """Sommets des emprises métier, indépendamment des couches de référence."""
    for record in records:
        if record.get("own_wkt"):
            shapes = [record["own_wkt"]]
        elif disorder:
            shapes = [record.get("parent_wkt")]
        else:
            shapes = [wkt for wkt, _, _, _ in location(record)]
        for wkt in shapes:
            if wkt:
                geometry = QgsGeometry.fromWkt(wkt)
                yield from ((point.x(), point.y()) for point in geometry.vertices())


def orient_map(item, records, *, disorder=False):
    """Configurer le seul cadre final, en appliquant les marges et le seuil 02A."""
    points = list(target_points(records, disorder=disorder))
    if not points:
        return None
    size = item.sizeWithUnits()
    north, fit, diagnostic = optimize(points, size.width(), size.height(),
                                      minimum_scale=MIN_REPORT_MAP_SCALE_DENOMINATOR)
    cx, cy = fit.center_x, fit.center_y
    item.zoomToExtent(QgsRectangle(cx-fit.width/2, cy-fit.height/2,
                                   cx+fit.width/2, cy+fit.height/2))
    item.setMapRotation(fit.angle)
    return dict(angle=fit.angle, north_scale=north.denominator,
                gain=north.denominator/fit.denominator, **diagnostic)


def map_decorations(layout, item, x, y, width, source):
    """Échelle et nord vrai liés au cadre, dans la bande hors carte."""
    from pathlib import Path
    from math import floor, log10
    from qgis.core import (QgsApplication, QgsLayoutItemPicture, QgsLayoutItemScaleBar,
                           QgsLayoutPoint, QgsLayoutSize, QgsBasicNumericFormat, Qgis)
    from qgis.PyQt.QtGui import QFont
    from .report_pdf import _label, GRAY
    bar = QgsLayoutItemScaleBar(layout)
    bar.setStyle("Single Box")
    bar.setLinkedMap(item)
    bar.setUnits(Qgis.DistanceUnit.Meters)
    target = max(item.extent().width()/6, 1)
    factor = 10 ** floor(log10(target))
    distance = max(k * factor for k in (1, 2, 5) if k * factor <= target)
    bar.setUnitsPerSegment(distance)
    bar.setNumberOfSegments(1)
    bar.setNumberOfSegmentsLeft(0)
    bar.setUnitLabel("m")
    bar.setHeight(1.5)
    bar.setFont(QFont("Liberation Sans", 7))
    fmt = QgsBasicNumericFormat()
    fmt.setShowThousandsSeparator(True)
    fmt.setThousandsSeparator(" ")
    fmt.setDecimalSeparator(",")
    fmt.setNumberDecimalPlaces(0)
    bar.setNumericFormat(fmt)
    layout.addLayoutItem(bar)
    bar.attemptMove(QgsLayoutPoint(x, y))
    _label(layout, source, x+width/3, y+1, 2*width/3-14, 6, 7, GRAY)
    path = next((Path(p)/"arrows/NorthArrow_04.svg" for p in QgsApplication.svgPaths()
                 if (Path(p)/"arrows/NorthArrow_04.svg").is_file()), None)
    if path:
        arrow = QgsLayoutItemPicture(layout)
        layout.addLayoutItem(arrow)
        arrow.attemptMove(QgsLayoutPoint(x+width-14, y))
        arrow.attemptResize(QgsLayoutSize(8, 8))
        arrow.setPicturePath(str(path))
        arrow.setResizeMode(QgsLayoutItemPicture.Zoom)
        arrow.setLinkedMap(item)
        arrow.setNorthMode(QgsLayoutItemPicture.TrueNorth)
        _label(layout, "N", x+width-5, y+1, 5, 6, 8, GRAY, True)
    return y+9

def rasterize_report_maps(layout, map_items, directory, offset, total, progress):
    """Rendre chaque cadre final une fois, maintenir les objets liés au cadre."""
    from pathlib import Path
    from qgis.PyQt.QtGui import QImageWriter
    from qgis.core import QgsLayoutExporter, QgsLayoutItemPicture
    from .perf import ENABLED, _log

    exporter = QgsLayoutExporter(layout)
    for index, map_item in enumerate(map_items):
        started = perf_counter() if ENABLED else None
        image = exporter.renderRegionToImage(map_item.sceneBoundingRect(), dpi=150)
        if image.isNull():
            raise RuntimeError("Rendu de la carte IGN impossible.")
        path = Path(directory) / f"carte-{offset + index:03d}.jpg"
        writer = QImageWriter(str(path), b"jpg")
        writer.setQuality(85)
        if not writer.write(image):
            raise RuntimeError("Écriture de la carte IGN impossible.")
        picture = QgsLayoutItemPicture(layout)
        picture.setPicturePath(str(path))
        picture.setResizeMode(QgsLayoutItemPicture.Stretch)
        layout.addLayoutItem(picture)
        picture.attemptMove(map_item.positionWithUnits())
        picture.attemptResize(map_item.sizeWithUnits())
        map_item.setVisible(False)
        if ENABLED:
            _log(f"pdf.synthetic.map_render index={offset + index + 1} "
                 f"total_ms={(perf_counter() - started) * 1000:.2f} "
                 f"jpeg_bytes={path.stat().st_size}")
        if progress:
            progress("Rendu cartographique", offset + index + 1, total)
