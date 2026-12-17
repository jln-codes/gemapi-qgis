"""Les liens ne sont sources d’emprise que sur sélection explicite."""
from osgeo import ogr

from gemapi_qgis.record import LINKED_OBJECTS, TARGETS
from .heritage_store import add_guards

FAMILY = 'liens_prestation'
TABLE = 'collecte_liens_prestation'
COMMAND = 'collecte_choix_liens'
OWNER = 'collecte_prestations'
ENDPOINTS = ('famille', 'objet_id', 'prestation_id')
FIELDS = ('id', *ENDPOINTS, 'contribue_emprise', 'instant', 'auteur_id')
SOURCES = (*LINKED_OBJECTS, 'desordres')
PRINCIPALS = ('digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage', 'sites_terrestres')
EDITABLE = {'designation', 'description', 'statut_id', 'quantite', 'unite'}
LOCK = ('Objets liés conservés au bureau. Emprise, rattachement, associations et suppression verrouillés. '
        'Préparez une mission incluant tous les objets liés pour les modifier.')


def office_rows(db, ids=None):
    from .heritage import id_filter
    condition, args = id_filter(ids)
    # Pas de lecture des géométries ni de jointure spatiale pour inventorier les liens.
    projection = ','.join(TARGETS[f].fk for f in LINKED_OBJECTS)
    rows = {}
    for table, fields, families in (('prestations_objets', projection, LINKED_OBJECTS),
                                    ('desordres_prestations', 'desordre_id', ('desordres',))):
        for uid, owner, instant, author, contributes, *targets in db.execute(
                f'SELECT id,prestation_id,cree_le,cree_par,contribue_emprise,{fields} FROM {table} WHERE {condition} ORDER BY id', args):
            if uid in rows:
                raise ValueError(f'Identité commune aux deux pivots, départ impossible · {uid}')
            (family, key), = [(f, obj) for f, obj in zip(families, targets) if obj]
            rows[uid] = dict(famille=family, objet_id=key, prestation_id=owner, cree_le=instant,
                             cree_par=author, contribue_emprise=contributes)
    return rows


def partition(db, ids, excluded, blocked):
    ids[FAMILY] = set()
    excluded[FAMILY] = set()
    retained = set()
    for uid, row in office_rows(db).items():
        family, key, owner = (row[field] for field in ENDPOINTS)
        source, prestation = key in ids[family], owner in ids['prestations']
        if source and prestation:
            ids[FAMILY].add(uid)
        else:
            excluded[FAMILY].add(uid)
            if source:
                retained.add((family, key))
            if prestation:
                retained.add(('prestations', owner))
    blocked.update(retained)
    return retained


def populate(store, state, author, add_feature):
    layer = store.CreateLayer(TABLE, geom_type=ogr.wkbNone)
    command = store.CreateLayer(COMMAND, geom_type=ogr.wkbNone)
    for target, names in ((layer, FIELDS), (command, ('prestation_id', 'initial', 'selection', 'instant',
                                                     'auteur_id', 'parent_capture', 'type_capture', 'emprise'))):
        for name in names:
            field = ogr.FieldDefn(name, ogr.OFTInteger if name in ('type_capture', 'contribue_emprise') else ogr.OFTString)
            field.SetNullable(name in ('parent_capture', 'type_capture', 'emprise'))
            target.CreateField(field)
    for uid, row in state.items():
        add_feature(layer, {'id': uid, **{key: row[key] for key in (*ENDPOINTS, 'contribue_emprise')},
                            'instant': row['cree_le'], 'auteur_id': author})


def install(db, specs, *, selective):
    add_guards(db, TABLE, FAMILY, selective=selective)
    db.execute(f'CREATE UNIQUE INDEX {TABLE}_couple ON {TABLE}(prestation_id,famille,objet_id)')
    db.execute(f'CREATE INDEX {TABLE}_source ON {TABLE}(famille,objet_id)')
    for family in SOURCES:
        for table, _ in specs[family].layers():
            db.execute(f"""CREATE TRIGGER {table}_associations BEFORE DELETE ON {table}
                WHEN EXISTS(SELECT 1 FROM {TABLE} WHERE famille='{family}' AND objet_id=OLD.id)
                BEGIN SELECT RAISE(ABORT,'Retirez d’abord les associations à une prestation'); END""")
    db.execute(f"""CREATE TRIGGER fiche_liee BEFORE DELETE ON {OWNER}
        WHEN EXISTS(SELECT 1 FROM {TABLE} WHERE prestation_id=OLD.id)
        BEGIN SELECT RAISE(ABORT,'Retirez les associations avant suppression'); END""")
    db.execute(f"""CREATE TRIGGER composant_parent BEFORE UPDATE OF famille,parent_id ON {OWNER}
        WHEN (OLD.famille IS NOT NEW.famille OR OLD.parent_id IS NOT NEW.parent_id)
        AND EXISTS(SELECT 1 FROM {TABLE} WHERE prestation_id=OLD.id AND famille<>'desordres')
        BEGIN SELECT RAISE(ABORT,'Retirez les composants avant de changer de patrimoine'); END""")
    db.execute(f"""CREATE TRIGGER lien_valide BEFORE INSERT ON {TABLE} BEGIN
        SELECT RAISE(ABORT,'Association déjà présente') WHERE EXISTS(
          SELECT 1 FROM {TABLE} WHERE id=NEW.id OR fid=NEW.fid OR
          (prestation_id=NEW.prestation_id AND famille=NEW.famille AND objet_id=NEW.objet_id));
        SELECT RAISE(ABORT,'Association verrouillée, objet absent ou parent incompatible')
        WHERE NOT EXISTS(SELECT 1 FROM {OWNER} p JOIN catalogue c ON c.famille=NEW.famille AND c.id=NEW.objet_id
          WHERE p.id=NEW.prestation_id AND p.verrou IS NULL AND c.famille IN {SOURCES}
          AND (c.famille='desordres' OR (p.famille IN {PRINCIPALS}
              AND p.famille=c.parent_famille AND p.parent_id=c.parent_id)));
        END""")
    db.execute(f"""CREATE TRIGGER lien_immuable BEFORE UPDATE ON {TABLE}
        WHEN NEW.fid IS NOT OLD.fid OR NEW.id IS NOT OLD.id OR NEW.famille IS NOT OLD.famille
        OR NEW.prestation_id IS NOT OLD.prestation_id OR NEW.objet_id IS NOT OLD.objet_id
        OR NEW.auteur_id IS NOT OLD.auteur_id
        BEGIN SELECT RAISE(ABORT,'Retirez puis recréez le lien pour le modifier'); END""")
    for event in ('INSERT','UPDATE'):
        db.execute(f"""CREATE TRIGGER lien_role_{event} BEFORE {event} ON {TABLE} BEGIN
            SELECT RAISE(ABORT,'Rôle invalide ou association verrouillée')
              WHERE NEW.contribue_emprise NOT IN (0,1)
              OR EXISTS(SELECT 1 FROM {OWNER} WHERE id=NEW.prestation_id AND verrou IS NOT NULL);
            SELECT RAISE(ABORT,'Une seule catégorie de sources géométriques')
              WHERE NEW.contribue_emprise=1 AND EXISTS(SELECT 1 FROM {TABLE}
              WHERE prestation_id=NEW.prestation_id AND contribue_emprise=1
              AND (famille='desordres')<>(NEW.famille='desordres'));
            END""")
    db.execute(f"""CREATE TRIGGER lien_retenu BEFORE DELETE ON {TABLE}
        WHEN EXISTS(SELECT 1 FROM {OWNER} WHERE id=OLD.prestation_id AND verrou IS NOT NULL)
        BEGIN SELECT RAISE(ABORT,'Associations conservées au bureau'); END""")


def read_mobile(db, active, author, canonical_uuid):
    links, pairs = {}, set()
    for raw in db.execute(f'SELECT {",".join(FIELDS)} FROM {TABLE} ORDER BY id'):
        row = dict(zip(FIELDS, raw))
        uid = canonical_uuid(row.pop('id'))
        family, obj, owner = (row[field] for field in ENDPOINTS)
        pair = family, canonical_uuid(obj), canonical_uuid(owner)
        if row['contribue_emprise'] not in (0, 1):
            raise ValueError(f'Rôle d’association invalide · {uid}')
        if (row['auteur_id'] != author or uid in links or pair in pairs or family not in SOURCES
                or obj not in active[family] or owner not in active['prestations']):
            raise ValueError(f'Association dupliquée ou extrémité absente de la mission · {uid}')
        links[uid] = row
        pairs.add(pair)
    return links


def install_command(db, clear_geometry):
    """L’insertion initiale et le sélecteur emploient le même différentiel atomique."""
    last_exported_fid, = db.execute(f'SELECT coalesce(max(fid),0) FROM {OWNER}').fetchone()
    db.execute(f"""CREATE TRIGGER choix_initial AFTER INSERT ON {OWNER}
        WHEN NEW.selection_initiale IS NOT NULL BEGIN
        INSERT INTO {COMMAND}(prestation_id,initial,selection,instant,auteur_id,parent_capture,type_capture,emprise)
          VALUES(NEW.id,'[]',NEW.selection_initiale,NEW.instant,NEW.auteur_id,
                 NEW.parent_capture,NEW.type_capture,NEW.emprise);
        END""")
    new_uuid = """lower(hex(randomblob(4)) || '-' || hex(randomblob(2)) || '-4' ||
                   substr(hex(randomblob(2)),2) || '-8' || substr(hex(randomblob(2)),2) || '-' || hex(randomblob(6)))"""
    mode = "json_extract(NEW.selection,'$.mode')"
    links = "SELECT value FROM json_each(NEW.selection,'$.liens')"
    sources = "SELECT value FROM json_each(NEW.selection,'$.sources')"
    before = f"SELECT id||'/'||contribue_emprise FROM {TABLE} WHERE prestation_id=NEW.prestation_id"
    contributors = f"""SELECT famille||'/'||objet_id FROM {TABLE}
                       WHERE prestation_id=NEW.prestation_id AND contribue_emprise=1"""
    changed = f"""NEW.parent_capture IS NOT NULL OR EXISTS({sources} EXCEPT {contributors})
                  OR EXISTS({contributors} EXCEPT {sources})
                  OR ({mode}='dessin' AND EXISTS(SELECT 1 FROM {OWNER}
                     WHERE id=NEW.prestation_id AND origine='Patrimoine de rattachement'))"""
    db.execute(f"""CREATE TRIGGER choix_abandonner AFTER INSERT ON {COMMAND}
        WHEN {mode}='abandon' BEGIN
        SELECT RAISE(ABORT,'Seule une nouvelle prestation à dessiner sans photo peut être abandonnée')
            WHERE NEW.auteur_id IS NOT (SELECT auteur_id FROM collecte_info)
            OR NOT EXISTS(SELECT 1 FROM {OWNER} WHERE id=NEW.prestation_id
                AND fid>{last_exported_fid} AND origine='À dessiner' AND verrou IS NULL)
            OR EXISTS(SELECT 1 FROM collecte_photos WHERE prestation_id=NEW.prestation_id);
        SELECT RAISE(ABORT,'Les liens ont changé. Rouvrez la sélection.')
            WHERE json_type(NEW.initial) IS NOT 'array'
            OR EXISTS({before} EXCEPT SELECT value FROM json_each(NEW.initial))
            OR EXISTS(SELECT value FROM json_each(NEW.initial) EXCEPT {before});
        DELETE FROM {TABLE} WHERE prestation_id=NEW.prestation_id;
        DELETE FROM {OWNER} WHERE id=NEW.prestation_id;
        DELETE FROM {COMMAND} WHERE fid<>NEW.fid;
        END""")
    db.execute(f"""CREATE TRIGGER choix_appliquer AFTER INSERT ON {COMMAND}
        WHEN {mode} IS NOT 'abandon' BEGIN
        SELECT RAISE(ABORT,'Prestation verrouillée ou auteur de mission invalide')
            WHERE NEW.auteur_id IS NOT (SELECT auteur_id FROM collecte_info) OR NOT EXISTS(
                SELECT 1 FROM {OWNER} WHERE id=NEW.prestation_id AND verrou IS NULL);
        SELECT RAISE(ABORT,'Sélection invalide') WHERE json_type(NEW.initial) IS NOT 'array'
            OR json_type(NEW.selection,'$.liens') IS NOT 'array'
            OR json_type(NEW.selection,'$.sources') IS NOT 'array'
            OR coalesce({mode},'') NOT IN ('patrimoine','dessin','sources') OR julianday(NEW.instant) IS NULL
            OR json_array_length(NEW.initial)<>(SELECT count(DISTINCT value) FROM json_each(NEW.initial))
            OR json_array_length(NEW.selection,'$.liens')<>(SELECT count(DISTINCT value) FROM ({links}))
            OR json_array_length(NEW.selection,'$.sources')<>(SELECT count(DISTINCT value) FROM ({sources}))
            OR EXISTS({sources} EXCEPT {links})
            OR ({mode}='sources')<>EXISTS({sources})
            OR ({mode}<>'patrimoine' AND NEW.parent_capture IS NOT NULL)
            OR ({mode}='patrimoine' AND NEW.parent_capture IS NULL AND NOT EXISTS(
              SELECT 1 FROM {OWNER} WHERE id=NEW.prestation_id AND origine='Patrimoine de rattachement'));
        SELECT RAISE(ABORT,'Les liens ont changé. Rouvrez la sélection.')
            WHERE EXISTS({before} EXCEPT SELECT value FROM json_each(NEW.initial))
               OR EXISTS(SELECT value FROM json_each(NEW.initial) EXCEPT {before});
        {clear_geometry(changed)}
        UPDATE {OWNER} SET origine=CASE
             WHEN {mode}='patrimoine' THEN 'Patrimoine de rattachement'
             WHEN {mode}='dessin' THEN CASE WHEN origine='Prestation' THEN origine ELSE 'À dessiner' END
             WHEN EXISTS(SELECT 1 FROM ({sources}) WHERE value LIKE 'desordres/%')
               THEN 'Désordres associés' ELSE 'Composants associés' END,
             capture_terrain=NEW.instant,emprise=NEW.emprise,type_capture=NEW.type_capture,
             parent_capture=NEW.parent_capture WHERE id=NEW.prestation_id AND ({changed});
        UPDATE {OWNER} SET selection_initiale=NULL,instant=NEW.instant WHERE id=NEW.prestation_id;
        DELETE FROM {TABLE} WHERE prestation_id=NEW.prestation_id AND famille||'/'||objet_id NOT IN ({links});
        UPDATE {TABLE} SET contribue_emprise=0,instant=NEW.instant WHERE prestation_id=NEW.prestation_id
            AND contribue_emprise=1 AND famille||'/'||objet_id NOT IN ({sources});
        UPDATE {TABLE} SET contribue_emprise=1,instant=NEW.instant WHERE prestation_id=NEW.prestation_id
            AND contribue_emprise=0 AND famille||'/'||objet_id IN ({sources});
        INSERT INTO {TABLE}(id,famille,objet_id,prestation_id,instant,auteur_id,contribue_emprise)
            SELECT {new_uuid},substr(value,1,instr(value,'/')-1),substr(value,instr(value,'/')+1),
                NEW.prestation_id,NEW.instant,NEW.auteur_id,value IN ({sources}) FROM ({links})
            WHERE value NOT IN (SELECT famille||'/'||objet_id FROM {TABLE} WHERE prestation_id=NEW.prestation_id);
        DELETE FROM {COMMAND} WHERE fid<>NEW.fid;
        END""")
