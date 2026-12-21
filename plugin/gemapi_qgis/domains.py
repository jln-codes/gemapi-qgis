"""Expressions SQL autonomes des domaines métier, également utilisées dans les missions."""

WHITE_SPACE = "char(9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288)"


def civil_date(field):
    return (f"typeof({field})='text' AND length({field})=10 AND instr({field},char(0))=0 "
            f"AND {field}>='0001-01-01' AND date({field},'+0 days') IS {field}")


def photo_reference(field):
    return (f"typeof({field})='text' AND instr({field},char(0))=0 "
            f"AND length(trim({field},{WHITE_SPACE}))>0")


def capture_instant(field):
    # Le calendrier est contrôlé sur la date seule. Le suffixe fixe l'UTC,
    # les heures et les fractions sont vérifiées sans aucune conversion.
    day = f"substr({field},1,10)"
    return (f"typeof({field})='text' AND instr({field},char(0))=0\n"
            f"        AND {civil_date(day)}\n"
            f"        AND substr({field},11,9) GLOB 'T[0-2][0-9]:[0-5][0-9]:[0-5][0-9]'\n"
            f"        AND substr({field},12,2)<='23'\n"
            f"        AND (substr({field},20) IN ('Z','+00:00') OR\n"
            f"             (substr({field},20,1)='.' AND (\n"
            f"                 (substr({field},-1)='Z' AND length({field}) BETWEEN 22 AND 27\n"
            f"                  AND substr({field},21,length({field})-21) NOT GLOB '*[^0-9]*') OR\n"
            f"                 (substr({field},-6)='+00:00' AND length({field}) BETWEEN 27 AND 32\n"
            f"                  AND substr({field},21,length({field})-26) NOT GLOB '*[^0-9]*'))))")
