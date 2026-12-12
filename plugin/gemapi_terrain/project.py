"""Constructeur QField repris de QFIELD-01 et adapté au modèle 908."""
import json

from qgis.core import (
    Qgis, QgsAttributeEditorContainer, QgsAttributeEditorField,
    QgsAttributeEditorRelation, QgsCoordinateReferenceSystem, QgsDataSourceUri,
    QgsDefaultValue, QgsEditFormConfig, QgsEditorWidgetSetup, QgsExpression,
    QgsFieldConstraints, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol,
    QgsOptionalExpression, QgsProject, QgsRectangle, QgsReferencedRectangle,
    QgsRelation, QgsRelationContext, QgsVectorLayer,
)
from qgis.PyQt.QtGui import QColor

from .data import DATABASE, DIMENSIONS, PROJECT, REFERENCES, REQUIRED, STORE, TARGETS
from gemapi_qgis.record import LOCATION_DEFAULTS, literal

UUID_EXPR = "lower(uuid('WithoutBraces'))"
UTC_EXPR = ("format_date(to_datetime('1970-01-01T00:00:00Z') + "
            "to_interval(floor(epoch(now())/1000) || ' seconds'), 'yyyy-MM-ddTHH:mm:ss') || 'Z'")

ALIASES = {
    'famille': 'Famille patrimoniale', 'parent_id': 'Objet de rattachement',
    'designation': 'Désignation', 'type_prestation_id': 'Type de prestation',
    'date_debut': 'Début', 'date_fin': 'Fin', 'statut_id': 'Statut',
    'prestataire_id': 'Prestataire', 'technicien_id': 'Technicien',
    'quantite': 'Quantité', 'unite': 'Unité', 'description': 'Description',
    'cote_id': 'Côté', 'position_id': 'Position', 'rive_id': 'Rive',
    'nom': 'Nom', 'commentaire': 'Commentaire', 'categorie': 'Catégorie',
    'source_trace': 'Source du tracé', 'type_ecoulement': 'Type d’écoulement', 'insee': 'Code INSEE',
    'storage_key': 'Photographie', 'photographe': 'Photographe', 'date_photo': 'Date de prise de vue',
    'ordre': 'Ordre d’affichage', 'valid': 'Validée', 'agent': 'Agent terrain',
    'multiple': 'Conserver le type multiple, même avec une seule partie',
    'reprendre': 'Capturer la géométrie du parent au retour bureau',
    'retirer': 'Retirer au retour',
}
GROUPS = {
    'Prestation': ('famille', 'parent_id', 'type_prestation_id', 'designation', 'statut_id',
                   'date_debut', 'date_fin', 'prestataire_id', 'technicien_id'),
    'Détails': ('quantite', 'unite', 'description', 'cote_id', 'position_id'),
    'Collecte': ('agent', 'multiple', 'reprendre', 'retirer'),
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


def add_layer(project, group, layer, *, editable=False):
    if not layer.isValid():
        raise ValueError(f'Couche invalide : {layer.name()} ({layer.error().summary()})')
    layer.setReadOnly(not editable)
    project.addMapLayer(layer, False)
    if group:
        group.addLayer(layer)
    return layer


def spatial(folder, table, title, geometry='', subset='', key='', family=None):
    uri = QgsDataSourceUri()
    uri.setDatabase(str(folder / DATABASE))
    # Le mode requête lit les emprises sans tenter d'écrire le cache de statistiques
    # des tables de géométrie. Le pragma protège également la connexion partagée.
    projection = '*' if key else 'rowid AS terrain_fid, *'
    projection += f', {literal(family)} AS famille' if family else ''
    query = f'(SELECT {projection} FROM {table}'
    if subset:
        query += ' WHERE ' + subset
    uri.setDataSource('', query + ')', geometry, '', key or 'terrain_fid')
    uri.setParam('pragma', 'query_only=ON')
    options = QgsVectorLayer.LayerOptions()
    options.forceReadOnly = True
    return QgsVectorLayer(uri.uri(False), title, 'spatialite', options)


def gpkg(folder, table, title):
    return QgsVectorLayer(f'{folder / STORE}|layername={table}', title, 'ogr')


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


def relation(project, parent, child, child_field, name, *, family=False):
    rel = QgsRelation(QgsRelationContext(project))
    rel.setId(f'{parent.id()}_{child.id()}')
    rel.setName(name)
    rel.setReferencedLayer(parent.id())
    rel.setReferencingLayer(child.id())
    rel.addFieldPair(child_field, 'id')
    if family:
        rel.addFieldPair('famille', 'famille')
    if not rel.isValid():
        raise ValueError(f'Relation invalide : {parent.name()}')
    project.relationManager().addRelation(rel)
    return rel


def tracking(layer, collector):
    for field in ('fid', 'id', 'instant'):
        widget(layer, field, 'Hidden')
    for field, expression, update in (
            ('id', UUID_EXPR, False), ('instant', UTC_EXPR, True),
            ('agent', "coalesce(nullif(@operator_name, ''), " + literal(collector) + ")", False)):
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expression, update))


def checkbox(layer, field):
    widget(layer, field, 'CheckBox', {'CheckedState': 1, 'UncheckedState': 0})


def capture_form(layer, catalog, references, status_id, collector, photographs):
    config, root = form(layer)
    pages = {name: tab(root, name) for name in GROUPS}
    for name, fields in GROUPS.items():
        add_fields(layer, pages[name], fields)
    position = tab(pages['Détails'], 'Cours d’eau')
    position.setIsGroupBox(True)
    position.setVisibilityExpression(
        QgsOptionalExpression(QgsExpression("current_value('famille') = 'cours_eau'"), True))
    add_fields(layer, position, ('rive_id',))
    tracking(layer, collector)
    widget(layer, 'capture_terrain', 'Hidden')
    shape_changed = '''geom_to_wkt($geometry, 17) IS NOT
                       geom_to_wkt(geometry(get_feature(@layer_id,'id',"id")), 17)'''
    capture = f'''CASE WHEN "capture_terrain" IS NULL OR {shape_changed} THEN {UTC_EXPR}
                  ELSE "capture_terrain" END'''
    layer.setDefaultValueDefinition(layer.fields().indexFromName('capture_terrain'), QgsDefaultValue(capture, True))
    for field in ('multiple', 'reprendre', 'retirer'):
        checkbox(layer, field)
    choices(layer, 'famille', [(target.label, family) for family, target in sorted(TARGETS.items(), key=lambda item: item[1].label)])
    relation_widget(layer, 'parent_id', catalog, '''"famille" = current_value('famille')''')
    constraint(layer, 'parent_id',
               f'''coalesce(attribute(get_feature('{catalog.id()}', map('famille', "famille", 'id', "parent_id")), 'famille') = "famille", FALSE)''',
               'Choisissez un objet de la famille sélectionnée.')
    for ref, field in REFERENCES.items():
        relation_widget(layer, field, references[ref])
    for field in REQUIRED:
        layer.setFieldConstraint(layer.fields().indexFromName(field), QgsFieldConstraints.ConstraintNotNull,
                                 QgsFieldConstraints.ConstraintStrengthHard)
    for field in ('date_debut', 'date_fin'):
        widget(layer, field, 'DateTime', {'display_format': 'dd/MM/yyyy', 'field_format': 'yyyy-MM-dd', 'calendar_popup': True})
    constraint(layer, 'date_fin', 'to_date("date_fin") >= to_date("date_debut")', 'La fin doit suivre ou égaler le début.')
    defaults = {'date_debut': "format_date(now(), 'yyyy-MM-dd')", 'date_fin': "format_date(now(), 'yyyy-MM-dd')",
                'statut_id': literal(status_id), **{field: literal(value) for field, value in LOCATION_DEFAULTS.items()}}
    for field, expr in defaults.items():
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expr))
    for field in ('technicien_id', 'prestataire_id'):
        config.setReuseLastValue(layer.fields().indexFromName(field), True)
    widget(layer, 'description', 'TextEdit', {'IsMultiline': True})
    photo_tab = tab(root, 'Photographies')
    photo_tab.addChildElement(QgsAttributeEditorRelation(photographs.id(), photo_tab))
    layer.setDisplayExpression('''CASE WHEN "retirer" THEN 'À retirer · ' ELSE '' END ||
                               coalesce("designation", 'Prestation terrain')''')
    layer.setEditFormConfig(config)


def photo_form(layer, collector):
    config, root = form(layer)
    add_fields(layer, tab(root, 'Photographie'),
               ('storage_key', 'designation', 'commentaire', 'date_photo', 'photographe', 'ordre', 'valid', 'retirer', 'agent'))
    tracking(layer, collector)
    widget(layer, 'prestation_id', 'Hidden')
    widget(layer, 'storage_key', 'ExternalResource', PHOTO_WIDGET)
    widget(layer, 'commentaire', 'TextEdit', {'IsMultiline': True})
    widget(layer, 'date_photo', 'DateTime', {'display_format': 'dd/MM/yyyy', 'field_format': 'yyyy-MM-dd',
                                            'calendar_popup': True, 'allow_null': True})
    for field in ('valid', 'retirer'):
        checkbox(layer, field)
    layer.setDefaultValueDefinition(layer.fields().indexFromName('ordre'), QgsDefaultValue('1'))
    constraint(layer, 'ordre', '"ordre" >= 1', 'L’ordre doit être un entier positif.')
    layer.setCustomProperty('QFieldSync/attachment_naming',
                            json.dumps({'storage_key': "'photos/' || " + UUID_EXPR + " || '.{extension}'"}))
    layer.setDisplayExpression('''concat("ordre", ' · ', coalesce("designation", "commentaire", 'Photographie'))''')
    layer.setEditFormConfig(config)


def build_project(folder, source, srid, collector):
    project = QgsProject(None, Qgis.ProjectCapabilities())
    qgz = folder / (PROJECT + '.qgz')
    project.setFileName(str(qgz))
    project.setTitle('GEMAPI — Prestations terrain')
    crs = QgsCoordinateReferenceSystem(f'EPSG:{srid}')
    project.setCrs(crs)
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    tree = project.layerTreeRoot()
    capture = tree.addGroup('Prestations terrain')
    heritage = tree.addGroup('Patrimoine')
    territory = tree.addGroup('Territoire')
    catalog = add_layer(project, None, gpkg(folder, 'catalogue', 'Catalogue patrimonial'))
    refs = {ref: add_layer(project, None, gpkg(folder, ref, f'Référentiel — {ref}')) for ref in REFERENCES}
    photos = add_layer(project, None, gpkg(folder, 'collecte_photos', 'Photographies terrain'), editable=True)
    photo_form(photos, collector)
    status_id, = source.execute("SELECT id FROM statuts_prestations WHERE code='EN_COURS'").fetchone()
    prestations = []
    for suffix, (_, label) in DIMENSIONS.items():
        layer = add_layer(project, capture, gpkg(folder, f'collecte_{suffix}', f'Saisie · {label}'), editable=True)
        photographs = relation(project, layer, photos, 'prestation_id', 'Photographies de la prestation')
        capture_form(layer, catalog, refs, status_id, collector, photographs)
        style(layer, '#e34b23', 1.15)
        prestations.append(layer)
    rows = source.execute('SELECT f_table_name, f_geometry_column, geometry_type FROM geometry_columns '
                          'ORDER BY (geometry_type-1)%3, f_table_name').fetchall()
    extent = QgsRectangle()
    extent.setMinimal()
    for table, geom, kind in rows:
        if table not in (*TARGETS, 'communes', 'contour_administratif', 'bassin_hydrographique'):
            continue
        subset = f'{geom} IS NOT NULL' if geom.startswith('geom_') and geom != 'geom_reference' else ''
        if not source.execute(f'SELECT 1 FROM {table} WHERE {geom} IS NOT NULL LIMIT 1').fetchone():
            continue
        target = TARGETS.get(table)
        title = target.label if target else {'communes': 'Communes', 'contour_administratif': 'Contour administratif',
                                              'bassin_hydrographique': 'Bassin versant'}[table]
        if subset:
            title += ' · ' + ('point', 'ligne', 'surface')[(kind-1) % 3]
        layer = add_layer(project, heritage if target else territory,
                          spatial(folder, table, title, geom, subset, family=table if target else None))
        extent.combineExtentWith(layer.extent())
        style(layer, COLORS.get(table, '#637865'), 0.75 if table == 'digues' else 0.45)
        if table != 'communes' and not target:
            tree.findLayer(layer.id()).setItemVisibilityChecked(False)
        config, root = form(layer)
        summary = tab(root, 'Patrimoine' if target else 'Territoire')
        add_fields(layer, summary, ('nom', 'designation', 'commentaire', 'categorie',
                                    'source_trace', 'type_ecoulement', 'insee'))
        layer.setDisplayExpression('"designation"' if target else '"nom"')
        if target:
            for child in prestations:
                rel = relation(project, layer, child, 'parent_id', child.name(), family=True)
                summary.addChildElement(QgsAttributeEditorRelation(rel.id(), summary))
        layer.setEditFormConfig(config)
    heritage.setExpanded(False)
    territory.setExpanded(False)
    if not extent.isEmpty():
        extent.scale(1.15)
        project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent, crs))
    project_metadata = project.metadata()
    project_metadata.setAuthor('GEMAPI Terrain')
    project.setMetadata(project_metadata)
    if not project.write(str(qgz)):
        raise OSError('Impossible d’écrire le projet terrain.')
    project.clear()
    return qgz
