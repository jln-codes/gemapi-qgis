"""Construction du projet mobile et de ses formulaires natifs."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from qgis.PyQt.QtCore import QVariant
from qgis.core import (
    Qgis, QgsAttributeEditorContainer, QgsAttributeEditorField, QgsExpressionContextUtils,
    QgsAttributeEditorRelation, QgsCoordinateReferenceSystem,
    QgsDefaultValue, QgsEditFormConfig, QgsEditorWidgetSetup, QgsExpression, QgsFeatureRequest, QgsField,
    QgsFieldConstraints, QgsFillSymbol, QgsMapLayer,
    QgsOptionalExpression, QgsProject, QgsProperty, QgsRasterLayer, QgsRectangle, QgsReferencedRectangle,
    QgsRelation, QgsRelationContext, QgsSymbol, QgsVectorLayer,
)
from qgis.PyQt.QtGui import QColor

from .association_store import TABLE as ASSOCIATION_TABLE, PRINCIPALS
from .operations import ACTION
from .data import DIMENSIONS, PROJECT, REFERENCES, REQUIRED, STORE, TARGETS
from .heritage import FOLLOW_UP, LABELS, UNSET
from .heritage_store import reference_tables
from .rasters import add_to_project as add_rasters
from ..cartography import COMPONENTS, ROOT_EXTENTS, charter_archive, component_title
from ..date_display import DATE_FORMAT, timestamp_expression
from ..measure_display import length_expression, trunk_expression
from ..photo_paths import (AH_COMPONENTS, DIRECT_ROOTS, FORBIDDEN_NAME, RESERVED_NAME, SECONDARY,
                           designation_key, new_photo_designation)
from ..record import LINKED_OBJECTS, LOCATION_DEFAULTS, literal
from ..suivi import FIELDS as FOLLOW_UP_FIELDS, LABELS as FOLLOW_UP_LABELS, UNDEFINED_DISORDER_TYPE

UUID_EXPR = "lower(uuid('WithoutBraces'))"
UTC_EXPR = ("format_date(to_datetime('1970-01-01T00:00:00Z') + "
            "to_interval(floor(epoch(now())/1000) || ' seconds'), 'yyyy-MM-ddTHH:mm:ss') || 'Z'")

ALIASES = {
    'origine': 'Emprise', 'verrou': 'Mission partielle', 'prestation_id': 'Prestation',
    'famille': 'Famille patrimoniale', 'parent_id': 'Objet de rattachement',
    'designation': 'Désignation', 'categorie_prestation_id': 'Catégorie', 'type_prestation_id': 'Type de prestation',
    'invasive': 'Végétation invasive',
    'date_debut': 'Début', 'date_fin': 'Fin', 'statut_id': 'Statut',
    'debut_m': 'Début (m)', 'fin_m': 'Fin (m)',
    'prestataire_id': 'Prestataire', 'technicien_id': 'Technicien responsable',
    'quantite': 'Quantité', 'unite': 'Unité', 'description': 'Description',
    'cote_id': 'Côté', 'position_id': 'Position', 'rive_id': 'Rive',
    'nom': 'Nom', 'commentaire': 'Commentaire', 'categorie': 'Catégorie',
    'type_ecoulement': 'Type d’écoulement', 'insee': 'Code INSEE',
    'storage_key': 'Photographie', 'date_photo': 'Date de prise de vue',
    'valid': 'Validée',
    'cours_eau_id': 'Cours d’eau principal',
    'source': 'Origine de la donnée',
    'type_id': 'Type', 'type_partie_id': 'Type de partie physique', 'type_structure_id': 'Type de structure',
    'type_cheminement_id': 'Type de cheminement', 'famille_vegetation': 'Famille de végétation',
    'fonction_id': 'Fonction', 'materiau_id': 'Matériau',
    'classement': 'Classement', 'population_protegee': 'Population protégée',
    'niveau_protection': 'Niveau de protection',
    'urgence_id': 'Urgence', 'nature_id': 'Nature', 'service_id': 'Service', 'implantation_id': 'Implantation',
    **{field: label for field, label in FOLLOW_UP_LABELS.items() if field not in ('storage_key', 'valid')},
}
GROUPS = {
    'Prestation': ('famille', 'parent_id', 'categorie_prestation_id', 'type_prestation_id', 'designation', 'statut_id',
                   'date_debut', 'date_fin', 'prestataire_id', 'technicien_id'),
    'Détails': ('quantite', 'unite', 'description', 'cote_id', 'position_id'),
}
PHOTO_WIDGET = {'RelativeStorage': 1, 'DocumentViewer': 1, 'FileWidget': True,
                'FileWidgetFilter': 'Images (*.jpg *.jpeg *.png *.webp)'}
DATE_WIDGET = {'display_format': DATE_FORMAT, 'field_format': 'yyyy-MM-dd',
               'calendar_popup': True, 'allow_null': True}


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


def add_length_display(layer, config, group, name, expression, label):
    index = layer.addExpressionField(length_expression(expression), QgsField(name, QVariant.String))
    layer.setFieldAlias(index, label)
    config.setReadOnly(index, True)
    widget(layer, name, 'TextEdit')
    group.addChildElement(QgsAttributeEditorField(name, index, group))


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
               'AllowNull': False, 'AllowMulti': False, 'FilterExpression': filter_expr}
    widget(layer, name, 'ValueRelation', options)


def choices(layer, name, rows):
    widget(layer, name, 'ValueMap', {'map': [{label: value} for label, value in rows]})


def constraint(layer, field, expression, explanation):
    idx = layer.fields().indexFromName(field)
    layer.setConstraintExpression(idx, expression, explanation)
    layer.setFieldConstraint(idx, QgsFieldConstraints.ConstraintExpression, QgsFieldConstraints.ConstraintStrengthHard)


def add_layer(project, group, layer, *, editable=False, identifiable=True):
    if not layer.isValid():
        raise ValueError(f'Couche invalide : {layer.name()} ({layer.error().summary()})')
    if isinstance(layer, QgsVectorLayer):
        layer.setReadOnly(not editable)
    if not identifiable:
        layer.setFlags(layer.flags() & ~QgsMapLayer.Identifiable)
    if group is None:
        layer.setFlags((layer.flags() | QgsMapLayer.Private) & ~(QgsMapLayer.Identifiable | QgsMapLayer.Searchable))
    project.addMapLayer(layer, False)
    if group:
        group.addLayer(layer)
    return layer


def gpkg(folder, table, title):
    # QField peut activer WAL à la première saisie. Les lecteurs ouverts avant
    # cette transition doivent eux aussi conserver les verrous SQLite.
    return QgsVectorLayer(f'{folder / STORE}|layername={table}|option:NOLOCK=NO', title, 'ogr')


def relation(project, parent, child, child_field, name, *, family=False, parent_family='famille'):
    rel = QgsRelation(QgsRelationContext(project))
    rel.setId(f'{parent.id()}_{child.id()}')
    rel.setName(name)
    rel.setStrength(Qgis.RelationshipStrength.Association)
    rel.setReferencedLayer(parent.id())
    rel.setReferencingLayer(child.id())
    rel.addFieldPair(child_field, 'id')
    if family:
        rel.addFieldPair('famille', parent_family)
    if not rel.isValid():
        raise ValueError(f'Relation invalide : {parent.name()}')
    project.relationManager().addRelation(rel)
    return rel


def tracking(layer, author_id):
    for field in ('fid', 'id', 'instant', 'auteur_id'):
        widget(layer, field, 'Hidden')
    for field, expression, update in (
            ('id', UUID_EXPR, False), ('instant', UTC_EXPR, True),
            ('auteur_id', literal(author_id), False)):
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expression, update))


def field_permissions(layer, family):
    if family == 'ah':
        layer.setCustomProperty('QFieldSync/is_feature_addition_locked', True)
    if family == 'digues':
        layer.setFieldAlias(layer.fields().indexFromName('parent_id'), 'Système d’endiguement')
        constraint(layer, 'designation', 'length(trim("designation"))>0 AND length($geometry)>0',
                   'Saisissez une désignation et numérisez un tracé de longueur positive.')


def parent_form(layer, catalog, families):
    family = next(iter(families)) if len(families) == 1 else None
    if family:
        widget(layer, 'famille', 'Hidden')
        layer.setDefaultValueDefinition(layer.fields().indexFromName('famille'), QgsDefaultValue(literal(family)))
    else:
        choices(layer, 'famille', sorted((LABELS[name], name) for name in families))
    choice = literal(family) if family else "current_value('famille')"
    relation_widget(layer, 'parent_id', catalog, f'"famille" = {choice}')
    expression = (f'''coalesce(attribute(get_feature('{catalog.id()}', map('famille', "famille",'''
                  ''' 'id', "parent_id")), 'famille') = "famille", FALSE)''')
    return expression


def reference_widget(layer, field, reference):
    index = layer.fields().indexFromName(field.name)
    if field.required:
        relation_widget(layer, field.name, reference)
        if not field.default:
            # Aucun défaut arbitraire pour les champs sans valeur Indéfini.
            for row in reference.getFeatures():
                if row['libelle'] == 'Indéfini' or row['id'] == 'IND':
                    layer.setDefaultValueDefinition(index, QgsDefaultValue(literal(row['id'])))
                    break
        return
    if field.name == 'type_desordre_id':
        widget(layer, 'type_sans_categorie', 'Hidden')
        classified_type(layer, reference, 'desordre')
    else:
        layer.setDefaultValueDefinition(index, QgsDefaultValue(literal(UNSET)))
        entries = [(row['libelle'], row['id']) for row in reference.getFeatures()
                   if field.reference == 'cours_eau' or row['libelle'] != 'Indéfini']
        choices(layer, field.name, [('Indéfini', UNSET), *sorted(entries)])


def classified_type(layer, reference, family, undefined=None):
    """Limiter la liste et écarter la clé devenue invalide lors d'un changement de catégorie."""
    category, field = f'categorie_{family}_id', f'type_{family}_id'
    condition = f'"categorie_id" = current_value({literal(category)})'
    matches = (f"""attribute(get_feature('{reference.id()}', 'id', "{field}"), 'categorie_id')"""
               f' = "{category}"')
    if family == 'desordre':
        fallback = literal(UNDEFINED_DISORDER_TYPE)
        condition += f""" OR "id" = {fallback} OR (current_value('{category}') = {literal(UNSET)}
            AND "id" = current_value('type_sans_categorie'))"""
        matches += f""" OR "{field}" = {fallback} OR ("{category}" = {literal(UNSET)}
            AND "{field}" = "type_sans_categorie")"""
    elif undefined:
        fallback = (f'CASE WHEN "{category}" IS NULL OR "{category}" = {literal(undefined[0])} '
                    f'THEN {literal(undefined[1])} END')
    else:
        fallback = 'NULL'
    relation_widget(layer, field, reference, condition)
    constraint(layer, field, matches, 'Choisissez un type dans cette catégorie.')
    default = f'CASE WHEN "{field}" IS NOT NULL AND ({matches}) THEN "{field}" ELSE {fallback} END'
    layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(default, True))


def trace_tab(layer, config, *, watercourse=False):
    fields = {'cree_le': 'Création', 'date_modification': 'Dernière modification',
              'date_validation': 'Validation', 'instant': 'Dernière saisie terrain',
              'capture_terrain': 'Capture de l’emprise'}
    fields = {name: label for name, label in fields.items() if layer.fields().indexFromName(name) >= 0}
    if not fields and not watercourse:
        return
    page = tab(config.invisibleRootContainer(), 'Traçabilité')
    if watercourse:
        add_fields(layer, page, ('source',))
    for name, label in fields.items():
        virtual = name + '_affichage'
        index = layer.addExpressionField(timestamp_expression(name), QgsField(virtual, QVariant.String))
        layer.setFieldAlias(index, label)
        config.setReadOnly(index, True)
        widget(layer, virtual, 'TextEdit')
        add_fields(layer, page, (virtual,))


def tracking_dates(layer, *, required=False):
    for field, label in (('date_debut', 'Début du suivi'), ('date_fin', 'Fin du suivi')):
        idx = layer.fields().indexFromName(field)
        if idx >= 0:
            layer.setFieldAlias(idx, label)
            widget(layer, field, 'DateTime', {**DATE_WIDGET, 'allow_null': not (required and field == 'date_debut')})


def heritage_form(layer, catalog, references, spec, author, photographs=None):
    config, root = form(layer)
    page = tab(root, LABELS[spec.table] if spec.table in FOLLOW_UP else 'Patrimoine')
    tracking(layer, author)
    layer.addExpressionField(literal(spec.table), QgsField('terrain_famille', QVariant.String))
    widget(layer, 'terrain_famille', 'Hidden')
    if spec.variants:
        widget(layer, 'type_initial', 'Hidden')
    if spec.parents:
        if len(spec.parents) > 1:
            add_fields(layer, page, ('famille',))
        add_fields(layer, page, ('parent_id',))
        constraint(layer, 'parent_id', parent_form(layer, catalog, spec.parents),
                   'Choisissez un parent autorisé pour cet objet.')
        layer.setFieldConstraint(layer.fields().indexFromName('parent_id'), QgsFieldConstraints.ConstraintNotNull,
                                 QgsFieldConstraints.ConstraintStrengthHard)
    if spec.table in FOLLOW_UP:
        names = FOLLOW_UP_FIELDS[spec.table]
        if spec.table == 'desordres':
            names = ('designation', 'categorie_desordre_id', 'type_desordre_id', *names[3:])
        for name in names:
            if name == 'valid':
                continue
            group = page
            if name == 'urgence_id':
                group = tab(page, 'Suivi du désordre')
                group.setIsGroupBox(True)
                group.setVisibilityExpression(
                    QgsOptionalExpression(QgsExpression("current_value('famille') = 'desordres'"), True))
            add_fields(layer, group, (name,))
    else:
        add_fields(layer, page, (field.name for field in sorted(spec.fields, key=lambda field: (
            field.name != 'designation', field.name.startswith('date_') or field.name == 'commentaire'))))
        if layer.geometryType() == Qgis.GeometryType.Line:
            add_length_display(layer, config, page, 'longueur_m_affichage', 'length($geometry)', 'Longueur géométrique (m)')
    for field in spec.fields:
        index = layer.fields().indexFromName(field.name)
        if field.reference:
            reference_widget(layer, field, references[field.reference])
        elif field.name.startswith('date_'):
            widget(layer, field.name, 'DateTime', {**DATE_WIDGET, 'allow_null': not field.required})
        elif field.name == 'commentaire':
            widget(layer, field.name, 'TextEdit', {'IsMultiline': True})
        elif field.name == 'invasive':
            widget(layer, field.name, 'CheckBox', {
                'CheckedState': '1', 'UncheckedState': '0', 'AllowNullState': False})
        if field.required and field.name == 'designation':
            constraint(layer, field.name, 'length(trim("designation"))>0', 'Saisissez une désignation.')
        if field.required:
            layer.setFieldConstraint(index, QgsFieldConstraints.ConstraintNotNull, QgsFieldConstraints.ConstraintStrengthHard)
        if field.default:
            layer.setDefaultValueDefinition(index, QgsDefaultValue(field.default))
        if field.name == 'urgence_id':
            expression = '''CASE WHEN "famille"='desordres' THEN coalesce("urgence_id",'RefUrgence:99')
                             ELSE 'RefUrgence:99' END'''
            layer.setDefaultValueDefinition(index, QgsDefaultValue(expression, True))
            constraint(layer, field.name, '''"famille"='desordres' OR "urgence_id"='RefUrgence:99' ''',
                       'Une visite du patrimoine exige une urgence indéfinie.')
        if field.name in ('date_debut', 'date_observation') and field.required:
            layer.setDefaultValueDefinition(index, QgsDefaultValue("format_date(now(), 'yyyy-MM-dd')"))
    if spec.table not in FOLLOW_UP:
        tracking_dates(layer, required=True)
    if layer.fields().indexFromName('date_fin') >= 0:
        constraint(layer, 'date_fin', '"date_debut" IS NULL OR "date_fin" IS NULL OR "date_fin">="date_debut"',
                   'La fin doit suivre ou égaler le début.')
    if spec.valid:
        widget(layer, 'valid', 'Hidden')
        layer.setDefaultValueDefinition(layer.fields().indexFromName('valid'), QgsDefaultValue('0'))
    if photographs:
        photo_tab = tab(root, 'Photographies')
        photo_tab.addChildElement(QgsAttributeEditorRelation(photographs.id(), photo_tab))
    if spec.table == 'observations':
        title = f"""concat('Observation · ', format_date(to_date("date_observation"), '{DATE_FORMAT}'), ' · ',
            attribute(get_feature('{catalog.id()}',map('famille',"famille",'id',"parent_id")),'libelle'))"""
    else:
        title = f"""attribute(get_feature('{catalog.id()}',map(
            'famille',{literal(spec.table)},'id',"id")),'libelle')"""
    layer.setDisplayExpression(f"""coalesce(nullif(trim("designation"), ''), {title}, {literal(LABELS[spec.table])})""")
    trace_tab(layer, config)
    layer.setEditFormConfig(config)


def capture_form(layer, catalog, references, status_id, author_id, photographs, categories, undefined):
    config, root = form(layer)
    pages = {name: tab(root, name) for name in GROUPS}
    info = tab(pages['Prestation'], 'Associations conservées au bureau')
    info.setIsGroupBox(True)
    info.setVisibilityExpression(QgsOptionalExpression(QgsExpression('"verrou" IS NOT NULL'), True))
    add_fields(layer, info, ('verrou',))
    widget(layer, 'verrou', 'TextEdit', {'IsMultiline': True})
    for field in ('origine', 'verrou'):
        config.setReadOnly(layer.fields().indexFromName(field), True)
    layer.setDefaultValueDefinition(layer.fields().indexFromName('origine'), QgsDefaultValue("''"))
    choices(layer, 'origine', [
        ('À choisir', ''),
        ('Emprise du patrimoine', 'Patrimoine de rattachement'),
        ('Dessin à réaliser', 'À dessiner'),
        ('Emprise dessinée', 'Prestation'),
        ('Géométrie des objets associés', 'Objets associés'),
    ])
    add_fields(layer, pages['Prestation'], ('famille', 'parent_id'))
    add_fields(layer, pages['Prestation'], ('origine',))
    for name, fields in GROUPS.items():
        add_fields(layer, pages[name], tuple(f for f in fields if f not in ('famille', 'parent_id')))
    for field in ('famille', 'parent_id', 'categorie_prestation_id', 'type_prestation_id', 'date_debut', 'date_fin',
                  'prestataire_id', 'technicien_id', 'cote_id', 'position_id', 'rive_id'):
        editable = '"verrou" IS NULL'
        props = config.dataDefinedFieldProperties(field)
        props.setProperty(QgsEditFormConfig.Editable, QgsProperty.fromExpression(editable))
        config.setDataDefinedFieldProperties(field, props)
    position = tab(pages['Détails'], 'Cours d’eau')
    position.setIsGroupBox(True)
    position.setVisibilityExpression(
        QgsOptionalExpression(QgsExpression("current_value('famille') = 'cours_eau'"), True))
    add_fields(layer, position, ('rive_id',))
    tracking(layer, author_id)
    widget(layer, 'capture_terrain', 'Hidden')
    parent = parent_form(layer, catalog, TARGETS)
    constraint(layer, 'parent_id', f"""{parent} AND "famille" NOT IN ('ah','desordres')""",
               'Choisissez un patrimoine de rattachement valide.')
    choices(layer, 'categorie_prestation_id', categories)
    for ref, field in REFERENCES.items():
        if ref == 'types_prestations':
            classified_type(layer, references[ref], 'prestation', undefined)
        else:
            relation_widget(layer, field, references[ref])
    for field in REQUIRED:
        layer.setFieldConstraint(layer.fields().indexFromName(field), QgsFieldConstraints.ConstraintNotNull,
                                 QgsFieldConstraints.ConstraintStrengthHard)
    for field in ('date_debut', 'date_fin'):
        widget(layer, field, 'DateTime', {'display_format': DATE_FORMAT, 'field_format': 'yyyy-MM-dd', 'calendar_popup': True})
    constraint(layer, 'date_fin', 'to_date("date_fin") >= to_date("date_debut")', 'La fin doit suivre ou égaler le début.')
    defaults = {'date_debut': "format_date(now(), 'yyyy-MM-dd')", 'date_fin': "format_date(now(), 'yyyy-MM-dd')",
                'statut_id': literal(status_id), 'technicien_id': literal(author_id),
                **{field: literal(value) for field, value in LOCATION_DEFAULTS.items()}}
    if undefined:
        defaults['categorie_prestation_id'] = literal(undefined[0])
    for field, expr in defaults.items():
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expr))
    config.setReuseLastValue(layer.fields().indexFromName('prestataire_id'), True)
    widget(layer, 'description', 'TextEdit', {'IsMultiline': True})
    photo_tab = tab(root, 'Photographies')
    photo_tab.addChildElement(QgsAttributeEditorRelation(photographs.id(), photo_tab))
    layer.setDisplayExpression(f"""coalesce(nullif(trim("designation"), ''), concat(
        attribute(get_feature('{references['types_prestations'].id()}', 'id', "type_prestation_id"), 'libelle'),
        ' · ', format_date(to_date("date_debut"), '{DATE_FORMAT}'), ' · ',
        attribute(get_feature('{catalog.id()}',map('famille',"famille",'id',"parent_id")),'libelle')))""")
    trace_tab(layer, config)
    layer.setEditFormConfig(config)


def mapping(folder, project, group, family):
    """Le FID sert au canevas. Seul le couple famille, UUID ouvre la fiche."""
    title, view, shape = {
        'desordres': ('Désordres', 'suivi', 'desordre_geom'),
        'observations': ('Observations localisées', 'visites', 'observation_geom'),
        'prestations': ('Prestations', 'interventions', 'dessin'),
    }[family]
    for dim, (_, label) in DIMENSIONS.items():
        drawing = add_layer(project, None, gpkg(folder, shape + '_' + dim, title + ' · ' + label), editable=True)
        for field in drawing.fields():
            widget(drawing, field.name(), 'Hidden')
        layer = add_layer(project, group, gpkg(folder, view + '_' + dim, title + ' — ' + dim.capitalize()))
        if family == 'observations':
            group.findLayer(layer.id()).setItemVisibilityChecked(False)
        # L’identification ouvre la fiche métier par famille et UUID dans QField.
        # Une vue ne possède donc aucun formulaire d’attributs concurrent. En
        # particulier, les fournisseurs OGR peuvent exposer le FID d’une vue
        # différemment selon leur version, ce qui décale les indices enregistrés.
        config, root = form(layer)
        tab(root, title)
        for field in layer.fields():
            widget(layer, field.name(), 'Hidden')
        layer.setEditFormConfig(config)
        layer.setDisplayExpression(f"""coalesce(nullif(trim("designation"), ''), {literal(title)})""")
        if family == 'prestations':
            layer.setOpacity(1)
            symbol = layer.renderer().symbol()
            symbol.setDataDefinedProperty(QgsSymbol.Property.Opacity,
                QgsProperty.fromExpression('CASE WHEN "verrou" IS NULL THEN 100 ELSE 55 END'))


def background(project, tree):
    """Le fond XYZ n'est sollicité que si l'utilisateur l'active."""
    group = tree.addGroup('Fonds de carte')
    osm = QgsRasterLayer('type=xyz&url=https://tile.openstreetmap.org/%7Bz%7D/%7Bx%7D/%7By%7D.png'
                         '&zmin=0&zmax=19', 'OpenStreetMap', 'wms')
    osm.serverProperties().setAttribution('© les contributeurs d’OpenStreetMap')
    osm.serverProperties().setAttributionUrl('https://www.openstreetmap.org/copyright')
    if not osm.isValid():
        raise ValueError('Le fournisseur XYZ de QGIS est indisponible.')
    add_layer(project, group, osm, identifiable=False)
    group.findLayer(osm.id()).setItemVisibilityChecked(False)


def photo_segment_expression(source, catalog):
    """Limiter les noms embarqués aux racines présentes dans le catalogue."""
    roots = {(feature['famille'], feature['id']) for feature in catalog.getFeatures()
             if feature['famille'] in (*DIRECT_ROOTS, 'ah', 'cours_eau')}
    rivers = dict(source.execute('SELECT id,designation FROM cours_eau'))
    counts = {}
    for designation in rivers.values():
        key = designation_key(designation)
        counts[key] = counts.get(key, 0) + 1
    names = {('cours_eau', uid): name for uid, name in rivers.items() if ('cours_eau', uid) in roots
             and counts[designation_key(name)] == 1}
    for family in (*DIRECT_ROOTS, 'ah'):
        names.update(((family, uid), name) for uid, name in source.execute(f'SELECT id,designation FROM {family}')
                     if (family, uid) in roots)
    # Une chaîne vide bloque le repli pour une racine connue sans nom portable.
    # Un argument NULL invaliderait toute la carte dans une expression QGIS.
    segments = dict.fromkeys(roots, '')
    for key, name in names.items():
        try:
            segments[key] = new_photo_designation(name)
        except ValueError:
            continue
    args = ', '.join(f'{literal(family + "/" + uid)}, {literal(name)}'
                     for (family, uid), name in sorted(segments.items()))
    return f'map({args})'


def photo_naming(prestations, observations, catalog, segments, editable_roots):
    """Parcours des trois niveaux de patrimoine autorisés."""
    def feature(layer, key):
        return f"get_feature({literal(layer.id())}, 'id', {key})"

    def parent(value):
        return (f"get_feature({literal(catalog.id())},"
                f" map('famille', attribute({value}, 'parent_famille'), 'id', attribute({value}, 'parent_id')))")

    components = ', '.join(map(literal, sorted(AH_COMPONENTS)))
    roots = ', '.join(map(literal, sorted(DIRECT_ROOTS)))
    secondary = ', '.join(map(literal, sorted(SECONDARY)))
    forbidden = QgsExpression.quotedString(FORBIDDEN_NAME)
    reserved = QgsExpression.quotedString(RESERVED_NAME)
    layer_ids = ', '.join(f'{literal(family)}, {literal(layer.id())}'
                          for family, layer in sorted(editable_roots.items()))

    prestation = feature(prestations, '"prestation_id"')
    observation = feature(observations, '"observation_id"')
    variables = (
        ('fiche_photo', f'CASE WHEN "prestation_id" IS NOT NULL THEN {prestation} ELSE {observation} END'),
        ('lien_photo', f"""get_feature({literal(catalog.id())},
            map('famille', attribute(@fiche_photo, 'famille'), 'id', attribute(@fiche_photo, 'parent_id')))"""),
        ('objet_photo', f"""CASE WHEN attribute(@lien_photo, 'famille') = 'desordres'
            THEN {parent('@lien_photo')} ELSE @lien_photo END"""),
        ('secondaire_photo', f"attribute(@objet_photo, 'famille') IN ({secondary})"),
        ('structure_photo', f"CASE WHEN @secondaire_photo THEN {parent('@objet_photo')} ELSE @objet_photo END"),
        ('composant_photo', f"attribute(@structure_photo, 'famille') IN ({components})"),
        ('racine_photo', f"CASE WHEN @composant_photo THEN {parent('@structure_photo')} ELSE @structure_photo END"),
        ('famille_photo', "attribute(@racine_photo, 'famille')"),
        ('id_racine_photo', "attribute(@racine_photo, 'id')"),
        ('cle_photo', "@famille_photo || '/' || @id_racine_photo"),
        ('segments_photo', segments),
        ('nom_photo', f"""CASE WHEN map_exist(@segments_photo, @cle_photo)
            THEN map_get(@segments_photo, @cle_photo)
            ELSE attribute(get_feature(map_get(map({layer_ids}), @famille_photo), 'id', @id_racine_photo),
                           'designation') END"""),
        ('branche_photo', """CASE WHEN "prestation_id" IS NOT NULL THEN '/prestations'
            WHEN attribute(@lien_photo, 'famille') = 'desordres' THEN '/desordres'
            WHEN @secondaire_photo THEN '/' || attribute(@objet_photo, 'famille') ELSE '' END"""),
    )
    expression = f"""CASE WHEN (@famille_photo IN ({roots})
            OR (@famille_photo = 'ah' AND @composant_photo)
            OR (@famille_photo = 'cours_eau' AND @branche_photo = '/prestations'))
            AND length(@nom_photo) BETWEEN 1 AND 60 AND trim(@nom_photo) = @nom_photo
            AND right(@nom_photo,1) <> '.' AND regexp_match(@nom_photo, {forbidden}) = 0
            AND regexp_match(@nom_photo, {reserved}) = 0
        THEN 'medias/' || @famille_photo || '/' || @nom_photo ||
            CASE WHEN @composant_photo THEN '/' || attribute(@structure_photo, 'famille') ELSE '' END ||
            @branche_photo || '/' || {UUID_EXPR} || '.{{extension}}' END"""
    for name, value in reversed(variables):
        expression = f"with_variable('{name}', {value}, {expression})"
    return expression


def photo_form(layer, author_id, prestations, observations, catalog, segments, editable_roots):
    config, root = form(layer)
    page = tab(root, 'Photographie')
    if layer.fields().indexFromName('fichier_retenu') >= 0:
        message = tab(page, 'Image historique')
        message.setVisibilityExpression(QgsOptionalExpression(QgsExpression(
            """"fichier_retenu" IS NOT NULL AND coalesce(current_value('storage_key'), '') = ''"""), True))
        add_fields(layer, message, ('fichier_retenu',))
        index = layer.fields().indexFromName('fichier_retenu')
        layer.setFieldAlias(index, 'Disponibilité')
        config.setReadOnly(index, True)
    add_fields(layer, page, ('storage_key', 'designation', 'commentaire', 'date_photo'))
    tracking(layer, author_id)
    widget(layer, 'prestation_id', 'Hidden')
    widget(layer, 'observation_id', 'Hidden')
    widget(layer, 'valid', 'Hidden')
    widget(layer, 'storage_key', 'ExternalResource', PHOTO_WIDGET)
    constraint(layer, 'storage_key',
               '''"fid" >= 0 OR coalesce("storage_key",'')<>'' OR trim(coalesce("commentaire",''))<>'' ''',
               'Ajoutez une image ou un commentaire, ou annulez la photographie.')
    widget(layer, 'commentaire', 'TextEdit', {'IsMultiline': True})
    widget(layer, 'date_photo', 'DateTime', {'display_format': DATE_FORMAT, 'field_format': 'yyyy-MM-dd',
                                            'calendar_popup': True, 'allow_null': True})
    for field, expression in (('valid', '0'), ('date_photo', "format_date(now(), 'yyyy-MM-dd')")):
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expression))
    naming = photo_naming(prestations, observations, catalog, segments, editable_roots)
    layer.setCustomProperty('QFieldSync/attachment_naming', json.dumps({'storage_key': naming}))
    layer.setDisplayExpression(f'''coalesce(nullif(trim("designation"),''), nullif(trim("commentaire"),''),
        concat('Photographie ', format_date(to_date("date_photo"), '{DATE_FORMAT}')))''')
    trace_tab(layer, config)
    layer.setEditFormConfig(config)


def build_project(folder, source, srid, author_id, title='GEMAPI QField', *, specs, scope=None, progress=None, raster_layers=()):
    project = QgsProject(None, Qgis.ProjectCapabilities())
    qgz = folder / (PROJECT + '.qgz')
    project.setFileName(str(qgz))
    from .data import EDITION
    project.writeEntry('Patrimoine', 'edition', EDITION)
    project.setTitle(f'GEMAPI — {title}')
    crs = QgsCoordinateReferenceSystem(f'EPSG:{srid}')
    project.setCrs(crs)
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    tree = project.layerTreeRoot()
    capture = tree.addGroup('Prestations terrain')
    follow_up = tree.addGroup('Suivi du patrimoine') if 'observations' in specs else None
    heritage = tree.addGroup('Patrimoine')
    territory = tree.addGroup('Territoire')
    tables = tree.addGroup('Tables et référentiels')
    catalog = add_layer(project, None, gpkg(folder, 'catalogue', 'Catalogue patrimonial'))
    refs = {ref: add_layer(project, None, gpkg(folder, ref, f'Référentiel — {ref}'))
            for ref in sorted(REFERENCES.keys() | reference_tables(specs))}
    photos = add_layer(project, None, gpkg(folder, 'collecte_photos', 'Photographies terrain'), editable=True)
    add_layer(project, None, gpkg(folder, ASSOCIATION_TABLE, 'Associations des prestations'))
    command = add_layer(project, None, gpkg(folder, ACTION, 'Validation de la saisie'), editable=True)
    for field in command.fields():
        widget(command, field.name(), 'Hidden')
    status_id, = source.execute("SELECT id FROM statuts_prestations WHERE code='EN_COURS'").fetchone()
    categories = list(source.execute("""SELECT libelle,id FROM prestations_categorie c
        WHERE EXISTS(SELECT 1 FROM types_prestations WHERE categorie_id=c.id) ORDER BY ordre,libelle"""))
    undefined = source.execute("SELECT categorie_id,id FROM types_prestations WHERE code='INDEFINI'").fetchone()
    prestations = add_layer(project, None, gpkg(folder, 'collecte_prestations', 'Prestations'))
    pictures = relation(project, prestations, photos, 'prestation_id', 'Photographies de la prestation')
    capture_form(prestations, catalog, refs, status_id, author_id, pictures, categories, undefined)
    mapping(folder, project, capture, 'prestations')
    for family in FOLLOW_UP:
        mapping(folder, project, follow_up, family)
    rows = source.execute('SELECT f_table_name, f_geometry_column, geometry_type FROM geometry_columns '
                          'ORDER BY (geometry_type-1)%3, f_table_name').fetchall()
    rows.append(('troncons_virtuels', 'geom', 2))
    with closing(sqlite3.connect(folder / STORE)) as db:
        collection, = db.execute('SELECT identifiant FROM collecte_info').fetchone()
        context = {table.removeprefix('carte_') for table, in db.execute(
                "SELECT table_name FROM gpkg_geometry_columns WHERE table_name LIKE 'carte_%'")}
    extent = QgsRectangle()
    extent.setMinimal()
    parents = []
    children = []
    for spec in specs.values():
        if progress:
            progress('Construction des formulaires terrain')
        variants = tuple(spec.layers())
        for table, kind in variants:
            title = LABELS[spec.table]
            if spec.table in COMPONENTS:
                title = component_title(spec.table, (kind - 1) % 3)
            elif len(variants) > 1:
                title += ' · ' + ('point', 'ligne', 'surface')[(kind-1) % 3]
            layer = gpkg(folder, table, title)
            if spec.table in FOLLOW_UP:
                group = None
            else:
                group = heritage if layer.isSpatial() else tables
            add_layer(project, group, layer, editable=group is not None)
            photographs = (relation(project, layer, photos, 'observation_id', 'Photographies de l’observation')
                           if spec.table == 'observations' else None)
            heritage_form(layer, catalog, refs, spec, author_id, photographs)
            field_permissions(layer, spec.table)
            if spec.table == 'digues' and scope and not scope.ids['systemes']:
                layer.setReadOnly(True)
            if layer.isSpatial():
                extent.combineExtentWith(layer.extent())
            parents.append((layer, spec.table))
            if spec.parents and group is not None:
                children.append((layer, spec.parents))
    observation_layer, = [layer for layer, family in parents if family == 'observations']
    editable_roots = {family: layer for layer, family in parents if family in DIRECT_ROOTS and not layer.readOnly()}
    photo_form(photos, author_id, prestations, observation_layer, catalog,
               photo_segment_expression(source, catalog), editable_roots)
    for table, geom, kind in rows:
        if (table in specs and table not in ROOT_EXTENTS) or table not in (*ROOT_EXTENTS, *TARGETS, 'communes', 'contour_administratif', 'bassin_hydrographique', 'troncons_virtuels'):
            continue
        subset = f'{geom} IS NOT NULL' if geom.startswith('geom_') and geom != 'geom_reference' else ''
        if table not in context:
            continue
        if progress:
            progress('Construction des couches de consultation')
        target = TARGETS.get(table)
        if table in ROOT_EXTENTS:
            title = LABELS.get(table, 'Systèmes d’endiguement') + ' — Emprises'
        else:
            title = target.label if target else {'communes': 'Communes', 'contour_administratif': 'Contour administratif',
                                              # BEGIN GEMAPI
                                              'bassin_hydrographique': 'Bassin versant',
                                              # END GEMAPI
                                              'troncons_virtuels': 'Tronçons'}[table]
        if subset:
            title += ' · ' + ('point', 'ligne', 'surface')[(kind-1) % 3]
        layer = gpkg(folder, 'carte_' + table, title)
        add_layer(project, heritage if target or table in ROOT_EXTENTS or scope and table == 'troncons_virtuels' else territory, layer,
                  identifiable=table not in ('communes', 'contour_administratif', 'bassin_hydrographique'))
        if scope and table == 'cours_eau':
            rivers = ','.join(literal(uid) for family, uid in sorted(scope.selected) if family == table)
            if rivers:
                # La vue initiale d’une sélection ne couvre que ses cours d’eau métier.
                for feature in layer.getFeatures(QgsFeatureRequest().setFilterExpression(f'"id" IN ({rivers})')):
                    if feature.hasGeometry():
                        extent.combineExtentWith(feature.geometry().boundingBox())
        elif not scope or any(family == table for family, _ in scope.selected):
            extent.combineExtentWith(layer.extent())
        if table == 'communes':
            layer.renderer().setSymbol(QgsFillSymbol.createSimple({
                'color': '#f2eee3', 'style': 'no' if raster_layers else 'solid',
                'outline_color': QColor('#f2eee3').darker(125).name(),
                'outline_width': '0.25'}))
        elif table == 'contour_administratif':
            symbol = QgsFillSymbol.createSimple({
                'color': '#637865', 'style': 'no' if raster_layers else 'solid',
                'outline_color': QColor('#637865').darker(125).name(),
                'outline_width': '0.25'})
            symbol.setOpacity(0.55)
            layer.renderer().setSymbol(symbol)
        # BEGIN GEMAPI
        elif table == 'bassin_hydrographique':
            layer.renderer().setSymbol(QgsFillSymbol.createSimple({
                'style': 'no', 'outline_color': '#145d91', 'outline_width': '0.7'}))
        # END GEMAPI
        if table not in (*ROOT_EXTENTS, 'communes', 'bassin_hydrographique') and not target:
            tree.findLayer(layer.id()).setItemVisibilityChecked(False)
        config, root = form(layer)
        summary = tab(root, 'Patrimoine' if target or table in ROOT_EXTENTS else 'Territoire')
        if table == 'troncons_virtuels':
            add_fields(layer, summary, ('designation',))
            for name in ('debut_m', 'fin_m'):
                add_length_display(layer, config, summary, name + '_affichage', f'"{name}"', ALIASES[name])
        else:
            add_fields(layer, summary, ('nom', 'designation', 'commentaire', 'categorie',
                                        'date_debut', 'date_fin', 'type_ecoulement', 'insee'))
        if layer.geometryType() == Qgis.GeometryType.Line and (target or table == 'troncons_virtuels'):
            expression = '"fin_m" - "debut_m"' if table == 'troncons_virtuels' else 'length($geometry)'
            add_length_display(layer, config, summary, 'longueur_m_affichage', expression, 'Longueur géométrique (m)')
        tracking_dates(layer)
        trace_tab(layer, config, watercourse=table == 'cours_eau')
        if table == 'troncons_virtuels':
            layer.setDisplayExpression(trunk_expression())
        else:
            layer.setDisplayExpression('"designation"' if target or table in ROOT_EXTENTS else '"nom"')
        if target:
            parents.append((layer, table))
        layer.setEditFormConfig(config)
    for layer, family in parents:
        if family in FOLLOW_UP:
            continue
        config = layer.editFormConfig()
        group = tab(config.invisibleRootContainer(), 'Objets liés')
        for child, allowed in children:
            if family in allowed:
                rel = relation(project, layer, child, 'parent_id', child.name(), family=True,
                               parent_family='terrain_famille' if family in specs else 'famille')
                group.addChildElement(QgsAttributeEditorRelation(rel.id(), group))
        if group.children():
            layer.setEditFormConfig(config)
    systemes = add_layer(project, tables, gpkg(folder, 'systemes', 'Systèmes d’endiguement'))
    systemes.setDisplayExpression('"designation"')
    config, root = form(systemes)
    add_fields(systemes, tab(root, 'Système d’endiguement'),
               ('designation', 'classement', 'population_protegee', 'niveau_protection', 'date_debut', 'date_fin'))
    tracking_dates(systemes)
    systemes.setEditFormConfig(config)
    add_rasters(project, tree, folder, raster_layers)
    background(project, tree)
    roles = {layer.source().split('|layername=')[1].split('|')[0]: layer.id()
             for layer in project.mapLayers().values() if '|layername=' in layer.source()}
    config = {
        'roles': roles, 'mission': collection, 'auteur': author_id, 'srid': srid,
        'familles': {**LABELS, 'prestations': 'Prestation', 'systemes': 'Système d’endiguement'},
        'parents': {**{k: list(v.parents) for k, v in specs.items()}, 'prestations': list(TARGETS)},
        'tables': {**{k: dict(v.layers()) for k, v in specs.items()},
                   'cours_eau': {'carte_cours_eau': 5},
                   'prestations': {'collecte_prestations': 100}, 'systemes': {'systemes': 100}},
        'composants': list(LINKED_OBJECTS), 'principaux': PRINCIPALS,
        'categories': [dict(id=key, libelle=name) for name, key in categories],
        'defauts': dict(LOCATION_DEFAULTS, statut_id=status_id, technicien_id=author_id,
                       categorie_prestation_id=undefined[0], type_prestation_id=undefined[1]),
        'champs': {k: [f.name for f in v.fields] for k, v in specs.items() if k in FOLLOW_UP},
        'libelles': ALIASES, 'retenus': sorted('/'.join(key) for key in scope.retained_associations) if scope else [],
    }
    QgsExpressionContextUtils.setProjectVariable(project, 'gemapi_mission', json.dumps(config, ensure_ascii=False))
    heritage.setExpanded(False)
    territory.setExpanded(False)
    if scope and scope.extent:
        extent = QgsRectangle(*scope.extent)
    if scope and extent.isEmpty() and not extent.isNull():
        extent.grow(100)
    if not extent.isEmpty():
        extent.scale(1.15)
        view = QgsReferencedRectangle(extent, crs)
        project.viewSettings().setDefaultViewExtent(view)
        if scope:
            project.viewSettings().setPresetFullExtent(view)
    project_metadata = project.metadata()
    project_metadata.setAuthor('GEMAPI QField')
    project.setMetadata(project_metadata)
    if not project.write(str(qgz)):
        raise OSError('Impossible d’écrire le projet terrain.')
    project.clear()
    with TemporaryDirectory(dir=folder) as temp:
        styled = Path(temp) / qgz.name
        charter_archive(qgz, styled, terrain=True, complete_history=scope is None)
        styled.replace(qgz)
    return qgz
