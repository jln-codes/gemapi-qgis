"""Contrôles indépendants des sélections et du contenu métier des rapports."""

from contextlib import closing
from pathlib import Path
import shutil
import tempfile
import unittest

from gemapi_qgis.report_disorders import grouped
from gemapi_qgis.spatialite import connect, transaction
from gemapi_qgis.surveillance_report_data import NEVER_OBSERVED, count, prepare
from plugin.tests.qualifier_rapports_01b_data import alternative_database, enrich, identity
from plugin.tools.demo_reference import demo_directory


class SurveillanceReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.work.cleanup)
        cls.root = Path(cls.work.name)
        cls.path = cls.root / "montagny.sqlite"
        shutil.copyfile(demo_directory() / "montagny.sqlite", cls.path)
        cls.fixture = enrich(cls.path, [(None, "Sans fichier"), ("photos/manquante.jpg", "Manquante")])

    def records(self, **filters):
        filters.setdefault("states", ())
        filters.setdefault("disorders", self.fixture["disorders"])
        albums = filters.pop("albums", True)
        result = prepare(self.path, filters, detailed=True, albums=albums)
        self.assertEqual(len(result), count(self.path, filters))
        return {row["id"]: row for row in result}

    def test_undefined_type_filter_and_group(self):
        path = self.root / "indefini.sqlite"
        shutil.copyfile(self.path, path)
        with closing(connect(path)) as db:
            db.actor = db.execute("SELECT id FROM techniciens WHERE actif LIMIT 1").fetchone()[0]
            with transaction(db):
                db.executemany("UPDATE desordres SET type_desordre_id=? WHERE id=?",
                               [(None, identity("polygon")), ("RefTypeDesordre:99", identity("line"))])
        filters = {"states": (), "disorders": self.fixture["disorders"], "types": ["RefTypeDesordre:99"]}
        rows = prepare(path, filters, detailed=True)
        self.assertEqual(count(path, filters), 2)
        self.assertEqual({row["id"] for row in rows}, {identity("polygon"), identity("line")})
        self.assertEqual({(row["type_id"], row["type"]) for row in rows},
                         {("RefTypeDesordre:99", "Indéfini")})
        self.assertEqual(len([g for g in grouped(rows, ("types",)) if g[0] == 0]), 1)

    def test_activity_urgency_and_last_observation(self):
        polygon, line = identity("polygon"), identity("line")
        current = self.records()
        self.assertEqual(len(current), 6)
        self.assertEqual(len(self.records(states=("actif",))), 4)
        self.assertEqual(len(self.records(states=("archive",))), 2)
        self.assertEqual(set(self.records(urgences=(NEVER_OBSERVED,))), set(current) - {polygon, line})
        self.assertEqual(set(self.records(urgences=("RefUrgence:99",))), {line})
        self.assertEqual(set(self.records(urgences=(self.fixture["urgent"], "RefUrgence:99"))),
                         {polygon, line})
        observations = current[polygon]["observations"]
        self.assertEqual([o["id"] for o in observations],
                         self.fixture["same_day"] + [identity("initial")])
        self.assertEqual([p["designation"] for p in observations[0]["photos"]],
                         ["Manquante", "Sans fichier"])
        self.assertEqual(self.records(albums=False)[polygon]["observations"][0]["photos"], [])
        self.assertTrue(observations[0]["author"])

    def test_canonical_lineage_scope_and_group_counts(self):
        all_rows = self.records()
        direct = self.fixture["digues"]
        extended = self.fixture["secondary_digue"]
        self.assertEqual(set(self.records(digues=(direct, extended))), set(all_rows))
        self.assertIn(identity("polygon"), self.records(scope=("digues", extended)))
        self.assertEqual(len(self.records(scope=("desordres", identity("multiline")))), 1)
        self.assertEqual(self.records(scope=("desordres", identity("multiline")),
                                      states=("actif",)), {})
        self.assertEqual(set(self.records(categories=(self.fixture["category"],),
                                          types=(self.fixture["type"],))), set(all_rows))
        with closing(connect(self.path, readonly=True)) as db:
            sid = db.execute("SELECT systeme_endiguement_id FROM digues WHERE id=?", (extended,)).fetchone()[0]
            self.assertTrue(sid)
            refs = db.execute("""SELECT c.id FROM communes c CROSS JOIN desordres d
                                  WHERE d.id=? AND ST_Intersects(c.geom,d.geometry)=1""",
                              (identity("line"),)).fetchall()
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertIn(identity("polygon"), self.records(systemes=(sid,), digues=(extended,)))
        self.assertGreater(len(refs), 1)
        actual = all_rows[identity("line")]
        self.assertEqual({uid for uid, _ in actual["communes"]}, {row[0] for row in refs})
        self.assertIn(identity("line"), self.records(communes=tuple(row[0] for row in refs)))
        groups = list(grouped(list(all_rows.values()), ("communes", "states")))
        self.assertGreater(sum(total for depth, _label, total, _items in groups if depth == 0), 6)
        for _depth, _label, total, items in groups:
            if items:
                self.assertEqual(total, len({row["id"] for row in items}))

    def test_geometry_and_alternative_srid(self):
        alternative = self.root / "montagny-cc48.sqlite"
        alternative_database(alternative)
        records = prepare(alternative, {"states": ()}, detailed=True)
        self.assertEqual({row["storage_srid"] for row in records}, {3948})
        self.assertEqual({row["geometry_type"] for row in records},
                         {"POINT", "MULTIPOINT", "LINESTRING", "MULTILINESTRING", "POLYGON", "MULTIPOLYGON"})
        self.assertEqual([row["parts"] for row in records if row["geometry_type"] == "MULTILINESTRING"], [1])
        self.assertEqual(sum(row["x"] is not None for row in records), 1)
        self.assertTrue(all(row["parent_wkt"] and row["own_wkt"] for row in records))


if __name__ == "__main__":
    unittest.main()
