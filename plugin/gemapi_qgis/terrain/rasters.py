"""Préparation de rasters locaux consultatifs, indépendamment des données métier."""
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
import re
from time import perf_counter
from xml.etree import ElementTree as ET

from osgeo import gdal
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsCsException, QgsGeometry,
                       QgsMapLayer, QgsPointXY, QgsProject, QgsRasterLayer, QgsRasterRange)

from .heritage import id_filter
from .scope import PATRIMONY, SHAPES, TRONCONS, region_for, walk
from ..cartography import ROOT_EXTENTS

GROUP = 'Rasters complémentaires'
STYLE = QgsMapLayer.Symbology | QgsMapLayer.Rendering
TIFF = {'.tif', '.tiff'}
# Noms produits par le constructeur, indépendants du chemin et du nom d'origine.
RASTER_FILE = re.compile(r'rasters/(?:raster-[0-9]{6,}\.vrt|tiles/tuile-[0-9]{6,}\.tif)(?:\.aux\.xml|\.ovr|\.msk)?')
RASTER_DIRS = {'rasters', 'rasters/tiles'}


@dataclass(frozen=True)
class Request:
    path: Path
    name: str
    style: str = ''
    nodata: tuple = ()


@dataclass(frozen=True)
class Tile:
    path: Path
    size: int
    modified: int
    name: str


@dataclass(frozen=True)
class Layer:
    name: str
    file: str
    style: str
    vrt: bytes | None
    diagnostic: str
    nodata: tuple = ()


@dataclass(frozen=True)
class Plan:
    tiles: tuple
    layers: tuple
    warnings: tuple
    footprint: bytes
    buffer_m: int

    @property
    def size(self):
        return sum(tile.size for tile in self.tiles) + sum(len(layer.vrt or b'') for layer in self.layers)

    def summary(self):
        return '\n'.join((f'Rasters embarqués · {len(self.layers)}',
                          f'Fichiers GeoTIFF distincts · {len(self.tiles)} ({self.size / 1048576:.2f} Mio hors compression ZIP)',
                          *(f'{layer.name} · {layer.diagnostic}' for layer in self.layers),
                          *self.warnings,
                          'Couverture géométrique des fenêtres disponibles, sans analyse des pixels NoData.'))


def candidates(project):
    """Les seules sources locales GDAL proposées lors de la préparation."""
    return [layer for layer in project.layerTreeRoot().layerOrder()
            if isinstance(layer, QgsRasterLayer) and layer.providerType() == 'gdal'
            and Path(layer.source()).suffix.lower() in TIFF | {'.vrt'}
            and Path(layer.source()).is_file()]


def snapshot(layer):
    if not layer.isValid() or layer.dataProvider() is None:
        raise ValueError(f'{layer.name()} · source raster invalide.')
    doc = QDomDocument()
    error = layer.exportNamedStyle(doc, categories=STYLE)
    if error:
        raise ValueError(f'{layer.name()} · rendu non exportable : {error}')
    provider = layer.dataProvider()
    nodata = tuple((provider.useSourceNoDataValue(band),
                    tuple((str(r.min()), str(r.max()), r.bounds()) for r in provider.userNoDataValues(band)))
                   for band in range(1, provider.bandCount() + 1))
    return Request(Path(layer.source()).resolve(), layer.name(), doc.toString(), nodata)


def geometry(wkb):
    result = QgsGeometry()
    if wkb:
        result.fromWkb(bytes(wkb))
    return result


def union(shapes):
    return QgsGeometry.unaryUnion(shapes) if shapes else QgsGeometry()


def footprint(db, selection, scope, srid):
    """Références explicites seulement, sans remontée vers un parent ajouté."""
    if selection and (selection.communes or selection.extent):
        region = region_for(db, selection, srid)
        return geometry(db.execute('SELECT AsBinary(?)', (region,)).fetchone()[0]), ()
    if selection is None:
        # Les cours d'eau génériques de contexte n'étendent pas une mission complète.
        keys = set()
        # BEGIN GEMAPI
        keys.update(('milieux_naturels', uid) for uid, in db.execute('SELECT id FROM milieux_naturels'))
        # END GEMAPI
        for family in ROOT_EXTENTS:
            keys.update((family, uid) for uid, in db.execute(f'SELECT id FROM {family}'))
    else:
        keys = set(scope.selected)
        # Un descendant sélectionné ne déclenche jamais l'emprise de son ancêtre.
        if selection.descendants:
            links = {}
            for parent, pid, family, uid in db.execute('SELECT * FROM v_liens_patrimoine'):
                if family in PATRIMONY:
                    links.setdefault((parent, pid), set()).add((family, uid))
            keys.update(walk({key for key in scope.selected if key[0] not in ROOT_EXTENTS}, links) & scope.descendants)
    shapes, warnings = [], []
    for family in sorted({family for family, _ in keys}):
        if family not in ROOT_EXTENTS and family not in SHAPES:
            continue
        field = 'geom' if family in ROOT_EXTENTS else SHAPES[family]
        table = TRONCONS if family == 'troncons_virtuels' else family
        clause, args = id_filter(uid for name, uid in keys if name == family)
        for title, wkb in db.execute(f'SELECT designation,AsBinary({field}) FROM {table} WHERE {clause} ORDER BY id', args):
            if wkb:
                shapes.append(geometry(wkb))
            else:
                warnings.append(f'{title} · géométrie absente, exclue du périmètre raster.')
    return union(shapes), tuple(warnings)


# Sous-ensemble déclaratif du VRT GDAL. Aucun code, fichier annexe, source distante,
# VRT imbriqué, transformation ou fonction de pixels ne peut y être introduit.
CHILDREN = {
    'VRTDataset': {'SRS', 'GeoTransform', 'VRTRasterBand', 'Metadata'},
    'VRTRasterBand': {'NoDataValue', 'ColorInterp', 'ColorTable', 'CategoryNames', 'Scale', 'Offset',
                      'UnitType', 'Description', 'Metadata', 'SimpleSource', 'ComplexSource'},
    'SimpleSource': {'SourceFilename', 'SourceBand', 'SourceProperties', 'SrcRect', 'DstRect', 'Resampling'},
    'ComplexSource': {'SourceFilename', 'SourceBand', 'SourceProperties', 'SrcRect', 'DstRect', 'Resampling',
                      'NODATA', 'ScaleOffset', 'ScaleRatio', 'LUT', 'UseMaskBand', 'ColorTableComponent'},
    'ColorTable': {'Entry'}, 'CategoryNames': {'Category'}, 'Metadata': {'MDI'},
}
ATTRIBUTES = {
    'VRTDataset': {'rasterXSize', 'rasterYSize'}, 'VRTRasterBand': {'dataType', 'band'},
    'SRS': {'dataAxisToSRSAxisMapping', 'coordinateEpoch'}, 'SourceFilename': {'relativeToVRT'},
    'SimpleSource': {'resampling'}, 'ComplexSource': {'resampling'},
    'SourceProperties': {'RasterXSize', 'RasterYSize', 'DataType', 'BlockXSize', 'BlockYSize'},
    'SrcRect': {'xOff', 'yOff', 'xSize', 'ySize'}, 'DstRect': {'xOff', 'yOff', 'xSize', 'ySize'},
    'Entry': {'c1', 'c2', 'c3', 'c4'}, 'Metadata': {'domain'}, 'MDI': {'key'},
}


def vrt_tree(path):
    raw = path.read_text(encoding='utf-8-sig')
    if re.search(r'<!\s*(DOCTYPE|ENTITY)', raw, re.I):
        raise ValueError('Déclaration XML externe interdite dans le VRT.')
    root = ET.fromstring(raw)
    if root.tag != 'VRTDataset' or not root.findall('VRTRasterBand'):
        raise ValueError('Seules les mosaïques VRT déclaratives sont prises en charge.')
    for node in root.iter():
        if set(node.attrib) - ATTRIBUTES.get(node.tag, set()) or any(
                child.tag not in CHILDREN.get(node.tag, set()) for child in node):
            raise ValueError(f'Configuration VRT non prise en charge : {node.tag}.')
    for parent in (root, *root.findall('VRTRasterBand')):
        for metadata in parent.findall('Metadata'):
            if metadata.get('domain', '') not in ('', 'IMAGE_STRUCTURE', 'lidar_hd_2026'):
                raise ValueError('Domaine de métadonnées VRT non pris en charge.')
            # Les métadonnées descriptives peuvent porter des chemins de bibliothèque.
            parent.remove(metadata)
    return root


def local_source(path, node):
    name = node.text or ''
    if not name or name.lower().startswith('/vsi') or '://' in name or node.get('relativeToVRT') not in ('0', '1'):
        raise ValueError('Source VRT non locale ou référence invalide.')
    source = Path(name)
    if node.get('relativeToVRT') == '1':
        if source.is_absolute():
            raise ValueError('Référence VRT relative incohérente.')
        source = path.parent / source
    elif not source.is_absolute():
        raise ValueError('Référence VRT absolue incohérente.')
    if source.suffix.lower() not in TIFF or (':' in name and not source.drive):
        raise ValueError('Les sources d’un VRT doivent être des GeoTIFF locaux autonomes.')
    resolved = source.resolve()
    if str(resolved).lower().startswith('/vsi'):
        raise ValueError('Chemin virtuel GDAL interdit.')
    return resolved


def statistics_only(path):
    """Les caches de statistiques GDAL ne changent ni valeurs ni géoréférencement."""
    root = ET.parse(path).getroot()
    if root.tag != 'PAMDataset' or root.attrib:
        return False
    for band in root:
        if band.tag != 'PAMRasterBand' or set(band.attrib) != {'band'}:
            return False
        for metadata in band:
            if metadata.tag != 'Metadata' or metadata.attrib:
                return False
            if any(item.tag != 'MDI' or set(item.attrib) != {'key'}
                   or not item.get('key', '').startswith('STATISTICS_') or len(item)
                   for item in metadata):
                return False
    return True


def auxiliary_statistics(source, path):
    return path == Path(str(source) + '.aux.xml') and statistics_only(path)


def inspect_tiff(path):
    if not path.is_file() or str(path).lower().startswith('/vsi'):
        raise OSError('GeoTIFF local absent.')
    ds = gdal.OpenEx(str(path), gdal.OF_RASTER | gdal.OF_READONLY, allowed_drivers=['GTiff'])
    if ds is None or any(other != path and not auxiliary_statistics(path, other)
                         for other in (Path(name).resolve() for name in (ds.GetFileList() or ()))):
        raise ValueError('GeoTIFF non autonome ou illisible (fichiers annexes éventuels).')
    return ds.RasterXSize, ds.RasterYSize, ds.RasterCount, ds.GetGeoTransform(), ds.GetProjection()


def rect(node, width, height):
    values = tuple(float(node.get(key, 'nan')) for key in ('xOff', 'yOff', 'xSize', 'ySize')) if node is not None else (0., 0., width, height)
    x, y, w, h = values
    if not all(map(isfinite, values)) or min(x, y) < 0 or min(w, h) <= 0 or x+w > width+1e-7 or y+h > height+1e-7:
        raise ValueError('Fenêtre raster hors domaine ou non prise en charge.')
    return values


def polygon(transform, window):
    x, y, w, h = window
    points = [QgsPointXY(transform[0]+u*transform[1]+v*transform[2], transform[3]+u*transform[4]+v*transform[5])
              for u, v in ((x,y), (x+w,y), (x+w,y+h), (x,y+h), (x,y))]
    result = QgsGeometry.fromPolygonXY([points])
    if not result.isGeosValid() or result.area() <= 0:
        raise ValueError('Géoréférencement raster invalide.')
    return result


def transformed(shape, storage, wkt):
    crs = QgsCoordinateReferenceSystem.fromWkt(wkt or '')
    if not crs.isValid():
        raise ValueError('SCR raster absent ou invalide.')
    value = QgsGeometry(shape)
    if storage != crs and value.transform(QgsCoordinateTransform(storage, crs, QgsProject.instance())) != 0:
        raise ValueError('Transformation du périmètre raster impossible.')
    return value


def coverage(shape, buffered, available):
    if available.isEmpty() or not available.intersects(shape):
        return 'absence de couverture du patrimoine' if not available.intersects(buffered) else 'tampon seul couvert partiellement'
    if not shape.difference(available).isEmpty():
        return 'patrimoine partiellement couvert'
    if not buffered.difference(available).isEmpty():
        return 'patrimoine couvert, tampon partiel'
    return 'patrimoine et tampon couverts'


def analyse(db, selection, scope, srid, requests, buffer_m=25, progress=None, timings=None):
    if not 0 <= buffer_m <= 100:
        raise ValueError('Tampon raster entre 0 et 100 mètres attendu.')
    started = perf_counter()
    original, absent = footprint(db, selection, scope, srid)
    if original.isEmpty():
        return Plan((), (), (*absent, 'Aucune géométrie exploitable pour les rasters.'), b'', buffer_m)
    buffered = original.buffer(buffer_m, 8) if buffer_m else original
    if buffered.isEmpty():
        raise ValueError('Le tampon raster est vide ou invalide.')
    if timings is not None:
        timings['emprise_raster'] = perf_counter() - started
    started = perf_counter()
    storage = QgsCoordinateReferenceSystem.fromEpsgId(srid)
    tiles, layers, warnings = {}, [], list(absent)
    inspected = {}

    def tile(path):
        if path not in tiles:
            stat = path.stat()
            if (stat.st_size, stat.st_mtime_ns) != inspected[path][1]:
                raise ValueError('Une tuile a changé pendant l’analyse.')
            tiles[path] = Tile(path, stat.st_size, stat.st_mtime_ns, f'tuile-{len(tiles)+1:06}.tif')
        return tiles[path]

    def dataset(path):
        if path not in inspected:
            before = path.stat()
            info = inspect_tiff(path)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError('Une tuile a changé pendant l’analyse.')
            inspected[path] = info, (after.st_size, after.st_mtime_ns)
        return inspected[path][0]

    for request in requests:
        if progress:
            progress('Analyse raster · ' + request.name)
        retained = set(tiles)
        try:
            if request.path.suffix.lower() in TIFF:
                w, h, _, transform, projection = dataset(request.path)
                area = polygon(transform, (0, 0, w, h))
                shape, target = (transformed(g, storage, projection) for g in (original, buffered))
                if not area.intersects(target):
                    warnings.append(f'{request.name} · aucune couverture, raster omis.')
                    continue
                entry = tile(request.path)
                layers.append(Layer(request.name, 'tiles/' + entry.name, request.style, None,
                                    f'copie intégrale, {coverage(shape, target, area)}', request.nodata))
                continue
            if request.path.suffix.lower() != '.vrt':
                raise ValueError('Format raster non pris en charge.')
            aux = Path(str(request.path) + '.aux.xml')
            if aux.exists() and not auxiliary_statistics(request.path, aux):
                raise ValueError('Métadonnées auxiliaires VRT non prises en charge.')
            root = vrt_tree(request.path)
            width, height = (int(root.get(key, 0)) for key in ('rasterXSize', 'rasterYSize'))
            if min(width, height) <= 0:
                raise ValueError('Dimensions VRT invalides.')
            transform = tuple(float(v) for v in root.findtext('GeoTransform', '').split(','))
            if len(transform) != 6 or not all(map(isfinite, transform)):
                raise ValueError('Géoréférencement VRT non affine.')
            shape, target = (transformed(g, storage, root.findtext('SRS')) for g in (original, buffered))
            available, needed, missing, used = None, set(), set(), set()
            for band in root.findall('VRTRasterBand'):
                windows = []
                removed = False
                for count, node in enumerate(tuple(band)):
                    if node.tag not in ('SimpleSource', 'ComplexSource'):
                        continue
                    if progress and count % 32 == 0:
                        progress('Sélection des tuiles raster')
                    filename = node.find('SourceFilename')
                    if filename is None or len(node.findall('SourceFilename')) != 1:
                        raise ValueError('Source VRT indéterminée.')
                    path = local_source(request.path, filename)
                    if node.find('SrcRect') is None or node.find('DstRect') is None:
                        raise ValueError('Fenêtres source et destination explicites requises.')
                    area = polygon(transform, rect(node.find('DstRect'), width, height))
                    if not area.intersects(target):
                        removed = True
                        band.remove(node)
                        continue
                    needed.add(path)
                    if progress:
                        progress('Sélection des tuiles raster')
                    try:
                        w, h, bands, _, _ = dataset(path)
                    except (OSError, ValueError, RuntimeError) as error:
                        if path not in missing and len(missing) < 3:
                            warnings.append(f'{request.name} · tuile {path.name} indisponible : {error}')
                        missing.add(path)
                        removed = True
                        band.remove(node)
                        continue
                    index = int(node.findtext('SourceBand', '1'))
                    if not 1 <= index <= bands:
                        raise ValueError('Bande source VRT invalide.')
                    rect(node.find('SrcRect'), w, h)
                    entry = tile(path)
                    filename.text = 'tiles/' + entry.name
                    filename.set('relativeToVRT', '1')
                    used.add(path)
                    windows.append(area)
                if removed and band.find('NoDataValue') is None:
                    raise ValueError('VRT sans NoData explicite : la sélection changerait la transparence.')
                current = union(windows)
                available = current if available is None else available.intersection(current)
            if not used:
                warnings.append(f'{request.name} · aucune tuile disponible sur le périmètre ({len(missing)} manquante(s)).')
                continue
            layers.append(Layer(request.name, f'raster-{len(layers)+1:06}.vrt', request.style,
                                ET.tostring(root, encoding='utf-8', xml_declaration=True),
                                f'{len(used)}/{len(needed)} tuiles disponibles, {len(missing)} manquante(s), '
                                f'{coverage(shape, target, available)}', request.nodata))
        except (ValueError, RuntimeError, OSError, ET.ParseError, OverflowError, QgsCsException) as error:
            for path in set(tiles) - retained:
                del tiles[path]
            warnings.append(f'{request.name} · raster omis : {error}')
    plan = Plan(tuple(tiles.values()), tuple(layers), tuple(warnings), bytes(buffered.asWkb()), buffer_m)
    if timings is not None:
        timings['selection_rasters'] = perf_counter() - started
        started = perf_counter()
        plan.size
        timings['estimation_rasters'] = perf_counter() - started
    return plan


def materialize(folder, plan, progress=None, timings=None):
    if not plan.layers:
        return ()
    root = folder / 'rasters'
    (root / 'tiles').mkdir(parents=True)
    started = perf_counter()
    for tile in plan.tiles:
        def unchanged():
            stat = tile.path.stat()
            return (stat.st_size, stat.st_mtime_ns) == (tile.size, tile.modified)
        if not unchanged():
            raise ValueError('Une source raster a changé depuis l’aperçu.')
        with tile.path.open('rb') as src, (root / 'tiles' / tile.name).open('xb') as dest:
            while block := src.read(4 << 20):
                if progress:
                    progress('Copie des tuiles raster')
                dest.write(block)
            if dest.tell() != tile.size or not unchanged():
                raise ValueError('Une source raster a changé pendant sa copie.')
    if timings is not None:
        timings['copie_tuiles'] = perf_counter() - started
    started = perf_counter()
    for layer in plan.layers:
        if layer.vrt:
            if progress:
                progress('Écriture des VRT portables')
            (root / layer.file).write_bytes(layer.vrt)
    if timings is not None:
        timings['ecriture_vrt'] = perf_counter() - started
    return plan.layers


def add_to_project(project, tree, folder, layers):
    if not layers:
        return
    group = tree.addGroup(GROUP)
    for item in layers:
        layer = QgsRasterLayer(str(folder / 'rasters' / item.file), item.name, 'gdal')
        if not layer.isValid():
            raise ValueError(f'Raster terrain invalide : {item.name}.')
        if item.style:
            doc = QDomDocument()
            if not doc.setContent(item.style)[0]:
                raise ValueError('Style raster illisible.')
            ok, error = layer.importNamedStyle(doc, STYLE)
            if not ok:
                raise ValueError(f'Style raster non chargé : {error}')
        for band, (use_source, ranges) in enumerate(item.nodata, 1):
            # Les parties absentes d’une mosaïque sélectionnée restent transparentes.
            layer.dataProvider().setUseSourceNoDataValue(band, use_source or item.vrt is not None)
            layer.dataProvider().setUserNoDataValue(band, [QgsRasterRange(float(low), float(high), bounds)
                                                           for low, high, bounds in ranges])
        layer.setFlags(layer.flags() & ~(QgsMapLayer.Identifiable | QgsMapLayer.Searchable))
        project.addMapLayer(layer, False)
        group.addLayer(layer)
