"""Mettre à niveau un dossier de projet GEMAPI complet et fermé vers un nouveau dossier."""
import argparse
import re
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import QgsDataSourceUri

from plugin.gemapi_qgis.spatialite import APPLICATION_ID
from plugin.tools.projet_qgis import archive

VERSION_INIT02 = 800
LINKED_OBJECTS = ("mobilier", "cheminements", "vegetation")
LIMITS = {"contour_administratif", "bassin_hydrographique"}
DIMENSIONS = {f"qgis_{table}_{name}": dimension for table in LINKED_OBJECTS
              for dimension, name in enumerate(("points", "lignes", "polygones"))}
SITE = "site_terrestre_id IS NOT NULL"
PRAGMAS = ["foreign_keys=ON", "recursive_triggers=ON", "ignore_check_constraints=OFF", "busy_timeout=1000"]


def upgrade_views(path):
    # Le correctif historique s’applique uniquement aux neuf vues du modèle 800.
    definitions = {
        f"qgis_{table}_{name}": f"CREATE VIEW qgis_{table}_{name} AS SELECT *,rowid AS qgis_fid "
                                f"FROM {table} WHERE ST_Dimension(geometry)={dimension}"
        for table in LINKED_OBJECTS
        for dimension, name in enumerate(("points", "lignes", "polygones"))
    }
    with closing(sqlite3.connect(path)) as db:
        db.enable_load_extension(True)
        db.load_extension("mod_spatialite")
        db.enable_load_extension(False)
        if (db.execute("PRAGMA application_id").fetchone()[0], db.execute("PRAGMA user_version").fetchone()[0]) != (APPLICATION_ID, VERSION_INIT02):
            raise ValueError("Édition ou version GEMAPI incompatible")
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            for name, desired in definitions.items():
                current = db.execute("SELECT sql FROM sqlite_schema WHERE type='view' AND name=?", (name,)).fetchone()
                registered = db.execute("SELECT view_rowid, read_only FROM views_geometry_columns WHERE view_name=?", (name,)).fetchall()
                if not current or registered != [('qgis_fid', 1)]:
                    raise ValueError(f"Vue absente ou métadonnées incompatibles : {name}")
                before = desired.replace("WHERE ST_Dimension", f"WHERE {SITE} AND ST_Dimension")
                if current[0].split() == desired.split():
                    continue
                if current[0].split() != before.split() or db.execute(
                        "SELECT 1 FROM sqlite_schema WHERE type='trigger' AND tbl_name=?", (name,)).fetchone():
                    raise ValueError(f"Vue personnalisée à examiner : {name}")
                db.execute(f'DROP VIEW "{name}"')
                db.execute(desired)
                for cache in ("views_geometry_columns_statistics", "views_geometry_columns_field_infos"):
                    db.execute(f"DELETE FROM {cache} WHERE view_name=?", (name,))
            if db.execute("PRAGMA integrity_check").fetchall() != [('ok',)] or db.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Échec du contrôle d’intégrité")


def upgrade_project(project):
    source = archive(project)
    root = source['root']
    preview = '"designation" || \' — \' || CASE WHEN "site_terrestre_id" IS NOT NULL THEN coalesce(attribute(get_feature(\'sites_terrestres\',\'id\',"site_terrestre_id"),\'nom\'),"site_terrestre_id") WHEN "troncon_id" IS NOT NULL THEN \'Tronçon \' || "troncon_id" WHEN "ah_ouvrage_id" IS NOT NULL THEN \'Ouvrage AH \' || "ah_ouvrage_id" WHEN "ah_stockage_id" IS NOT NULL THEN \'Stockage AH \' || "ah_stockage_id" ELSE \'Section AH \' || "ah_section_id" END'
    paths, tables = set(), set()
    for layer in root.findall('projectlayers/maplayer'):
        if layer.findtext('provider') != 'spatialite':
            continue
        uri = QgsDataSourceUri(layer.findtext('datasource'))
        relative = Path(uri.database())
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError("Une source SpatiaLite sort du dossier de projet")
        paths.add(relative)
        table = uri.table()
        tables.add(table)
        if table in DIMENSIONS:
            for tag in ('extent', 'wgs84extent'):
                cached = layer.find(tag)
                if cached is not None:
                    layer.remove(cached)
        if table in DIMENSIONS or table in LINKED_OBJECTS:
            expression = layer.find('previewExpression')
            if expression is not None and expression.text:
                old = expression.text
                # Remplacer uniquement la présentation de l’ancienne distribution.
                site = re.fullmatch(r'''"designation" \|\| ' — ' \|\| attribute\(get_feature\('([^']+)','id',"site_terrestre_id"\),'nom'\)''', old)
                if site:
                    expression.text = re.sub(r"get_feature\('[^']+'", lambda _: f"get_feature('{site[1]}'", preview)
        if table in LIMITS:
            layer.set('readOnly', '0')
            for group, tag, key, values in (
                ('defaults', 'default', 'field', {'expression': '1', 'applyOnUpdate': '0'}),
                ('editable', 'field', 'name', {'editable': '0'}),
            ):
                parent = layer.find(group)
                if parent is None:
                    parent = ET.SubElement(layer, group)
                item = parent.find(f"{tag}[@{key}='id']")
                if item is None:
                    item = ET.SubElement(parent, tag, {key: 'id'})
                item.attrib.update(values)
    required = LIMITS | set(DIMENSIONS) | set(LINKED_OBJECTS)
    if len(paths) != 1 or not required.issubset(tables):
        raise ValueError("Le projet doit référencer les couches INIT-02 et une seule base locale")
    rel, = paths
    if root.find('transaction') is None or root.find('transaction').get('mode') != 'AutomaticGroups':
        raise ValueError("Le projet doit utiliser les groupes de transactions automatiques")

    def rewrite(value):
        if not value.startswith('dbname='):
            return value
        uri = QgsDataSourceUri(value)
        table = uri.table()
        if Path(uri.database()) != rel:
            raise ValueError("Source secondaire vers une autre base")
        if table in LIMITS:
            # Préserver les pragmas locaux qui ne concernent pas l’intégrité.
            names = {p.split('=')[0] for p in PRAGMAS}
            extra = [p for p in uri.params('pragma') if p.split('=')[0].lower() not in names]
            uri.removeParam('pragma')
            for pragma in PRAGMAS + extra:
                uri.setParam('pragma', pragma)
        elif table in DIMENSIONS or table in LINKED_OBJECTS:
            subset = uri.sql().strip()
            desired = f"ST_Dimension(geometry)={DIMENSIONS[table]}" if table in DIMENSIONS else ""
            original = SITE + (" AND " + desired if desired else "")
            if subset == original:
                uri.setSql(desired)
            elif SITE.lower() in subset.lower():
                raise ValueError(f"Filtre personnalisé à examiner : {table}")
            else:
                return value
        else:
            return value
        return uri.uri(False)

    for element in root.iter():
        if element.text and element.text.startswith('dbname='):
            element.text = rewrite(element.text)
        for key, value in element.attrib.items():
            if value.startswith('dbname='):
                element.set(key, rewrite(value))
    with ZipFile(project, 'w') as package:
        package.comment = source['comment']
        for info, payload in source['members']:
            if info.filename == source['name']:
                prefix = payload.split(b'<qgis', 1)[0]
                payload = prefix + ET.tostring(root, encoding='utf-8')
            package.writestr(info, payload)
    return rel


def migrate(source, destination):
    project = Path(source).resolve(strict=True)
    folder = project.parent
    dest = Path(destination).resolve()
    if dest.exists() or dest.is_relative_to(folder) or Path(destination).is_symlink():
        raise ValueError("Choisir un nouveau dossier hors du dossier source")
    for path in folder.rglob('*'):
        if path.is_symlink() or path.name.endswith(('-wal', '-journal', '-shm')):
            raise ValueError("Fermer les accès SQLite et utiliser un dossier autonome sans liens")
    with TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / 'projet'
        stage.mkdir()
        shutil.copy2(project, stage / project.name)
        database = upgrade_project(stage / project.name)
        if not (folder / database).is_file():
            raise ValueError("Base locale introuvable")

        def ignored(directory, names):
            return [n for n in names if Path(directory) / n in (project, folder / database)]

        shutil.copytree(folder, stage, dirs_exist_ok=True, ignore=ignored)
        source_uri = (folder / database).as_uri() + "?mode=ro"
        with closing(sqlite3.connect(source_uri, uri=True)) as reader:
            with closing(sqlite3.connect(stage / database)) as snapshot:
                reader.backup(snapshot)
        upgrade_views(stage / database)
        # Réserver exclusivement le nom, aussi si deux migrations finissent ensemble.
        dest.mkdir()
        try:
            stage.replace(dest)
        except OSError:
            dest.rmdir()
            raise
    return dest / project.name


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('projet', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print(migrate(args.projet, args.destination))
