"""Construction du projet mobile et de ses formulaires natifs."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from qgis.PyQt.QtCore import QVariant
from qgis.core import (
    Qgis, QgsAttributeEditorContainer, QgsAttributeEditorField, QgsAttributeEditorQmlElement, QgsExpressionContextUtils,
    QgsAttributeEditorRelation, QgsCoordinateReferenceSystem, QgsDataSourceUri,
    QgsDefaultValue, QgsEditFormConfig, QgsEditorWidgetSetup, QgsExpression, QgsField,
    QgsFieldConstraints, QgsFillSymbol, QgsMapLayer,
    QgsOptionalExpression, QgsProject, QgsProperty, QgsRasterLayer, QgsRectangle, QgsReferencedRectangle,
    QgsRelation, QgsRelationContext, QgsVariantUtils, QgsVectorLayer,
)
from qgis.PyQt.QtGui import QColor

from .association_store import COMMAND, TABLE as ASSOCIATION_TABLE
from .data import DATABASE, DIMENSIONS, PROJECT, REFERENCES, REQUIRED, STORE, TARGETS
from .heritage import FOLLOW_UP, LABELS, UNSET
from .heritage_store import reference_tables
from .scope import TRONCONS
from ..cartography import COMPONENTS, charter_archive, component_title
from ..date_display import DATE_FORMAT, timestamp_expression
from ..photo_paths import MEDIA_ROOTS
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
    command = QgsAttributeEditorQmlElement('', pages['Prestation'])
    command.setShowLabel(False)
    command.setQmlCode("""import QtQuick
import QtQuick.Controls
Button {
    text: "Emprise et associations"
    onClicked: iface.executeAction("qfield://gemapi-emprise")
}""")
    pages['Prestation'].addChildElement(command)
    add_fields(layer, pages['Prestation'], ('origine',))
    for name, fields in GROUPS.items():
        add_fields(layer, pages[name], tuple(f for f in fields if f not in ('famille', 'parent_id')))
    for field in ('famille', 'parent_id', 'categorie_prestation_id', 'type_prestation_id', 'date_debut', 'date_fin',
                  'prestataire_id', 'technicien_id', 'cote_id', 'position_id', 'rive_id'):
        editable = '"verrou" IS NULL'
        if field in ('famille', 'parent_id'):
            editable += """ AND "parent_capture" IS NULL
                            AND ("selection_initiale" IS NULL OR coalesce("origine",'')='')
                            AND coalesce("origine",'') <> 'Patrimoine de rattachement'
                            AND coalesce(aggregate('Associations des prestations','count',"id",
                              "prestation_id"=attribute(@parent,'id') AND "famille"<>'desordres'),0)=0"""
        props = config.dataDefinedFieldProperties(field)
        props.setProperty(QgsEditFormConfig.Editable, QgsProperty.fromExpression(editable))
        config.setDataDefinedFieldProperties(field, props)
    position = tab(pages['Détails'], 'Cours d’eau')
    position.setIsGroupBox(True)
    position.setVisibilityExpression(
        QgsOptionalExpression(QgsExpression("current_value('famille') = 'cours_eau'"), True))
    add_fields(layer, position, ('rive_id',))
    tracking(layer, author_id)
    for field in ('capture_terrain', 'parent_capture', 'type_capture', 'selection_initiale', 'emprise'):
        widget(layer, field, 'Hidden')
    parent = parent_form(layer, catalog, TARGETS)
    constraint(layer, 'parent_id', f"""{parent} AND "famille" NOT IN ('ah','desordres')""",
               'Choisissez un patrimoine de rattachement valide.')
    constraint(layer, 'origine',
               """coalesce("origine" IN ('À dessiner','Prestation','Patrimoine de rattachement',
                                         'Objets associés'), FALSE)
                  AND ("parent_capture" IS NULL OR "parent_capture" = ("famille" || '/' || "parent_id"))""",
               'Ouvrez Emprise et associations pour choisir une emprise valide.')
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
    photo_tab.setVisibilityExpression(
        QgsOptionalExpression(QgsExpression("""$id > 0 AND
            ("origine" <> 'À dessiner' OR $id <= @gemapi_derniere_prestation_exportee)"""), True))
    photo_tab.addChildElement(QgsAttributeEditorRelation(photographs.id(), photo_tab))
    layer.setDisplayExpression(f"""coalesce(nullif(trim("designation"), ''), concat(
        attribute(get_feature('{references['types_prestations'].id()}', 'id', "type_prestation_id"), 'libelle'),
        ' · ', format_date(to_date("date_debut"), '{DATE_FORMAT}'), ' · ',
        attribute(get_feature('{catalog.id()}',map('famille',"famille",'id',"parent_id")),'libelle')))""")
    trace_tab(layer, config)
    layer.setEditFormConfig(config)


def observation_layers(folder, project, group, owner, *, family='observations'):
    """Les dessins ne portent que la référence de la fiche existante."""
    from .observation_shapes import drawings

    key = 'observation_id' if family == 'observations' else 'desordre_id'
    label = 'Observations localisées' if family == 'observations' else 'Dessins de désordres'
    cfg = owner.editFormConfig()
    page = tab(cfg.invisibleRootContainer(), 'Localisation facultative')
    if family == "observations":
        page.setVisibilityExpression(QgsOptionalExpression(QgsExpression(
        """"famille" <> 'desordres'"""), True))
    owner.addExpressionField(owner.displayExpression(), QgsField('libelle_fiche', QVariant.String))
    widget(owner, 'libelle_fiche', 'Hidden')
    for table, kind, title in drawings(DIMENSIONS, family):
        layer = add_layer(project, group, gpkg(folder, table, label + ' · ' + title), editable=True)
        config, root = form(layer)
        add_fields(layer, tab(root, 'Observation'), (key,))
        widget(layer, 'fid', 'Hidden')
        widget(layer, key, 'ValueRelation', {
            'Layer': owner.id(), 'Key': 'id', 'Value': 'libelle_fiche',
            'FilterExpression': """"famille" <> 'desordres'""" if family == "observations" else "",
            'OrderByValue': True, 'AllowNull': False, 'AllowMulti': False})
        rel = relation(project, owner, layer, key, layer.name())
        page.addChildElement(QgsAttributeEditorRelation(rel.id(), page))
        layer.setEditFormConfig(config)
        layer.setDisplayExpression(
            f"""attribute(get_feature('{owner.id()}','id',"{key}"),'libelle_fiche')""")
    if family == 'desordres':
        for suffix, (_, title) in DIMENSIONS.items():
            layer = add_layer(project, group, gpkg(folder, 'desordres_consultation_'+suffix,
                'Désordres hérités au départ · '+title), editable=False)
            layer.setDisplayExpression('"designation"')
    owner.setEditFormConfig(cfg)


def prestation_layers(folder, project, group, catalog, refs, photos, status_id, author_id, categories, undefined):
    """Un seul propriétaire des attributs, des photos et des liens, même en mode mixte."""
    owner = add_layer(project, group, gpkg(folder, 'collecte_prestations', 'Prestations'), editable=True)
    pictures = relation(project, owner, photos, 'prestation_id', 'Photographies de la prestation')
    capture_form(owner, catalog, refs, status_id, author_id, pictures, categories, undefined)
    cfg = owner.editFormConfig()
    drawings = tab(cfg.invisibleRootContainer(), 'Dessin')
    drawings.setVisibilityExpression(QgsOptionalExpression(QgsExpression(
        """"verrou" IS NULL AND "origine" IN ('Prestation','À dessiner')"""), True))
    owner.addExpressionField(owner.displayExpression(),
                             QgsField('libelle_fiche', QVariant.String))
    widget(owner, 'libelle_fiche', 'Hidden')
    for suffix, (_, label) in DIMENSIONS.items():
        for prefix, title, editable in (('dessin', 'Dessin', True), ('carte', 'Emprise au départ', False)):
            layer = add_layer(project, group, gpkg(folder, f'{prefix}_{suffix}', f'{title} · {label}'),
                              editable=editable)
            form_config, root = form(layer)
            page = tab(root, 'Prestation')
            add_fields(layer, page, ('prestation_id',))
            widget(layer, 'fid', 'Hidden')
            options = {'Layer': owner.id(), 'Key': 'id', 'Value': 'libelle_fiche',
                       'OrderByValue': True, 'AllowNull': False, 'AllowMulti': False}
            rel = relation(project, owner, layer, 'prestation_id', layer.name())
            if editable:
                options['FilterExpression'] = """"verrou" IS NULL AND "origine" IN ('Prestation','À dessiner')"""
                for field, expr in (('instant', UTC_EXPR), ('auteur_id', literal(author_id))):
                    widget(layer, field, 'Hidden')
                    idx = layer.fields().indexFromName(field)
                    layer.setDefaultValueDefinition(idx, QgsDefaultValue(expr, field == 'instant'))
                drawings.addChildElement(QgsAttributeEditorRelation(rel.id(), drawings))
            widget(layer, 'prestation_id', 'ValueRelation', options)
            layer.setEditFormConfig(form_config)
            layer.setDisplayExpression(
                f"""attribute(get_feature('{owner.id()}','id',"prestation_id"),'libelle_fiche')""")
    owner.setEditFormConfig(cfg)
    return owner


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


def photo_naming(prestations, observations, catalog):
    """Parcours des trois niveaux de patrimoine autorisés."""
    def feature(layer, key):
        return f"get_feature({literal(layer.id())}, 'id', {key})"

    def parent(value):
        return (f"get_feature({literal(catalog.id())},"
                f" map('famille', attribute({value}, 'parent_famille'), 'id', attribute({value}, 'parent_id')))")

    roots = ', '.join(map(literal, sorted(MEDIA_ROOTS)))
    def directory(value):
        return f"(attribute({value}, 'famille') || '/' || attribute({value}, 'id'))"

    prestation = feature(prestations, '"prestation_id"')
    observation = feature(observations, '"observation_id"')
    # Le catalogue vivant porte aussi le parent des désordres. La clé est un couple.
    return f"""with_variable('fiche_photo',
        CASE WHEN "prestation_id" IS NOT NULL THEN {prestation} ELSE {observation} END,
        with_variable('lien_photo', get_feature({literal(catalog.id())},
            map('famille', attribute(@fiche_photo, 'famille'), 'id', attribute(@fiche_photo, 'parent_id'))),
        with_variable('objet_photo', CASE WHEN attribute(@lien_photo, 'famille') = 'desordres'
            THEN {parent('@lien_photo')} ELSE @lien_photo END,
        with_variable('parent_photo', {parent('@objet_photo')},
        with_variable('racine_photo', {parent('@parent_photo')},
        with_variable('dossier_photo', CASE
            WHEN attribute(@objet_photo, 'famille') IN ({roots}) THEN {directory('@objet_photo')}
            WHEN attribute(@parent_photo, 'famille') IN ({roots})
                THEN {directory('@parent_photo')} || '/' || {directory('@objet_photo')}
            WHEN attribute(@racine_photo, 'famille') IN ({roots})
                THEN {directory('@racine_photo')} || '/' || {directory('@parent_photo')} || '/' || {directory('@objet_photo')}
            END,
        CASE WHEN @dossier_photo IS NOT NULL
            THEN 'medias/' || @dossier_photo || '/' || {UUID_EXPR} || '.{{extension}}' END))))))"""


def photo_form(layer, author_id, prestations, observations, catalog):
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
    widget(layer, 'commentaire', 'TextEdit', {'IsMultiline': True})
    widget(layer, 'date_photo', 'DateTime', {'display_format': DATE_FORMAT, 'field_format': 'yyyy-MM-dd',
                                            'calendar_popup': True, 'allow_null': True})
    for field, expression in (('valid', '0'), ('date_photo', "format_date(now(), 'yyyy-MM-dd')")):
        layer.setDefaultValueDefinition(layer.fields().indexFromName(field), QgsDefaultValue(expression))
    layer.setCustomProperty('QFieldSync/attachment_naming',
                            json.dumps({'storage_key': photo_naming(prestations, observations, catalog)}))
    layer.setDisplayExpression(f'''coalesce(nullif(trim("designation"),''), nullif(trim("commentaire"),''),
        concat('Photographie ', format_date(to_date("date_photo"), '{DATE_FORMAT}')))''')
    trace_tab(layer, config)
    layer.setEditFormConfig(config)


def build_project(folder, source, srid, author_id, title='GEMAPI QField', *, specs, scope=None, progress=None):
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
    command = add_layer(project, None, gpkg(folder, COMMAND, 'Choix des associations'), editable=True)
    for field in command.fields():
        widget(command, field.name(), 'Hidden')
    for field, expression in (('instant', UTC_EXPR), ('auteur_id', literal(author_id))):
        command.setDefaultValueDefinition(command.fields().indexFromName(field), QgsDefaultValue(expression))
    status_id, = source.execute("SELECT id FROM statuts_prestations WHERE code='EN_COURS'").fetchone()
    categories = source.execute("""SELECT libelle,id FROM prestations_categorie c
        WHERE EXISTS(SELECT 1 FROM types_prestations WHERE categorie_id=c.id) ORDER BY ordre,libelle""")
    undefined = source.execute("SELECT categorie_id,id FROM types_prestations WHERE code='INDEFINI'").fetchone()
    prestations = prestation_layers(folder, project, capture, catalog, refs, photos, status_id, author_id,
                                    categories, undefined)
    QgsExpressionContextUtils.setProjectVariable(project, 'gemapi_parents_prestation', json.dumps(tuple(TARGETS)))
    last_fid = prestations.maximumValue(prestations.fields().indexFromName('fid'))
    QgsExpressionContextUtils.setProjectVariable(project, 'gemapi_derniere_prestation_exportee',
                                                 0 if QgsVariantUtils.isNull(last_fid) else int(last_fid))
    rows = source.execute('SELECT f_table_name, f_geometry_column, geometry_type FROM geometry_columns '
                          'ORDER BY (geometry_type-1)%3, f_table_name').fetchall()
    rows.append(('troncons_virtuels', 'geom', 2))
    if scope:
        with closing(sqlite3.connect(folder / STORE)) as db:
            context = {table.removeprefix('carte_') for table, in db.execute(
                "SELECT table_name FROM gpkg_geometry_columns WHERE table_name LIKE 'carte_%'")}
    extent = QgsRectangle()
    extent.setMinimal()
    parents = []
    children = []
    linked_choices = {}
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
                group = follow_up
            else:
                group = heritage if layer.isSpatial() else tables
            add_layer(project, group, layer, editable=True)
            photographs = (relation(project, layer, photos, 'observation_id', 'Photographies de l’observation')
                           if spec.table == 'observations' else None)
            heritage_form(layer, catalog, refs, spec, author_id, photographs)
            if layer.isSpatial():
                extent.combineExtentWith(layer.extent())
            parents.append((layer, spec.table))
            if spec.parents:
                children.append((layer, spec.parents))
                for parent in spec.parents:
                    options = linked_choices.setdefault(parent, {}).setdefault(LABELS[spec.table], [])
                    options.append({'layer': layer.name(), 'geometry':
                                    ('Point', 'Ligne', 'Surface')[(kind-1) % 3] if layer.isSpatial() else None})
    observation_layer, = [layer for layer, family in parents if family == 'observations']
    targets = {family: [layer.name() for layer, key in parents if key == family]
               for family in (*TARGETS, 'desordres')}
    observation_layers(folder, project, follow_up, observation_layer)
    disorder_layer, = [layer for layer, family in parents if family == "desordres"]
    observation_layers(folder, project, follow_up, disorder_layer, family="desordres")
    photo_form(photos, author_id, prestations, observation_layer, catalog)
    QgsExpressionContextUtils.setProjectVariable(project, 'gemapi_associations', json.dumps({
        'prestations': [prestations.name()], **targets,
        'composants': {key: LABELS[key] for key in LINKED_OBJECTS},
        'retenues': sorted('/'.join(key) for key in scope.retained_associations) if scope else [],
    }, ensure_ascii=False))
    for table, geom, kind in rows:
        if table in specs or table not in (*TARGETS, 'communes', 'contour_administratif', 'bassin_hydrographique', 'troncons_virtuels'):
            continue
        subset = f'{geom} IS NOT NULL' if geom.startswith('geom_') and geom != 'geom_reference' else ''
        source_table = TRONCONS if table == 'troncons_virtuels' else table
        if scope:
            if table not in context:
                continue
        elif not source.execute(f'SELECT 1 FROM {source_table} WHERE {geom} IS NOT NULL LIMIT 1').fetchone():
            continue
        if progress:
            progress('Construction des couches de consultation')
        target = TARGETS.get(table)
        title = target.label if target else {'communes': 'Communes', 'contour_administratif': 'Contour administratif',
                                              # BEGIN GEMAPI
                                              'bassin_hydrographique': 'Bassin versant',
                                              # END GEMAPI
                                              'troncons_virtuels': 'Tronçons'}[table]
        if subset:
            title += ' · ' + ('point', 'ligne', 'surface')[(kind-1) % 3]
        layer = gpkg(folder, 'carte_' + table, title) if scope else spatial(
            folder, source_table, title, geom, subset, key='qgis_fid' if table == 'troncons_virtuels' else '',
            family=table if target else None)
        if scope:
            layer.addExpressionField('$id', QgsField('terrain_fid', QVariant.LongLong))
        add_layer(project, heritage if target or scope and table == 'troncons_virtuels' else territory, layer,
                  identifiable=table not in ('communes', 'contour_administratif', 'bassin_hydrographique'))
        if not scope or any(family == table for family, _ in scope.selected):
            extent.combineExtentWith(layer.extent())
        if table == 'communes':
            layer.renderer().setSymbol(QgsFillSymbol.createSimple({
                'color': '#f2eee3', 'outline_color': QColor('#f2eee3').darker(125).name(),
                'outline_width': '0.25'}))
        elif table == 'contour_administratif':
            symbol = QgsFillSymbol.createSimple({
                'color': '#637865', 'outline_color': QColor('#637865').darker(125).name(),
                'outline_width': '0.25'})
            symbol.setOpacity(0.55)
            layer.renderer().setSymbol(symbol)
        # BEGIN GEMAPI
        elif table == 'bassin_hydrographique':
            layer.renderer().setSymbol(QgsFillSymbol.createSimple({
                'style': 'no', 'outline_color': '#145d91', 'outline_width': '0.7'}))
        # END GEMAPI
        if table not in ('communes', 'bassin_hydrographique') and not target:
            tree.findLayer(layer.id()).setItemVisibilityChecked(False)
        config, root = form(layer)
        summary = tab(root, 'Patrimoine' if target else 'Territoire')
        add_fields(layer, summary, ('nom', 'designation', 'commentaire', 'categorie',
                                    'date_debut', 'date_fin', 'type_ecoulement', 'insee'))
        tracking_dates(layer)
        trace_tab(layer, config, watercourse=table == 'cours_eau')
        if table == 'troncons_virtuels':
            layer.setDisplayExpression("""coalesce(nullif(trim("designation"), ''), concat(
                'Tronçon ', format_number("debut_m",2), ' – ', format_number("fin_m",2), ' m'))""")
        else:
            layer.setDisplayExpression('"designation"' if target else '"nom"')
        if target:
            parents.append((layer, table))
        layer.setEditFormConfig(config)
    for layer, family in parents:
        if family == 'observations':
            continue
        config = layer.editFormConfig()
        group = tab(config.invisibleRootContainer(), 'Objets liés')
        for child, allowed in (*children, (prestations, TARGETS)):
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
    background(project, tree)
    QgsExpressionContextUtils.setProjectVariable(project, 'gemapi_enfants', json.dumps(linked_choices, ensure_ascii=False))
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
        charter_archive(qgz, styled, terrain=True)
        styled.replace(qgz)
    return qgz
