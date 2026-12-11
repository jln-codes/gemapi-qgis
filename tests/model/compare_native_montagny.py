"""Comparer Montagny 905 à une démonstration distribuée 901 à 904, en lecture seule."""
import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3


PERIMETERS = ('contour_administratif', 'bassin_hydrographique')
LOCATION_DEFAULTS = {'cote_id': 'RefCote:99', 'position_id': 'RefPosition:99'}
# Seules ces anciennes valeurs textuelles figurent dans les démonstrations distribuées.
POSITION = "CASE position WHEN 'Berge' THEN 'RefPosition:11' WHEN 'Crête' THEN 'RefPosition:8' WHEN 'Indéfini' THEN 'RefPosition:99' END"
RIVE = """CASE WHEN cours_eau_id IS NULL THEN 'RefRive:99'
               ELSE CASE rive WHEN 'Gauche' THEN 'RefRive:1' WHEN 'Droite' THEN 'RefRive:2'
               WHEN 'Les deux' THEN 'RefRive:3' WHEN 'Indéfinie' THEN 'RefRive:99' END END"""


def columns(db, schema, table):
    return {r[1]: r for r in db.execute(f'PRAGMA {schema}.table_xinfo("{table}")')}


def projections(db, table, version):
    old = columns(db, 'avant', table)
    new = columns(db, 'apres', table)
    previous = {field: f'"{field}"' for field in old if field in new}
    if 'designation' in new:
        if table == 'systemes':
            previous['designation'] = 'libelle'
        elif table == 'prestations':
            previous['designation'] = 'intitule'
        elif 'nom' in old:
            previous['designation'] = 'nom'
        elif 'designation' not in old:
            assert table in ('ah_sections', 'troncons_virtuels')
            previous['designation'] = 'NULL'
    for field, default in LOCATION_DEFAULTS.items():
        if field in new:
            if field in old:
                previous[field] = f'''COALESCE("{field}", '{default}')'''
            else:
                previous[field] = f"'{default}'"
    if table == 'prestations':
        previous.update(position_id=POSITION, rive_id=RIVE)
    if table == 'observations':
        previous['urgence_id'] = "COALESCE(urgence_id, 'RefUrgence:99')"
    if table == 'ah_stockage' and version < 903:
        previous.pop('surface_ha')
    if table in PERIMETERS:
        assert new['nom'][2:5] == ('TEXT', 0, None)
        assert version != 901 or 'nom' not in old
        previous['nom'] = 'NULL'
    return previous


def compare(reference, target):
    root = Path(__file__).resolve().parents[2]
    tables = re.findall(r"^CREATE TABLE (\w+) ", (root / "model/schema.sql").read_text(), re.M)
    with closing(sqlite3.connect(":memory:", uri=True)) as db:
        db.enable_load_extension(True)
        db.load_extension("mod_spatialite")
        db.enable_load_extension(False)
        for name, path in (("avant", reference), ("apres", target)):
            db.execute(f"ATTACH ? AS {name}", (path.resolve().as_uri() + "?mode=ro",))
        version = db.execute("PRAGMA avant.user_version").fetchone()[0]
        assert version in (901, 902, 903, 904) and db.execute("PRAGMA apres.user_version").fetchone() == (905,)
        assert len(tables) == 47
        assert columns(db, 'avant', 'typologies_troncon') and not columns(db, 'apres', 'typologies_troncon')
        for table in tables:
            if table in ('cotes', 'positions'):
                continue  # Leur nouveau catalogue est qualifié dans qualifier_modele_905.py.
            fields = projections(db, table, version)
            assert fields, table
            previous = f"SELECT {','.join(fields.values())} FROM avant.{table}"
            current = f"SELECT {','.join(fields)} FROM apres.{table}"
            for a, b in ((previous, current), (current, previous)):
                assert db.execute(f"{a} EXCEPT {b} LIMIT 1").fetchone() is None, table
        if version < 903:
            assert not db.execute("""SELECT ah_id FROM avant.ah_stockage GROUP BY ah_id
                                     HAVING count(DISTINCT categorie)>1""").fetchall()
            assert not db.execute("""SELECT a.id FROM apres.ah a WHERE a.categorie IS NOT
                                     (SELECT max(s.categorie) FROM avant.ah_stockage s WHERE s.ah_id=a.id)""").fetchall()
        assert not db.execute("""SELECT id FROM apres.ah_stockage WHERE surface_m2 IS NOT ST_Area(geom)
                                 OR surface_ha IS NOT ST_Area(geom)/10000.0
                                 OR surface_km2 IS NOT ST_Area(geom)/1000000.0""").fetchall()
        for table in PERIMETERS:
            assert not db.execute(f'SELECT id FROM apres.{table} WHERE surface_km2 IS NOT ST_Area(geom)/1000000.0').fetchall()
    print(f"Montagny {version} → 905 : données de 45 tables comparées, dont désignations, localisations et géométries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    compare(args.reference, args.target)
