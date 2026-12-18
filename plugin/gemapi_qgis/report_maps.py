"""Isolated QGIS layout maps for prestation locations (no project edits)."""

import json
import hashlib
from time import perf_counter
from urllib.request import urlopen
from .perf import measure
from .crs import EPSG_2154, qualified_business_crs
from .record import TARGETS
from .cartography import FAMILIES, GROUPS, GEOMETRY_ORDER
from .report_data import business_label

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
            "name": "circle", "color": color, "outline_color": "white",
            "outline_width": "0.5", "size": "4.5" if own else "3"})
    elif kind == QgsWkbTypes.LineGeometry:
        symbol = QgsLineSymbol.createSimple({
            "line_color": color, "line_width": "1.1" if own else "0.65",
            "line_style": "dash" if family == "troncons_virtuels" else "solid"})
    else:
        symbol = QgsFillSymbol.createSimple({
            "style": "no", "outline_color": color,
            "outline_width": "0.9" if own else "0.55",
            "outline_style": "dash" if family == "troncons_virtuels" else "solid"})
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.setCustomProperty("report/family", family)
    return layer


def layer_order(layer):
    group, rank, _color = FAMILIES[layer.customProperty("report/family")]
    return (next(i for i, (name, _) in enumerate(GROUPS) if name == group),
            rank, GEOMETRY_ORDER[QgsWkbTypes.geometryDisplayString(layer.geometryType())])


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
