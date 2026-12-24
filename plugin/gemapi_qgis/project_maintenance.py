"""Actualisations ciblées de QGZ et sauvegardes, sans écriture métier."""
from copy import deepcopy
from contextlib import closing
from dataclasses import dataclass
from io import BytesIO
import hashlib
import json
import os
import shutil
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .project_context import qualify, source_signature
from .project_service import _database_paths, project_layers
from .project_template import project_bytes
from .cartography import SECTOR_VIEW, layer_family
from .project_resources import resource_path
from .measure_display import length_fields
from .spatialite import EDITION, connect
from qgis.core import QgsDataSourceUri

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


@dataclass
class SyncPlan:
    source: dict
    destination: dict
    root: ET.Element
    payload: bytes
    report: dict
    pending: bool

    def apply(self, backup_dir, *, backup_suffix=".qgz"):
        if self.report.get("conflits"):
            raise ValueError("\n".join(self.report["conflits"]))
        if not self.pending:
            return None
        def unchanged():
            if any(digest(p['path']) != p['hash'] for p in (self.source, self.destination) if p is not None):
                raise ValueError('Un projet a changé depuis la comparaison ; recommencer avant toute écriture.')
        unchanged()
        backup_dir = Path(backup_dir)
        backup_dir.mkdir(parents=True, exist_ok=True)
        target = self.destination['path']
        backup = backup_dir/(target.stem+'-'+self.destination['hash'][:16]+backup_suffix)
        if backup.exists():
            if digest(backup) != self.destination['hash']:
                raise ValueError('Une sauvegarde différente porte déjà ce nom.')
        else:
            with backup.open("xb") as stream:
                stream.write(self.destination["contents"])
            shutil.copystat(target, backup)
        unchanged()
        if digest(backup) != self.destination['hash']:
            raise ValueError('Sauvegarde incohérente ; destination inchangée.')
        fd, temporary = tempfile.mkstemp(prefix='.'+target.stem+'-', suffix='.qgz', dir=target.parent)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(self.payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temporary, target.stat().st_mode & 0o777)
            unchanged()
            os.replace(temporary, target)
        finally:
            Path(temporary).unlink(missing_ok=True)
        return backup



def _payload(document, root):
    xml = document['xml'].split(b'<qgis', 1)[0] + ET.tostring(root, encoding='utf-8')
    buffer = BytesIO()
    with ZipFile(buffer, 'w') as output:
        output.comment = document['comment']
        for entry, data in document['members']:
            output.writestr(deepcopy(entry), xml if entry.filename == document['name'] else data)
    return buffer.getvalue()


def _child(parent, name):
    child = parent.find(name)
    return child if child is not None else ET.SubElement(parent, name)


def _keyed(parent, child, key, value):
    return next((node for node in parent.findall(child) if node.get(key) == value), None)


def _put(parent, expected, existing):
    if existing is None:
        parent.append(deepcopy(expected))
    else:
        position = list(parent).index(existing)
        parent.remove(existing)
        parent.insert(position, deepcopy(expected))


def _project_contract(path, document):
    context = qualify(_database_paths(document['root'], path), project=True)
    if context.path is None:
        raise ValueError(context.reason or "Aucune base compatible et unique dans ce QGZ.")
    if document['root'].findtext('properties/Patrimoine/edition') not in (None, '', EDITION):
        raise ValueError("Édition du projet incompatible.")
    return context.path


def _reference(path, database):
    with ZipFile(BytesIO(project_bytes(path, database, include_layouts=False))) as source:
        name, = [name for name in source.namelist() if name.endswith('.qgs')]
        return ET.fromstring(source.read(name))


def _relation_contract(relation):
    return (relation.get('referencingLayer'), relation.get('referencedLayer'),
            relation.get('strength', 'Association'),
            tuple(sorted((pair.get('referencingField'), pair.get('referencedField'))
                         for pair in relation.findall('fieldRef'))))


def _options(widget):
    if widget is None:
        return {}
    return {option.get('name'): option for option in widget.findall('config/Option/Option')}


# Comparaison conservatrice avec les configurations 0.9.67 réellement distribuées.
STYLE_TAGS = ('renderer-v2', 'map-layer-style-manager', 'labeling', 'layerOpacity', 'blendMode', 'featureBlendMode')
STYLE_ATTRIBUTES = ('labelsEnabled', 'hasScaleBasedVisibilityFlag', 'minScale', 'maxScale')


def style_fingerprint(layer):
    nodes = []
    for tag in STYLE_TAGS:
        node = deepcopy(layer.find(tag))
        if node is not None:
            for part in node.iter('layer'):
                part.attrib.pop('id', None)
        nodes.append(canonical(node))
    return hashlib.sha256(repr((tuple(layer.get(key) for key in STYLE_ATTRIBUTES), nodes)).encode()).hexdigest()


def tree_fingerprint(tree):
    tree = deepcopy(tree)
    for node in tree.iter('layer-tree-layer'):
        node.attrib.pop('source', None)
    return hashlib.sha256(repr(canonical(tree)).encode()).hexdigest()


def _update_charter_tree(root, reference, changes, warnings, legacy):
    tree, wanted = root.find('layer-tree-group'), reference.find('layer-tree-group')
    fingerprint = tree_fingerprint(tree)
    if fingerprint == tree_fingerprint(wanted):
        return
    if fingerprint not in legacy.get('@legend', ()):
        warnings.append("Organisation de la légende conservée : configuration locale ou origine incertaine.")
        return
    nodes = {node.get('id'): node for node in tree.iter('layer-tree-layer')}
    target = deepcopy(wanted)
    if set(nodes) != {node.get('id') for node in target.iter('layer-tree-layer')}:
        warnings.append("Organisation de la légende conservée : ensembles de couches différents.")
        return
    for group in target.iter('layer-tree-group'):
        for node in group.findall('layer-tree-layer'):
            _put(group, nodes[node.get('id')], node)
    _put(root, target, tree)
    changes.append("Légende et ordre de rendu · charte 0.1.0 (organisation standard reconnue)")


def _update_charter_style(layer, standard, changes, warnings, legacy):
    family = layer_family(standard)
    if family is None or layer.find('renderer-v2') is None or standard.find('renderer-v2') is None:
        return
    current = style_fingerprint(layer)
    if current == style_fingerprint(standard):
        return
    title = layer.findtext('layername')
    if current not in legacy.get(layer.findtext('id'), ()):
        warnings.append(f"{title} · style cartographique conservé : personnalisation ou origine incertaine.")
        return
    for tag in STYLE_TAGS:
        old, wanted = layer.find(tag), standard.find(tag)
        if old is not None:
            layer.remove(old)
        if wanted is not None:
            layer.append(deepcopy(wanted))
    for key in STYLE_ATTRIBUTES:
        if key in standard.attrib:
            layer.set(key, standard.get(key))
        else:
            layer.attrib.pop(key, None)
    changes.append(f"{title} · charte cartographique 0.1.0 (style standard reconnu)")


def _repair_layer(layer, expected, changes, conflicts, columns):
    title = layer.findtext('layername')

    def change(label):
        changes.append(f"{title} · {label}")

    # Conserver les préférences graphiques et les autres widgets. Les configurations
    # relationnelles et les deux widgets GEMAPI rétablissent le contrat fonctionnel.
    required_fields = set()
    for field in expected.findall('fieldConfiguration/field'):
        widget = field.find('editWidget')
        kind = widget.get('type') if widget is not None else None
        name = field.get('name')
        if columns is not None and name not in columns:
            # Certains réglages du gabarit concernent des champs absents de
            # cette source (notamment les observations localisées). QGIS les
            # élimine à l'enregistrement ; ne pas les réintroduire.
            continue
        if kind not in ('GemapiFeatureForm', 'GemapiPatrimonyParent', 'ValueRelation', 'RelationReference'):
            continue
        if kind in ('GemapiFeatureForm', 'GemapiPatrimonyParent'):
            required_fields.add(name)
        fields = _child(layer, 'fieldConfiguration')
        existing = _keyed(fields, 'field', 'name', name)
        actual = existing.find('editWidget') if existing is not None else None
        if actual is None or actual.get('type') != kind:
            if existing is None:
                fields.append(deepcopy(field))
            else:
                _put(existing, widget, actual)
            change(f"éditeur métier de {name} ({kind})")
        elif kind in ('ValueRelation', 'RelationReference'):
            old, wanted = _options(actual), _options(widget)
            keys = ('Layer', 'Key', 'Value', 'AllowNull', 'Relation', 'AllowNULL')
            if wanted.get('ReadOnly') is not None and wanted['ReadOnly'].get('value') == 'true':
                keys += ('ReadOnly',)
            for key in keys:
                if key in wanted and (key not in old or old[key].get('value') != wanted[key].get('value')):
                    parent = _child(_child(actual, 'config'), 'Option')
                    parent.set('type', 'Map')
                    _put(parent, wanted[key], old.get(key))
                    change(f"référence {name}/{key}")

    # Un formulaire personnalisé peut avoir omis les champs d'ancrage des
    # widgets. Ajouter uniquement ceux qui figurent dans le formulaire courant.
    form = layer.find('attributeEditorForm')
    if layer.findtext('editorlayout') == 'tablayout' and form is not None:
        present = {field.get('name') for field in form.iter('attributeEditorField')}
        for field in expected.findall('.//attributeEditorForm//attributeEditorField'):
            name = field.get('name')
            if name in required_fields - present:
                container = next(iter(form.findall('attributeEditorContainer')), form)
                container.append(deepcopy(field))
                present.add(name)
                change(f"champ nécessaire {name} dans le formulaire")
    elif required_fields and layer.findtext('editorlayout') == 'uifilelayout':
        conflicts.append(f"{title} · formulaire UI personnalisé : vérifier les champs d’ancrage GEMAPI dans ce fichier.")

    for default in expected.findall('defaults/default'):
        name = default.get('field')
        if not default.get('expression'):
            continue
        parent = _child(layer, 'defaults')
        old = _keyed(parent, 'default', 'field', name)
        technical = name in ('id', 'cree_le', 'valid', 'actif')
        if old is None or not old.get('expression') or (technical and
                (old.get('expression') != default.get('expression') or old.get('applyOnUpdate', '0') != '0')):
            _put(parent, default, old)
            change(f"valeur initiale de {name}")

    for field in expected.findall('editable/field[@editable="0"]'):
        if expected.findtext('provider') == 'virtual' and field.get('name') in length_fields(SECTOR_VIEW):
            continue
        parent = _child(layer, 'editable')
        old = _keyed(parent, 'field', 'name', field.get('name'))
        if old is None or old.get('editable') != '0':
            _put(parent, field, old)
            change(f"protection du champ {field.get('name')}")

    for required in expected.findall('constraints/constraint'):
        bits = int(required.get('constraints', 0))
        if not bits:
            continue
        parent = _child(layer, 'constraints')
        old = _keyed(parent, 'constraint', 'field', required.get('field'))
        updated = deepcopy(old) if old is not None else deepcopy(required)
        updated.set('constraints', str(bits | int(updated.get('constraints', 0))))
        for attr in ('notnull_strength', 'unique_strength', 'exp_strength'):
            if required.get(attr) == '1':
                updated.set(attr, '1')
        if canonical(old) != canonical(updated):
            _put(parent, updated, old)
            change(f"contraintes de {required.get('field')}")
    for required in expected.findall('constraintExpressions/constraint'):
        if not required.get('exp'):
            continue
        parent = _child(layer, 'constraintExpressions')
        old = _keyed(parent, 'constraint', 'field', required.get('field'))
        if old is not None and old.get('exp') not in ('', None, required.get('exp')):
            conflicts.append(f"{title} · contrainte personnalisée sur {required.get('field')} à concilier avec le contrat.")
        elif old is None or not old.get('exp'):
            _put(parent, required, old)
            change(f"expression de contrainte de {required.get('field')}")

    for field in expected.findall('expressionfields/field'):
        name = field.get('name')
        if name == 'longueur_m_numerique' and expected.findtext('provider') == 'virtual':
            # La présentation métrique insère aussi la mesure dans le formulaire.
            continue
        parent = _child(layer, 'expressionfields')
        old = _keyed(parent, 'field', 'name', name)
        if old is None:
            parent.append(deepcopy(field))
            change(f"champ calculé {name}")
        # Les champs calculés existants peuvent porter un libellé personnalisé.
        # Leur expression est conservée ; les références canoniques sont stables.

    for action in expected.findall('attributeactions/actionsetting'):
        parent = _child(layer, 'attributeactions')
        old = _keyed(parent, 'actionsetting', 'id', action.get('id'))
        if old is None:
            if any(item.get('action') == action.get('action') for item in parent.findall('actionsetting')):
                continue
            parent.append(deepcopy(action))
            change(f"action {action.get('name')}")
        elif old.get('action') != action.get('action'):
            old.set('action', action.get('action'))
            change(f"commande Python {old.get('name')}")

    if expected.get('readOnly') == '1' and layer.get('readOnly') != '1':
        layer.set('readOnly', '1')
        change("protection en lecture seule")


def _length_configuration(layer, expected, changes, warnings):
    table = (SECTOR_VIEW if expected.findtext('provider') == 'virtual'
             else QgsDataSourceUri(expected.findtext('datasource')).table())
    title = layer.findtext('layername')
    for name in length_fields(table):
        actual = layer.find(f"fieldConfiguration/field[@name='{name}']/editWidget")
        options = _options(actual)
        rounded_widget = (actual is not None and actual.get('type') == 'Range'
                          and options.get('Precision') is not None and options['Precision'].get('value') == '0')
        if actual is not None and not rounded_widget and (actual.get('type') not in ('', 'TextEdit', None) or options):
            warnings.append(f"{title} · éditeur personnalisé {name} conservé.")
            continue
        expected_field = expected.find(f"expressionfields/field[@name='{name}']")
        actual_field = layer.find(f"expressionfields/field[@name='{name}']")
        if expected_field is not None:
            if actual_field is None:
                # Ajouter la mesure dans la composition existante, près de la
                # borne de fin. Ne pas recréer les onglets ni réordonner les colonnes.
                if layer.find(f"fieldConfiguration/field[@name='{name}']") is not None:
                    warnings.append(f"{title} · champ personnel {name} conservé.")
                    continue
                _child(layer, 'expressionfields').append(deepcopy(expected_field))
                alias = expected.find(f"aliases/alias[@field='{name}']")
                if alias is not None and layer.find(f"aliases/alias[@field='{name}']") is None:
                    _child(layer, 'aliases').append(deepcopy(alias))
                form_item = expected.find(f".//attributeEditorField[@name='{name}']")
                for group in layer.findall('.//attributeEditorContainer'):
                    anchor = group.find("attributeEditorField[@name='fin_m']")
                    if anchor is not None and form_item is not None:
                        group.insert(list(group).index(anchor)+1, deepcopy(form_item))
                        break
                columns = layer.find('attributetableconfig/columns')
                column = expected.find(f"attributetableconfig/columns/column[@name='{name}']")
                anchor = columns.find("column[@name='fin_m'][@hidden='0']") if columns is not None else None
                if anchor is not None and column is not None:
                    columns.insert(list(columns).index(anchor)+1, deepcopy(column))
                changes.append(f"{title} · mesure numérique {name}")
            else:
                expression = actual_field.get('expression')
                previous = ('round(length($geometry),0)',) if table == 'digues' else ()
                if expression not in (expected_field.get('expression'), *previous):
                    warnings.append(f"{title} · expression personnalisée {name} conservée.")
                    continue
                if expression != expected_field.get('expression') or actual_field.get('precision') in ('2', '6'):
                    actual_field.set('expression', expected_field.get('expression'))
                    actual_field.set('precision', '0')
                    changes.append(f"{title} · longueur numérique exacte {name}")

        wanted = expected.find(f"fieldConfiguration/field[@name='{name}']/editWidget")
        fields = _child(layer, 'fieldConfiguration')
        field = _keyed(fields, 'field', 'name', name)
        actual = field.find('editWidget') if field is not None else None
        if rounded_widget:
            continue
        if field is None:
            field = ET.SubElement(fields, 'field', name=name)
        _put(field, wanted, actual)
        editable = _child(layer, 'editable')
        lock = _keyed(editable, 'field', 'name', name)
        if lock is None:
            lock = ET.SubElement(editable, 'field', name=name)
        lock.set('editable', '0')
        changes.append(f"{title} · présentation au mètre de {name}")

    if table == SECTOR_VIEW:
        old = layer.find('previewExpression')
        wanted = expected.find('previewExpression')
        previous = '''coalesce(nullif(trim("designation"),''),concat('Tronçon ',format_number("debut_m",2),' – ',format_number("fin_m",2),' m'))'''
        if old is not None and old.text == previous:
            old.text = wanted.text
            changes.append(f"{title} · désignation métrique automatique")
        elif old is not None and old.text != wanted.text:
            warnings.append(f"{title} · désignation automatique personnalisée conservée.")


def analyse(path):
    """Planifier les réparations du projet destination, sans écrire ni charger de rasters."""
    path = Path(path).resolve(strict=True)
    document = archive(path)
    database = _project_contract(path, document)
    root = deepcopy(document['root'])
    reference = _reference(path, database)
    actual = project_layers(root, path)
    expected = {layer.findtext('id'): layer for layer in reference.findall('projectlayers/maplayer')
                if layer.findtext('provider') in ('spatialite', 'virtual')}
    tables = {QgsDataSourceUri(layer.findtext('datasource')).table() for layer in expected.values()
              if layer.findtext('provider') == 'spatialite'}
    with closing(connect(database, readonly=True)) as db:
        table_columns = {table: {row[1] for row in db.execute('SELECT * FROM pragma_table_xinfo(?)', (table,))}
                         for table in tables}
    changes, conflicts, warnings = [], [], []
    legacy = json.loads(resource_path("legacy-cartography.json").read_text())[EDITION]
    integrated = any(owner != path for _, owner in actual.values())
    missing = expected.keys() - actual.keys()
    if missing and not integrated:
        conflicts.append("Couches métier absentes : " + ", ".join(expected[key].findtext('layername') for key in sorted(missing)))
    for key in sorted(expected.keys() & actual.keys()):
        layer, owner = actual[key]
        standard = expected[key]
        provider = layer.findtext('provider')
        source = layer.findtext('datasource')
        columns = table_columns.get(QgsDataSourceUri(source).table()) if provider == 'spatialite' else None
        from .project_service import local_database_path
        if (source_signature(provider, source) != source_signature(standard.findtext('provider'), standard.findtext('datasource'))
                or local_database_path(provider, source, owner) != database):
            conflicts.append(f"{layer.findtext('layername')} · source incompatible avec son identifiant canonique.")
            continue
        if provider == 'spatialite':
            # Les pragmas sont une protection de la transaction native, pas un style.
            required = ("pragma='foreign_keys=ON'", "pragma='recursive_triggers=ON'",
                        "pragma='ignore_check_constraints=OFF'")
            if any(value not in source for value in required):
                conflicts.append(f"{layer.findtext('layername')} · rétablir les pragmas de protection de la source selon le projet standard.")
        if owner == path:
            _repair_layer(layer, standard, changes, conflicts, columns)
            _length_configuration(layer, standard, changes, warnings)
            _update_charter_style(layer, standard, changes, warnings, legacy)
        else:
            master_changes = []
            _repair_layer(deepcopy(layer), standard, master_changes, conflicts, columns)
            if master_changes:
                conflicts.append(f"Actualiser le projet maître {owner.name} : {layer.findtext('layername')}.")
            master_lengths = []
            _length_configuration(deepcopy(layer), standard, master_lengths, warnings)
            master_styles = []
            _update_charter_style(deepcopy(layer), standard, master_styles, warnings, legacy)
            if master_styles:
                warnings.append(f"Appliquer la charte au projet maître {owner.name} : {layer.findtext('layername')}." )
            if master_lengths:
                warnings.append(f"Harmoniser les longueurs dans le projet maître {owner.name} : {layer.findtext('layername')}.")

    if not integrated:
        _update_charter_tree(root, reference, changes, warnings, legacy)

    relations = _child(root, 'relations')
    for relation in reference.findall('relations/relation'):
        if not {relation.get('referencingLayer'), relation.get('referencedLayer')} <= actual.keys():
            continue
        old = _keyed(relations, 'relation', 'id', relation.get('id'))
        if old is None:
            relations.append(deepcopy(relation))
            changes.append("Relation métier à ajouter · " + relation.get('id'))
        elif _relation_contract(old) != _relation_contract(relation):
            conflicts.append("Relation de même identifiant mais de définition différente · " + relation.get('id'))

    transaction = _child(root, 'transaction')
    if transaction.get('mode') != 'AutomaticGroups':
        transaction.set('mode', 'AutomaticGroups')
        changes.append("Mode transactionnel du projet · groupes automatiques QGIS")
    properties = _child(root, 'properties')
    for section, key, value in (('Patrimoine', 'edition', EDITION), ('gemapi', 'interface', 'desktop')):
        item = _child(_child(properties, section), key)
        if item.text != value:
            item.text = value
            item.set('type', 'QString')
            changes.append(f"Identification du projet · {section}/{key}")

    report = {'destination': str(path), 'destination_sha256': document['hash'],
              'modifications_necessaires': bool(changes), 'changements': changes,
              'personnalisations_conservees': warnings,
              'conflits': conflicts, 'projet_derive': integrated,
              'couches_non_integrees': [expected[key].findtext('layername') for key in sorted(missing)] if integrated else [],
              'ameliorations_facultatives': "Styles, noms, groupes, formulaires graphiques et compositions personnalisables dans QGIS."}
    return SyncPlan(None, document, root, _payload(document, root), report, bool(changes))
