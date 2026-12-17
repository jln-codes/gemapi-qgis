"""Associations des prestations aux composants directs et aux désordres."""
import json
from uuid import UUID

from . import patrimoine
from .spatialite_operations import Conflit


class ConflitAssociations(Conflit):
    """La collection a changé depuis l’ouverture de la fiche."""


def snapshot(db, prestation_id):
    return dict(db.execute(
        'SELECT desordre_id, id FROM desordres_prestations WHERE prestation_id=?',
        (prestation_id,)))


def save_associations(db, prestation_id, initial, chosen):
    """Appliquer le delta dans la transaction métier déjà ouverte."""
    chosen = [str(UUID(str(uid))) for uid in chosen]
    desired = set(chosen)
    if len(desired) != len(chosen):
        raise ValueError('Un même désordre ne peut être associé qu’une fois.')
    if snapshot(db, prestation_id) != initial:
        raise ConflitAssociations('Les désordres associés ont changé. Rechargez la prestation.')
    added = sorted(desired - initial.keys())
    if added:
        existing = {uid for uid, in db.execute(
            'SELECT id FROM desordres WHERE id IN (SELECT value FROM json_each(?))',
            (json.dumps(added),))}
        if existing != set(added):
            raise ValueError('Un désordre sélectionné n’existe plus.')
    if any(family == 'desordres' and uid not in desired
           for family, uid in linked_contributors(db, prestation_id)):
        raise ValueError("Le retrait d’une source nécessite le formulaire complet.")
    db.executemany('DELETE FROM desordres_prestations WHERE id=?',
                   ((initial[uid],) for uid in sorted(initial.keys() - desired)))
    db.executemany(
        'INSERT INTO desordres_prestations (desordre_id,prestation_id,cree_par,cree_le,contribue_emprise) '
        'SELECT ?,?,auteur,instant,0 FROM _ecriture WHERE id=1',
        ((uid, prestation_id) for uid in added))


def rows_by_owner(db, family, owners):
    """Lire les liens en lot en conservant une entrée par objet, pour fiches et rapports."""
    if family == 'prestations':
        sql = """SELECT a.prestation_id,d.id,v.designation,d.date_debut,
                        CASE WHEN d.date_fin IS NULL THEN 'Actif' ELSE 'Archivé' END,a.contribue_emprise
                 FROM desordres_prestations a JOIN desordres d ON d.id=a.desordre_id
                 JOIN v_objets_patrimoine v ON v.famille='desordres' AND v.objet_id=d.id
                 WHERE a.prestation_id"""
        default_name = 'Désordre'
    elif family == 'desordres':
        sql = """SELECT a.desordre_id,p.id,v.designation,p.date_debut,s.libelle,a.contribue_emprise
                 FROM desordres_prestations a JOIN prestations p ON p.id=a.prestation_id
                 JOIN v_objets_patrimoine v ON v.famille='prestations' AND v.objet_id=p.id
                 LEFT JOIN statuts_prestations s ON s.id=p.statut_id
                 WHERE a.desordre_id"""
        default_name = 'Prestation'
    else:
        raise ValueError(f'Famille sans association : {family}')
    result = {}
    owners = tuple(owners)
    if owners:
        for owner, uid, name, when, status, contributes in db.execute(
                sql + ' IN (SELECT value FROM json_each(?)) ORDER BY 1,4 DESC,2',
                (json.dumps(list(owners)),)):
            result.setdefault(owner, []).append({
                'id': uid, 'designation': name or default_name,
                'date': when, 'statut': status, 'contribue_emprise': contributes})
    return result


def candidates(db, parent=None, *, include_archived=False, ids=None):
    if parent is not None:
        ids = [row.objet[1] for row in patrimoine.descendants(db, parent, inclure_photos=False)
               if row.objet[0] == 'desordres']
    conditions, params = [], []
    if not include_archived:
        conditions.append('d.date_fin IS NULL')
    if ids is not None:
        conditions.append('d.id IN (SELECT value FROM json_each(?))')
        params.append(json.dumps(list(ids)))
    where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
    return [(uid, f'{name}' + (f' — {context}' if context else '')
                  + (' — Archivé' if end else ''))
            for uid, name, end, context in db.execute(f"""
        SELECT d.id,v.designation,d.date_fin,obj.designation
        FROM desordres d JOIN v_objets_patrimoine v ON v.famille='desordres' AND v.objet_id=d.id
        LEFT JOIN v_liens_patrimoine l ON l.famille='desordres' AND l.objet_id=d.id
        LEFT JOIN v_objets_patrimoine obj ON obj.famille=l.parent_famille AND obj.objet_id=l.parent_id
        {where}
        ORDER BY d.date_fin IS NOT NULL,v.designation COLLATE NOCASE,d.id
        """, params)]


def linked_sources(db, prestation_id):
    """Clés typées des deux pivots et UUID des liens, y compris après transfert."""
    return {(family, key): link for family, key, link in db.executeSql("""
        SELECT famille,objet_id,association_id FROM v_prestations_objets WHERE prestation_id=?
        UNION ALL
        SELECT 'desordres',desordre_id,id FROM desordres_prestations WHERE prestation_id=?
        """, (prestation_id, prestation_id))}


def linked_contributors(db, prestation_id):
    return {tuple(key) for key in db.executeSql("""
        SELECT famille,objet_id FROM v_prestations_objets WHERE prestation_id=? AND contribue_emprise=1
        UNION ALL
        SELECT 'desordres',desordre_id FROM desordres_prestations WHERE prestation_id=? AND contribue_emprise=1
        """, (prestation_id, prestation_id))}


def component_choices(db, parent, existing=()):
    """Garder les liens historiques visibles en dehors du périmètre des ajouts."""
    from .record import LINKED_OBJECTS
    direct = set(patrimoine.enfants(db, parent)) if parent else set()
    keys = [key for key in direct.union(existing) if key[0] in LINKED_OBJECTS]
    names = {(family, uid): name for family, uid, name in db.execute("""
        SELECT o.famille,o.objet_id,o.designation FROM v_objets_patrimoine o
        JOIN json_each(?) j ON o.famille=json_extract(j.value,'$[0]')
                            AND o.objet_id=json_extract(j.value,'$[1]')""", (json.dumps(keys),))}
    return {key: (names.get(key) or 'Sans désignation') +
            (" · historique hors parent" if key not in direct else
             " · déjà associé" if key in existing else "") for key in sorted(keys)}


class LinkDraft:
    """Instantané d'ouverture. Le delta et les révisions sont contrôlés sous BEGIN IMMEDIATE."""

    def __init__(self, db, prestation_id=None):
        from .record import TARGETS
        self.prestation_id = prestation_id
        self.initial = linked_sources(db, prestation_id) if prestation_id else {}
        self.initial_contributors = linked_contributors(db, prestation_id) if prestation_id else set()
        self.contributors = self.initial_contributors.copy()
        self.ids = self.initial.copy()
        # Les déclencheurs incrémentent la révision aussi pour géométrie et filiation.
        # Ne charger aucun BLOB lors de l'inventaire des sources possibles.
        sql = " UNION ALL ".join(f"SELECT '{table}',id,date_modification FROM {table}"
                                 for table in (*TARGETS, 'desordres'))
        self.versions = {(family, uid): rev for family, uid, rev in db.executeSql(sql)}
        self.selected = set(self.initial)
        self.replacement = None

    @property
    def changed(self):
        return self.selected != self.initial.keys() or self.sources_changed

    @property
    def sources_changed(self):
        return self.contributors != self.initial_contributors

    def check(self, db, prestation_id, parent, previous_parent=None):
        from .record import LINKED_OBJECTS, TARGETS
        if (self.prestation_id != prestation_id or
                (prestation_id and (linked_sources(db, prestation_id) != self.initial or
                                    linked_contributors(db, prestation_id) != self.initial_contributors))):
            raise ConflitAssociations("Les associations ont changé. Rechargez la prestation.")
        components = {key for key in self.selected if key[0] in LINKED_OBJECTS}
        if any(family not in (*LINKED_OBJECTS, 'desordres') for family, _ in self.selected):
            raise ValueError("Source d’association inconnue.")
        if not self.contributors <= self.selected:
            raise ValueError("Chaque source d’emprise doit être associée à la prestation.")
        if self.contributors & components and self.contributors - components:
            raise ValueError("Pour l’emprise, choisissez des composants ou des désordres, jamais les deux.")
        if previous_parent and previous_parent != parent and components.intersection(self.initial):
            raise ValueError("Retirez les composants associés avant de changer de patrimoine principal.")
        sources = self.selected.union(self.initial, [parent])
        if previous_parent:
            sources.add(previous_parent)
        for family, uid in sources:
            if family not in TARGETS and family != 'desordres':
                raise ValueError("Source d’association inconnue.")
            row = db.execute(f"SELECT date_modification FROM {family} WHERE id=?", (uid,)).fetchone()
            if row is None or self.versions.get((family, uid), object()) != row[0]:
                raise ConflitAssociations("Une source ou sa filiation a changé. Rouvrez la fiche.")
        for key in components.difference(self.initial):
            if patrimoine.parent(db, key) != parent:
                raise ValueError("Chaque nouveau composant doit dépendre directement du patrimoine principal.")

    def remove_links(self, db):
        for key in self.initial.keys() - self.selected:
            table = 'desordres_prestations' if key[0] == 'desordres' else 'prestations_objets'
            db.execute(f"DELETE FROM {table} WHERE id=?", (self.initial[key],))

    def capture(self, db, prestation_id):
        from uuid import uuid4
        from .record import TARGETS
        # Une bascule de contribution conserve l’identité et les métadonnées du lien.
        for key in (self.contributors ^ self.initial_contributors) & self.selected & self.initial.keys():
            table = 'desordres_prestations' if key[0] == 'desordres' else 'prestations_objets'
            db.execute(f"UPDATE {table} SET contribue_emprise=? WHERE id=?",
                       (int(key in self.contributors), self.initial[key]))
        for key in sorted(self.selected - self.initial.keys()):
            family, uid = key
            table, field = (('desordres_prestations', 'desordre_id') if family == 'desordres'
                            else ('prestations_objets', TARGETS[family].fk))
            # Conserver le même ordre de calcul entre aperçu et enregistrement.
            link = self.ids.setdefault(key, str(uuid4()))
            db.execute(f"""INSERT INTO {table}(id,prestation_id,{field},cree_par,cree_le,contribue_emprise)
                        SELECT ?,?,?,auteur,instant,? FROM _ecriture WHERE id=1""",
                       (link, prestation_id, uid, int(key in self.contributors)))
        if not self.sources_changed or not self.contributors:
            return
        db.execute("""UPDATE prestations SET (geom,origine_mesures)=(
                      SELECT geom,origine_mesures FROM v_emprises_associations WHERE prestation_id=?),
                      capture_le=(SELECT instant FROM _ecriture WHERE id=1) WHERE id=?""",
                   (prestation_id, prestation_id))
