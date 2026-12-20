"""Assembler le gabarit QGIS dans le SCR de la base."""
from contextlib import closing
from copy import deepcopy
from io import BytesIO
import os
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from qgis.PyQt.QtXml import QDomDocument
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform,
                       QgsCoordinateTransformContext, QgsDataSourceUri, QgsRectangle)

from .cartography import apply_charter, sector_map_source
from .crs import EPSG_2154
from .project_resources import resource_path
from .form_layout import configure
from .spatialite import EDITION, connect, installed_srid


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


def project_bytes(destination, database=None):
    """Assembler le QGZ sur la base indiquée ; sans argument, reproduire Montagny."""
    destination = Path(destination)
    demo_profile = database is None
    database = Path(database) if database is not None else destination.parent / "montagny.sqlite"
    xml = resource_path("project.qgs.in").read_bytes()
    root = ET.fromstring(xml)
    complete_template(root)
    apply_charter(root)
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
