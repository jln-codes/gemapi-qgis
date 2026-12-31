"""Générer le bloc SQL embarqué de normalisation Unicode des désignations."""
import argparse
import json
from pathlib import Path
import unicodedata

UNICODE_VERSION = '15.0.0'
FAMILIES = ('systemes', 'digues', 'ah', 'milieux_naturels', 'ah_ouvrage', 'ah_sections', 'ah_stockage')
AH_COMPONENTS = frozenset(FAMILIES[-3:])
WHITE_SPACE = (9, 10, 11, 12, 13, 32, 133, 160, 5760, *range(8192, 8203),
               8232, 8233, 8239, 8287, 12288)
BEGIN = '-- BEGIN DESIGNATIONS NFC 926'
END = '-- END DESIGNATIONS NFC 926'


def quote_json(rows):
    return "'" + json.dumps(rows, ensure_ascii=True, separators=(',', ':')).replace("'", "''") + "'"


def insert_rows(table, rows, width):
    fields = ','.join(f"value->>{index}" for index in range(width))
    return '\n'.join(f"INSERT INTO {table} SELECT {fields} FROM json_each({quote_json(rows[start:start+160])});"
                     for start in range(0, len(rows), 160))


def unicode_tables():
    if unicodedata.unidata_version != UNICODE_VERSION:
        raise ValueError(f'Génération des tables avec Unicode {UNICODE_VERSION} requise.')
    props, compositions = [], []
    for cp in range(0x110000):
        char = chr(cp)
        combining = unicodedata.combining(char)
        folded = char.casefold()
        raw = unicodedata.decomposition(char)
        nfd = (unicodedata.normalize('NFD', char) if not 0xAC00 <= cp <= 0xD7A3 else char)
        if combining or folded != char or nfd != char:
            props.append((cp, combining, nfd if nfd != char else None, folded if folded != char else None))
        if raw and not raw.startswith('<'):
            pair = ''.join(chr(int(value, 16)) for value in raw.split())
            if len(pair) == 2 and unicodedata.normalize('NFC', pair) == char:
                compositions.append((pair[0], pair[1], char))
    # Les syllabes hangul sont définies par simple calcul, selon les mêmes
    # indices que dans UnicodeData, sans introduire 11 172 entrées textuelles.
    return f"""CREATE TABLE _unicode_designations (
    cp INTEGER PRIMARY KEY,
    ccc INTEGER NOT NULL,
    decomposition TEXT,
    casefold TEXT
) STRICT;
CREATE TABLE _unicode_compositions (
    premier TEXT NOT NULL,
    suivant TEXT NOT NULL,
    compose TEXT NOT NULL,
    PRIMARY KEY (premier,suivant)
) STRICT, WITHOUT ROWID;

{insert_rows('_unicode_designations', props, 4)}
{insert_rows('_unicode_compositions', compositions, 3)}

INSERT INTO _unicode_designations
WITH RECURSIVE syllabes(i) AS (VALUES(0) UNION ALL SELECT i+1 FROM syllabes WHERE i<11171)
SELECT 44032+i,0,char(4352+i/588,4449+(i/28)%21) ||
    CASE WHEN i%28=0 THEN '' ELSE char(4519+i%28) END,NULL FROM syllabes;

INSERT INTO _unicode_compositions
WITH RECURSIVE syllabes(i) AS (VALUES(0) UNION ALL SELECT i+1 FROM syllabes WHERE i<11171)
SELECT CASE WHEN i%28=0 THEN char(4352+i/588) ELSE char(44032+i-i%28) END,
       CASE WHEN i%28=0 THEN char(4449+(i/28)%21) ELSE char(4519+i%28) END,
       char(44032+i) FROM syllabes;"""


def nfc(source, prefix):
    """Décomposer, ordonner les marques puis composer en respectant les blocages."""
    return f"""{prefix}_lignes(famille,id,texte) AS (SELECT famille,id,texte FROM {source}),
{prefix}_lettres(famille,id,texte,pos,ch) AS (
    SELECT famille,id,texte,1,substr(texte,1,1) FROM {prefix}_lignes WHERE texte<>''
    UNION ALL SELECT famille,id,texte,pos+1,substr(texte,pos+1,1)
    FROM {prefix}_lettres WHERE pos<length(texte)
),
{prefix}_decomp(famille,id,pos,part) AS (
    SELECT l.famille,l.id,l.pos,coalesce(u.decomposition,l.ch)
    FROM {prefix}_lettres l LEFT JOIN _unicode_designations u ON u.cp=unicode(l.ch)
),
{prefix}_points(famille,id,pos,part,segment,ch) AS (
    SELECT famille,id,pos,part,1,substr(part,1,1) FROM {prefix}_decomp
    UNION ALL SELECT famille,id,pos,part,segment+1,substr(part,segment+1,1)
    FROM {prefix}_points WHERE segment<length(part)
),
{prefix}_groupes AS (
    SELECT p.*,coalesce(u.ccc,0) ccc,
           sum(coalesce(u.ccc,0)=0) OVER (
               PARTITION BY p.famille,p.id ORDER BY p.pos,p.segment) groupe
    FROM {prefix}_points p LEFT JOIN _unicode_designations u ON u.cp=unicode(p.ch)
),
{prefix}_ordre AS (
    SELECT famille,id,ch,ccc,row_number() OVER (
        PARTITION BY famille,id ORDER BY groupe,ccc,pos,segment) rang FROM {prefix}_groupes
),
{prefix}_suite(famille,id,rang,avant,debut,marques,ccc) AS (
    SELECT famille,id,0,'','','',0 FROM {prefix}_lignes
    UNION ALL
    SELECT s.famille,s.id,o.rang,
           CASE WHEN c.compose IS NULL AND o.ccc=0 THEN s.avant||s.debut||s.marques ELSE s.avant END,
           coalesce(c.compose,CASE WHEN o.ccc=0 THEN o.ch ELSE s.debut END),
           CASE WHEN c.compose IS NOT NULL THEN s.marques WHEN o.ccc=0 THEN '' ELSE s.marques||o.ch END,
           CASE WHEN c.compose IS NOT NULL THEN s.ccc ELSE o.ccc END
    FROM {prefix}_suite s JOIN {prefix}_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    LEFT JOIN _unicode_compositions c ON c.premier=s.debut AND c.suivant=o.ch
                                    AND (s.ccc=0 OR s.ccc<o.ccc)
),
{prefix}_nfc AS (
    SELECT s.famille,s.id,s.avant||s.debut||s.marques AS texte FROM {prefix}_suite s
    LEFT JOIN {prefix}_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    WHERE o.rang IS NULL
)"""


def view():
    inputs = '\nUNION ALL\n'.join(
        f"SELECT '{table}',id,{('ah_id' if table in AH_COMPONENTS else 'NULL')},designation FROM {table}"
        for table in FAMILIES)
    space = ','.join(map(str, WHITE_SPACE))
    devices = "'CON','PRN','AUX','NUL','CONIN$','CONOUT$'," + ','.join(
        f"'{prefix}{suffix}'" for prefix in ('COM','LPT') for suffix in '123456789¹²³')
    return f"""CREATE VIEW _sources_designations(famille,id,perimetre,designation) AS
{inputs};

CREATE VIEW v_designations_portables AS
WITH RECURSIVE
entrees(famille,id,texte) AS (
    SELECT s.famille,s.id,CASE WHEN length(designation)<=240 AND instr(designation,char(0))=0
                           THEN designation ELSE '' END
    FROM _sources_designations s LEFT JOIN _ecriture e ON e.id=1
    WHERE e.designation_famille IS NULL OR
          (e.designation_famille=s.famille AND e.designation_perimetre IS s.perimetre)
),
{nfc('entrees', 'nom')},
caracteres(famille,id,texte,pos,resultat,espace,controle) AS (
    SELECT famille,id,texte,0,'',0,0 FROM nom_nfc
    UNION ALL
    SELECT r.famille,r.id,r.texte,r.pos+1,
           CASE WHEN unicode(substr(r.texte,r.pos+1,1)) IN ({space}) THEN r.resultat
                ELSE r.resultat || CASE WHEN r.espace=1 AND r.resultat<>'' THEN ' ' ELSE '' END ||
                     coalesce(u.casefold,substr(r.texte,r.pos+1,1)) END,
           unicode(substr(r.texte,r.pos+1,1)) IN ({space}),
           r.controle OR unicode(substr(r.texte,r.pos+1,1))<32
    FROM caracteres r LEFT JOIN _unicode_designations u ON u.cp=unicode(substr(r.texte,r.pos+1,1))
    WHERE r.pos<length(r.texte)
),
repli(famille,id,texte) AS (
    SELECT famille,id,resultat FROM caracteres WHERE pos=length(texte)
),
{nfc('repli', 'cle')}
SELECT source.famille,source.id,source.perimetre,source.designation,r.texte AS designation_nfc,
       c.texte AS cle,
       length(r.texte) BETWEEN 1 AND 60 AND NOT r.controle
       AND unicode(substr(r.texte,1,1)) NOT IN ({space})
       AND unicode(substr(r.texte,-1,1)) NOT IN ({space})
       AND r.texte NOT GLOB '*[<>:"/\\|?*]*' AND substr(r.texte,-1,1)<>'.'
       AND upper(rtrim(CASE WHEN instr(r.texte,'.')>0 THEN substr(r.texte,1,instr(r.texte,'.')-1)
                           ELSE r.texte END)) NOT IN ({devices}) AS portable
FROM caracteres r
JOIN cle_nfc c USING(famille,id)
JOIN _sources_designations source USING(famille,id)
WHERE r.pos=length(r.texte);"""


def guards():
    common = """    UPDATE _ecriture SET designation_famille='{table}',designation_perimetre={perimetre} WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='{table}' AND perimetre IS {perimetre}
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;"""
    sql = []
    for table in FAMILIES:
        columns = 'designation,ah_id' if table in AH_COMPONENTS else 'designation'
        changed = ' OR OLD.ah_id IS NOT NEW.ah_id' if table in AH_COMPONENTS else ''
        for action, operation in (('INSERT','INSERT'), ('UPDATE', f'UPDATE OF {columns}')):
            when = f'\nWHEN OLD.designation IS NOT NEW.designation{changed}' if action == 'UPDATE' else ''
            perimetre = 'NEW.ah_id' if table in AH_COMPONENTS else 'NULL'
            sql.append(f"""CREATE TRIGGER designation_{table}_{action} AFTER {operation} ON {table}{when}
BEGIN
{common.format(table=table, perimetre=perimetre)}
END;""")
    for table in ('_unicode_designations', '_unicode_compositions'):
        for action in ('INSERT','UPDATE','DELETE'):
            sql.append(f"""CREATE TRIGGER {table}_{action} BEFORE {action} ON {table}
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;""")
    return '\n\n'.join(sql)


def block():
    return (f"{BEGIN}\n-- Données dérivées d’Unicode {UNICODE_VERSION} · licence Unicode, voir NOTICE.\n"
            f"{unicode_tables()}\n\n{view()}\n\n{guards()}\n{END}")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('schema', type=Path)
    args = cli.parse_args()
    original = args.schema.read_text(encoding='utf-8')
    start = original.index(BEGIN)
    end = original.index(END) + len(END)
    args.schema.write_text(original[:start] + block() + original[end:], encoding='utf-8')
