"""Une validation QField = une insertion OGR, consommée par le GeoPackage."""
from osgeo import ogr

from ..record import FIELDS
from .association_store import COMMAND, OWNER

ACTION = 'collecte_validation'


def populate(store):
    command = store.CreateLayer(ACTION, geom_type=ogr.wkbNone)
    for name in ('mission', 'auteur_id', 'instant', 'famille', 'operation'):
        field = ogr.FieldDefn(name, ogr.OFTString)
        field.SetNullable(False)
        command.CreateField(field)


def value(path):
    return f"json_extract(NEW.operation,'$.{path}')"


def write_record(table, fields, path='fiche'):
    names = ','.join(fields)
    values = ','.join(value(path + '.' + name) for name in fields)
    creating = ("json_type(NEW.operation,'$.visite')='object'" if path == 'visite'
                else "json_type(NEW.operation,'$.revision') IS NOT 'text'")
    sql = f"""INSERT INTO {table}(id,{names},instant,auteur_id)
        SELECT {value(path + '.id')},{values},NEW.instant,NEW.auteur_id WHERE {creating};"""
    if path == 'fiche':
        sql += f"""UPDATE {table} SET ({names},instant)=({values},NEW.instant)
            WHERE id={value('fiche.id')} AND NOT ({creating});"""
    return sql


def check_geometry(db, table, kind, dim, srid):
    """Contrôler au même endroit les commandes et les corrections natives."""
    expected = ogr.GeometryTypeToName(kind).replace(' ', '').upper()
    geom = 'GeomFromGPB(NEW.geom)'
    metric = {'points': '1', 'lignes': f'ST_Length({geom})', 'polygones': f'ST_Area({geom})'}[dim]
    for event in ('INSERT', 'UPDATE OF geom'):
        db.execute(f"""CREATE TRIGGER {table}_forme_{event.split()[0]} BEFORE {event} ON {table}
            WHEN GeometryType({geom}) IS NOT '{expected}' OR ST_SRID({geom}) IS NOT {srid}
                OR ST_IsValid({geom}) IS NOT 1 OR ST_IsEmpty({geom}) IS NOT 0 OR {metric}<=0
            BEGIN SELECT RAISE(ABORT,'Forme vide, invalide ou de dimension incorrecte'); END""")


def forms(db, family, dimensions, srid, *, clear):
    key = family[:-1] + '_id'
    prefix = 'dessin_' if family == 'prestations' else family[:-1] + '_geom_'
    sql = []
    for dim, (kind, _) in dimensions.items():
        table = prefix + dim
        wkt = value('formes.' + dim)
        geom = f'CastToMulti(GeomFromText({wkt},{srid}))'
        if clear:
            sql.append(f"""DELETE FROM {table} WHERE {key}={value('fiche.id')}
                AND json_type(NEW.operation,'$.formes.{dim}') IS NOT NULL;""")
        else:
            check_geometry(db, table, kind, dim, srid)
            trace = family == 'prestations'
            sql.append(f"""
                INSERT INTO {table}({key},geom{',instant,auteur_id' if trace else ''})
                SELECT {value('fiche.id')},AsGPB({geom}){',NEW.instant,NEW.auteur_id' if trace else ''}
                WHERE {wkt} IS NOT NULL;""")
    return '\n'.join(sql)


def install(db, specs, dimensions, srid):
    visit, _ = next(specs['observations'].layers())
    fault, _ = next(specs['desordres'].layers())
    uid = value('fiche.id')
    db.execute(f"""CREATE TRIGGER validation_mission BEFORE INSERT ON {ACTION} BEGIN
        SELECT RAISE(ABORT,'Mission ou identité incorrecte') WHERE NOT EXISTS(
            SELECT 1 FROM collecte_info WHERE auteur_id=NEW.auteur_id AND identifiant=NEW.mission)
            OR NEW.famille NOT IN ('observations','desordres','prestations')
            OR length({uid}) IS NOT 36 OR julianday(NEW.instant) IS NULL
            OR coalesce({value('suppression')},0) NOT IN (0,1)
            OR ({value('visite')} IS NOT NULL AND NEW.famille<>'desordres')
            OR EXISTS(SELECT 1 FROM json_each(NEW.operation,'$.formes')
                      WHERE key NOT IN ('points','lignes','polygones'));
        END""")
    for family, table in [('desordres', fault), ('observations', visit), ('prestations', OWNER)]:
        fields = (('famille', 'parent_id', *FIELDS, 'categorie_prestation_id') if table == OWNER
                  else tuple(f for f in specs[family].names if f != 'valid'))
        check = f"""SELECT RAISE(ABORT,'Fiche modifiée ou supprimée, rouvrez la fiche')
            WHERE {value('revision')} IS NOT (SELECT instant FROM {table} WHERE id={uid});"""
        db.execute(f"""CREATE TRIGGER supprimer_{family} AFTER INSERT ON {ACTION}
            WHEN NEW.famille='{family}' AND {value('suppression')}=1 BEGIN
            {check}
            SELECT RAISE(ABORT,'Fiche absente') WHERE {value('revision')} IS NULL;
            DELETE FROM {table} WHERE id={uid};
            DELETE FROM {ACTION} WHERE fid=NEW.fid; END""")
        before = after = ''
        if family == 'desordres':
            visit_fields = tuple(f for f in specs['observations'].names if f != 'valid')
            after = f"""SELECT RAISE(ABORT,'Visite initiale sans désordre') WHERE
                {value('visite')} IS NOT NULL AND ({value('visite.famille')} IS NOT 'desordres'
                OR length({value('visite.id')}) IS NOT 36 OR {value('visite.parent_id')} IS NOT {uid} OR {value('revision')} IS NOT NULL);
                {write_record(visit, visit_fields, 'visite')}"""
        if family == 'prestations':
            before = f"""INSERT INTO {COMMAND}(prestation_id,initial,selection,instant,auteur_id)
                SELECT {uid},{value('initial')},{value('selection')},NEW.instant,NEW.auteur_id
                WHERE (SELECT verrou FROM {OWNER} WHERE id={uid}) IS NULL;"""
            after = f"""SELECT RAISE(ABORT,'Choisissez une emprise complète') WHERE EXISTS(
                SELECT 1 FROM {OWNER} WHERE id={uid} AND (origine='À dessiner'
                    OR (origine='Prestation')<>(capture_terrain IS NOT NULL)));
                UPDATE {OWNER} SET capture_terrain=NEW.instant WHERE id={uid} AND origine='Prestation'
                    AND EXISTS(SELECT 1 FROM json_each(NEW.operation,'$.formes'));"""
        db.execute(f"""CREATE TRIGGER enregistrer_{family} AFTER INSERT ON {ACTION}
            WHEN NEW.famille='{family}' AND coalesce({value('suppression')},0)=0 BEGIN
            {check}
            {forms(db, family, dimensions, srid, clear=True)}
            {write_record(table, fields)}
            {before}
            {forms(db, family, dimensions, srid, clear=False)}
            {after}
            DELETE FROM {ACTION} WHERE fid=NEW.fid;
            END""")
