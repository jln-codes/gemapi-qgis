"""Présentation des formulaires GEMAPI, indépendante des écritures métier."""
from xml.etree import ElementTree as ET
from qgis.core import QgsDataSourceUri, QgsValueMapFieldFormatter

from .date_display import DATE_FORMAT, timestamp_expression
from .measure_display import LENGTH_WIDGET, length_fields
from .linked_objects import SUPPORTS, CLASSIFICATION, OPTIONAL_TYPE
from .form_catalog import (FORM_SUPPORTS, FORM_TARGETS, PRESTATION_VIEWS, RELATION_TABS, business_expression,
                           parent_expression, reference_layer_ids, section_expression, SURVEILLANCE_TABLES)

STRUCTURAL = {'systemes', 'digues', 'ah', 'ah_sections', 'ah_ouvrage',
              'ah_stockage', 'milieux_naturels'}
TRACE = ('id', 'version', 'cree_le', 'cree_par', 'date_modification', 'modifie_par')
ACTIVE_REFERENCES = {
    'prestataires': ('nom', 'actif'),
    'techniciens': ('nom', 'prenom', 'actif'),
    'types_prestations': ('categorie_id', 'code', 'libelle', 'actif'),
}
ACTIVE_CHECKBOX = {'CheckedState': 1, 'UncheckedState': 0, 'AllowNull': False}
VALIDATION_CHECKBOX = {'CheckedState': '1', 'UncheckedState': '0', 'AllowNullState': False}
VALIDATION_VALUES = {'map': [{'Oui': 1}, {'Non': 0}, {'Indéfini': QgsValueMapFieldFormatter.NULL_VALUE}]}
LABELS = {'nom': 'Nom', 'prenom': 'Prénom', 'actif': 'Actif',
          'categorie_id': 'Catégorie', 'designation': 'Désignation', 'libelle': 'Libellé',
          'commentaire': 'Commentaire', 'id': 'Identifiant (UUID)', 'version': 'Révision',
          'cree_le': 'Création', 'cree_par': 'Auteur de création', 'modifie_par': 'Dernier auteur',
          'date_modification': 'Dernière modification', 'valid': 'Validé',
          'date_debut': 'Début', 'date_fin': 'Fin', 'ah_id': 'Aménagement hydraulique',
          'systeme_endiguement_id': 'Système d’endiguement', 'cours_eau_id': "Cours d'eau",
          'ah_section_id': 'Cours d’eau AH', 'ah_ouvrage_id': 'Ouvrage AH', 'ah_stockage_id': 'Zone de stockage AH',
          'type_partie_id': 'Type de partie', 'type_structure_id': 'Type de structure',
          'type_id': 'Type', 'type_cheminement_id': 'Type de cheminement',
          'famille_vegetation': 'Famille de végétation', 'invasive': 'Végétation invasive', 'rive_id': 'Rive',
          'fonction_id': 'Fonction',
          'materiau_id': 'Matériau', 'position_id': 'Position', 'cote_id': 'Côté',
          'surface_ha': 'Surface (ha)',
          'population_protegee': 'Population protégée', 'niveau_protection': 'Niveau de protection',
          'categorie': 'Catégorie'}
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


def integer_checkbox(widget):
    widget.clear()
    widget.set('type', 'CheckBox')
    options = node(node(widget, 'config'), 'Option', type='Map')
    for key, value in ACTIVE_CHECKBOX.items():
        boolean = isinstance(value, bool)
        node(options, 'Option', name=key, type='bool' if boolean else 'int',
             value=str(value).lower() if boolean else value)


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
        effective_disorder = table.startswith('qgis_desordres_effectifs_')
        if effective_disorder:
            table = 'desordres'
        if table in (*PRESTATION_VIEWS,*SURVEILLANCE_TABLES):layer.set('readOnly','1')
        configure_table(layer, table, db, layers_by_table)
        # Ces vues exposent uniquement des relations existantes en consultation.
        if table in ('qgis_troncons_virtuels_carte', 'qgis_prestations__ah', 'qgis_prestations__milieux_naturels'):
            for option in layer.findall("fieldConfiguration/field/editWidget[@type='RelationReference']"
                                        "/config/Option/Option[@name='AllowNULL']"):
                option.set('value', 'false')
        columns_info = list(db.execute(f'PRAGMA table_xinfo("{table}")'))
        fields = [row[1] for row in columns_info]
        for name in ('ah_id', 'ah_ouvrage_id', 'ah_section_id', 'ah_stockage_id'):
            alias = layer.find(f"aliases/alias[@field='{name}']")
            if alias is not None:
                alias.set('name', field_label(name, table))
        if table in (*STRUCTURAL, *CLASSIFICATION) and 'date_debut' in fields:
            defaults = layer.find('defaults')
            if defaults is None:
                defaults = node(layer, 'defaults')
            start = defaults.find("default[@field='date_debut']")
            if start is None:
                start = node(defaults, 'default', field='date_debut')
            start.set('expression', "format_date(now(), 'yyyy-MM-dd')")
            start.set('applyOnUpdate', '0')
            for tag, field, expression, message in (
                    ('constraints', 'date_debut', None, None),
                    ('constraints', 'date_fin', None, None),
                    ('constraintExpressions', 'date_fin', '"date_fin" IS NULL OR "date_fin" >= "date_debut"',
                     'La fin du suivi doit suivre ou égaler le début.')):
                section = layer.find(tag)
                if section is None:
                    section = node(layer, tag)
                rule = section.find(f"constraint[@field='{field}']")
                if rule is None:
                    rule = node(section, 'constraint', field=field)
                if expression:
                    rule.set('exp', expression)
                    rule.set('desc', message)
                else:
                    flag = 1 if field == 'date_debut' else 4
                    rule.set('constraints', str(int(rule.get('constraints', '0')) | flag))
                    rule.set('notnull_strength' if flag == 1 else 'exp_strength', '1')
        if 'valid' in fields:
            defaults = layer.find('defaults')
            if defaults is None:
                defaults = node(layer, 'defaults')
            default = defaults.find("default[@field='valid']")
            if default is None:
                default = node(defaults, 'default', field='valid')
            default.set('expression', '1')
            default.set('applyOnUpdate', '0')
            configs = layer.find('fieldConfiguration')
            if configs is None:
                configs = node(layer, 'fieldConfiguration')
            cfg = configs.find("field[@name='valid']")
            if cfg is None:
                cfg = node(configs, 'field', name='valid')
            cfg.clear()
            cfg.set('name', 'valid')
            nullable = not next(row[3] for row in columns_info if row[1] == 'valid')
            widget = node(cfg, 'editWidget', type='ValueMap' if nullable else 'CheckBox')
            options = node(node(widget, 'config'), 'Option', type='Map')
            if nullable:
                # Le widget à trois états de QGIS peut afficher NULL comme coché.
                entries = node(options, 'Option', name='map', type='List')
                for entry in VALIDATION_VALUES['map']:
                    label, value = next(iter(entry.items()))
                    node(node(entries, 'Option', type='Map'), 'Option', name=label,
                         type='int' if isinstance(value, int) else 'QString', value=value)
            else:
                for key, value in VALIDATION_CHECKBOX.items():
                    node(options, 'Option', name=key, type='bool' if isinstance(value, bool) else 'QString',
                         value=str(value).lower() if isinstance(value, bool) else value)
        if table == 'cours_eau':
            configure_watercourse_form(layer)
            configure_authors(layer, layers_by_table, fields)
            continue
        if table in PRESTATION_VIEWS:
            configure_prestation_form(layer, table, db, layers_by_table)
            configure_authors(layer, layers_by_table, fields)
            continue
        if 'cree_par' in fields:
            configure_authors(layer, layers_by_table, fields)
        if table in TERRITORIAL or table == 'qgis_troncons_virtuels_carte':
            configs = layer.find('fieldConfiguration')
            if configs is None:
                configs = node(layer, 'fieldConfiguration')
            # Le champ de présentation active les mêmes conventions locales de saisie.
            id_field = configs.find("field[@name='id']")
            if id_field is None:
                id_field = node(configs, 'field', name='id')
            id_field.clear()
            id_field.set('name', 'id')
            node(node(id_field, 'editWidget', type=PRESENTATION_WIDGET), 'config')
            form = layer.find('attributeEditorForm')
            if form is None:
                form = node(layer, 'attributeEditorForm')
            form.clear()
            names = (('nom','surface_km2_numerique') if table in TERRITORIAL else
                     ('designation','digue_id','debut_m','fin_m','longueur_m_numerique'))
            for title, items in (('Fiche', names), ('Traçabilité', TRACE[1:])):
                page = container(form, title, tab=True)
                if title == 'Fiche' and table in TERRITORIAL:
                    node(page, 'attributeEditorTextElement', name='Note :', showLabel=1).text = 'Un seul multipolygone autorisé.'
                for name in items:
                    node(page, 'attributeEditorField', name=name, showLabel=1,
                         index=fields.index(name) if name in fields else len(fields))
            set_text(layer, 'editorlayout', 'tablayout')
            continue
        if table == 'types_desordre':
            # Le référentiel reste consultatif. Le contrôle fait aussi partie du SQL.
            constraints = layer.find('constraintExpressions')
            if constraints is None:
                constraints = node(layer, 'constraintExpressions')
            node(constraints, 'constraint', field='code', exp='regexp_match("code", \'^[A-Z]{3}$\')',
                 desc='Trois lettres majuscules de A à Z')
            alias = layer.find("aliases/alias[@field='code']")
            if alias is not None:
                alias.set('name', 'Code (3 lettres majuscules)')
        # Ces références ont des formulaires générés ou un identifiant masqué.
        # Activer la présentation locale des absences via un champ texte visible.
        if table in ACTIVE_REFERENCES or table == 'communes' or ('libelle' in fields and 'id' in fields):
            name = 'libelle' if 'libelle' in fields else 'nom'
            configs = layer.find('fieldConfiguration')
            if configs is None:
                configs = node(layer, 'fieldConfiguration')
            label = configs.find(f"field[@name='{name}']")
            if label is None:
                label = node(configs, 'field', name=name)
            editor = label.find('editWidget')
            if editor is None:
                editor = node(label, 'editWidget')
                node(editor, 'config')
            if editor.get('type') in (None, '', 'TextEdit'):
                editor.set('type', PRESENTATION_WIDGET)
        if table == 'types_prestations':
            # Une catégorie obligatoire doit être choisie dans le référentiel.
            widget = configs.find("field[@name='categorie_id']/editWidget")
            widget.clear()
            widget.set('type', 'ValueMap')
            options = node(node(widget, 'config'), 'Option', type='Map')
            entries = node(options, 'Option', name='map', type='List')
            # L'éditeur affiche sinon « (NULL) » à la création. Cette valeur
            # reste nulle et la catégorie obligatoire doit être choisie.
            node(node(entries, 'Option', type='Map'), 'Option', name='Choisir une catégorie…', type='QString',
                 value=QgsValueMapFieldFormatter.NULL_VALUE)
            for uid, title in db.execute('SELECT id,libelle FROM prestations_categorie ORDER BY ordre,id'):
                node(node(entries, 'Option', type='Map'), 'Option', name=title, type='QString', value=uid)
        if table in ACTIVE_REFERENCES:
            configure_active_reference(layer, table, fields)
            continue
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
            if table in ('ah_sections','digues') and field == 'longueur_m':
                continue
            if table == 'ah_stockage' and field in AREA_DIVISORS:
                continue
            if field not in by_name:
                if field not in (*TRACE, *parents, 'nature_id', 'service_id', 'implantation_id', 'designation','cote_id','position_id', 'prestation_id', 'commentaire', 'date_debut', 'date_fin', 'longueur_m') and (
                        table, field) not in (('ah', 'categorie'), ('ah_sections', 'valid'), ('vegetation', 'invasive')):
                    continue
                cfg = node(configs,'field',name=field)
                widget = node(cfg,'editWidget',type='TextEdit')
                node(widget,'config')
            else:
                cfg = by_name[field]
                widget = cfg.find('editWidget')
            if field == 'id' or (field == 'designation' and table in CLASSIFICATION):
                widget.set('type', PRESENTATION_WIDGET)
            if (table, field) == ('vegetation', 'invasive'):
                integer_checkbox(widget)
            defaults_qualification = {
                'nature_id': 'IND', 'service_id': 'IND', 'implantation_id': 'IND',
                'urgence_id': 'RefUrgence:99', 'cote_id': 'RefCote:99', 'position_id': 'RefPosition:99',
                'type_structure_id': 'RefNature:99', 'type_cheminement_id': 'IND',
                'type_partie_id': 'INDETERMINE', 'famille_vegetation': 'INDEFINI', 'invasive': 0,
            }
            if table == 'equipements_mesure':
                defaults_qualification['type_id'] = 'IND'
            if field in defaults_qualification:
                defaults = layer.find('defaults')
                if defaults is None:
                    defaults = node(layer, 'defaults')
                default = defaults.find(f"default[@field='{field}']")
                if default is None:
                    default = node(defaults,'default',field=field,applyOnUpdate='0')
                default.set('expression', repr(defaults_qualification[field]))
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
            label = field_label(field, table)
            required = table in CLASSIFICATION and field == CLASSIFICATION[table][0] and table not in OPTIONAL_TYPE
            required |= field in required_fields and field not in TRACE and field not in ('valid', 'invasive')
            if required: label += ' *'
            alias = aliases.find(f"alias[@field='{field}']")
            if alias is None: alias = node(aliases, 'alias', field=field, index=columns.index(field))
            alias.set('name', label)
            if (table, field) == ('digues', 'longueur_m'):
                lock = editable.find(f"field[@name='{field}']")
                if lock is None: lock = node(editable, 'field', name=field)
                lock.set('editable','0')
                widget.set('type','TextEdit')
            if field in TRACE:
                dest = trace
                lock = editable.find(f"field[@name='{field}']")
                if lock is None: lock = node(editable, 'field', name=field)
                lock.set('editable', '0')
            elif field in ('nom', 'designation', 'libelle', 'nature_id', 'type_id', 'type_partie_id',
                           'type_structure_id', 'type_cheminement_id', 'famille_vegetation', 'invasive'):
                dest = identification
            elif field in ('ah_id', 'systeme_endiguement_id', 'cours_eau_id','observation_id','prestation_id'):
                dest = parent
            elif field in ('commentaire', 'valid'):
                dest = notes
            else:
                dest = details
            if field == 'urgence_id':
                dest = container(details, 'Suivi du désordre')
                dest.set('visibilityExpressionEnabled', '1')
                dest.set('visibilityExpression', '"desordre_id" IS NOT NULL')
            node(dest, 'attributeEditorField', name=field, index=columns.index(field), showLabel=1)
            if field == 'commentaire':
                widget.clear(); widget.set('type', 'TextEdit')
                options = node(node(widget, 'config'), 'Option', type='Map')
                node(options, 'Option', name='IsMultiline', type='bool', value='true')
            if field in ('date_debut','date_fin','date_observation','date_photo'):
                date_widget(widget, field in required_fields)
            if field == 'population_protegee':
                widget.clear();widget.set('type','Range')
                options=node(node(widget,'config'),'Option',type='Map')
                for key,val,typ in [('Min','-2147483648','int'),('Max','2147483647','int'),
                                    ('Step','1','int'),('AllowNull','true','bool'),('Style','SpinBox','QString')]:
                    node(options,'Option',name=key,value=val,type=typ)
        if table == 'ah_stockage':
            for index, field in enumerate(AREA_DIVISORS, start=len(columns) - len(AREA_DIVISORS)):
                node(details, 'attributeEditorField', name=field + '_numerique', index=index, showLabel=1)
        if table in ('ah_sections','digues'):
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
        if table == 'observations':
            # L'observation porte le contexte et l'urgence, indépendamment du désordre.
            sheet[:] = [parent, identification, details, notes]
            details[:] = sorted(details, key=lambda x: x.get('name') != 'date_observation')
        for group in (identification, parent, details, notes):
            if not len(group): sheet.remove(group)
        set_text(layer, 'editorlayout', 'tablayout')
        set_text(layer, 'editforminit', '')
        set_text(layer, 'editforminitcodesource', '0')
        set_text(layer, 'editforminitcode', '')
        set_text(layer, 'editforminitfilepath', '')


    for layer in layers:
        table = QgsDataSourceUri(layer.findtext('datasource')).table()
        if table and layer.find('attributeEditorForm') is not None:
            present_timestamps(layer, len(list(db.execute(f'PRAGMA table_xinfo("{table}")'))))
        if table:
            configure_length_widgets(layer, table)


def configure_length_widgets(layer, table):
    for name in length_fields(table):
        configs = layer.find('fieldConfiguration')
        if configs is None:
            configs = node(layer, 'fieldConfiguration')
        cfg = configs.find(f"field[@name='{name}']")
        if cfg is None:
            cfg = node(configs, 'field', name=name)
        previous = cfg.find('editWidget')
        if previous is not None:
            cfg.remove(previous)
        widget = node(cfg, 'editWidget', type='Range')
        options = node(node(widget, 'config'), 'Option', type='Map')
        for key, value in LENGTH_WIDGET.items():
            kind = ('bool' if isinstance(value, bool) else 'int' if isinstance(value, int)
                    else 'double' if isinstance(value, float) else 'QString')
            node(options, 'Option', name=key, type=kind,
                 value=str(value).lower() if isinstance(value, bool) else value)
        editable = layer.find('editable')
        if editable is None:
            editable = node(layer, 'editable')
        lock = editable.find(f"field[@name='{name}']")
        if lock is None:
            lock = node(editable, 'field', name=name)
        lock.set('editable', '0')


def present_timestamps(layer, field_count):
    for item in layer.findall('.//attributeEditorField'):
        name = item.get('name')
        if name not in ('cree_le', 'date_modification', 'date_validation', 'capture_le'):
            continue
        expressions = layer.find('expressionfields')
        if expressions is None:
            expressions = node(layer, 'expressionfields')
        virtual = name + '_affichage'
        index = field_count + len(expressions)
        node(expressions, 'field', name=virtual, type=10, typeName='text', length=0,
             precision=0, subType=0, comment='', expression=timestamp_expression(name))
        aliases = layer.find('aliases')
        if aliases is None:
            aliases = node(layer, 'aliases')
        node(aliases, 'alias', field=virtual, index=index,
             name='Date de capture' if name == 'capture_le' else field_label(name))
        editable = layer.find('editable')
        if editable is None:
            editable = node(layer, 'editable')
        node(editable, 'field', name=virtual, editable=0)
        item.set('name', virtual)
        item.set('index', str(index))


def date_widget(widget, required=False):
    widget.clear()
    widget.set('type', 'DateTime')
    options = node(node(widget, 'config'), 'Option', type='Map')
    for key, value, typ in [('field_format','yyyy-MM-dd','QString'),
                            ('display_format',DATE_FORMAT,'QString'),
                            ('calendar_popup','true','bool'),('allow_null','false' if required else 'true','bool')]:
        node(options, 'Option', name=key, type=typ, value=value)


def field_label(field, table=None):
    if table in (*STRUCTURAL, *SUPPORTS, 'cours_eau'):
        if field in ('date_debut', 'date_fin'):
            return 'Début du suivi' if field == 'date_debut' else 'Fin du suivi'
    extra = {'urgence_id':'Urgence', 'categorie_desordre_id':'Catégorie de désordre',
             'type_desordre_id':'Type de désordre', 'suite_apporter_id':'Suite à apporter',
             'type_prestation_id':'Type de prestation', 'storage_key':'Photographie',
             'observation_id':'Observation', 'prestation_id':'Prestation', 'milieu_naturel_id':'Milieu naturel',
             'type_prestation_id':'Type de prestation', 'technicien_id':'Technicien', 'statut_id':'Statut', 'prestataire_id':'Prestataire',
             'classement':'Classement', 'debut_m':'Début (m)', 'fin_m':'Fin (m)', 'date_observation':'Date d’observation',
             'date_photo':'Date de prise de vue', 'type_geometrie':'Géométrie',
             'longueur_m':'Longueur (m)',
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


def configure_active_reference(layer, table, fields):
    configs = layer.find('fieldConfiguration')
    identifier = configs.find("field[@name='id']/editWidget")
    identifier.clear()
    identifier.set('type', 'Hidden')
    integer_checkbox(configs.find("field[@name='actif']/editWidget"))
    layer.find("defaults/default[@field='actif']").set('expression', '1')
    form = layer.find('attributeEditorForm')
    if form is None:
        form = node(layer, 'attributeEditorForm')
    form.clear()
    for title, names in (('Fiche', ACTIVE_REFERENCES[table]), ('Traçabilité', TRACE[1:])):
        page = container(form, title, tab=True)
        for field in (field for field in names if field in fields):
            node(page, 'attributeEditorField', name=field, index=fields.index(field), showLabel=1)
            alias = layer.find(f"aliases/alias[@field='{field}']")
            if alias is not None and not alias.get('name'):
                alias.set('name', field_label(field))
    set_text(layer, 'editorlayout', 'tablayout')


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
    if table in ('ah_sections','digues','qgis_troncons_virtuels_carte'):
        for field in list(expressions):
            if field.get('name') in ('gemapi_section','longueur_m_numerique'):expressions.remove(field)
        expression = '"fin_m" - "debut_m"' if table == 'qgis_troncons_virtuels_carte' else 'length($geometry)'
        node(expressions,'field',name='longueur_m_numerique',expression=expression,
             type=6,typeName='double',length=0,precision=0,subType=0,comment='Mesure numérique, SCR métrique de stockage')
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
               'nature_id','service_id','implantation_id','type_cheminement_id','famille_vegetation','invasive','categorie','code','classement','population_protegee',
               'niveau_protection','date_debut','date_fin','date_observation','date_photo',
               'longueur_m','longueur_m_numerique','surface_ha_numerique','surface_m2_numerique','surface_km2_numerique',
               'debut_m','fin_m','insee','quantite','unite','storage_key']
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
        visible = ['prestation_id', *(f for f in ('milieu_naturel_id','ah_id') if f in fields)]
    for field in visible:
        width = 225 if field in ordered[:9] else 145
        node(columns,'column',type='field',name=field,hidden=0,width=width)
        alias = aliases.find(f"alias[@field='{field}']")
        if alias is None:
            alias = node(aliases,'alias',field=field)
        alias.set('name',field_label(field, table))
        if field in HYDRO_FIELDS:alias.set('name',HYDRO_FIELDS[field][1])
    for field in sorted(fields.difference(visible)):
        node(columns,'column',type='field',name=field,hidden=1,width=-1)
    node(columns,'column',type='actions',hidden=1,width=-1)


PRESTATION_NOTICE = ('Vue en lecture seule. La création et l’édition des prestations '
                    'se font depuis l’extension gemapi-qgis.')
SURVEILLANCE_NOTICE = ('Vue en lecture seule. La création, la correction et la suppression '
                      'se font depuis le module Suivi du patrimoine de gemapi-qgis.')
PHOTO_NOTICE = ('Vue en lecture seule. Gérez la photographie depuis le module Prestations ou '
                'Suivi du patrimoine, selon son rattachement.')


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
        dest=qualification if field in (*HYDRO_FIELDS,'direction') else trace if field in TRACE or field=='source' else identity
        node(dest,'attributeEditorField',name=field,index=names.index(field),showLabel=1)
        label='Orientation confirmée (sens de numérisation)' if field=='direction' else HYDRO_FIELDS[field][1] if field in HYDRO_FIELDS else field_label(field, 'cours_eau')
        if field=='source':
            label='Origine de la donnée'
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
    for name in ('type_prestation', 'statut', 'prestataire', 'technicien', 'valid'):
        if name not in columns:
            catalogue = ids['qgis_prestations_fiches']
            node(expressions, 'field', name=name, type=2 if name == 'valid' else 10,
                 typeName='integer' if name == 'valid' else 'text', length=0,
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
                                                     'prestataire','technicien','valid','quantite','unite','cote_id','position_id','rive_id')),
        (container(sheet,'Description'), ('description',)),
        (container(form,'Photographies',tab=True,columns=2), ()),
        (container(form,'Géométrie et mesures',tab=True,columns=2), ('mode','type_geometrie','longueur_m','surface_m2','surface_ha','nombre_points','origine_mesures','capture_le')),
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
        if field == 'valid':
            widget.set('type','CheckBox')
            for key, value in VALIDATION_CHECKBOX.items():
                node(options, 'Option', name=key, type='bool' if isinstance(value, bool) else 'QString',
                     value=str(value).lower() if isinstance(value, bool) else value)
        localization = {'cote_id':'cotes', 'position_id':'positions', 'rive_id':'rives'}
        if field in localization:
            widget.set('type','ValueRelation')
            node(options,'Option',name='AllowNull',type='bool',value='false')
            for key, val in [('Layer',ids[localization[field]]),('Key','id'),('Value','libelle')]:
                node(options,'Option',name=key,value=val,type='QString')
        if field in ('date_debut','date_fin'):
            widget.set('type','DateTime')
            for key, val, typ in [('field_format','yyyy-MM-dd','QString'),('display_format',DATE_FORMAT,'QString'),
                                   ('calendar_popup','true','bool')]:
                node(options,'Option',name=key,value=val,type=typ)
        alias = aliases.find(f"alias[@field='{field}']")
        if alias is None: alias=node(aliases,'alias',field=field)
        label = {'gemapi_parent_family':'Famille du patrimoine','gemapi_parent_name':'Patrimoine de rattachement',
                 'quantite':'Quantité déclarée','unite':'Unité déclarée','designation':'Désignation',
                 'mode':'Mode géométrique','capture_le':'Date d’acquisition','origine_mesures':'Provenance du dessin'}.get(field,field_label(field))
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
