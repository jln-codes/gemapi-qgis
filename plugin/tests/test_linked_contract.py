"""Contrôle des champs réellement lus, écrits et protégés pour chaque fiche 08B."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gemapi_qgis.linked_objects import (CLASSIFICATION, EXTRA_FIELDS, REFERENCE_FIELDS,
                                      SUPPORTS, change_parent, parent_values, delete_linked, linked_record, parent_query, save_linked)
from gemapi_qgis.record import TARGETS
from gemapi_qgis.spatialite import connect
from gemapi_qgis.spatialite_operations import Conflit
from model.generer import build


def exercise(path):
    with closing(connect(path, readonly=True)) as reader:
        actor, = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
    with closing(connect(path, actor)) as writer, closing(connect(path, readonly=True)) as db:
        geom, axis = db.execute("SELECT AsBinary(GeomFromText('MULTILINESTRING((1 1,2 2),(3 3,4 4))',2154)),"
                                "AsBinary(GeomFromText('LINESTRING(1 1,10 1)',2154))").fetchone()
        for table, (type_col, lookup) in CLASSIFICATION.items():
            type_id = db.execute(f"SELECT id FROM {lookup} ORDER BY id LIMIT 1").fetchone()[0]
            shape = 'MULTIPOINT((1 1),(2 2))' if table == 'equipements_mesure' else 'MULTILINESTRING((1 1,2 2),(3 3,4 4))'
            geom, = db.execute('SELECT AsBinary(GeomFromText(?,2154))',(shape,)).fetchone()
            fields = {}
            for field in EXTRA_FIELDS.get(table, ()):
                ref = REFERENCE_FIELDS[field][1]
                fields[field] = db.execute(f"SELECT id FROM {ref} ORDER BY id LIMIT 1").fetchone()[0]
            values = dict(designation=None, type_id=type_id, commentaire="Test",
                          date_debut="2020-01-01", date_fin="2020-12-31", valid=1, srid=2154, fields=fields)
            uid = revision = None
            for kind in SUPPORTS[table]:
                parent = db.execute(f"SELECT id FROM {kind} ORDER BY id LIMIT 1").fetchone()[0] if kind else None
                if uid:
                    current = linked_record(db, table, uid)
                    change_parent(writer, table, uid, revision, parent_values(table, current), (kind, parent))
                    revision = linked_record(db, table, uid)["revision"]
                uid = save_linked(writer, table, uid, revision, **values, parent=kind, parent_id=parent,
                                  geometry_wkb=None if uid else geom)
                row = linked_record(db, table, uid)
                if values["designation"] is None:
                    assert row["designation"] and row["designation"].rsplit('-', 1)[-1].isdigit()
                    values["designation"] = row["designation"]
                assert row["designation"] == values["designation"]
                assert row["wkb"] == geom and row[type_col] == type_id and row["modifie_par"] == writer.actor
                assert all(row[field] == value for field, value in fields.items())
                assert all(row[TARGETS[k].fk] == (parent if k == kind else None) for k in SUPPORTS[table])
                assert row["date_debut"] == values["date_debut"] and row["date_fin"] == values["date_fin"]
                assert row["commentaire"] == values["commentaire"] and row["valid"] == 1
                assert db.execute(parent_query(table)+" WHERE o.id=?", (uid,)).fetchone()[2] == parent
                if revision is not None:
                    assert row["revision"] > revision
                    try:
                        delete_linked(writer, table, uid, revision)
                    except Conflit:
                        pass
                    else:
                        raise AssertionError(f"Révision obsolète acceptée dans {table}")
                revision = row["revision"]
            delete_linked(writer, table, uid, revision)
            assert db.execute(f"SELECT id FROM {table} WHERE id=?", (uid,)).fetchone() is None
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


class LinkedContract(unittest.TestCase):
    def test_trace_revalide_explicitement(self):
        from gemapi_qgis.secteurs import read_sectors, save_sectors
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / "audits") as work:
            path = build(Path(work) / "montagny.sqlite", demo=True)
            with closing(connect(path, readonly=True)) as reader:
                actor, = reader.execute("SELECT id FROM techniciens WHERE actif=1 LIMIT 1").fetchone()
                key, inverse = reader.execute("SELECT id,AsBinary(ST_Reverse(geom)) FROM digues "
                                              "WHERE designation='Digue des Prés'").fetchone()
                original = read_sectors(reader, key)
                rows = [row[:-1] for row in original[1]]
                self.assertEqual(len(rows), 3)
                with closing(connect(path, actor)) as writer:
                    with self.assertRaisesRegex(ValueError, "revalidation"):
                        save_sectors(writer, key, original, rows, inverse)
                    self.assertEqual(read_sectors(reader, key), original)
                    save_sectors(writer, key, original, rows, inverse, verified=True)
                    record, sectors = read_sectors(reader, key)
                    self.assertEqual(record[2], inverse)
                    for old, new in zip(original[1], sectors, strict=True):
                        self.assertEqual(old[:2] + old[3:], new[:2] + new[3:])
                        self.assertAlmostEqual(old[2], new[2])
                    with self.assertRaises(Conflit):
                        save_sectors(writer, key, original, rows, original[0][2])

    def test_all_fields_and_supports(self):
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / "audits") as work:
            exercise(build(Path(work)/"montagny.sqlite", demo=True))

    def test_sector_follow_up_edits_preserve_creation_and_protect_revision(self):
        from gemapi_qgis.secteurs import read_sectors, save_sectors
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / "audits") as work:
            path = build(Path(work) / "montagny.sqlite", demo=True)
            with closing(connect(path, readonly=True)) as reader:
                actor, = reader.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
                digue, = reader.execute("SELECT digue_id FROM troncons_virtuels LIMIT 1").fetchone()
                original = read_sectors(reader, digue)
                changed = [row[:-1] for row in original[1]]
                changed[0] = (*changed[0][:4], '2026-03-05', '2026-03-21')
                key = changed[0][0]
                sql = "SELECT cree_le, cree_par, version, date_debut, date_fin FROM troncons_virtuels WHERE id=?"
                before = reader.execute(sql, (key,)).fetchone()
                with closing(connect(path, actor)) as writer:
                    save_sectors(writer, digue, original, changed, original[0][2])
                    after = reader.execute(sql, (key,)).fetchone()
                    self.assertEqual(after, (*before[:2], before[2] + 1, *changed[0][-2:]))
                    with self.assertRaises(Conflit):
                        save_sectors(writer, digue, original, changed, original[0][2])
                    self.assertEqual(reader.execute(sql, (key,)).fetchone(), after)
