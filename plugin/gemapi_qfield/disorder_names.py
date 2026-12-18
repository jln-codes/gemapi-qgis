"""Numérotation hors ligne des composants et désordres. Aucun UUID n’est dérivé du nom."""
from collections import defaultdict
import re

from gemapi_qgis.record import LINKED_OBJECTS
from .heritage import LABELS


NUMBERED = (*LINKED_OBJECTS, 'desordres')
ROOTS = ('digues', 'ah', 'sites_terrestres')


def numbering_type(spec):
    field = next(field for field in spec.fields
                 if field.name.startswith('type_') or field.name in ('famille_vegetation', 'nature_id'))
    if spec.table == 'reseaux_equipements':
        return field, 'id', 'IND'
    if spec.table == 'desordres':
        return field, 'code', 'IND'
    # Le type reste affiché dans son intégralité dans la nomenclature.
    label = ("CASE WHEN id='BAR' AND libelle='Barrière / chaîne' THEN 'Barrière' ELSE libelle END"
             if spec.table == 'ouvrages_particuliers' else 'libelle')
    return field, label, LABELS[spec.table]


def install(db, source, specs):
    # La sélection ne reçoit que les maxima des périmètres embarqués,
    # y compris lorsqu’aucun historique n’est envoyé au téléphone.
    roots = set(db.execute(f"SELECT famille,id FROM catalogue WHERE famille IN {ROOTS}"))
    # Ne pas exporter le début des désignations libres d’objets hors mission.
    prefixes = {}
    for kind in NUMBERED:
        if kind in specs:
            field, column, default = numbering_type(specs[kind])
            prefixes[kind] = {default, *(item.strip() for item, in db.execute(
                f"SELECT {column} FROM {field.reference} WHERE {column} IS NOT NULL"))}
    numbers = defaultdict(int)
    for kind, family, uid, name in source.execute(
            "SELECT famille,famille_principale,principal_id,designation FROM v_numerotation_objets"):
        if (family, uid) in roots and (match := re.fullmatch(r'(.+)-([0-9]+)', name or '')):
            if match[1] in prefixes.get(kind, ()):
                key = kind, family, uid, match[1]
                numbers[key] = max(numbers[key], int(match[2]))
    db.execute("""CREATE TABLE collecte_series(
        nature TEXT, famille TEXT, objet_id TEXT, code TEXT, maximum INTEGER NOT NULL,
        PRIMARY KEY(nature,famille,objet_id,code)) WITHOUT ROWID""")
    db.executemany("INSERT INTO collecte_series VALUES(?,?,?,?,?)",
                   ((*key, value) for key, value in sorted(numbers.items())))
    db.execute("""CREATE TABLE collecte_designations(
        famille TEXT, id TEXT, designation TEXT NOT NULL, PRIMARY KEY(famille,id)) WITHOUT ROWID""")

    # Partir du parent réel, éventuellement créé ou transféré en mission.
    # Les seules racines du compteur sont la digue, l’AH et le site.
    db.execute(f"""CREATE VIEW collecte_perimetres AS
        WITH RECURSIVE parents(famille,objet_id,racine,racine_id) AS (
            SELECT famille,id,famille,id FROM catalogue WHERE famille IN {ROOTS}
            UNION ALL
            SELECT c.famille,c.id,p.racine,p.racine_id FROM catalogue c
            JOIN parents p ON (c.parent_famille,c.parent_id)=(p.famille,p.objet_id)
            WHERE c.famille NOT IN {ROOTS})
        SELECT * FROM parents""")
    for family, spec in specs.items():
        if family in NUMBERED:
            for table, _ in spec.layers():
                allow_rename(db, family, table)


def allow_rename(db, family, table):
    db.execute(f"""CREATE TRIGGER {table}_personnaliser AFTER UPDATE OF designation ON {table}
            WHEN NEW.designation IS NOT OLD.designation BEGIN
            DELETE FROM collecte_designations WHERE famille='{family}' AND id=NEW.id AND designation IS NOT NEW.designation;
            END""")
    db.execute(f"""CREATE TRIGGER {table}_oublier AFTER DELETE ON {table} BEGIN
            DELETE FROM collecte_designations WHERE famille='{family}' AND id=OLD.id; END""")


def allocate(spec, table):
    """Dans le déclencheur d’ajout au catalogue, après inscription de la fiche."""
    family = spec.table
    if family not in NUMBERED:
        return ''
    field, name, default = numbering_type(spec)
    default = default.replace("'", "''")
    predicate = "AND trim(libelle)<>'Indéfini'" if family != 'desordres' else ''
    if family == 'equipements_mesure':
        predicate += " AND id<>'IND'"
    elif family == 'parties_physiques':
        predicate += " AND id<>'INDETERMINE'"
    return f"""INSERT INTO collecte_designations(famille,id,designation)
        SELECT '{family}',NEW.id,code || '-' || (max(
            coalesce((SELECT s.maximum FROM collecte_series s
                      WHERE s.nature='{family}' AND (s.famille,s.objet_id,s.code)=(x.racine,x.racine_id,x.code)),0),
            coalesce((SELECT max(cast(substr(c.titre,length(x.code)+2) AS INTEGER))
                      FROM catalogue c JOIN collecte_perimetres p ON (c.famille,c.id)=(p.famille,p.objet_id)
                      WHERE c.famille='{family}' AND c.id<>NEW.id AND (p.racine,p.racine_id)=(x.racine,x.racine_id)
                      AND substr(c.titre,1,length(x.code)+1)=x.code||'-'
                      AND substr(c.titre,length(x.code)+2) NOT GLOB '*[^0-9]*'),0)) + 1)
        FROM (SELECT racine,racine_id,coalesce((SELECT nullif(trim({name}),'')
              FROM {field.reference} WHERE id=NEW.{field.name} {predicate}),'{default}') AS code
              FROM collecte_perimetres WHERE famille=NEW.famille AND objet_id=NEW.parent_id) x
        WHERE coalesce(trim(NEW.designation,char(9,10,11,12,13,32)),'')='';
        UPDATE {table} SET designation=(SELECT designation FROM collecte_designations WHERE famille='{family}' AND id=NEW.id)
        WHERE id=NEW.id AND coalesce(trim(NEW.designation,char(9,10,11,12,13,32)),'')='';
        SELECT RAISE(ABORT,'Périmètre de numérotation introuvable') WHERE NOT EXISTS(
            SELECT 1 FROM {table} WHERE id=NEW.id AND designation IS NOT NULL);"""


def check_collisions(db, plan, mobile):
    """Examiner le graphe complet après application théorique du bilan, y compris les exclus."""
    generated = {(s['table'], s['id']) for s in plan.steps if s['table'] in NUMBERED and s['action'] == 'create'
                 and mobile[s['table']][s['id']].get('automatique')}
    if not generated:
        return
    parents = {(f, uid): (parent, pid) for parent, pid, f, uid in db.execute(
        'SELECT * FROM v_liens_patrimoine') if f not in ('photos','observations','prestations')}
    names = {(family, uid): name for family, uid, name in db.execute(
        'SELECT famille,id,designation FROM v_numerotation_objets')}
    for step in plan.steps:
        family, uid = step['table'], step['id']
        if step['desired'] is None:
            parents.pop((family, uid), None)
            names.pop((family, uid), None)
        elif 'values' in step['desired']:
            values = step['desired']['values']
            if 'parent_id' in values:
                parents[family, uid] = values['famille'], values['parent_id']
            if family in NUMBERED:
                names[family, uid] = values['designation']

    groups = defaultdict(list)
    for item, name in names.items():
        key = item
        while key in parents and key[0] not in ROOTS:
            key = parents[key]
        groups[item[0], key, name].append(item)
    for (_, _, name), ids in groups.items():
        if len(ids) > 1 and generated.intersection(ids):
            plan.conflicts.append(f'Désignation automatique {name} déjà utilisée sur ce patrimoine. '
                                  'Personnalisez la désignation de la nouvelle fiche dans QField puis réessayez.')
