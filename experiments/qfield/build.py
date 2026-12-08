#!/usr/bin/python3
"""Construit un projet QField autonome à partir de la distribution publique 0.9.3."""

import argparse
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import (
    Qgis, QgsApplication, QgsAttributeEditorContainer, QgsAttributeEditorField,
    QgsAttributeEditorRelation, QgsCoordinateReferenceSystem, QgsDataSourceUri,
    QgsDefaultValue, QgsEditFormConfig, QgsEditorWidgetSetup, QgsExpression,
    QgsFieldConstraints, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol,
    QgsOptionalExpression, QgsPalLayerSettings, QgsProject, QgsReferencedRectangle,
    QgsRelation, QgsRelationContext, QgsVectorLayer, QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtGui import QColor

from collecte import DIMENSIONS, LOCATION, POSITIONS, REFERENCES, REQUIRED, RIVES, ROOT, TARGETS, create_store

ALIASES = {
    'famille': 'Famille patrimoniale', 'parent_id': 'Objet de rattachement', 'intitule': 'Intitulé',
    'type_prestation_id': 'Type de prestation', 'date_debut': 'Début', 'date_fin': 'Fin',
    'statut_id': 'Statut', 'prestataire_id': 'Prestataire', 'technicien_id': 'Technicien',
    'quantite': 'Quantité', 'unite': 'Unité', 'description': 'Description', 'position': 'Position',
    'rive': 'Rive', 'photo_1': 'Photo 1', 'photo_1_commentaire': 'Commentaire photo 1',
    'photo_2': 'Photo 2', 'photo_2_commentaire': 'Commentaire photo 2', 'nom': 'Nom',
    'designation': 'Désignation', 'commentaire': 'Commentaire', 'type_prestation': 'Type de prestation',
    'prestataire': 'Prestataire', 'technicien': 'Technicien', 'statut': 'Statut', 'libelle': 'Désignation',
    'origine_mesures': 'Origine de la géométrie', 'capture_le': 'Date de capture',
    'type_ecoulement': 'Type d’écoulement', 'source_trace': 'Source du tracé',
    'categorie': 'Catégorie', 'insee': 'Code INSEE',
    'nombre_points': 'Nombre de points', 'longueur_m': 'Longueur (m)', 'surface_m2': 'Surface (m²)',
}
GROUPS = {
    'Prestation': ('famille', 'parent_id', 'type_prestation_id', 'intitule', 'statut_id', 'date_debut', 'date_fin', 'prestataire_id', 'technicien_id'),
    'Détails': ('quantite', 'unite', 'description'),
    'Photos': ('photo_1', 'photo_1_commentaire', 'photo_2', 'photo_2_commentaire'),
}
PHOTO_WIDGET = {'RelativeStorage': 1, 'DocumentViewer': 1, 'FileWidget': True,
                'FileWidgetFilter': 'Images (*.jpg *.jpeg *.png *.webp)'}
COLORS = {'cours_eau': '#5790ac', 'digues': '#a45531', 'ah_sections': '#915385', 'ah_ouvrage': '#a35977',
          'ah_stockage': '#8ec6cb', 'sites_terrestres': '#abd5ae', 'communes': '#f2eee3'}


def widget(layer, name, kind, options=None):
    idx = layer.fields().indexFromName(name)
    if idx < 0:
        raise ValueError(f'{layer.name()} : champ inconnu {name}')
    layer.setEditorWidgetSetup(idx, QgsEditorWidgetSetup(kind, options or {}))


def add_fields(layer, group, names):
    for name in names:
        idx = layer.fields().indexFromName(name)
        if idx >= 0:
            layer.setFieldAlias(idx, ALIASES.get(name, name))
            group.addChildElement(QgsAttributeEditorField(name, idx, group))


def form(layer):
    config = layer.editFormConfig()
    config.setLayout(QgsEditFormConfig.TabLayout)
    config.clearTabs()
    return config, config.invisibleRootContainer()


def tab(root, name):
    group = QgsAttributeEditorContainer(name, root)
    root.addChildElement(group)
    return group


def relation_widget(layer, name, reference, filter_expr=''):
    options = {'Layer': reference.id(), 'Key': 'id', 'Value': 'libelle', 'OrderByValue': True,
               'AllowNull': True, 'AllowMulti': False, 'FilterExpression': filter_expr}
    widget(layer, name, 'ValueRelation', options)


def choices(layer, name, rows):
    widget(layer, name, 'ValueMap', {'map': [{label: value} for label, value in rows]})


def constraint(layer, field, expression, explanation):
    idx = layer.fields().indexFromName(field)
    layer.setConstraintExpression(idx, expression, explanation)
    layer.setFieldConstraint(idx, QgsFieldConstraints.ConstraintExpression, QgsFieldConstraints.ConstraintStrengthHard)


def capture_form(layer, catalog, references, status_id):
    config, root = form(layer)
    pages = {name: tab(root, name) for name in GROUPS}
    for name, fields in GROUPS.items():
        add_fields(layer, pages[name], fields)
    position = tab(pages['Détails'], 'Positionnement')
    position.setIsGroupBox(True)
    position.setVisibilityExpression(QgsOptionalExpression(QgsExpression(f'"famille" IN {LOCATION!r}'), True))
    add_fields(layer, position, ('rive', 'position'))
    for key in ('fid', 'id', 'capture_le'):
        widget(layer, key, 'Hidden')
    choices(layer, 'famille', [(target.label, family) for family, target in sorted(TARGETS.items(), key=lambda item: item[1].label)])
    relation_widget(layer, 'parent_id', catalog, '''"famille" = current_value('famille')''')
    constraint(layer, 'parent_id', f'''coalesce(attribute(get_feature('{catalog.id()}', 'id', "parent_id"), 'famille') = "famille", FALSE)''',
               'Choisissez un objet de la famille sélectionnée.')
    for ref, field in REFERENCES.items():
        relation_widget(layer, field, references[ref])
    for field in REQUIRED:
        layer.setFieldConstraint(layer.fields().indexFromName(field), QgsFieldConstraints.ConstraintNotNull, QgsFieldConstraints.ConstraintStrengthHard)
    for field in ('date_debut', 'date_fin'):
        widget(layer, field, 'DateTime', {'display_format': 'dd/MM/yyyy', 'field_format': 'yyyy-MM-dd', 'calendar_popup': True})
    constraint(layer, 'date_fin', 'to_date("date_fin") >= to_date("date_debut")', 'La fin doit suivre ou égaler le début.')
    defaults = {'id': "lower(uuid('WithoutBraces'))", 'capture_le': "format_date(to_datetime('1970-01-01T00:00:00Z') + to_interval(floor(epoch(now())/1000) || ' seconds'), 'yyyy-MM-ddTHH:mm:ss') || 'Z'",
                'date_debut': "format_date(now(), 'yyyy-MM-dd')", 'date_fin': "format_date(now(), 'yyyy-MM-dd')",
                'position': "'Indéfini'", 'rive': "'Indéfinie'", 'statut_id': f"'{status_id}'"}
    for field, expr in defaults.items():
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expr))
    for field in ('technicien_id', 'prestataire_id'):
        config.setReuseLastValue(layer.fields().indexFromName(field), True)
    choices(layer, 'position', [(value, value) for value in POSITIONS])
    choices(layer, 'rive', [(value, value) for value in RIVES])
    widget(layer, 'description', 'TextEdit', {'IsMultiline': True})
    for field in ('photo_1', 'photo_2'):
        widget(layer, field, 'ExternalResource', PHOTO_WIDGET)
    layer.setCustomProperty('QFieldSync/attachment_naming', json.dumps({f'photo_{i}':
        "'photos/' || lower(uuid('WithoutBraces')) || '.{extension}'" for i in (1, 2)}))
    layer.setDisplayExpression('coalesce("intitule", \'Prestation terrain\')')
    layer.setEditFormConfig(config)


def add_layer(project, group, layer, *, editable=False):
    if not layer.isValid():
        raise ValueError(f'Couche invalide : {layer.name()} ({layer.error().summary()})')
    layer.setReadOnly(not editable)
    project.addMapLayer(layer, False)
    if group:
        group.addLayer(layer)
    return layer


def spatial(folder, table, title, geometry='', subset='', key=''):
    uri = QgsDataSourceUri()
    uri.setDatabase(str(folder / 'montagny.sqlite'))
    # Le mode requête lit les emprises sans tenter d'écrire le cache de statistiques
    # des tables de géométrie. Le pragma protège également la connexion partagée.
    projection = '*' if key else 'rowid AS terrain_fid, *'
    query = f'(SELECT {projection} FROM {table}'
    if subset:
        query += ' WHERE ' + subset
    uri.setDataSource('', query + ')', geometry, '', key or 'terrain_fid')
    uri.setParam('pragma', 'query_only=ON')
    options = QgsVectorLayer.LayerOptions()
    options.forceReadOnly = True
    return QgsVectorLayer(uri.uri(False), title, 'spatialite', options)


def gpkg(folder, table, title):
    return QgsVectorLayer(f'{folder / "collecte.gpkg"}|layername={table}', title, 'ogr')


def style(layer, color, width=0.5):
    kind = layer.geometryType()
    if kind == Qgis.GeometryType.Point:
        symbol = QgsMarkerSymbol.createSimple({'color': color, 'size': '2.7', 'outline_color': 'white', 'outline_width': '0.25'})
    elif kind == Qgis.GeometryType.Line:
        symbol = QgsLineSymbol.createSimple({'line_color': color, 'line_width': str(width)})
    else:
        symbol = QgsFillSymbol.createSimple({'color': color, 'outline_color': QColor(color).darker(125).name(), 'outline_width': '0.25'})
        if color != COLORS['communes']:
            symbol.setOpacity(0.55)
    layer.renderer().setSymbol(symbol)


def relation(project, parent, child, child_field, name):
    rel = QgsRelation(QgsRelationContext(project))
    rel.setId('historique_' + parent.id())
    rel.setName(name)
    rel.setReferencedLayer(parent.id())
    rel.setReferencingLayer(child.id())
    rel.addFieldPair(child_field, 'id')
    if not rel.isValid():
        raise ValueError(f'Relation invalide : {parent.name()}')
    project.relationManager().addRelation(rel)
    return rel


def history_form(layer, *, refs=None):
    config, root = form(layer)
    ref_fields = REFERENCES.values() if refs else ('type_prestation', 'statut', 'prestataire', 'technicien')
    fields = ('intitule', *ref_fields, 'date_debut', 'date_fin', 'description', 'quantite', 'unite', 'rive', 'position')
    add_fields(layer, tab(root, 'Prestation'), fields)
    add_fields(layer, tab(root, 'Capture'), ('origine_mesures', 'capture_le', 'nombre_points', 'longueur_m', 'surface_m2'))
    add_fields(layer, tab(root, 'Photos'), GROUPS['Photos'])
    for field in ('photo_1', 'photo_2'):
        widget(layer, field, 'ExternalResource', PHOTO_WIDGET)
    if refs:
        for ref, field in REFERENCES.items():
            relation_widget(layer, field, refs[ref])
    layer.setEditFormConfig(config)
    layer.setDisplayExpression('coalesce("intitule", "date_debut")')


def build_project(folder):
    project = QgsProject(None, Qgis.ProjectCapabilities())
    qgz = folder / 'montagny_terrain.qgz'
    project.setFileName(str(qgz))
    project.setTitle('Montagny — Prestations terrain')
    crs = QgsCoordinateReferenceSystem('EPSG:2154')
    project.setCrs(crs)
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    tree = project.layerTreeRoot()
    capture = tree.addGroup('Saisir une prestation')
    history = tree.addGroup('Prestations enregistrées')
    heritage = tree.addGroup('Patrimoine')
    territory = tree.addGroup('Territoire')
    catalog = add_layer(project, None, gpkg(folder, 'catalogue', 'Catalogue patrimonial'))
    refs = {ref: add_layer(project, None, gpkg(folder, ref, f'Référentiel — {ref}')) for ref in REFERENCES}
    with sqlite3.connect(f'{(folder / "montagny.sqlite").as_uri()}?immutable=1', uri=True) as db:
        db.enable_load_extension(True)
        db.load_extension('mod_spatialite')
        status_id, = db.execute("SELECT id FROM statuts_prestations WHERE code='EN_COURS'").fetchone()
        for suffix, (_, label) in DIMENSIONS.items():
            layer = add_layer(project, capture, gpkg(folder, f'collecte_{suffix}', f'Saisie · {label}'), editable=True)
            capture_form(layer, catalog, refs, status_id)
            style(layer, '#e34b23', 1.15)
        fiches = add_layer(project, history, spatial(folder, 'qgis_prestations_fiches', 'Toutes les fiches', key='qgis_fid'))
        history_form(fiches)
        for suffix, (_, label) in DIMENSIONS.items():
            layer = add_layer(project, history, spatial(folder, f'qgis_prestations_carte_{suffix}', f'Historique · {label}', 'geom', key='qgis_fid'))
            history_form(layer, refs=refs)
            style(layer, '#926584', 0.7)
        history.setExpanded(False)
        history.setItemVisibilityChecked(False)
        # Points au premier plan, tracés puis surfaces, même lorsque plusieurs formes coexistent.
        rows = db.execute('SELECT f_table_name, f_geometry_column, geometry_type FROM geometry_columns ORDER BY (geometry_type-1)%3, f_table_name').fetchall()
        for table, geom, kind in rows:
            if table not in TARGETS:
                continue
            subset = f'{geom} IS NOT NULL' if geom.startswith('geom_') and geom != 'geom_reference' else ''
            if not db.execute(f'SELECT 1 FROM {table} WHERE {geom} IS NOT NULL LIMIT 1').fetchone():
                continue
            title = TARGETS[table].label
            if subset:
                title += ' · ' + ('point', 'ligne', 'surface')[(kind-1) % 3]
            layer = add_layer(project, heritage, spatial(folder, table, title, geom, subset))
            style(layer, COLORS.get(table, '#637865'), 0.75 if table == 'digues' else 0.45)
            layer.setDisplayExpression(f'''attribute(get_feature('{catalog.id()}', 'id', "id"), 'libelle')''')
            config, root = form(layer)
            summary = tab(root, 'Patrimoine')
            # Le même libellé complet que dans le sélecteur est affiché en haut de la fiche.
            add_fields(layer, summary, ('nom', 'designation', 'commentaire', 'categorie', 'source_trace', 'type_ecoulement'))
            rel = relation(project, layer, fiches, TARGETS[table].fk, 'Prestations enregistrées')
            summary.addChildElement(QgsAttributeEditorRelation(rel.id(), summary))
            layer.setEditFormConfig(config)
        commune = add_layer(project, territory, spatial(folder, 'communes', 'Communes', 'geom'))
        style(commune, COLORS['communes'])
        commune.setDisplayExpression('"nom"')
        config, root = form(commune)
        add_fields(commune, tab(root, 'Commune'), ('nom', 'insee'))
        commune.setEditFormConfig(config)
        labels = QgsPalLayerSettings()
        labels.fieldName = 'nom'
        labels.placement = Qgis.LabelPlacement.OverPoint
        fmt = labels.format()
        fmt.setSize(9)
        fmt.setColor(QColor('#68685d'))
        labels.setFormat(fmt)
        commune.setLabeling(QgsVectorLayerSimpleLabeling(labels))
        commune.setLabelsEnabled(True)
        heritage.setExpanded(False)
        territory.setExpanded(False)
        coords = db.execute("SELECT MbrMinX(geom),MbrMinY(geom),MbrMaxX(geom),MbrMaxY(geom) FROM communes WHERE nom='Montagny'").fetchone()
        from qgis.core import QgsRectangle
        area = QgsRectangle(*coords)
        area.scale(1.2)
        project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(area, crs))
    project_metadata = project.metadata()
    project_metadata.setAuthor('GEMAPI-QGIS')
    project.setMetadata(project_metadata)
    if not project.write(str(qgz)):
        raise OSError(project.error())
    project.clear()
    # QGIS sérialise aussi des URI de secours absolues dans les relations.
    # Conserver les ressources internes du QGZ et rendre ces liens transportables.
    with ZipFile(qgz) as source:
        members = {name: source.read(name) for name in source.namelist()}
    qgs, = (name for name in members if name.endswith('.qgs'))
    xml = ET.fromstring(members[qgs])
    for key in ('saveUser', 'saveUserFull'):
        xml.attrib.pop(key, None)
    for rel in xml.iter('relation'):
        for key, value in rel.attrib.items():
            rel.set(key, value.replace(str(folder) + '/', './'))
    members[qgs] = ET.tostring(xml, encoding='utf-8', xml_declaration=True)
    with ZipFile(qgz, 'w', ZIP_DEFLATED) as archive:
        for name, data in members.items():
            archive.writestr(name, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dossier', type=Path, help='Nouveau dossier terrain (doit être absent)')
    parser.add_argument('--zip', type=Path, help='Archive à créer après contrôle du contenu')
    args = parser.parse_args()
    folder = args.dossier.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    dist = ROOT / 'dist'
    for filename in ('montagny.sqlite', 'NOTICE', 'LICENSE', 'SOURCES.md'):
        shutil.copyfile(dist / filename, folder / filename)
    shutil.copytree(dist / 'photos', folder / 'photos')
    # Le plugin de projet porte le même nom que le QGZ. Il est proposé par QField
    # lors de l'ouverture et reste facultatif pour la saisie par formulaire.
    shortcut = Path(__file__).with_name('montagny_terrain.qml')
    shutil.copyfile(shortcut, folder / shortcut.name)
    create_store(folder)
    audits = ROOT / 'audits'
    audits.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=audits) as profile:
        os.environ['TMPDIR'] = profile
        app = QgsApplication([b'qgis'], False, profile)
        app.setPrefixPath('/usr', True)
        app.initQgis()
        build_project(folder)
        app.exitQgis()
    if (folder / 'montagny.sqlite').read_bytes() != (dist / 'montagny.sqlite').read_bytes():
        raise RuntimeError('La copie de Montagny diffère de la distribution.')
    if args.zip:
        subprocess.run([sys.executable, str(ROOT / 'scripts/check_public_content.py'), str(folder)], check=True)
        with ZipFile(args.zip, 'x', ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob('*')):
                if path.is_file():
                    archive.write(path, path.relative_to(folder))
    print(folder / 'montagny_terrain.qgz')


if __name__ == '__main__':
    main()
