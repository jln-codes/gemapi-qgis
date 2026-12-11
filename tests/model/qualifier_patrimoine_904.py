"""Reconstituer la forêt depuis les clés étrangères et mesurer les parcours."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from qualifier_administratif_903 import COUNTS, storage_crs
from plugin.gemapi_qgis.patrimoine import ancetres, descendants, enfants, parent, racine
from plugin.gemapi_qgis.spatialite import connect, transaction, utc_now

FAMILLES = set("""
    systemes ah sites_terrestres cours_eau digues troncons_virtuels ah_sections ah_ouvrage
    ah_stockage parties_physiques structures_constitutives ouvrages_hydrauliques
    ouvrages_particuliers equipements_mesure cheminements vegetation prestations
    desordres observations photos
""".split())
HORS_FILIATION = {('ah', 'cours_eau_id'), ('digues', 'cours_eau_id'),
                  ('prestations', 'controle_rattachement')}
LIENS = 'SELECT parent_famille,parent_id,famille,objet_id FROM v_liens_patrimoine'
ENFANTS = LIENS + ' WHERE parent_famille=? AND parent_id=?'
PARCOURS_SQL = """
WITH RECURSIVE arbre(famille,objet_id,profondeur) AS (
    VALUES(?,?,0)
    UNION ALL
    SELECT l.famille,l.objet_id,a.profondeur+1
    FROM arbre a JOIN v_liens_patrimoine l
      ON (l.parent_famille,l.parent_id)=(a.famille,a.objet_id)
)
SELECT * FROM arbre WHERE profondeur>0
"""


def oracle(db):
    objets, parents = set(), {}
    for table in sorted(FAMILLES):
        refs = [(r[2], r[3]) for r in db.execute(f'PRAGMA foreign_key_list({table})')
                if r[2] in FAMILLES and (table, r[3]) not in HORS_FILIATION]
        champs = ','.join(['id', *(champ for _, champ in refs)])
        for uid, *cles in db.execute(f'SELECT {champs} FROM {table}'):
            enfant = (table, uid)
            objets.add(enfant)
            liens = [(cible, cle) for (cible, _), cle in zip(refs, cles) if cle is not None]
            assert len(liens) <= 1, (enfant, liens)
            if liens:
                parents[enfant] = liens[0]
    return objets, parents


def reconcile(db, *, exhaustive):
    objets, parents = oracle(db)
    inventaire = db.execute('SELECT * FROM v_objets_patrimoine').fetchall()
    assert all(designation.strip() for _, _, designation in inventaire)
    assert len(inventaire) == len(objets)
    assert {(f, u) for f, u, _ in inventaire} == objets
    liens = db.execute(LIENS).fetchall()
    assert len(liens) == len(parents)
    assert set(liens) == {(*p, *c) for c, p in parents.items()}
    assert set(parents.values()) <= objets
    index = defaultdict(set)
    for enfant, ancetre in parents.items():
        index[ancetre].add(enfant)
    membres = set()
    for objet in objets:
        ascendants = [objet]
        while ascendants[-1] in parents:
            suivant = parents[ascendants[-1]]
            assert suivant not in ascendants, ascendants
            ascendants.append(suivant)
        if exhaustive:
            assert parent(db, objet) == parents.get(objet)
            assert set(enfants(db, objet)) == index[objet]
            assert ancetres(db, objet) == [(*p, i) for i, p in enumerate(ascendants[1:], 1)]
            assert racine(db, objet) == ascendants[-1]
        if len(ascendants) > 1 and ascendants[-1][0] in ('ah', 'systemes') and objet[0] != 'photos':
            membres.add((*ascendants[-1], *ascendants[-2], *objet))
    for objet in objets if exhaustive else objets - parents.keys():
        attendus = set()
        etape = {(suivant, objet, 1, suivant) for suivant in index[objet]}
        while etape:
            attendus.update(etape)
            etape = {(enfant, suivant, profondeur + 1, composante)
                     for suivant, _, profondeur, composante in etape for enfant in index[suivant]}
        assert attendus == {(m.objet, m.parent, m.profondeur, m.composante) for m in descendants(db, objet)}
        if exhaustive:
            assert {(*p, d) for p, _, d, _ in attendus} == set(db.execute(PARCOURS_SQL, objet))
    assert set(db.execute('SELECT * FROM v_patrimoine_administratif')) == membres
    assert set(db.execute('SELECT ah_id,prestation_id FROM prestations__ah')) == {
        (uid, pid) for table, uid, _, _, famille, pid in membres if table == 'ah' and famille == 'prestations'}
    return dict(objets=len(objets), liens=len(liens), racines=len(objets - parents.keys()),
                feuilles=len(objets - set(parents.values())), membres_administratifs=len(membres))


def changements(path):
    with closing(connect(path, 'Recette')) as writer, closing(connect(path, 'Lecture', readonly=True)) as reader:
        select = lambda sql: writer.execute(sql).fetchone()[0]
        ouvrage = ('ouvrages_particuliers', select("SELECT id FROM ouvrages_particuliers WHERE digue_id IS NOT NULL LIMIT 1"))
        site = ('sites_terrestres', select('SELECT id FROM sites_terrestres ORDER BY id LIMIT 1'))
        ancien = parent(reader, ouvrage)
        prestation = select("SELECT id FROM prestations WHERE cours_eau_id IS NOT NULL AND "
                           "coalesce(photo_1,'') NOT LIKE 'photos/absente-test-pdf-%' ORDER BY id LIMIT 1")
        refs = 'SELECT emplacement,chemin FROM v_references_photographiques WHERE famille=? AND objet_id=?'
        refs_avant = reader.execute(refs, ('prestations', prestation)).fetchall()
        with transaction(writer):
            writer.execute('UPDATE ouvrages_particuliers SET digue_id=NULL WHERE id=?', ouvrage[1:])
            assert racine(writer, ouvrage) == ouvrage and racine(reader, ouvrage) != ouvrage
        assert racine(reader, ouvrage) == ouvrage and ouvrage not in enfants(reader, ancien)
        with transaction(writer):
            writer.execute('UPDATE ouvrages_particuliers SET site_terrestre_id=? WHERE id=?', (site[1], ouvrage[1]))
            observation = writer.execute("""INSERT INTO observations(ouvrage_particulier_id,date_observation)
                VALUES(?,'2026-01-01') RETURNING id""", ouvrage[1:]).fetchone()[0]
            photo = writer.execute("""INSERT INTO photos(observation_id,storage_key)
                VALUES(?,'photos/recette-904.jpg') RETURNING id""", (observation,)).fetchone()[0]
            writer.execute("UPDATE prestations SET photo_1='photos/recette-904.jpg' WHERE id=?", (prestation,))
            assert racine(reader, ('photos', photo)) is None
            assert reader.execute(refs, ('prestations', prestation)).fetchall() == refs_avant
        assert ancetres(reader, ('photos', photo)) == [
            ('observations', observation, 1), (*ouvrage, 2), (*site, 3)]
        assert (1, 'photos/recette-904.jpg') in reader.execute(refs, ('prestations', prestation)).fetchall()
        try:
            with transaction(writer):
                writer.execute('DELETE FROM photos WHERE id=?', (photo,))
                writer.execute('UPDATE ouvrages_particuliers SET site_terrestre_id=NULL WHERE id=?', ouvrage[1:])
                assert racine(writer, ('photos', photo)) is None
                assert racine(writer, ouvrage) == ouvrage
                raise InterruptedError
        except InterruptedError:
            pass
        assert racine(reader, ('photos', photo)) == site
        with transaction(writer):
            writer.execute('DELETE FROM photos WHERE id=?', (photo,))
            writer.execute('DELETE FROM observations WHERE id=?', (observation,))
        assert racine(reader, ('photos', photo)) is None
        assert parent(reader, ouvrage) == site
        with transaction(writer):
            writer.execute('UPDATE ouvrages_particuliers SET site_terrestre_id=NULL,digue_id=? WHERE id=?',
                           (ancien[1], ouvrage[1]))
            assert parent(writer, ouvrage) == ancien and parent(reader, ouvrage) == site
        assert parent(reader, ouvrage) == ancien and ouvrage not in enfants(reader, site)
        assert reader.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not reader.execute('PRAGMA foreign_key_check').fetchall()


def benchmark(effect):
    times = []
    for _ in range(8):
        start = perf_counter()
        result = effect()
        times.append((perf_counter() - start) * 1000)
    return {'ms': round(median(times[1:]), 3), 'lignes': len(result)}


def charge(db):
    # Les mêmes rattachements sont ajoutés au témoin 903 et au 904.
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA recursive_triggers=ON')
    with db:
        db.execute('INSERT INTO _ecriture(id,auteur,instant) VALUES(1,?,?)', ('Recette de charge', utc_now()))
        for table, field in [('digues', 'digue_id'), ('ah_stockage', 'ah_stockage_id'),
                             ('desordres', 'desordre_id'), ('ouvrages_particuliers', 'ouvrage_particulier_id')]:
            ids = [row[0] for row in db.execute(f'SELECT id FROM {table} ORDER BY id LIMIT 4')]
            db.executemany(f"INSERT INTO observations({field},date_observation) VALUES(?,'2026-01-01')",
                           ((ids[i % len(ids)],) for i in range(2500)))
        db.execute('DELETE FROM _ecriture')


def mesures(db, avant):
    digue, unite = db.execute('SELECT id,systeme_endiguement_id FROM digues ORDER BY id LIMIT 1').fetchone()
    ah, = db.execute('SELECT ah_id FROM ah_stockage ORDER BY id LIMIT 1').fetchone()
    photo, = db.execute('SELECT id FROM photos ORDER BY id LIMIT 1').fetchone()
    mesure = {}
    for racine_admin in [('systemes', unite), ('ah', ah)]:
        famille = racine_admin[0]
        mesure[f'{famille}_vue_903'] = benchmark(lambda: avant.execute(COUNTS, racine_admin).fetchall())
        mesure[f'{famille}_vue_904'] = benchmark(lambda: db.execute(COUNTS, racine_admin).fetchall())
        def indicateurs():
            return Counter((m.composante, m.objet[0]) for m in descendants(db, racine_admin, inclure_photos=False))
        assert indicateurs() == {((f, u), type_): n for f, u, type_, n in avant.execute(COUNTS, racine_admin)}
        mesure[f'{famille}_agregation_904'] = benchmark(indicateurs)
    mesure['inventaire'] = benchmark(lambda: db.execute('SELECT * FROM v_objets_patrimoine').fetchall())
    mesure['enfants_digue'] = benchmark(lambda: enfants(db, ('digues', digue)))
    mesure['ancetres_photo'] = benchmark(lambda: ancetres(db, ('photos', photo)))
    mesure['descendants_digue'] = benchmark(lambda: list(descendants(db, ('digues', digue))))
    mesure['descendants_digue_cte'] = benchmark(lambda: db.execute(PARCOURS_SQL, ('digues', digue)).fetchall())
    mesure['photos_se'] = benchmark(lambda: [m for m in descendants(db, ('systemes', unite)) if m.objet[0]=='photos'])
    return mesure


def qualify(base, reference, sortie, surfaces):
    with TemporaryDirectory(dir=sortie.parent) as tmp:
        neuf, ancien = (Path(tmp) / nom for nom in ('neuf.sqlite', 'ancien.sqlite'))
        shutil.copyfile(base, neuf)
        shutil.copyfile(reference, ancien)
        with closing(sqlite3.connect(ancien)) as avant, closing(sqlite3.connect(neuf)) as db:
            for connection in (avant, db):
                connection.enable_load_extension(True)
                connection.load_extension('mod_spatialite')
                connection.enable_load_extension(False)
            report = dict(zip(('sqlite','spatialite'), db.execute('SELECT sqlite_version(),spatialite_version()').fetchone()))
            report['montagny'] = reconcile(db, exhaustive=True)
            patrimoine_903 = list(avant.execute('SELECT * FROM v_patrimoine_administratif'))
            assert set(patrimoine_903) == set(db.execute('SELECT * FROM v_patrimoine_administratif'))
            assert set(avant.execute('SELECT * FROM prestations__ah')) == set(db.execute('SELECT * FROM prestations__ah'))
            assert racine(db, ('digues','inconnu')) is None
            assert db.execute("""SELECT famille,count(*),count(DISTINCT chemin) FROM v_references_photographiques
                                 GROUP BY famille ORDER BY famille""").fetchall() == [('photos', 5, 5), ('prestations', 105, 25)]
            assert db.execute("SELECT count(DISTINCT chemin) FROM v_references_photographiques WHERE chemin LIKE 'photos/absente-test-pdf-%'").fetchone() == (20,)
            report['mesures_montagny'] = mesures(db, avant)
            for connection in (avant, db):
                charge(connection)
            report['charge'] = reconcile(db, exhaustive=False)
            report['mesures_charge'] = mesures(db, avant)
            exemple = ('digues', db.execute('SELECT id FROM digues ORDER BY id LIMIT 1').fetchone()[0])
            report['plan_enfants'] = [r[3] for r in db.execute('EXPLAIN QUERY PLAN ' + ENFANTS, exemple)
                                      if 'SEARCH' in r[3] or 'SCAN ' in r[3]]
        shutil.copyfile(base, neuf)
        changements(neuf)
        if surfaces:
            for srid in (2154, *range(3942, 3951)):
                storage_crs(Path(tmp) / f'{srid}.sqlite', srid, modele=904)
            report['scr_surfaces'] = [2154, *range(3942, 3951)]
    sortie.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('base', type=Path)
    cli.add_argument('reference_903', type=Path)
    cli.add_argument('resultats', type=Path)
    cli.add_argument('--surfaces', action='store_true')
    args = cli.parse_args()
    qualify(args.base, args.reference_903, args.resultats, args.surfaces)
