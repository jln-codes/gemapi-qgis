"""Parcours en lecture des identités (famille, UUID) et des liens métier."""
from collections import defaultdict
from dataclasses import dataclass
import re


_TECHNICAL_ID = re.compile(
    r" \[[0-9a-f]{8}\]|\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.IGNORECASE)


def libelle_metier(value):
    """Masquer les identifiants techniques dans une désignation présentée."""
    return _TECHNICAL_ID.sub('', str(value) if value is not None else '').strip()


def contexte_designation(db, objet):
    names = []
    for family, uid, _ in reversed(ancetres(db, objet)):
        row = db.execute('SELECT designation FROM v_objets_patrimoine WHERE famille=? AND objet_id=?',
                         (family, uid)).fetchone()
        if row and (name := libelle_metier(row[0])):
            names.append(name)
    return ' › '.join(names)


@dataclass(frozen=True)
class Membre:
    objet: tuple[str, str]
    parent: tuple[str, str]
    profondeur: int
    composante: tuple[str, str]


def _voisins(db, famille, ids, *, ascendant=False):
    source, cible = ('famille,objet_id', 'parent_famille,parent_id') if ascendant else (
        'parent_famille,parent_id', 'famille,objet_id')
    type_source, id_source = source.split(',')
    # Les lots restent compatibles avec la limite historique de paramètres SQLite.
    for debut in range(0, len(ids), 500):
        lot = ids[debut:debut + 500]
        parametres = ','.join('?' for _ in lot)
        yield from db.execute(
            f'SELECT {id_source},{cible} FROM v_liens_patrimoine '
            f'WHERE {type_source}=? AND {id_source} IN ({parametres})', (famille, *lot))


def enfants(db, objet):
    return [(famille, uid) for _, famille, uid in _voisins(db, objet[0], [objet[1]])]


def parent(db, objet):
    lien = next(_voisins(db, objet[0], [objet[1]], ascendant=True), None)
    return lien[1:] if lien else None


def ancetres(db, objet):
    """Renvoyer (famille, UUID, profondeur) du parent vers la racine."""
    resultat = []
    vus = {objet}
    courant = parent(db, objet)
    while courant:
        if courant in vus:
            raise ValueError(f'Cycle patrimonial vers {courant}')
        vus.add(courant)
        resultat.append((*courant, len(resultat) + 1))
        courant = parent(db, courant)
    return resultat


def racine(db, objet):
    if db.execute('SELECT 1 FROM v_objets_patrimoine WHERE famille=? AND objet_id=?', objet).fetchone() is None:
        return None
    ascendants = ancetres(db, objet)
    return ascendants[-1][:2] if ascendants else objet


def descendants(db, objet, *, inclure_photos=True):
    """Parcourir par profondeur, à partir des index de FK de chaque famille."""
    niveau = {objet: None}
    visites = {objet}
    profondeur = 1
    while niveau:
        par_famille = defaultdict(list)
        for famille, uid in niveau:
            if inclure_photos or famille not in ('observations', 'prestations'):
                par_famille[famille].append(uid)
        suivants = {}
        for famille, ids in par_famille.items():
            for uid, famille_enfant, id_enfant in _voisins(db, famille, ids):
                enfant = (famille_enfant, id_enfant)
                if enfant in visites:
                    raise ValueError(f'Filiation répétée ou cyclique vers {enfant}')
                visites.add(enfant)
                support = (famille, uid)
                composante = niveau[support] or enfant
                suivants[enfant] = composante
                yield Membre(enfant, support, profondeur, composante)
        niveau = suivants
        profondeur += 1
