"""Maquette 03B1 du delta d'une prestation, isolée du lecteur d'échange."""
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from plugin.gemapi_qgis.associations import LinkDraft, linked_sources
from plugin.gemapi_qgis.spatialite import connect, transaction
from tests.model.test_prestations_objets_912 import Fixture, POLYGON, uid


@dataclass
class Depart:
    initial: LinkDraft
    revision: str
    visibles: dict


def depart(db, key, hors_mission=()):
    liens = LinkDraft(db, key)
    revision, = db.execute('SELECT date_modification FROM prestations WHERE id=?', (key,)).fetchone()
    return Depart(liens, revision, {k: v for k, v in liens.initial.items() if k not in hors_mission})


def appliquer(db, reference, recus, retraits, description=None, omettre_capture=False):
    """Sous transaction, pour une fiche existante et des sources connues au départ."""
    draft = reference.initial
    key = draft.prestation_id
    initial = reference.visibles
    if set(initial.values()) - set(recus.values()) != retraits:
        raise ValueError('Retrait absent ou injustifié')
    if len(set(recus.values())) != len(recus) or any(
            lien in draft.initial.values() and draft.initial.get(cible) != lien
            for cible, lien in recus.items()):
        raise ValueError('Identité de lien réutilisée')
    delta = initial != recus
    if delta and len(initial) != len(draft.initial):
        raise ValueError('Sources partielles, préparer une mission complète')
    if not delta and description is None:
        return
    revision, parent = db.execute('SELECT date_modification,digue_id FROM prestations WHERE id=?',
                                  (key,)).fetchone()
    if revision != reference.revision or linked_sources(db, key) != draft.initial:
        raise ValueError('Conflit bureau')
    if delta:
        if not recus or any(recus[k] != initial[k] for k in initial.keys() & recus.keys()):
            raise ValueError('Remplacement explicite nécessaire')
        draft.selected = set(recus)
        draft.contributors = draft.selected.copy()
        draft.ids = dict(recus)
        draft.check(db, key, ('digues', parent))
        draft.remove_links(db)
        if not omettre_capture:
            draft.apply_links(db, key)
            db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(key,))
    if description is not None:
        db.execute('UPDATE prestations SET description=? WHERE id=?', (description, key))


class Retour(unittest.TestCase):
    def test_selectif_et_changement_de_mode(self):
        path = Path(self.enterContext(TemporaryDirectory())) / 'essai.sqlite'
        f = Fixture(path)
        db = self.enterContext(closing(f.db))
        lecteur = self.enterContext(closing(connect(path, readonly=True)))
        with transaction(db):
            key = f.prestation()
            a = ('equipements_mesure', f.objet('equipements_mesure', 'POINT(1 1)'))
            b = ('cheminements', f.objet('cheminements', 'LINESTRING(0 0,10 0)'))
            c = ('ouvrages_particuliers', f.objet('ouvrages_particuliers', POLYGON))
            d = ('desordres', f.objet('desordres', 'POINT(1 1)'))
            e = ('desordres', f.objet('desordres', POLYGON))
            draft = LinkDraft(db, key)
            draft.selected = {a, b, c}
            draft.contributors = draft.selected.copy()
            draft.check(db, key, ('digues', f.digue))
            draft.apply_links(db, key)
            db.execute("UPDATE prestations SET mode='ASSOCIATIONS',geom=NULL,origine_mesures=NULL,capture_le=NULL WHERE id=?",(key,))
        historique = f.row(key)
        self.assertEqual(historique[2:6], (1, 10, 100, '1.25'))
        partiel = depart(lecteur, key, [b])
        with transaction(db):
            db.execute("UPDATE cheminements SET geom_lignes=GeomFromText('MULTILINESTRING((1 1,3 3))',2154) WHERE id=?",
                       (b[1],))
        with self.assertRaisesRegex(ValueError, 'Retrait'), transaction(db):
            appliquer(db, partiel, {a: partiel.visibles[a]}, set())
        with self.assertRaisesRegex(ValueError, 'partielles'), transaction(db):
            appliquer(db, partiel, {a: partiel.visibles[a]}, {partiel.visibles[c]})
        with transaction(db):
            appliquer(db, partiel, partiel.visibles, set(), 'Correction')
        self.assertEqual(f.row(key)[3], 2**0.5*2)
        self.assertEqual(linked_sources(lecteur, key), partiel.initial.initial)
        mission = depart(lecteur, key)
        choix = {d: uid(), e: uid()}
        retraits = set(mission.visibles.values())
        with self.assertRaises(sqlite3.IntegrityError), transaction(db):
            appliquer(db, mission, choix, retraits, omettre_capture=True)
        self.assertEqual(f.row(key)[3], 2**0.5*2)
        self.assertEqual(linked_sources(lecteur, key), mission.visibles)
        with transaction(db):
            appliquer(db, mission, choix, retraits)
            self.assertEqual(linked_sources(lecteur, key), mission.visibles)
        self.assertEqual(f.row(key)[2:7], (1, None, 100, '1.25', 'Objets associés'))
        self.assertEqual(linked_sources(lecteur, key), choix)
        with self.assertRaisesRegex(ValueError, 'Conflit'), transaction(db):
            appliquer(db, mission, {d: uid()}, retraits)
        self.assertFalse(lecteur.execute('SELECT * FROM _ecriture').fetchall())
        self.assertFalse(lecteur.execute('PRAGMA foreign_key_check').fetchall())
