"""Contrats patrimoniaux lus dans le catalogue GEMAPI installé."""
from dataclasses import dataclass
import json

from osgeo import ogr

from ..record import TARGETS
from ..cartography import ROOT_EXTENTS
from ..spatialite_operations import GEOMETRY_COLUMNS
from ..suivi import TITLES

# Ordre topologique des familles éditées. Les relations admises proviennent des FK.
HERITAGE = ('digues', 'ah', 'milieux_naturels', 'ah_stockage', 'ah_ouvrage', 'ah_sections',
            *(family for family in GEOMETRY_COLUMNS if family not in ('desordres', 'observations')))
FOLLOW_UP = ('desordres', 'observations')
FAMILIES = (*HERITAGE, *FOLLOW_UP)
LABELS = {'ah': 'Aménagements hydrauliques', 'systemes': 'Systèmes d’endiguement',
          **{family: target.label for family, target in TARGETS.items()}, **TITLES}
CATALOG_FAMILIES = {*TARGETS, 'ah', 'desordres'}
TECHNICAL = {'id', 'cree_le', 'cree_par', 'modifie_par', 'date_modification', 'version',
             'multi_explicite', 'valide_par', 'date_validation', 'valid'}
TRACKING = ('instant', 'auteur_id')
PARENT = ('famille', 'parent_id')
# La validation de ces familles a été ajoutée au modèle du bureau en 926.
# La collecte au format 16 ne transporte pas ce nouvel état.
OFFICE_VALIDATION = {
    'digues', 'ah', 'ah_ouvrage', 'ah_stockage',
    # BEGIN GEMAPI
    'milieux_naturels',
    # END GEMAPI
}
# Clé d’interface réservée aux choix facultatifs, jamais à une filiation.
UNSET = '@gemapi:absent'


@dataclass(frozen=True)
class Field:
    name: str
    type: str
    required: bool
    default: str | None
    reference: str | None


@dataclass(frozen=True)
class Contract:
    table: str
    parents: dict
    fields: tuple
    geometry: str | None
    variants: tuple
    valid: bool
    revision: bool

    @property
    def names(self):
        return (*[field.name for field in self.fields],
                *(['valid'] if self.valid else []), *(PARENT if self.parents else ()))

    def layers(self):
        for kind in self.variants or (ogr.wkbNone,):
            yield f'p_{self.table}_{kind}', kind


def contracts(db, *, surveillance=False, digues=True):
    result = {}
    geometry_types = {}
    for table, field, kind in db.execute('SELECT f_table_name,f_geometry_column,geometry_type FROM geometry_columns'):
        geometry_types.setdefault(table, {})[field] = kind
    for table in FAMILIES if surveillance else HERITAGE:
        if table == 'digues' and not digues:
            continue
        fks = {field: ref for _, _, ref, field, *_ in db.execute(f'PRAGMA foreign_key_list({table})')}
        parents = {ref: field for field, ref in fks.items()
                   if ref in CATALOG_FAMILIES | {'systemes'} and field != 'cours_eau_id'}
        geoms = geometry_types.get(table, {})
        main_geom = 'geometry' if table in GEOMETRY_COLUMNS else TARGETS[table].geometry if table in TARGETS else None
        # Une fiche ordinaire, les dessins éventuels sont des enfants sans attribut métier.
        variants = () if table in (*ROOT_EXTENTS, 'observations', 'desordres') else tuple(sorted(geoms.values()))
        fields = []
        columns = list(db.execute(f'PRAGMA table_xinfo({table})'))
        for _, name, kind, required, default, _, hidden in columns:
            if hidden or name in TECHNICAL or name in geoms or name in parents.values():
                continue
            fields.append(Field(name, kind, bool(required), default, fks.get(name)))
        names = {column[1] for column in columns}
        result[table] = Contract(table, parents, tuple(fields), main_geom, variants,
                                 'valid' in names and table not in OFFICE_VALIDATION, 'version' in names)
    return result


def id_filter(ids, column='id'):
    if ids is None:
        return '1', ()
    return f'{column} IN (SELECT value FROM json_each(?))', (json.dumps(sorted(ids)),)


def office_rows(db, spec, ids=None):
    fields = (*[column.name for column in spec.fields], *spec.parents.values(),
              *(['valid'] if spec.valid else ()), *(['version'] if spec.revision else ()),
              'date_modification', 'cree_par', 'modifie_par')
    shape = f'lower(hex(AsBinary({spec.geometry})))' if spec.geometry else 'NULL'
    result = {}
    clause, args = id_filter(ids)
    for uid, wkb, *values in db.execute(
            f'SELECT id,{shape},{",".join(fields)} FROM {spec.table} WHERE {clause} ORDER BY id', args):
        row = dict(zip(fields, values))
        data = {field.name: row.pop(field.name) for field in spec.fields}
        for family, name in spec.parents.items():
            parent_id = row.pop(name)
            if parent_id:
                data.update(famille=family, parent_id=parent_id)
        if spec.valid:
            data['valid'] = row.pop('valid')
        result[uid] = {'values': data, 'wkb': wkb or None, **row}
    return result


def static_links(db, specs):
    editable = ','.join(f"'{family}'" for family in specs)
    return db.execute(f"""SELECT parent_famille,parent_id,famille,objet_id FROM v_liens_patrimoine
                      WHERE parent_famille IN ({editable}) AND famille NOT IN ({editable},'prestations','photos')""")


def reference_labels(db, table):
    names = {row[1] for row in db.execute(f'PRAGMA table_xinfo({table})')}
    label = next(name for name in ('libelle', 'designation', 'nom') if name in names)
    return db.execute(f'SELECT id,{label}{",categorie_id,code" if table == "types_desordre" else ""} FROM {table} ORDER BY id')
