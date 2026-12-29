"""Représentations mobiles typées, catalogue et protections locales."""
from osgeo import ogr

from ..domains import civil_date
from ..suivi import UNDEFINED_DISORDER_TYPE

from . import disorder_names
from .heritage import CATALOG_FAMILIES, LABELS, TRACKING, UNSET, reference_labels, static_links


def reference_tables(specs):
    return {field.reference for spec in specs.values() for field in spec.fields if field.reference}


def populate(store, source, specs, state, author, crs, add_feature, add_fields, existing_refs):
    optional = {field.reference for spec in specs.values() for field in spec.fields
                if field.reference and not field.required}
    undefined = {table: set() for table in optional}
    for table in sorted(reference_tables(specs) - existing_refs):
        ref = store.CreateLayer(table, geom_type=ogr.wkbNone)
        fields = ('id', 'libelle', 'categorie_id', 'code') if table == 'types_desordre' else ('id', 'libelle')
        add_fields(ref, fields)
        for row in reference_labels(source, table):
            if table in optional:
                if row[0] == UNSET:
                    raise ValueError(f'Identifiant de référentiel réservé au format terrain · {table}')
                if table not in ('cours_eau','types_desordre') and row[1] == 'Indéfini':
                    undefined[table].add(row[0])
            add_feature(ref, dict(zip(fields, row)))
    for spec in specs.values():
        layers = {}
        for table, kind in spec.layers():
            options = ['GEOMETRY_NULLABLE=NO'] if spec.variants else []
            layer = store.CreateLayer(table, crs if spec.variants else None, kind, options=options)
            for name in ('id', *spec.names, *TRACKING):
                business = next((field for field in spec.fields if field.name == name), None)
                kind_ogr = {'REAL': ogr.OFTReal, 'INTEGER': ogr.OFTInteger}.get(
                    business.type if business else 'INTEGER' if name == 'valid' else 'TEXT', ogr.OFTString)
                column = ogr.FieldDefn(name, kind_ogr)
                column.SetNullable(name not in ('id', *TRACKING, 'famille', 'parent_id')
                                   and not (business and business.required))
                if business and business.default:
                    column.SetDefault(business.default)
                elif name == 'valid':
                    column.SetDefault('0')
                layer.CreateField(column)
            if spec.variants:
                layer.CreateField(ogr.FieldDefn('type_initial', ogr.OFTInteger))
            if spec.table == 'desordres':
                layer.CreateField(ogr.FieldDefn('type_sans_categorie', ogr.OFTString))
            layers[kind] = layer
        for uid, row in state[spec.table].items():
            shape = ogr.CreateGeometryFromWkb(bytes.fromhex(row['wkb'])) if spec.variants else None
            kind = ogr.GT_Flatten(shape.GetGeometryType()) if shape else ogr.wkbNone
            values = {'type_initial': kind} if shape else {}
            if kind not in layers:
                kind += 3
                shape = ogr.ForceTo(shape, kind)
            if not row['date_modification']:
                # Les objets historiques n'ont pas tous une date de dernière modification.
                instant = source.execute(f'SELECT cree_le FROM {spec.table} WHERE id=?', (uid,)).fetchone()[0]
            else:
                instant = row['date_modification']
            display = row['values'].copy()
            # Aide d'affichage uniquement. Ne pas inventer une catégorie pour une fiche historique.
            if spec.table == 'desordres' and display['categorie_desordre_id'] is None:
                values['type_sans_categorie'] = display['type_desordre_id']
            for field in spec.fields:
                if (field.reference and not field.required and
                        (display[field.name] is None or display[field.name] in undefined[field.reference])):
                    display[field.name] = UNDEFINED_DISORDER_TYPE if field.name == 'type_desordre_id' else UNSET
            add_feature(layers[kind], {'id': uid, **display, **values, 'instant': instant, 'auteur_id': author}, shape)


def add_guards(db, table, family, *, selective=False):
    db.execute(f'CREATE UNIQUE INDEX {table}_id ON {table}(id)')
    db.execute(f"""CREATE TRIGGER {table}_supprime AFTER DELETE ON {table} BEGIN
                   INSERT INTO collecte_suppressions VALUES
                   ('{family}',OLD.id,strftime('%Y-%m-%dT%H:%M:%fZ','now'),OLD.auteur_id); END""")
    db.execute(f"""CREATE TRIGGER {table}_uuid_supprime BEFORE INSERT ON {table}
                   WHEN EXISTS(SELECT 1 FROM collecte_suppressions WHERE famille='{family}' AND id=NEW.id)
                   BEGIN SELECT RAISE(ABORT,'UUID déjà supprimé dans cette collecte'); END""")
    db.execute(f"""CREATE TRIGGER {table}_identite BEFORE UPDATE OF id ON {table}
                   WHEN NEW.id IS NOT OLD.id BEGIN SELECT RAISE(ABORT,'Identité de collecte immuable'); END""")
    for event in ('INSERT', 'UPDATE'):
        db.execute(f"""CREATE TRIGGER {table}_auteur_{event} BEFORE {event} ON {table}
                       WHEN NEW.auteur_id IS NOT (SELECT auteur_id FROM collecte_info)
                       BEGIN SELECT RAISE(ABORT,'Auteur terrain différent de celui du départ'); END""")
    if selective:
        db.execute(f"""CREATE TRIGGER {table}_dependances_retenues BEFORE DELETE ON {table}
                       WHEN EXISTS(SELECT 1 FROM collecte_dependances_retenues
                                   WHERE famille='{family}' AND id=OLD.id)
                       BEGIN SELECT RAISE(ABORT,'Ce dossier a des objets liés conservés au bureau'); END""")


def mobile_label(spec):
    """Libellé du catalogue, sans modifier la désignation saisie."""
    fallback = "'" + LABELS[spec.table].replace("'", "''") + "'"
    terms = [fallback]
    for field in spec.fields:
        if not field.reference:
            continue
        label = f"(SELECT libelle FROM {field.reference} WHERE id=NEW.{field.name} AND libelle<>'Indéfini')"
        if field.name.startswith('type_') or field.name in ('famille_vegetation', 'nature_id'):
            terms[0] = f'coalesce({label},{fallback})'
        elif field.name in ('cote_id', 'position_id'):
            terms.append(label)
    if 'date_debut' in spec.names:
        terms.insert(1, 'NEW.date_debut')
    if spec.parents:
        terms.append('(SELECT titre FROM catalogue WHERE famille=NEW.famille AND id=NEW.parent_id)')
    detail = terms[0] + ''.join(f" || coalesce(' · ' || {term},'')" for term in terms[1:])
    return f"coalesce(nullif(trim(NEW.designation),''), {detail})"


def disambiguate(db):
    """Les suffixes ne sont nécessaires que pendant la coexistence d’homonymes."""
    db.execute('CREATE INDEX catalogue_titres ON catalogue(famille,titre)')
    for event, rows in (('INSERT', ('NEW',)), ('UPDATE OF titre', ('OLD', 'NEW')), ('DELETE', ('OLD',))):
        clause = ' OR '.join(f'(famille={row}.famille AND titre={row}.titre)' for row in rows)
        db.execute(f"""CREATE TRIGGER catalogue_homonymes_{event.split()[0]} AFTER {event} ON catalogue BEGIN
            UPDATE catalogue SET libelle=titre || CASE WHEN famille NOT IN ('systemes','digues') AND EXISTS (
                SELECT 1 FROM catalogue c WHERE c.famille=catalogue.famille
                AND c.titre=catalogue.titre AND c.id<>catalogue.id)
                THEN ' [' || substr(id,1,8) || ']' ELSE '' END WHERE {clause}; END""")


def install(db, source, specs, prest_tables, *, selective=False):
    db.execute('''CREATE TABLE collecte_liens_fixes(
                  parent_famille TEXT, parent_id TEXT, famille TEXT, objet_id TEXT,
                  PRIMARY KEY(parent_famille,parent_id,famille,objet_id)) WITHOUT ROWID''')
    if not selective:
        db.executemany('INSERT INTO collecte_liens_fixes VALUES(?,?,?,?)', static_links(source, specs))
    disambiguate(db)
    disorder_names.install(db, source, specs)
    descendants = [*prest_tables]
    descendants += [table for spec in specs.values() if spec.parents for table, _ in spec.layers()]
    for table in descendants:
        db.execute(f'CREATE INDEX {table}_parent ON {table}(famille,parent_id)')
    for spec in specs.values():
        name = spec.table
        label = mobile_label(spec)
        for table, _ in spec.layers():
            add_guards(db, table, name, selective=selective)
            if name == 'ah':
                db.execute(f"""CREATE TRIGGER {table}_consultation_creation BEFORE INSERT ON {table}
                    BEGIN SELECT RAISE(ABORT,'Créer les aménagements hydrauliques au bureau'); END""")
            elif name == 'digues':
                db.execute(f"""CREATE TRIGGER {table}_nouvelle_digue BEFORE INSERT ON {table}
                    WHEN NEW.type_initial IS NOT NULL OR NOT EXISTS
                         (SELECT 1 FROM systemes WHERE id=NEW.parent_id)
                         OR EXISTS (SELECT 1 FROM {table} WHERE id=NEW.id OR fid=NEW.fid)
                    BEGIN SELECT RAISE(ABORT,'Choisissez un système d’endiguement de la mission'); END""")
                for event in ('UPDATE', 'DELETE'):
                    guard = 'OLD.type_initial IS NOT NULL'
                    if event == 'UPDATE':
                        guard += ' OR NEW.type_initial IS NOT NULL OR NOT EXISTS (SELECT 1 FROM systemes WHERE id=NEW.parent_id)'
                    db.execute(f"""CREATE TRIGGER {table}_digue_{event} BEFORE {event} ON {table}
                        WHEN {guard}
                        BEGIN SELECT RAISE(ABORT,'Digue du départ en consultation ou système absent'); END""")
            if name in CATALOG_FAMILIES:
                parent = 'NEW.famille,NEW.parent_id' if spec.parents else 'NULL,NULL'
                fields = 'designation,famille,parent_id' if spec.parents else 'designation'
                fields += ''.join(',' + f.name for f in spec.fields if f.reference)
                dated = 'date_debut' in spec.names
                if dated:
                    fields += ',date_debut'
                date = 'NEW.date_debut' if dated else 'NULL'
                db.execute(f"""CREATE TRIGGER {table}_catalogue_ajout AFTER INSERT ON {table} BEGIN
                        INSERT INTO catalogue(famille,id,titre,parent_famille,parent_id,date_metier)
                        VALUES('{name}',NEW.id,{label},{parent},{date});
                        {disorder_names.allocate(spec, table)} END""")
                change = ' OR '.join(f'NEW.{field} IS NOT OLD.{field}' for field in fields.split(','))
                db.execute(f"""CREATE TRIGGER {table}_catalogue_nom AFTER UPDATE OF {fields} ON {table}
                        WHEN {change} BEGIN
                        UPDATE catalogue SET (titre,parent_famille,parent_id,date_metier)=({label},{parent},{date})
                        WHERE famille='{name}' AND id=NEW.id; END""")
                db.execute(f"""CREATE TRIGGER {table}_catalogue_retrait AFTER DELETE ON {table} BEGIN
                        DELETE FROM catalogue WHERE famille='{name}' AND id=OLD.id; END""")
            used = [f"EXISTS(SELECT 1 FROM {child} WHERE famille='{name}' AND parent_id=OLD.id)"
                    for child in descendants]
            used.append(f"EXISTS(SELECT 1 FROM collecte_liens_fixes WHERE parent_famille='{name}' AND parent_id=OLD.id)")
            if name == 'observations':
                used.append('EXISTS(SELECT 1 FROM collecte_photos WHERE observation_id=OLD.id)')
            db.execute(f"""CREATE TRIGGER {table}_enfants BEFORE DELETE ON {table} WHEN {' OR '.join(used)}
                BEGIN SELECT RAISE(ABORT,'Ce patrimoine possède des objets liés.'); END""")
            checks = []
            if name == 'observations':
                checks.append("SELECT RAISE(ABORT,'Urgence réservée aux désordres') "
                              "WHERE NEW.famille<>'desordres' AND NEW.urgence_id IS NOT 'RefUrgence:99';")
                checks.append(f"""SELECT RAISE(ABORT,'Observation antérieure au désordre')
                    WHERE NEW.famille='desordres' AND NEW.date_observation <
                    (SELECT date_metier FROM catalogue WHERE famille='desordres' AND id=NEW.parent_id);""")
                checks.append(f"SELECT RAISE(ABORT,'Date invalide') WHERE NOT ({civil_date('NEW.date_observation')});")
            if 'date_debut' in spec.names:
                checks.append(f"SELECT RAISE(ABORT,'Début obligatoire ou invalide') WHERE NOT ({civil_date('NEW.date_debut')});")
                checks.append(f"SELECT RAISE(ABORT,'Fin invalide') WHERE NEW.date_fin IS NOT NULL "
                              f"AND NOT ({civil_date('NEW.date_fin')});")
            if name == 'desordres':
                visits, _ = next(specs['observations'].layers())
                db.execute(f"""CREATE TRIGGER {table}_debut BEFORE UPDATE OF date_debut ON {table}
                    WHEN EXISTS(SELECT 1 FROM {visits} WHERE famille='desordres' AND parent_id=OLD.id
                                                          AND date_observation<NEW.date_debut)
                    BEGIN SELECT RAISE(ABORT,'Début postérieur à une observation'); END""")
            if name == 'vegetation':
                checks.append("SELECT RAISE(ABORT,'Végétation invasive attendue à 0 ou 1') "
                              "WHERE NEW.invasive NOT IN (0,1);")
            if 'date_fin' in spec.names:
                checks.append("SELECT RAISE(ABORT,'La fin précède le début') WHERE NEW.date_fin < NEW.date_debut;")
            if any(field.name == 'designation' and field.required for field in spec.fields):
                checks.append("SELECT RAISE(ABORT,'Désignation obligatoire') WHERE trim(NEW.designation)='';")
            if spec.parents:
                families = ','.join(f"'{family}'" for family in spec.parents)
                checks.append(f"""SELECT RAISE(ABORT,'Parent absent ou incompatible')
                    WHERE NEW.famille NOT IN ({families}) OR NOT EXISTS
                    (SELECT 1 FROM catalogue WHERE famille=NEW.famille AND id=NEW.parent_id);""")
            checks.extend(f"""SELECT RAISE(ABORT,'Référence inconnue ({field.reference})')
                WHERE NEW.{field.name} IS NOT NULL AND ({int(field.required)} OR NEW.{field.name}<>'{UNSET}')
                AND NOT EXISTS
                (SELECT 1 FROM {field.reference} WHERE id=NEW.{field.name});"""
                          for field in spec.fields if field.reference)
            if checks:
                for event in ('INSERT', 'UPDATE'):
                    statements = list(checks)
                    if name == 'desordres':
                        edited = (' AND (NEW.categorie_desordre_id IS NOT OLD.categorie_desordre_id'
                                  ' OR NEW.type_desordre_id IS NOT OLD.type_desordre_id)') if event == 'UPDATE' else ''
                        statements.append(f"""SELECT RAISE(ABORT,'Type incompatible avec la catégorie')
                            WHERE NEW.categorie_desordre_id IS NOT NULL AND NEW.categorie_desordre_id<>'{UNSET}' AND EXISTS (
                                SELECT 1 FROM types_desordre WHERE id=NEW.type_desordre_id
                                AND code<>'IND' AND categorie_id IS NOT NULL AND categorie_id<>NEW.categorie_desordre_id)"""
                                          + edited + ';')
                    db.execute(f'CREATE TRIGGER {table}_liens_{event} BEFORE {event} ON {table} BEGIN '
                               + '\n'.join(statements) + ' END')


def read_mobile(db, specs, srid, author, canonical_uuid, geometry):
    output = {}
    automatic = {(family, uid): name for family, uid, name in db.execute(
        'SELECT famille,id,designation FROM collecte_designations')}
    for family, spec in specs.items():
        rows = output[family] = {}
        names = ('id', *spec.names, *TRACKING)
        for table, kind in spec.layers():
            shape = db.execute('SELECT column_name,geometry_type_name,srs_id FROM gpkg_geometry_columns WHERE table_name=?',
                               (table,)).fetchone()
            expected = ('geom', ogr.GeometryTypeToName(kind).replace(' ', '').upper(), srid) if spec.variants else None
            if (tuple(shape) if shape else None) != expected:
                raise ValueError(f'Géométrie ou SCR inattendu dans {table}.')
            geom = ',AsBinary(GeomFromGPB(geom)),ST_SRID(GeomFromGPB(geom))' if spec.variants else ''
            for raw in db.execute(f'SELECT {",".join(names)}{geom} FROM {table} ORDER BY id'):
                row = dict(zip(names, raw))
                uid = canonical_uuid(row.pop('id'))
                for field in spec.fields:
                    if field.reference and not field.required and row[field.name] == UNSET:
                        row[field.name] = None
                if uid in rows or row['auteur_id'] != author:
                    raise ValueError(f'{family} · identifiant ou auteur invalide pour {uid}.')
                if spec.variants and (raw[-1] != srid or raw[-2] is None
                                      or int(geometry(raw[-2].hex(), True).wkbType()) != kind):
                    raise ValueError(f'{family} · géométrie invalide pour {uid}.')
                row['wkb'] = raw[-2].hex() if spec.variants else None
                if family in disorder_names.NUMBERED:
                    row['automatique'] = (family, uid) in automatic and automatic[family, uid] == row['designation']
                rows[uid] = row
    return output
