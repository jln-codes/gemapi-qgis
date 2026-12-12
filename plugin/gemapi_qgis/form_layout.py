"""Présentation des formulaires GEMAPI, indépendante des écritures métier."""
from xml.etree import ElementTree as ET
from qgis.core import QgsDataSourceUri

from .linked_objects import SUPPORTS, CLASSIFICATION, OPTIONAL_TYPE
from .form_catalog import (FORM_SUPPORTS, FORM_TARGETS, PRESTATION_VIEWS, RELATION_TABS, business_expression,
                           parent_expression, reference_layer_ids, section_expression, SURVEILLANCE_TABLES)

STRUCTURAL = {'systemes', 'digues', 'ah', 'ah_sections', 'ah_ouvrage',
              'ah_stockage', 'sites_terrestres'}
TRACE = ('id', 'version', 'cree_le', 'cree_par', 'date_modification', 'modifie_par')
LABELS = {'nom': 'Nom', 'designation': 'Désignation', 'libelle': 'Libellé',
          'commentaire': 'Commentaire', 'id': 'Identifiant (UUID)', 'version': 'Révision',
          'cree_le': 'Création', 'cree_par': 'Auteur de création', 'modifie_par': 'Dernier auteur',
          'date_modification': 'Dernière modification', 'valid': 'Validé',
          'valide_par': 'Validé par', 'date_validation': 'Date de validation',
          'date_debut': 'Début', 'date_fin': 'Fin', 'ah_id': 'Aménagement hydraulique',
          'systeme_endiguement_id': 'Système d’endiguement', 'cours_eau_id': 'Cours d’eau',
          'type_partie_id': 'Type de partie', 'type_structure_id': 'Type de structure',
          'type_id': 'Type', 'type_cheminement_id': 'Type de cheminement',
          'famille_vegetation': 'Famille de végétation', 'rive_id': 'Rive',
          'fonction_id': 'Fonction',
          'materiau_id': 'Matériau', 'position_id': 'Position', 'cote_id': 'Côté',
          'source_id': 'Source de l’information', 'source_trace': 'Source du tracé',
          'identifiant_externe': 'Référence externe', 'surface_ha': 'Surface (ha)',
          'longueur': 'Longueur (m)', 'largeur_max': 'Largeur maximale (m)',
          'hauteur': 'Hauteur (m)', 'annee_construction': 'Année de construction',
          'population_protegee': 'Population protégée', 'niveau_protection': 'Niveau de protection',
          'dimension_horizontale': 'Dimension horizontale (m)',
          'dimension_verticale': 'Dimension verticale (m)', 'categorie': 'Catégorie'}
PRESENTATION_WIDGET = 'GemapiFeatureForm'
PARENT_WIDGET = 'GemapiPatrimonyParent'
TERRITORIAL = ('contour_administratif', 'bassin_hydrographique')
AREA_DIVISORS = {'surface_m2': 1, 'surface_ha': 10000, 'surface_km2': 1000000}
HYDRO_FIELDS = {
    'gemapi_cours_composantes': ('num_geometries($geometry)','Nombre de composantes géométriques',2),
    'gemapi_cours_qualifie': ('coalesce("direction"=1 AND num_geometries($geometry)=1,false)',
                             'Qualification calculée : orientation et composante unique',1),
}
NOTICE = ('Le rattachement nécessite gemapi-qgis actif. '
          'Si les deux listes ne sont pas visibles, fermez la fiche et activez l’extension. '
          'Aucun rattachement ne doit être saisi ici sous forme d’UUID.')


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})


def set_text(layer, tag, value):
    element = layer.find(tag)
    if element is None:
        element = ET.SubElement(layer, tag)
    element.text = value


def container(parent, name, tab=False, columns=1):
    return node(parent, 'attributeEditorContainer', name=name, type='Tab' if tab else 'GroupBox',
                groupBox=0 if tab else 1, columnCount=columns, showLabel=1)


def configure(root, db):
    """Appliquer une présentation commune aux variantes géométriques du projet."""
    layers = root.findall('projectlayers/maplayer')
    properties=root.find('properties')
    if properties is None:properties=node(root,'properties')
    scope=properties.find('gemapi')
    if scope is None:scope=node(properties,'gemapi')
    role=scope.find('interface')
    if role is None:role=node(scope,'interface',type='QString')
    role.text='desktop'
    layers_by_table = reference_layer_ids(layers)
    for layer in layers:
        table = QgsDataSourceUri(layer.findtext('datasource')).table()
        if not table:
            continue
        if table in (*PRESTATION_VIEWS,*SURVEILLANCE_TABLES):layer.set('readOnly','1')
        configure_table(layer, table, db, layers_by_table)
        fields = [row[1] for row in db.execute(f'PRAGMA table_xinfo("{table}")')]
        if table == 'cours_eau':
            configure_watercourse_form(layer)
            configure_authors(layer, layers_by_table, fields)
            continue
        if table in PRESTATION_VIEWS:
            configure_prestation_form(layer, table, db, layers_by_table)
            configure_authors(layer, layers_by_table, fields)
            continue
        if table in TERRITORIAL:
            node(layer.find('attributeEditorForm'), 'attributeEditorField',
                 name='surface_km2_numerique', index=2, showLabel=1)
            continue
        if 'cree_par' in fields:
            configure_authors(layer, layers_by_table, fields)
        if table not in FORM_SUPPORTS and table not in STRUCTURAL and table != 'photos':
            continue
        catalogue = list(db.execute(f'PRAGMA table_xinfo("{table}")'))
        columns = [row[1] for row in catalogue]
        required_fields = {row[1] for row in catalogue if row[3]}
        foreign_keys = {row[3]:(row[2],row[4]) for row in db.execute(f'PRAGMA foreign_key_list("{table}")')}
        old = layer.find('attributeEditorForm')
        if table == 'ah_stockage':
            for field in layer.findall("fieldConfiguration/field[@name='categorie']"):
                layer.find('fieldConfiguration').remove(field)
        if old is not None:
            layer.remove(old)
        form = node(layer, 'attributeEditorForm')
        if table in SURVEILLANCE_TABLES:
            note=node(form,'attributeEditorTextElement',name='gemapi_surveillance_notice',showLabel=0)
            note.text = PHOTO_NOTICE if table == 'photos' else SURVEILLANCE_NOTICE
        sheet = container(form, 'Fiche', tab=True)
        identification = container(sheet, 'Identification', columns=1)
        parent = container(sheet, 'Rattachement', columns=1)
        details = container(sheet, 'Caractéristiques', columns=2)
        notes = container(sheet, 'Informations complémentaires', columns=1)
        if table in RELATION_TABS:
            linked = container(form, 'Relations', tab=True)
            hint = node(linked, 'attributeEditorTextElement', name='gemapi_relations', showLabel=0)
            hint.text = 'Activez gemapi-qgis pour consulter les objets liés.'
        trace = container(form, 'Traçabilité', tab=True)
        configs = layer.find('fieldConfiguration')
        aliases = layer.find('aliases')
        editable = layer.find('editable')
        if aliases is None: aliases = node(layer, 'aliases')
        if editable is None: editable = node(layer, 'editable')
        parents = [FORM_TARGETS[p].fk for p in FORM_SUPPORTS.get(table, ())]
        by_name = {f.get('name'): f for f in configs.findall('field')}
        # One native multi-field wrapper owns all alternative foreign keys.
        for field in columns:
            if table == 'ah_sections' and field == 'longueur_m':
                continue
            if table == 'ah_stockage' and field in AREA_DIVISORS:
                continue
            if field not in by_name:
                if field not in (*TRACE, 'designation','cote_id','position_id', 'prestation_id', 'ordre') and (table, field) != ('ah','categorie'):
                    continue
                cfg = node(configs,'field',name=field)
                widget = node(cfg,'editWidget',type='TextEdit')
                node(widget,'config')
            else:
                cfg = by_name[field]
                widget = cfg.find('editWidget')
            if field == 'id':
                widget.set('type', PRESENTATION_WIDGET)
            if field in ('cote_id','position_id') or (table == 'observations' and field == 'urgence_id'):
                defaults = layer.find('defaults')
                default = defaults.find(f"default[@field='{field}']")
                if default is None:
                    default = node(defaults,'default',field=field,applyOnUpdate='0')
                default.set('expression', repr({'urgence_id':'RefUrgence:99','cote_id':'RefCote:99','position_id':'RefPosition:99'}[field]))
            if field in parents:
                widget.clear(); widget.set('type', PARENT_WIDGET if field == parents[0] else 'Hidden')
                continue
            if field in ('ah_id','systeme_endiguement_id','cours_eau_id','observation_id','prestation_id'):
                target, display = {'ah_id':('ah','designation'), 'systeme_endiguement_id':('systemes','designation'),
                                   'cours_eau_id':('cours_eau','designation'),
                                   'observation_id':('observations','designation'), 'prestation_id':('qgis_prestations_fiches','designation')}[field]
                widget.clear();widget.set('type','ValueRelation')
                options = node(node(widget,'config'),'Option',type='Map')
                for key,val,typ in [('Layer',layers_by_table[target],'QString'),('Key','id','QString'),
                                    ('Value',display,'QString'),('AllowNull','false' if field in required_fields else 'true','bool'),
                                    ('OrderByValue','true','bool'),('UseCompleter','false','bool')]:
                    node(options,'Option',name=key,value=val,type=typ)
            if widget.get('type')=='ValueRelation':
                for option in widget.findall("config/Option/Option[@name='UseCompleter']"):
                    option.set('value','false')
            if field in foreign_keys:
                target,key=foreign_keys[field]
                if target in layers_by_table and target not in STRUCTURAL and target not in FORM_SUPPORTS:
                    target_fields={row[1] for row in db.execute(f'PRAGMA table_info("{target}")')}
                    if 'libelle' in target_fields:
                        widget.clear();widget.set('type','ValueRelation')
                        options=node(node(widget,'config'),'Option',type='Map')
                        for k,v,typ in [('Layer',layers_by_table[target],'QString'),('Key',key,'QString'),
                                        ('Value','libelle','QString'),('OrderByValue','true','bool'),
                                        ('AllowNull','false' if field in required_fields else 'true','bool'),
                                        ('UseCompleter','false','bool')]:
                            node(options,'Option',name=k,value=v,type=typ)
            label = field_label(field)
            if table in SUPPORTS:
                label = {'longueur':'Longueur déclarée (m)', 'largeur_max':'Largeur maximale déclarée (m)',
                         'hauteur':'Hauteur déclarée (m)', 'dimension_horizontale':'Dimension horizontale déclarée (m)',
                         'dimension_verticale':'Dimension verticale déclarée (m)'}.get(field,label)
            required = table in CLASSIFICATION and field == CLASSIFICATION[table][0] and table not in OPTIONAL_TYPE
            required |= table in ('cheminements', 'vegetation') and field == 'designation'
            required |= field in required_fields and field not in TRACE and field != 'valid'
            if required: label += ' *'
            alias = aliases.find(f"alias[@field='{field}']")
            if alias is None: alias = node(aliases, 'alias', field=field, index=columns.index(field))
            alias.set('name', label)
            if field in TRACE:
                dest = trace
                lock = editable.find(f"field[@name='{field}']")
                if lock is None: lock = node(editable, 'field', name=field)
                lock.set('editable', '0')
            elif field in ('nom', 'designation', 'libelle', 'type_id', 'type_partie_id',
                           'type_structure_id', 'type_cheminement_id', 'famille_vegetation'):
                dest = identification
            elif field in ('ah_id', 'systeme_endiguement_id', 'cours_eau_id','observation_id','prestation_id'):
                dest = parent
            elif field in ('commentaire', 'source_id', 'source_trace', 'valid', 'valide_par', 'date_validation'):
                dest = notes
            else:
                dest = details
            node(dest, 'attributeEditorField', name=field, index=columns.index(field), showLabel=1)
            if field in ('commentaire', 'suite', 'evolution'):
                widget.clear(); widget.set('type', 'TextEdit')
                options = node(node(widget, 'config'), 'Option', type='Map')
                node(options, 'Option', name='IsMultiline', type='bool', value='true')
            if field == 'date_validation':
                # La valeur ISO conserve la zone et les fractions de seconde du modèle.
                widget.clear()
                widget.set('type','TextEdit')
            if field in ('date_debut','date_fin','date_observation','date_photo'):
                widget.clear(); widget.set('type', 'DateTime')
                options = node(node(widget, 'config'), 'Option', type='Map')
                for key, value, typ in [('field_format','yyyy-MM-dd','QString'),
                                         ('display_format','dd/MM/yyyy','QString'),
                                         ('calendar_popup','true','bool'),('allow_null','false' if field in required_fields else 'true','bool')]:
                    node(options, 'Option', name=key, type=typ, value=value)
            if field in ('population_protegee','annee_construction'):
                widget.clear();widget.set('type','Range')
                options=node(node(widget,'config'),'Option',type='Map')
                for key,val,typ in [('Min','-2147483648','int'),('Max','2147483647','int'),
                                    ('Step','1','int'),('AllowNull','true','bool'),('Style','SpinBox','QString')]:
                    node(options,'Option',name=key,value=val,type=typ)
        if table == 'ah_stockage':
            for index, field in enumerate(AREA_DIVISORS, start=len(columns) - len(AREA_DIVISORS)):
                node(details, 'attributeEditorField', name=field + '_numerique', index=index, showLabel=1)
        if table == 'ah_sections':
            node(details,'attributeEditorField',name='longueur_m_numerique',index=len(columns)-1,showLabel=1)
            lock=editable.find("field[@name='longueur_m_numerique']")
            if lock is None:lock=node(editable,'field',name='longueur_m_numerique')
            lock.set('editable','0')
        # Put the designation before classification, irrespective of SQL column order.
        identification[:] = sorted(identification, key=lambda x: x.get('name') not in ('nom','designation','libelle'))
        if parents:
            node(parent, 'attributeEditorField', name=parents[0], index=columns.index(parents[0]), showLabel=0)
            notice = node(parent, 'attributeEditorTextElement', name='gemapi_parent_notice', showLabel=0)
            notice.text = NOTICE
        for group in (identification, parent, details, notes):
            if not len(group): sheet.remove(group)
        set_text(layer, 'editorlayout', 'tablayout')
        set_text(layer, 'editforminit', '')
        set_text(layer, 'editforminitcodesource', '0')
        set_text(layer, 'editforminitcode', '')
        set_text(layer, 'editforminitfilepath', '')


def field_label(field):
    extra = {'urgence_id':'Urgence', 'categorie_desordre_id':'Catégorie de désordre',
             'type_desordre_id':'Type de désordre', 'suite_apporter_id':'Suite à apporter',
             'type_prestation_id':'Type de prestation', 'storage_key':'Photographie',
             'observation_id':'Observation', 'prestation_id':'Prestation', 'ordre':'Ordre d’affichage', 'site_terrestre_id':'Site terrestre',
             'type_prestation_id':'Type de prestation', 'technicien_id':'Technicien', 'statut_id':'Statut', 'prestataire_id':'Prestataire',
             'lieu_dit':'Lieu-dit', 'classement':'Classement', 'debut_m':'Début (m)', 'fin_m':'Fin (m)', 'date_observation':'Date de visite',
             'date_photo':'Date de prise de vue', 'evolution':'Évolution', 'type_geometrie':'Géométrie',
             'nombre_desordres':'Nombre de désordres', 'longueur_m':'Longueur (m)',
             'surface_m2':'Surface (m²)', 'surface_m2_numerique':'Surface (m²)',
             'surface_ha_numerique':'Surface (ha)', 'surface_km2_numerique':'Surface (km²)',
             'gemapi_parent':'Rattachement', 'longueur_m_numerique':'Longueur géométrique (m)'}
    return LABELS.get(field) or extra.get(field) or field.removesuffix('_id').replace('_',' ').capitalize()


def configure_authors(layer, ids, fields):
    configs = layer.find('fieldConfiguration')
    if configs is None:
        configs = node(layer, 'fieldConfiguration')
    aliases = layer.find('aliases')
    if aliases is None:
        aliases = node(layer, 'aliases')
    editable = layer.find('editable')
    if editable is None:
        editable = node(layer, 'editable')
    for field in (field for field in TRACE if field in fields and field != 'id'):
        alias = aliases.find(f"alias[@field='{field}']")
        if alias is None:
            alias = node(aliases, 'alias', field=field)
        alias.set('name', field_label(field))
        alias.set('index', str(fields.index(field)))
        lock = editable.find(f"field[@name='{field}']")
        if lock is None:
            lock = node(editable, 'field', name=field)
        lock.set('editable', '0')
        if field not in ('cree_par', 'modifie_par'):
            continue
        cfg = configs.find(f"field[@name='{field}']")
        if cfg is None:
            cfg = node(configs, 'field', name=field)
        widget = cfg.find('editWidget')
        if widget is None:
            widget = node(cfg, 'editWidget')
        widget.clear()
        widget.set('type', 'ValueRelation')
        options = node(node(widget, 'config'), 'Option', type='Map')
        for key, value, kind in (
            ('Layer', ids['techniciens'], 'QString'), ('Key', 'id', 'QString'),
            ('Value', 'nom_complet', 'QString'), ('AllowNull', 'true', 'bool')
        ):
            node(options, 'Option', name=key, value=value, type=kind)


def configure_table(layer, table, db, ids):
    fields = {r[1] for r in db.execute(f'PRAGMA table_xinfo("{table}")') if r[2].upper()!='BLOB'}
    if not fields:
        return
    expression = business_expression(table, fields, ids)
    if expression:
        set_text(layer,'previewExpression',expression)
    expressions = layer.find('expressionfields')
    if expressions is None:
        expressions = node(layer,'expressionfields')
    if table == 'techniciens':
        node(expressions, 'field', name='nom_complet',
             expression="""trim(concat("prenom", ' ', "nom"))""",
             type=10, typeName='text', length=0, precision=0, subType=0, comment='')
    if table == 'cours_eau':
        for field in list(expressions):
            if field.get('name') in HYDRO_FIELDS:expressions.remove(field)
        for name,(formula,label,kind) in HYDRO_FIELDS.items():
            node(expressions,'field',name=name,expression=formula,type=kind,typeName='bool' if kind==1 else 'integer',
                 length=0,precision=0,subType=0,comment='Indicateur calculé ; modèle physique 906 inchangé')
            fields.add(name)
        fields.difference_update(('section','valide'))
    if table == 'ah_sections':
        for field in list(expressions):
            if field.get('name') in ('gemapi_section','longueur_m_numerique'):expressions.remove(field)
        node(expressions,'field',name='longueur_m_numerique',expression='length($geometry)',
             type=6,typeName='double',length=0,precision=2,subType=0,comment='Mesure de présentation, SCR métrique de stockage')
        fields.discard('longueur_m');fields.add('longueur_m_numerique')
    if table == 'qgis_prestations_fiches':
        for expression_field in list(expressions):
            if expression_field.get('name') in ('quantite_numerique','gemapi_parent'):
                expressions.remove(expression_field)
    if 'quantite' in fields and table.startswith('qgis_prestations_'):
        node(expressions, 'field', name='quantite_numerique',
             expression="""try(to_real(replace(trim("quantite"), ',', '.')), NULL)""",
             type=6, typeName='double', length=0, precision=0, subType=0, comment='')
        fields.add('quantite_numerique')
    if table == 'ah_stockage' or table in TERRITORIAL:
        for field in (field for field in AREA_DIVISORS if field in fields):
            name = field + '_numerique'
            expression = f'area($geometry) / {AREA_DIVISORS[field]}'
            if table in TERRITORIAL:
                expression = f'round({expression}, 2)'
            node(expressions, 'field', name=name, expression=expression,
                 type=6, typeName='double', length=0, precision=0, subType=0, comment='')
            fields.remove(field)
            fields.add(name)
    for field, formula in [('gemapi_parent', parent_expression(table,ids))]:
        if formula:
            node(expressions,'field',name=field,expression=formula,type=10,typeName='text',
                 length=0,precision=0,subType=0,comment='')
            fields.add(field)
    config = layer.find('attributetableconfig')
    if config is None:
        config = node(layer,'attributetableconfig')
    columns = config.find('columns')
    if columns is None:
        columns = node(config,'columns')
    columns.clear()
    ordered = ['libelle','nom','designation','gemapi_parent',
               'ah_id','systeme_endiguement_id','cours_eau_id','type_prestation','prestataire','statut','technicien',
               'type_prestation_id','prestataire_id','statut_id','technicien_id','type_desordre_id','urgence_id','type_partie_id','type_structure_id','type_id',
               'type_cheminement_id','famille_vegetation','categorie','classement','population_protegee',
               'niveau_protection','date_debut','date_fin','date_observation','date_photo',
               'longueur_m','longueur_m_numerique','surface_ha_numerique','surface_m2_numerique','surface_km2_numerique',
               'debut_m','fin_m','abrege','insee','quantite','unite','storage_key']
    aliases = layer.find('aliases')
    if aliases is None:
        aliases = node(layer,'aliases')
    visible = [field for field in ordered if field in fields]
    if table == 'cours_eau':visible += ['direction',*HYDRO_FIELDS]
    if table == 'qgis_prestations_fiches':
        visible = [name for name in visible if name not in ('type_prestation_id','prestataire_id','statut_id','technicien_id','cours_eau_id')]
    elif table.startswith('qgis_prestations_carte_') and 'cours_eau_id' in visible:
        visible.remove('cours_eau_id')
    if 'prestation_id' in fields:
        visible = ['prestation_id', *(f for f in ('site_terrestre_id','ah_id') if f in fields)]
    for field in visible:
        width = 225 if field in ordered[:9] else 145
        node(columns,'column',type='field',name=field,hidden=0,width=width)
        alias = aliases.find(f"alias[@field='{field}']")
        if alias is None:
            alias = node(aliases,'alias',field=field)
        alias.set('name',field_label(field))
        if field in HYDRO_FIELDS:alias.set('name',HYDRO_FIELDS[field][1])
    for field in sorted(fields.difference(visible)):
        node(columns,'column',type='field',name=field,hidden=1,width=-1)
    node(columns,'column',type='actions',hidden=1,width=-1)


PRESTATION_NOTICE = ('Vue en lecture seule. La création et l’édition des prestations '
                    'se font depuis l’extension gemapi-qgis.')
SURVEILLANCE_NOTICE = ('Vue en lecture seule. La création, la correction et la suppression '
                      'se font depuis le module Surveillance de gemapi-qgis.')
PHOTO_NOTICE = ('Vue en lecture seule. Gérez la photographie depuis le module Prestations ou '
                'Surveillance, selon son rattachement.')


def configure_watercourse_form(layer):
    """Indicateurs hydrographiques visibles, sans nouveau prérequis métier."""
    old=layer.find('attributeEditorForm')
    if old is not None:layer.remove(old)
    form=node(layer,'attributeEditorForm');sheet=container(form,'Fiche',tab=True)
    identity=container(sheet,'Identification');qualification=container(sheet,'Qualification hydrographique')
    trace=container(form,'Traçabilité',tab=True)
    configs=layer.find('fieldConfiguration');editable=layer.find('editable');aliases=layer.find('aliases')
    if editable is None:editable=node(layer,'editable')
    if aliases is None:aliases=node(layer,'aliases')
    names=['id','designation','type_ecoulement','direction','source',*(field for field in TRACE if field not in ('id', 'version')),*HYDRO_FIELDS]
    for field in names:
        cfg=configs.find(f"field[@name='{field}']")
        if cfg is None:cfg=node(configs,'field',name=field)
        widget=cfg.find('editWidget')
        if widget is None:widget=node(cfg,'editWidget',type='TextEdit')
        if field in HYDRO_FIELDS or field=='direction':
            widget.clear();widget.set('type','CheckBox' if field!='gemapi_cours_composantes' else 'TextEdit')
            options=node(node(widget,'config'),'Option',type='Map')
            if widget.get('type')=='CheckBox':
                for key,val,typ in [('CheckedState','1','int'),('UncheckedState','0','int'),('AllowNull','true' if field=='direction' else 'false','bool')]:
                    node(options,'Option',name=key,value=val,type=typ)
        if field=='id':widget.set('type',PRESENTATION_WIDGET)
        dest=qualification if field in (*HYDRO_FIELDS,'direction') else trace if field in TRACE else identity
        node(dest,'attributeEditorField',name=field,index=names.index(field),showLabel=1)
        label='Orientation confirmée (sens de numérisation)' if field=='direction' else HYDRO_FIELDS[field][1] if field in HYDRO_FIELDS else field_label(field)
        alias=aliases.find(f"alias[@field='{field}']")
        if alias is None:alias=node(aliases,'alias',field=field)
        alias.set('name',label)
        if field in (*HYDRO_FIELDS,*TRACE):
            lock=editable.find(f"field[@name='{field}']")
            if lock is None:lock=node(editable,'field',name=field)
            lock.set('editable','0')
    note=node(qualification,'attributeEditorTextElement',name='Qualification :',showLabel=0)
    note.text=('Indicateurs informatifs, sans prérequis pour les prestations actuelles. '
               'Toute modification du tracé invalide l’orientation enregistrée. '
               'L’admissibilité comme axe exige en plus un tracé simple, ouvert et de longueur positive.')
    set_text(layer,'editorlayout','tablayout')
    for tag in ('editforminit','editforminitcode','editforminitfilepath'):set_text(layer,tag,'')
    set_text(layer,'editforminitcodesource','0')


def configure_prestation_form(layer, table, db, ids):
    """Vue native strictement consultative, sans les treize FK alternatives."""
    from .record import TARGETS
    columns = [row[1] for row in db.execute(f'PRAGMA table_xinfo({table})')]
    expressions = layer.find('expressionfields')
    # Les vues géométriques portent les codes. Le catalogue fournit les mêmes
    # libellés que dans la fiche de consultation, par UUID métier.
    for name in ('type_prestation', 'statut', 'prestataire', 'technicien'):
        if name not in columns:
            catalogue = ids['qgis_prestations_fiches']
            node(expressions, 'field', name=name, type=10, typeName='text', length=0,
                 precision=0, subType=0, comment='',
                 expression=f"""attribute(get_feature('{catalogue}', 'id', "id"), '{name}')""")
    for expression_field in list(expressions):
        if expression_field.get('name') in ('gemapi_parent_family','gemapi_parent_name'):
            expressions.remove(expression_field)
    for name, kind in (('gemapi_parent_family','family'),('gemapi_parent_name','name')):
        cases = []
        for family, target in TARGETS.items():
            label = target.label.replace("'", "''")
            if kind == 'family':
                result = f"'{label}'"
            else:
                value = f'''attribute(get_feature('{ids[family]}','id',"{target.fk}"),'{target.name}')'''
                result = section_expression(value,f'"{target.fk}"') if family=='ah_sections' else f"coalesce({value},'Sans désignation')"
            cases.append(f'WHEN "{target.fk}" IS NOT NULL THEN {result}')
        node(expressions,'field',name=name,expression='CASE '+' '.join(cases)+' END',
             type=10,typeName='text',length=0,precision=0,subType=0,comment='')
    all_names = columns + [field.get('name') for field in expressions]
    old = layer.find('attributeEditorForm')
    if old is not None: layer.remove(old)
    form = node(layer, 'attributeEditorForm')
    note = node(form, 'attributeEditorTextElement', name='gemapi_prestation_notice', showLabel=0)
    note.text = PRESTATION_NOTICE
    sheet = container(form, 'Fiche', tab=True)
    groups = [
        (container(sheet,'Identification'), ('designation',)),
        (container(sheet,'Rattachement',columns=2), ('gemapi_parent_family','gemapi_parent_name')),
        (container(sheet,'Intervention',columns=2), ('type_prestation','statut','date_debut','date_fin',
                                                     'prestataire','technicien','quantite','unite','cote_id','position_id','rive_id')),
        (container(sheet,'Description'), ('description',)),
        (container(form,'Photographies',tab=True,columns=2), ()),
        (container(form,'Mesures historiques',tab=True,columns=2), ('type_geometrie','longueur_m','surface_m2','surface_ha','nombre_points','origine_mesures','capture_le')),
        (container(form,'Traçabilité',tab=True,columns=2), tuple(field for field in TRACE if field in columns)),
    ]
    photo_tab = next(group for group, fields in groups if group.get('name') == 'Photographies')
    photo_note = node(photo_tab, 'attributeEditorTextElement', name='gemapi_photo_notice', showLabel=0)
    photo_note.text = 'Ouvrez gemapi-qgis pour consulter les photographies.'
    configs, aliases, editable = (layer.find(tag) for tag in ('fieldConfiguration','aliases','editable'))
    shown = {field for _, fields in groups for field in fields}
    for field in all_names:
        cfg = configs.find(f"field[@name='{field}']")
        if cfg is None: cfg = node(configs,'field',name=field)
        cfg.clear();cfg.set('name',field)
        widget = node(cfg,'editWidget',type=PRESENTATION_WIDGET if field=='id' else 'TextEdit' if field in shown else 'Hidden')
        options = node(node(widget,'config'),'Option',type='Map')
        if field == 'description':
            node(options,'Option',name='IsMultiline',type='bool',value='true')
        localization = {'cote_id':'cotes', 'position_id':'positions', 'rive_id':'rives'}
        if field in localization:
            widget.set('type','ValueRelation')
            for key, val in [('Layer',ids[localization[field]]),('Key','id'),('Value','libelle')]:
                node(options,'Option',name=key,value=val,type='QString')
        if field in ('date_debut','date_fin'):
            widget.set('type','DateTime')
            for key, val, typ in [('field_format','yyyy-MM-dd','QString'),('display_format','dd/MM/yyyy','QString'),
                                   ('calendar_popup','true','bool')]:
                node(options,'Option',name=key,value=val,type=typ)
        alias = aliases.find(f"alias[@field='{field}']")
        if alias is None: alias=node(aliases,'alias',field=field)
        label = {'gemapi_parent_family':'Famille du patrimoine','gemapi_parent_name':'Patrimoine de rattachement',
                 'quantite':'Quantité déclarée','unite':'Unité déclarée','designation':'Désignation',
                 'capture_le':'Date de capture','origine_mesures':'Origine des mesures'}.get(field,field_label(field))
        alias.set('name',label)
        lock=editable.find(f"field[@name='{field}']")
        if lock is None: lock=node(editable,'field',name=field)
        lock.set('editable','0')
    for group, fields in groups:
        for field in fields:
            node(group,'attributeEditorField',name=field,index=all_names.index(field),showLabel=1)
    set_text(layer,'editorlayout','tablayout')
    for tag in ('editforminit','editforminitcode','editforminitfilepath'): set_text(layer,tag,'')
    set_text(layer,'editforminitcodesource','0')
    set_text(layer,'readOnly','1')
