#!/usr/bin/env python3
"""Assembler un projet standard ou produire une copie cartographique de travail."""
import argparse
from contextlib import closing
from io import BytesIO
import hashlib
from pathlib import Path
import sqlite3
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))
from plugin.gemapi_qgis.cartography import charter_archive
from plugin.gemapi_qgis.project_service import local_database_path
from plugin.gemapi_qgis.project_template import construction_application, generate
from plugin.gemapi_qgis.spatialite import VERSION
from plugin.gemapi_qgis.sqlite_uri import sqlite_uri

GROUPS = {
    'styles_symboles': ('renderer-v2', 'selection', 'blendMode', 'featureBlendMode', 'layerOpacity'),
    'etiquettes': ('labeling', 'labelsEnabled'),
    'formulaires_widgets_contraintes': ('fieldConfiguration', 'attributeEditorForm', 'aliases',
        'defaults', 'constraints', 'constraintExpressions', 'editable', 'labelOnTop',
        'reuseLastValue', 'editform', 'editforminitcode', 'widgets', 'attributetableconfig'),
    'actions': ('attributeactions',),
}


def layers(root):
    result = {layer.findtext('id'): layer for layer in root.findall('./projectlayers/maplayer')}
    if None in result or len(result) != len(root.findall('./projectlayers/maplayer')):
        raise ValueError('Identifiants de couches absents ou dupliqués.')
    return result


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def archive(path):
    path = Path(path)
    contents = path.read_bytes()
    with ZipFile(BytesIO(contents)) as source:
        if len(set(source.namelist())) != len(source.namelist()):
            raise ValueError('Membres du QGZ ambigus.')
        members = [(entry, source.read(entry.filename)) for entry in source.infolist()]
        comment = source.comment
    names = [entry.filename for entry, _ in members if entry.filename.endswith('.qgs')]
    if len(names) != 1:
        raise ValueError('Le projet doit contenir exactement un document .qgs.')
    xml = next(data for entry, data in members if entry.filename == names[0])
    return {'path': path, 'hash': hashlib.sha256(contents).hexdigest(), 'members': members, 'comment': comment,
            'name': names[0], 'xml': xml, 'root': ET.fromstring(xml), 'contents': contents}


def canonical(node):
    """Ignore les indentations, l'ordre des attributs et les maps non ordonnées."""
    if node is None:
        return None
    children = list(node)
    if node.tag in ('projectlayers', 'relations'):
        children.sort(key=lambda n: n.findtext('id', n.get('id', '')))
    elif node.tag in ('qgis','maplayer','mapcanvas','ProjectViewSettings','resourceMetadata') or (
            node.tag == 'LayoutItem' and node.get('type') == '65639'):
        # Ces sections sont lues par leur nom. L'ordre de l'arbre des couches,
        # des widgets, des règles et des symboles reste significatif.
        children.sort(key=lambda n: n.tag)
    elif node.tag == 'Option' and node.get('type') == 'Map':
        children.sort(key=lambda n: n.get('name', ''))
    return (node.tag, tuple(sorted(node.attrib.items())), (node.text or '').strip(),
            tuple(canonical(child) for child in children))


def check_charter_source(path):
    document = archive(path)["root"]
    for layer in document.findall("./projectlayers/maplayer"):
        if layer.findtext("provider") != "spatialite":
            continue
        database = local_database_path("spatialite", layer.findtext("datasource", ""), path)
        if database is None or not database.is_file():
            continue
        with closing(sqlite3.connect(sqlite_uri(database), uri=True)) as connection:
            identity, = connection.execute("PRAGMA application_id").fetchone()
            version, = connection.execute("PRAGMA user_version").fetchone()
        if identity in (1195724097, 1397047624) and version == VERSION:
            return
    raise ValueError(f"Ouvrez un QGZ Desktop associé à une base du modèle {VERSION}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--base', type=Path, help='Base GEMAPI à associer au nouveau projet.')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--emprises', action='store_true', help='Spatialiser les couches SE et AH dans une copie du QGZ existant.')
    mode.add_argument('--charte', action='store_true', help='Appliquer la charte à une copie du QGZ source.')
    mode.add_argument('--generer', action='store_true', help='Assembler le projet sur --base, ou reproduire la présentation de Montagny.')
    args = parser.parse_args()
    try:
        if args.charte or args.emprises:
            if args.source is None or args.base:
                parser.error("--charte et --emprises attendent --source et une destination QGZ neuve.")
            source, destination = args.source.resolve(), args.destination.resolve()
            if source.suffix.lower() != ".qgz" or destination.suffix.lower() != ".qgz":
                parser.error("La source et la destination doivent être des fichiers QGZ.")
            if source.parent != destination.parent:
                parser.error("Créer la copie dans le dossier du QGZ source pour conserver les chemins relatifs.")
            check_charter_source(source)
            charter_archive(source, destination, roots_only=args.emprises)
            print(destination)
            return
        if args.generer:
            if args.source is not None:
                parser.error('La génération utilise le modèle de demo/projet.')
            if args.destination.suffix.lower() != '.qgz':
                parser.error('Un chemin .qgz est requis.')
            construction_application()
            generate(args.destination, args.base)
            return
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2,'Conflit : '+str(error)+'\n')


if __name__ == '__main__':
    main()
