"""Assembler le gabarit QGIS dans le SCR de la base."""
from contextlib import closing
from copy import deepcopy
from io import BytesIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5
import re
import sqlite3
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from qgis.PyQt.QtCore import QLocale
from qgis.PyQt.QtGui import QFont
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (Qgis, QgsApplication, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
                       QgsCoordinateTransformContext, QgsDataSourceUri, QgsPathResolver,
                       QgsProject, QgsReadWriteContext, QgsRectangle, QgsVectorTileLayer)

from .cartography import CHARTER, apply_charter, sector_database, sector_map_source, sector_source, spatialize_roots
from .crs import EPSG_2154
from .project_resources import resource_path
from .form_layout import configure
from .spatialite import EDITION, connect, installed_srid


IGN_BACKGROUND_ORDER = ('plan_ign_epure', 'plan_ign_raster', 'orthophotographies_ign')
IGN_BACKGROUND_IDS = frozenset(IGN_BACKGROUND_ORDER)
OSM_ID = 'OSM_Standard_26b7e24e_b975_4c5f_8f3d_cac8f4186859'
OSM_URL = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
OSM_CREDIT = '© les contributeurs d’OpenStreetMap'
OSM_LICENSE = 'https://www.openstreetmap.org/copyright'


def desktop_osm(layer, node):
    """Configurer le fond hérité sans modifier son identité ni sa source."""
    layer.find('layername').text = 'OpenStreetMap'
    attribution = layer.find('attribution')
    attribution.set('href', OSM_LICENSE)
    attribution.text = OSM_CREDIT
    layer.find('resourceMetadata/rights').text = f'{OSM_CREDIT} · {OSM_LICENSE}'
    node.attrib.update(name='OpenStreetMap', checked='Qt::Unchecked')


def osm_credit(root):
    properties = root.find('properties')
    if properties.find('CopyrightLabel') is not None:
        return False
    decoration = ET.SubElement(properties, 'CopyrightLabel')
    ET.SubElement(decoration, 'Enabled', type='bool').text = 'true'
    ET.SubElement(decoration, 'Label', type='QString').text = (
        f"[% if(is_layer_visible('{OSM_ID}'), '{OSM_CREDIT} · {OSM_LICENSE}', '') %]")
    ET.SubElement(decoration, 'MarginH', type='int').text = '2'
    ET.SubElement(decoration, 'MarginV', type='int').text = '2'
    return True


def _project_extent(db, crs):
    bounds = None
    for table, field in db.execute("SELECT f_table_name,f_geometry_column FROM geometry_columns "
                                   "WHERE f_table_name != '_qgis_types'"):
        table = '"' + table.replace('"', '""') + '"'
        field = '"' + field.replace('"', '""') + '"'
        row = db.execute(f"SELECT min(MbrMinX({field})),min(MbrMinY({field})),"
                         f"max(MbrMaxX({field})),max(MbrMaxY({field})) FROM {table}").fetchone()
        if row[0] is not None:
            if bounds is None:
                bounds = QgsRectangle(*row)
            else:
                bounds.combineExtentWith(QgsRectangle(*row))
    if bounds is None:
        transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"), crs,
                                           QgsCoordinateTransformContext())
        return transform.transformBoundingBox(crs.bounds())
    bounds.grow(max(25, .05 * max(bounds.width(), bounds.height())))
    return bounds


def _personal_project(root, db, srid, relative):
    crs = QgsCoordinateReferenceSystem.fromEpsgId(srid)
    if not crs.isValid():
        raise ValueError(f"Définition EPSG:{srid} indisponible dans QGIS")
    doc = QDomDocument()
    element = doc.createElement("crs")
    doc.appendChild(element)
    crs.writeXml(element, doc)
    descriptor = ET.fromstring(doc.toString()).find('spatialrefsys')
    extent = _project_extent(db, crs)
    coordinates = dict(xmin=str(extent.xMinimum()), xmax=str(extent.xMaximum()),
                       ymin=str(extent.yMinimum()), ymax=str(extent.yMaximum()))
    for key, value in coordinates.items():
        root.find(f"mapcanvas/extent/{key}").text = value
    root.find("ProjectViewSettings/DefaultViewExtent").attrib.update(coordinates)
    for frame in root.findall("Layouts/Layout/LayoutItem/Extent"):
        frame.attrib.update(coordinates)
    for layer in root.findall("projectlayers/maplayer"):
        if layer.findtext("provider") == "spatialite":
            for tag in ("extent", "wgs84extent", "resourceMetadata/extent/spatial"):
                for cached in layer.findall(tag):
                    parent = layer.find(tag.rpartition("/")[0]) if "/" in tag else layer
                    parent.remove(cached)

    # QGIS échappe le nom du fichier. Garder les autres paramètres tels quels,
    # y compris l’ordre des pragmas répétés des groupes transactionnels.
    db_uri = QgsDataSourceUri()
    db_uri.setDatabase(relative)
    encoded_db = db_uri.connectionInfo(False)
    placeholder = "dbname='@BASE_RELATIVE@'"

    def update_uri(value):
        if not value.startswith(placeholder) or QgsDataSourceUri(value).database() != "@BASE_RELATIVE@":
            raise ValueError("Source du gabarit inattendue")
        return encoded_db + value[len(placeholder):]

    for node in root.iter():
        old = node.find("spatialrefsys")
        if old is not None and old.findtext("authid") == EPSG_2154.code:
            index = list(node).index(old)
            node.remove(old)
            node.insert(index, deepcopy(descriptor))
        if node.text and "@BASE_RELATIVE@" in node.text:
            node.text = update_uri(node.text)
        for key, value in list(node.attrib.items()):
            if "@BASE_RELATIVE@" in value:
                node.set(key, update_uri(value))


def complete_template(root):
    """Décliner les couches du gabarit commun avant configuration depuis le catalogue."""
    family = 'ouvrages_particuliers'
    lookup = 'types_ouvrage_particulier'
    references = (('nature_id', 'natures_reseau', 'Natures de réseau'),
                  ('service_id', 'services_reseau', 'Services de réseau'),
                  ('implantation_id', 'implantations_reseau', 'Implantations de réseau'))

    def variant(element, reference):
        field, table, title = reference
        xml = ET.tostring(element, encoding='unicode')
        xml = xml.replace(lookup, table).replace('Types ouvrage particulier', title)
        xml = xml.replace(family, 'reseaux_equipements').replace('Ouvrages particuliers', 'Réseaux et équipements')
        xml = xml.replace('ouvrage_particulier_id', 'reseau_equipement_id')
        return ET.fromstring(xml.replace('type_id', field))

    layers = root.find('projectlayers')
    tree = root.find('layer-tree-group')
    for parent, tag in [(layers, 'maplayer'), (root.find('relations'), 'relation'),
                        *((group, 'layer-tree-layer') for group in tree.iter('layer-tree-group'))]:
        for item in parent.findall(tag):
            key = item.findtext('id') if tag == 'maplayer' else item.get('id', '')
            if key.startswith('qgis_desordres_') and tag != 'relation':
                # Réutiliser uniquement la présentation de la dimension spatiale.
                # La fiche et les relations restent celles du catalogue observations.
                xml = ET.tostring(item, encoding='unicode')
                parent.append(ET.fromstring(xml.replace('desordres', 'observations')
                                            .replace('Désordres (', 'Observations localisées (')))
                dimension = next(dim for dim in ('points','lignes','polygones') if key.startswith('qgis_desordres_'+dim))
                def effective_uri(uri):
                    return uri.replace('table="desordres" (geom_'+dimension+') sql=geom_'+dimension+' IS NOT NULL',
                                       'key=\'qgis_fid\' table="qgis_desordres_effectifs_'+dimension+'" (geom_effective) sql=')
                if tag == 'maplayer':
                    item.find('datasource').text = effective_uri(item.findtext('datasource'))
                else:
                    item.set('source',effective_uri(item.get('source')))

            if lookup in key or lookup in item.get('referencedLayer', ''):
                for reference in references:
                    parent.append(variant(item, reference))
            elif family in key or 'ouvrage_particulier_id' in key:
                parent.append(variant(item, references[0]))


_construction_app = None
_construction_profile = None


def construction_application():
    """Profil Qt/QGIS isolé pour les constructions en ligne de commande."""
    global _construction_app, _construction_profile
    if QgsApplication.instance() is None:
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        _construction_profile = TemporaryDirectory(prefix='.gemapi-profil-construction-')
        _construction_app = QgsApplication([], False, _construction_profile.name)
        _construction_app.initQgis()
        _construction_app.setFont(QFont('DejaVu Sans', 10))
        QLocale.setDefault(QLocale.c())
    return QgsApplication.instance()


def _stable_graphics(element, key):
    """Stabiliser les identités générées par QGIS et l'ordre XML du constructeur."""
    mapping = {}
    for node in element.iter():
        for attribute, value in sorted(node.attrib.items()):
            if value.startswith('<symbol '):
                value = ET.canonicalize(value)
                node.set(attribute, value)
            if re.fullmatch(r'\{[0-9a-f-]{36}\}', value):
                stable = mapping.setdefault(value, '{' + str(uuid5(NAMESPACE_URL,
                    f'{key}/{len(mapping)}')) + '}')
                node.set(attribute, stable)
        node.attrib = dict(sorted(node.attrib.items()))


def ign_backgrounds(root):
    """Construire les sources en ligne de QGIS sans télécharger de tuiles."""
    layer_list = root.find('projectlayers')
    tree = root.find('layer-tree-group')
    group = tree.find("layer-tree-group[@name='Fonds de carte']")
    osm_node = group.find(f"layer-tree-layer[@id='{OSM_ID}']")
    osm = next(layer for layer in layer_list if layer.findtext('id') == osm_node.get('id'))
    sources = []
    uri = QgsDataSourceUri()
    uri.setParam('type', 'xyz')
    uri.setParam('zmin', '0')
    epure_options = CHARTER['backgrounds']['ign_epure_qgis']
    uri.setParam('zmax', str(epure_options['native_max_zoom']))
    uri.setParam('url', 'https://data.geopf.fr/tms/1.0.0/PLAN.IGN/{z}/{x}/{y}.pbf')
    uri.setParam('styleUrl', 'https://data.geopf.fr/annexes/ressources/vectorTiles/styles/PLAN.IGN/epure.json')
    epure = QgsVectorTileLayer(bytes(uri.encodedUri()).decode(), 'Plan IGN Épuré')
    doc = QDomDocument()
    node = doc.createElement('maplayer')
    doc.appendChild(node)
    if not epure.isValid() or not epure.writeLayerXml(node, doc, QgsReadWriteContext()):
        raise ValueError('Impossible de préparer la source du Plan IGN Épuré.')
    standard = ET.fromstring(doc.toString())
    for element in ET.parse(resource_path('plan-ign-epure.xml')).getroot():
        old = standard.find(element.tag)
        if old is not None:
            standard.remove(old)
        standard.append(element)
    for placement in standard.findall('labeling/styles/style/settings/placement'):
        placement.set('allowDuplicateRemoval', '1')
        placement.set('minDistanceToDuplicates', str(epure_options['duplicate_distance_mm']))
        placement.set('labelMarginDistance', str(epure_options['label_margin_mm']))
    sources.append(('plan_ign_epure', standard))
    for identifier, title, layer_name, image_format in (
        ('plan_ign_raster', 'Plan IGN raster', 'GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2', 'image/png'),
        ('orthophotographies_ign', 'Orthophotographies IGN', 'ORTHOIMAGERY.ORTHOPHOTOS', 'image/jpeg'),
    ):
        # La grille PM_0_19 permet de demander directement la tuile WMTS
        # à partir des indices XYZ, sans bloquer la lecture sur GetCapabilities.
        layer = deepcopy(osm)
        layer.find('layername').text = title
        layer.find('.//rasterrenderer').set('opacity', '1')
        uri = QgsDataSourceUri()
        for key, value in {
            'crs': 'EPSG:3857', 'type': 'xyz', 'zmin': '0', 'zmax': '19',
            'url': 'https://data.geopf.fr/wmts?SERVICE=WMTS&VERSION=1.0.0&REQUEST=GetTile'
                   f'&LAYER={layer_name}&STYLE=normal&FORMAT={image_format}&TILEMATRIXSET=PM_0_19'
                   '&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}',
        }.items():
            uri.setParam(key, value)
        layer.find('datasource').text = bytes(uri.encodedUri()).decode()
        sources.append((identifier, layer))
    for index, (identifier, layer) in enumerate(sources):
        layer.find('id').text = identifier
        attribution = layer.find('attribution')
        if attribution is None:
            attribution = ET.SubElement(layer, 'attribution')
        attribution.attrib.clear()
        attribution.set('href', 'https://geoservices.ign.fr/')
        attribution.text = '© IGN'
        _stable_graphics(layer, identifier)
        layer_list.append(layer)
        group.insert(index, ET.Element('layer-tree-layer', id=identifier, name=layer.findtext('layername'),
                                      source=layer.findtext('datasource'), providerKey=layer.findtext('provider'),
                                      expanded='0', checked='Qt::Unchecked'))
    group.set('mutually-exclusive', '1')
    group.set('mutually-exclusive-child', '-1')
    desktop_osm(osm, osm_node)
    osm_credit(root)
    order = tree.find('custom-order')
    for index, (identifier, _) in enumerate(sources):
        items = list(order)
        osm_index = next((i for i, item in enumerate(items) if item.text == osm_node.get('id')), len(items))
        order.insert(osm_index, ET.Element('item'))
        order[osm_index].text = identifier


def _native_layouts(root, destination, database, xml):
    """Sérialiser uniquement les mises en page natives dans le gabarit d'origine."""
    from .native_layouts import PREFIX, PRINT_DIKE_ID, scopes, synchronize
    container = root.find('Layouts')
    container.clear()  # Le gabarit neuf ne comporte plus de carte d'exemple vide.
    with closing(connect(database, readonly=True)) as db:
        if not scopes(db):
            return
    construction_application()
    # Le fournisseur SpatiaLite peut rafraîchir ses statistiques à l'ouverture,
    # y compris avec ForceReadOnlyLayers. Travailler sur une capture SQLite
    # temporaire pour préserver les octets de la base réelle et la reproductibilité.
    with TemporaryDirectory(dir=destination.parent, prefix='.gemapi-cartes-') as directory:
        temporary = Path(directory) / 'projet.qgs'
        snapshot = Path(directory) / 'lecture.sqlite'
        with closing(connect(database, readonly=True)) as source, closing(sqlite3.connect(snapshot)) as target:
            source.backup(target)
        temporary_root = deepcopy(root)
        sources = {}
        relative = None
        for layer in temporary_root.findall('./projectlayers/maplayer'):
            provider = layer.findtext('provider')
            value = layer.findtext('datasource')
            if provider == 'spatialite':
                uri = QgsDataSourceUri(value)
                relative = uri.database()
                uri.setDatabase('./lecture.sqlite')
                value = uri.uri(False)
            elif provider == 'virtual' and sector_database(value):
                value = sector_source('./lecture.sqlite', int(layer.findtext('srs/spatialrefsys/srid')))
            layer.find('datasource').text = value
            sources[layer.findtext('id')] = value
        for layer in temporary_root.iter('layer-tree-layer'):
            if layer.get('id') in sources:
                layer.set('source', sources[layer.get('id')])
        temporary.write_bytes(xml.split(b'<qgis', 1)[0] + ET.tostring(temporary_root, encoding='utf-8'))
        project = QgsProject()
        try:
            if not project.read(str(temporary), Qgis.ProjectReadFlag.DontLoadLayouts | Qgis.ProjectReadFlag.ForceReadOnlyLayers):
                raise ValueError('Impossible de préparer les mises en page natives.')
            synchronize(project, snapshot.resolve())
            context = QgsReadWriteContext()
            context.setPathResolver(QgsPathResolver(str(destination.resolve())))
            # Une couche de lecture privée est nécessaire pour les digues dont
            # la couche métier est limitée en échelle. Elle n'entre pas dans l'arbre.
            private = project.mapLayer(PRINT_DIKE_ID)
            if private is not None:
                doc = QDomDocument()
                node = doc.createElement('maplayer')
                doc.appendChild(node)
                if not private.writeLayerXml(node, doc, context):
                    raise ValueError('Impossible de sérialiser la couche privée des digues.')
                element = ET.fromstring(doc.toString())
                element.find('datasource').text = relative + '|layername=digues'
                _stable_graphics(element, PRINT_DIKE_ID)
                root.find('projectlayers').append(element)
            sources = {layer.findtext('id'): layer.findtext('datasource')
                       for layer in root.findall('./projectlayers/maplayer')}
            for layout in project.layoutManager().printLayouts():
                doc = QDomDocument()
                doc.appendChild(layout.writeLayoutXml(doc, context))
                element = ET.fromstring(doc.toString())
                for styles in element.iter('LayerStyles'):
                    styles[:] = sorted(styles, key=lambda node: node.get('layerid', ''))
                _stable_graphics(element, layout.customProperty(PREFIX + 'key'))
                for node in element.iter():
                    if node.tag in ('Layer', 'layer-tree-layer', 'LayerStyle') and 'source' in node.attrib:
                        identifier = node.text if node.tag == 'Layer' else node.get('id', node.get('layerid'))
                        if identifier in sources:
                            node.set('source', sources[identifier])
                container.append(element)
        finally:
            project.clear()


def project_bytes(destination, database=None, *, include_layouts=True):
    """Assembler le QGZ sur la base indiquée ; sans argument, reproduire Montagny."""
    construction_application()
    destination = Path(destination)
    demo_profile = database is None
    database = Path(database) if database is not None else destination.parent / "montagny.sqlite"
    xml = resource_path("project.qgs.in").read_bytes()
    root = ET.fromstring(xml)
    complete_template(root)
    spatialize_roots(root)
    apply_charter(root)
    ign_backgrounds(root)
    properties = ET.SubElement(root.find("properties"), "Patrimoine")
    ET.SubElement(properties, "edition", type="QString").text = EDITION
    with closing(connect(database, "Construction du projet", readonly=True)) as db:
        srid = installed_srid(db)
        configure(root, db)
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type IN ('table','view')")}
        for layer in root.findall("./projectlayers/maplayer"):
            if layer.findtext("provider") == "spatialite":
                uri = QgsDataSourceUri(layer.findtext("datasource"))
                if uri.database() != "@BASE_RELATIVE@" or uri.table() not in tables:
                    raise ValueError(f"Source introuvable pour {layer.findtext('layername')}")
        if demo_profile and srid == EPSG_2154.srid:
            sector_map_source(root, "./montagny.sqlite")
            xml = xml.split(b"<qgis", 1)[0] + ET.tostring(root, encoding="utf-8")
            xml = xml.replace(b"@BASE_RELATIVE@", b"./montagny.sqlite")
        else:
            relative = Path(os.path.relpath(database.resolve(), destination.parent.resolve())).as_posix()
            relative = relative if relative.startswith("../") else "./" + relative
            _personal_project(root, db, srid, relative)
            sector_map_source(root)
            xml = xml.split(b"<qgis", 1)[0] + ET.tostring(root, encoding="utf-8")
    # Relire le XML dont les URI sont résolues, puis incorporer seulement les
    # objets graphiques produits par QGIS en conservant le gabarit contrôlé.
    root = ET.fromstring(xml)
    if include_layouts:
        _native_layouts(root, destination, database, xml)
    xml = xml.split(b"<qgis", 1)[0] + ET.tostring(root, encoding="utf-8")
    # Métadonnées ZIP fixes de la présentation validée. Les horodatages du clone
    # et la plateforme de construction ne doivent pas changer le projet.
    document_name = "prestations_demo.qgs" if demo_profile else destination.with_suffix(".qgs").name
    payload = BytesIO()
    with ZipFile(payload, "w") as archive_file:
        for name, data, stamp in ((document_name, xml, (2026, 11, 10, 17, 22, 30)),
                                  ("OCfiHI_styles.db", resource_path("styles.db").read_bytes(), (2026, 11, 10, 17, 6, 10))):
            entry = ZipInfo(name, stamp)
            entry.create_system = 3
            entry.create_version = 63
            entry.external_attr = 0o100664 << 16
            archive_file.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
    return payload.getvalue()


def generate(destination, database=None):
    payload = project_bytes(destination, database)
    with Path(destination).open("xb") as output:
        output.write(payload)
