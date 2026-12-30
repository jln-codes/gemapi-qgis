"""Périmètre canonique d'un départ sélectif, sans écriture sur la base de travail."""
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import date
from math import isfinite

from ..cartography import ROOT_EXTENTS
from ..patrimoine import libelle_metier
from ..record import TARGETS
from . import association_store
from .heritage import HERITAGE, id_filter

OPERATIONS = ('prestations', 'desordres', 'observations', 'photos')
PATRIMONY = (*HERITAGE, 'systemes', 'troncons_virtuels', 'cours_eau')
SELECTABLE = ('systemes', 'digues', 'ah', 'ah_ouvrage', 'ah_stockage', 'ah_sections',
              'milieux_naturels', 'cours_eau')
SHAPES = {**{family: target.geometry for family, target in TARGETS.items()},
          'troncons_virtuels': 'geom', 'communes': 'geom'}
CONTEXT = (*ROOT_EXTENTS, 'cours_eau', 'troncons_virtuels', 'communes',
           'contour_administratif', 'bassin_hydrographique')
CONTEXT_FIELDS = ('id', 'source', 'nom', 'designation', 'commentaire', 'categorie',
                  'date_debut', 'date_fin', 'debut_m', 'fin_m', 'type_ecoulement', 'insee')
TRONCONS = 'qgis_troncons_virtuels_carte'


def river_objects(db):
    """Les références hydrographiques sont des liens de sélection, sans filiation."""
    links = defaultdict(set)
    for family in ('ah', 'digues'):
        for river, uid in db.execute(f'SELECT cours_eau_id,id FROM {family} WHERE cours_eau_id IS NOT NULL'):
            links[river].add((family, uid))
    for river, family, uid in db.execute(
            "SELECT parent_id,famille,objet_id FROM v_liens_patrimoine WHERE parent_famille='cours_eau'"):
        links[river].add((family, uid))
    return links


def selectable_objects(db):
    # La présence au catalogue dépend d’une filiation métier, pas d’une
    # référence hydrographique ni d’un besoin technique de la mission.
    rivers = {uid for uid, in db.execute(
        "SELECT DISTINCT parent_id FROM v_liens_patrimoine WHERE parent_famille='cours_eau'")}
    for family, uid, name in db.execute(
            'SELECT famille,objet_id,designation FROM v_objets_patrimoine ORDER BY famille,designation,objet_id'):
        if family in SELECTABLE and (family != 'cours_eau' or uid in rivers):
            yield (family, uid), libelle_metier(name)


@dataclass(frozen=True)
class Selection:
    objects: tuple = ()
    communes: tuple = ()
    extent: tuple | None = None  # xmin, ymin, xmax, ymax dans le SCR de stockage
    descendants: bool = True
    prestations: bool = True
    desordres: bool = True
    observations: bool = True
    since: str | None = None
    photos: str = 'first'


@dataclass
class Scope:
    ids: dict
    selected: set
    descendants: set
    added: set
    excluded: dict
    blocked: set
    extent: tuple | None
    available: dict
    file_sizes: dict
    physical_files: int
    retained: dict
    missing: int
    without_reference: int
    retained_associations: set

    def summary(self):
        return '\n'.join((
            f'Patrimoine sélectionné · {len(self.selected)}',
            f'Descendants patrimoniaux inclus · {len(self.descendants)}',
            f'Objets ajoutés pour les filiations ou références · {len(self.added)}',
            f"Prestations · {len(self.ids['prestations'])}",
            f"Désordres · {len(self.ids['desordres'])}",
            f"Associations embarquées · {len(self.ids[association_store.FAMILY])}",
            f"Prestations à emprise verrouillée · {sum(f == 'prestations' for f, _ in self.retained_associations)}",
            f"Observations · {len(self.ids['observations'])}",
            f"Fiches photographiques · {len(self.ids['photos'])}",
            f'Références avec fichier sélectionné · {len(self.available)}',
            f'Fichiers sources physiques distincts · {self.physical_files}',
            f'Fichiers à transférer · {len(self.available)} ({sum(self.file_sizes.values()) / 1048576:.1f} Mio)',
            f'Fichiers disponibles conservés au bureau · {len(self.retained)}',
            f'Fichiers réellement indisponibles · {self.missing}',
            f'Fiches photo sans référence de fichier · {self.without_reference}'))

    def receipt(self):
        return {
            'exclus': {family: sorted(ids) for family, ids in self.excluded.items() if ids},
            'fichiers_retenus': self.retained,
            'liens_retenus': sorted(key for family, key in self.retained_associations if family == 'prestations'),
            'selection': sorted(self.selected),
            'dependances': sorted(self.added),
        }


def walk(start, links):
    seen = set(start)
    pending = deque(start)
    while pending:
        for key in links.get(pending.popleft(), ()):
            if key not in seen:
                seen.add(key)
                pending.append(key)
    return seen


def spatial_rows(db, family, region):
    if family in ('desordres','observations','prestations'):
        from ..patrimony_spatial import effective_candidates
        return effective_candidates(db, family, region)
    if family == 'troncons_virtuels':
        return {uid for uid, in db.execute(
            f'SELECT id FROM {TRONCONS} WHERE MbrIntersects(geom,?)=1 AND ST_Intersects(geom,?)=1',
            (region, region))}
    geometries = db.execute('SELECT f_geometry_column,spatial_index_enabled '
                            'FROM geometry_columns WHERE f_table_name=?', (family,)).fetchall()
    result = set()
    for column, indexed in geometries:
        if indexed == 1:
            clause = 'rowid IN (SELECT rowid FROM SpatialIndex WHERE f_table_name=? AND f_geometry_column=? AND search_frame=?)'
            args = (family, column, region)
        else:
            clause, args = f'MbrIntersects({column},?)=1', (region,)
        result.update(uid for uid, in db.execute(
            f'SELECT id FROM {family} WHERE {clause} AND ST_Intersects({column},?)=1', (*args, region)))
    return result


def region_for(db, selection, srid):
    if selection.extent is not None:
        x1, y1, x2, y2 = selection.extent
        if not all(map(isfinite, selection.extent)) or x1 >= x2 or y1 >= y2:
            raise ValueError('Emprise cartographique invalide.')
        return db.execute('SELECT BuildMbr(?,?,?,?,?)', (*selection.extent, srid)).fetchone()[0]
    if selection.communes:
        clause, args = id_filter(selection.communes)
        if db.execute('SELECT count(*) FROM communes WHERE ' + clause, args).fetchone()[0] != len(set(selection.communes)):
            raise ValueError('Une commune sélectionnée est absente de la base.')
        return db.execute('SELECT ST_Union(geom) FROM communes WHERE ' + clause, args).fetchone()[0]
    return None


def associated_rivers(db, patrimony):
    rivers = set()
    for family in ('ah', 'digues'):
        clause, args = id_filter(uid for table, uid in patrimony if table == family)
        rivers.update(('cours_eau', uid) for uid, in db.execute(
            f'SELECT DISTINCT cours_eau_id FROM {family} WHERE cours_eau_id IS NOT NULL AND {clause}', args))
    return rivers


def photographs(db, root, allowed, mode, resolver):
    clause, args = id_filter(allowed)
    available, sizes, retained = {}, {}, {}
    seen = set()
    physical = set()
    missing = without_reference = 0
    for uid, prestation, observation, key in db.execute(
            'SELECT id,prestation_id,observation_id,storage_key FROM photos '
            f'WHERE {clause} ORDER BY coalesce(date_photo, '
            '(SELECT date_observation FROM observations WHERE id=photos.observation_id), '
            '(SELECT date_fin FROM prestations WHERE id=photos.prestation_id)) DESC,id', args):
        parent = ('prestations', prestation) if prestation else ('observations', observation)
        if not key or not key.strip():
            without_reference += 1
            continue
        file = resolver(root, key)
        if file is None:
            missing += 1
        elif mode == 'none' or (mode == 'first' and parent in seen):
            retained[uid] = key
        else:
            available[uid] = file
            info = file.stat()
            sizes[uid] = info.st_size
            physical.add((info.st_dev, info.st_ino))
            seen.add(parent)
    return available, sizes, len(physical), retained, missing, without_reference


def calculate(db, root, selection, srid, resolver):
    if selection.photos not in ('none', 'first', 'all'):
        raise ValueError('Choisissez le transfert des photographies.')
    if selection.since and date.fromisoformat(selection.since).isoformat() != selection.since:
        raise ValueError('Date du filtre des historiques invalide.')
    if sum(bool(value) for value in (selection.objects, selection.communes, selection.extent)) != 1:
        raise ValueError('Choisissez des objets, des communes ou une emprise.')
    identities = {(family, uid) for family, uid in db.execute('SELECT famille,objet_id FROM v_objets_patrimoine')}
    selected = set(selection.objects)
    if any(family not in PATRIMONY or (family, uid) not in identities for family, uid in selected):
        raise ValueError('Un objet patrimonial sélectionné est absent de la base.')
    explicit_rivers = {uid for family, uid in selected if family == 'cours_eau'}
    spatial = region_for(db, selection, srid)
    if spatial is not None:
        selected.update((family, uid) for family in SHAPES if family != 'communes'
                        for uid in spatial_rows(db, family, spatial))
    if not selected:
        # Une mission spatiale sur une base vierge peut servir à créer les premières fiches.
        if spatial is None:
            raise ValueError('Sélectionnez au moins un objet patrimonial.')
    up, down, heritage = defaultdict(set), defaultdict(set), defaultdict(set)
    for pf, pid, family, uid in db.execute('SELECT * FROM v_liens_patrimoine'):
        child, parent = (family, uid), (pf, pid)
        up[child].add(parent)
        down[parent].add(child)
        if family in PATRIMONY:
            heritage[parent].add(child)
    targets = walk(selected, heritage) if selection.descendants and selection.objects else set(selected)
    if explicit_rivers:
        links = river_objects(db)
        associated = {key for uid in explicit_rivers for key in links[uid] if key[0] in PATRIMONY}
        targets.update(walk(associated, heritage) if selection.descendants else associated)
    descendants = targets - selected
    operational_roots = {child for parent in targets for child in down[parent] if child[0] in OPERATIONS}
    operations = walk(operational_roots, down)
    if spatial is not None:
        operations.update((family, uid) for family in ('desordres','observations','prestations')
                          for uid in spatial_rows(db, family, spatial))
    selected_ops = {key for key in operations if
                    (key[0] == 'prestations' and selection.prestations)
                    or (key[0] == 'desordres' and selection.desordres)
                    or (key[0] == 'observations' and selection.observations)}
    if selection.since:
        for family, field in (('prestations', 'date_fin'), ('observations', 'date_observation')):
            clause, args = id_filter(uid for table, uid in selected_ops if table == family)
            selected_ops.difference_update((family, uid) for uid, in db.execute(
                f'SELECT id FROM {family} WHERE {clause} AND {field} < ?', (*args, selection.since)))
    exported = walk(targets | selected_ops, up)
    exported |= associated_rivers(db, exported)
    added = exported - targets - selected_ops
    exported.update(child for parent in tuple(exported) if parent[0] in ('prestations', 'observations')
                    for child in down[parent] if child[0] == 'photos')
    blocked = {parent for parent in exported if down[parent] - exported}
    ids = {family: set() for family in (*PATRIMONY, *OPERATIONS, 'communes')}
    for family, uid in exported:
        ids[family].add(uid)
    excluded = defaultdict(set)
    for family, uid in identities - exported:
        excluded[family].add(uid)
    retained_associations = association_store.partition(db, ids, excluded, blocked)
    if selection.communes:
        ids['communes'].update(selection.communes)
    elif spatial is not None:
        ids['communes'] = spatial_rows(db, 'communes', spatial)
    else:
        # Le fond communal couvre les objets visés, hors références hydrographiques ajoutées.
        for family in SHAPES.keys() - {'communes'}:
            clause, args = id_filter((uid for table, uid in targets if table == family), 'o.id')
            table = TRONCONS if family == 'troncons_virtuels' else family
            geom = SHAPES[family]
            ids['communes'].update(uid for uid, in db.execute(
                f'SELECT DISTINCT c.id FROM communes c JOIN {table} o '
                f'ON MbrIntersects(c.geom,o.{geom})=1 AND ST_Intersects(c.geom,o.{geom})=1 '
                f'WHERE {clause}', args))
    extent = (tuple(db.execute('SELECT MbrMinX(?),MbrMinY(?),MbrMaxX(?),MbrMaxY(?)', (spatial,)*4).fetchone())
              if spatial is not None else None)
    return Scope(ids, selected, descendants, added, dict(excluded), blocked, extent,
                 *photographs(db, root, ids['photos'], selection.photos, resolver),
                 retained_associations)
