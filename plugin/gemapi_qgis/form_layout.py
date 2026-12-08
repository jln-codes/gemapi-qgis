"""Présentation des formulaires 902, indépendante des écritures métier."""
from copy import deepcopy
from xml.etree import ElementTree as ET
from qgis.core import QgsDataSourceUri

from .linked_objects import SUPPORTS, AUTONOMOUS, CLASSIFICATION, OPTIONAL_TYPE
from .record import TARGETS

STRUCTURAL = {'systemes', 'digues', 'ah', 'ah_sections', 'ah_ouvrage',
              'ah_stockage', 'sites_terrestres'}
TRACE = ('id', 'version', 'cree_le', 'modifie_par', 'date_modification')
LABELS = {'nom': 'Nom', 'designation': 'Désignation', 'libelle': 'Libellé',
          'commentaire': 'Commentaire', 'id': 'Identifiant (UUID)', 'version': 'Révision',
          'cree_le': 'Création', 'modifie_par': 'Dernier auteur',
          'date_modification': 'Dernière modification', 'valid': 'Validé',
          'valide_par': 'Validé par', 'date_validation': 'Date de validation',
          'date_debut': 'Début', 'date_fin': 'Fin', 'ah_id': 'Aménagement hydraulique',
          'systeme_endiguement_id': 'Système d’endiguement', 'cours_eau_id': 'Cours d’eau',
          'type_partie_id': 'Type de partie', 'type_structure_id': 'Type de structure',
          'type_id': 'Type', 'type_cheminement_id': 'Type de cheminement',
          'famille_vegetation': 'Famille de végétation', 'type_rive_id': 'Rive',
          'typologie_troncon_id': 'Typologie du tronçon', 'fonction_id': 'Fonction',
          'materiau_id': 'Matériau', 'position_id': 'Position', 'cote_id': 'Côté',
          'source_id': 'Source de l’information', 'source_trace': 'Source du tracé',
          'identifiant_externe': 'Référence externe', 'surface_ha': 'Surface (ha)',
          'longueur': 'Longueur (m)', 'largeur_max': 'Largeur maximale (m)',
          'hauteur': 'Hauteur (m)', 'annee_construction': 'Année de construction',
          'population_protegee': 'Population protégée', 'niveau_protection': 'Niveau de protection',
          'dimension_horizontale': 'Dimension horizontale (m)',
          'dimension_verticale': 'Dimension verticale (m)', 'categorie': 'Catégorie'}
NOTICE = ('Le rattachement nécessite gemapi-qgis 0.9.4 actif et les fonctions Python du formulaire. '
          'Si les deux listes ne sont pas visibles, fermez la fiche et activez l’extension. '
          'Aucun rattachement ne doit être saisi ici sous forme d’UUID.')
BOOTSTRAP = '''def gemapi_form(dialog, layer, feature):
    try:
        from gemapi_qgis.patrimony_forms import install
        install(dialog, layer, feature)
    except Exception:
        from qgis.core import QgsMessageLog, Qgis
        import traceback
        QgsMessageLog.logMessage(traceback.format_exc(), 'gemapi-qgis', Qgis.Critical)
'''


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
    names = {l.findtext('id'): l.findtext('layername') for l in root.findall('projectlayers/maplayer')}
    relation_names = {r.get('id'): names.get(r.get('referencingLayer'), 'Objets liés')
                      for r in root.findall('relations/relation')}
    layers_by_table = {}
    for candidate in root.findall('projectlayers/maplayer'):
        layers_by_table.setdefault(QgsDataSourceUri(candidate.findtext('datasource')).table(),candidate.findtext('id'))
    for layer in root.findall('projectlayers/maplayer'):
        table = QgsDataSourceUri(layer.findtext('datasource')).table()
        if table not in SUPPORTS and table not in STRUCTURAL:
            continue
        catalogue = list(db.execute(f'PRAGMA table_info("{table}")'))
        columns = [row[1] for row in catalogue]
        required_fields = {row[1] for row in catalogue if row[3]}
        foreign_keys = {row[3]:(row[2],row[4]) for row in db.execute(f'PRAGMA foreign_key_list("{table}")')}
        old = layer.find('attributeEditorForm')
        relations = [deepcopy(r) for r in old.iter('attributeEditorRelation')] if old is not None else []
        if old is not None:
            layer.remove(old)
        form = node(layer, 'attributeEditorForm')
        sheet = container(form, 'Fiche', tab=True)
        identification = container(sheet, 'Identification', columns=1)
        parent = container(sheet, 'Rattachement', columns=1)
        details = container(sheet, 'Caractéristiques', columns=2)
        notes = container(sheet, 'Informations complémentaires', columns=1)
        linked = container(form, 'Relations', tab=True) if relations else None
        for relation in relations:
            # Preserve the existing editor configuration, including Prestations read-only.
            group = container(linked, relation.get('label') or relation_names.get(relation.get('relation'), 'Objets liés'))
            group.set('collapsed', '1')
            group.append(relation)
        trace = container(form, 'Traçabilité', tab=True)
        configs = layer.find('fieldConfiguration')
        aliases = layer.find('aliases')
        editable = layer.find('editable')
        if aliases is None: aliases = node(layer, 'aliases')
        if editable is None: editable = node(layer, 'editable')
        parents = [TARGETS[p].fk for p in SUPPORTS.get(table, ())]
        by_name = {f.get('name'): f for f in configs.findall('field')}
        # Native field widgets are retained even when omitted from the layout:
        # QgsAttributeForm.changeAttribute feeds them and its normal save path.
        for field in columns:
            if field not in by_name:
                continue  # Geometry and computed/provider fields stay out of forms.
            cfg = by_name[field]
            widget = cfg.find('editWidget')
            if field in parents:
                widget.clear(); widget.set('type', 'Hidden')
                continue
            if field in ('ah_id','systeme_endiguement_id','cours_eau_id'):
                target, display = {'ah_id':('ah','nom'), 'systeme_endiguement_id':('systemes','libelle'),
                                   'cours_eau_id':('cours_eau','nom')}[field]
                widget.clear();widget.set('type','ValueRelation')
                options = node(node(widget,'config'),'Option',type='Map')
                for key,val,typ in [('Layer',layers_by_table[target],'QString'),('Key','id','QString'),
                                    ('Value',display,'QString'),('AllowNull','true','bool'),
                                    ('OrderByValue','true','bool'),('UseCompleter','false','bool')]:
                    node(options,'Option',name=key,value=val,type=typ)
            if widget.get('type')=='ValueRelation':
                for option in widget.findall("config/Option/Option[@name='UseCompleter']"):
                    option.set('value','false')
            if field in foreign_keys:
                target,key=foreign_keys[field]
                if target in layers_by_table and target not in STRUCTURAL and target not in SUPPORTS:
                    target_fields={row[1] for row in db.execute(f'PRAGMA table_info("{target}")')}
                    if 'libelle' in target_fields:
                        widget.clear();widget.set('type','ValueRelation')
                        options=node(node(widget,'config'),'Option',type='Map')
                        for k,v,typ in [('Layer',layers_by_table[target],'QString'),('Key',key,'QString'),
                                        ('Value','libelle','QString'),('OrderByValue','true','bool'),
                                        ('AllowNull','false' if field in required_fields else 'true','bool'),
                                        ('UseCompleter','false','bool')]:
                            node(options,'Option',name=k,value=v,type=typ)
            label = LABELS.get(field, field.replace('_', ' ').capitalize())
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
            elif field in ('ah_id', 'systeme_endiguement_id', 'cours_eau_id'):
                dest = parent
            elif field in ('commentaire', 'source_id', 'source_trace', 'valid', 'valide_par', 'date_validation'):
                dest = notes
            else:
                dest = details
            node(dest, 'attributeEditorField', name=field, index=columns.index(field), showLabel=1)
            if field == 'commentaire':
                widget.clear(); widget.set('type', 'TextEdit')
                options = node(node(widget, 'config'), 'Option', type='Map')
                node(options, 'Option', name='IsMultiline', type='bool', value='true')
            if field.startswith('date_') and field not in TRACE:
                widget.clear(); widget.set('type', 'DateTime')
                options = node(node(widget, 'config'), 'Option', type='Map')
                for key, value, typ in [('field_format','yyyy-MM-dd','QString'),
                                         ('display_format','dd/MM/yyyy','QString'),
                                         ('calendar_popup','true','bool'),('allow_null','true','bool')]:
                    node(options, 'Option', name=key, type=typ, value=value)
            if field in ('population_protegee','annee_construction'):
                widget.clear();widget.set('type','Range')
                options=node(node(widget,'config'),'Option',type='Map')
                for key,val,typ in [('Min','-2147483648','int'),('Max','2147483647','int'),
                                    ('Step','1','int'),('AllowNull','true','bool'),('Style','SpinBox','QString')]:
                    node(options,'Option',name=key,value=val,type=typ)
        # Put the designation before classification, irrespective of SQL column order.
        identification[:] = sorted(identification, key=lambda x: x.get('name') not in ('nom','designation','libelle'))
        if parents:
            hidden = container(sheet, 'Rattachements techniques')
            hidden.set('visibilityExpressionEnabled','1')
            hidden.set('visibilityExpression','false')
            for field in parents:
                node(hidden, 'attributeEditorField', name=field, index=columns.index(field), showLabel=0)
            notice = node(parent, 'attributeEditorTextElement', name='gemapi_parent_notice', showLabel=0)
            notice.text = NOTICE
        for group in (identification, parent, details, notes):
            if not len(group): sheet.remove(group)
        set_text(layer, 'editorlayout', 'tablayout')
        set_text(layer, 'editforminit', 'gemapi_form')
        set_text(layer, 'editforminitcodesource', '2')  # QgsEditFormConfig.CodeSourceDialog
        set_text(layer, 'editforminitcode', BOOTSTRAP)
