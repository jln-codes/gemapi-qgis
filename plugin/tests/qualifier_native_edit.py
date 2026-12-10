"""Recette des écritures via QgsVectorLayer et relecture SpatiaLite indépendante."""
from contextlib import closing
from pathlib import Path
import os
import shutil
import sys
import tempfile
from sqlite3 import OperationalError

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "plugin"), str(ROOT / "tests/model"), str(ROOT)]
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from plugin.tools.demo_reference import demo_directory
from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsDataSourceUri,
                       QgsGeometry, QgsProject, QgsVectorLayerUtils)
from gemapi_qgis.native_edit import NativeEditing
from gemapi_qgis.project_service import create_project
from gemapi_qgis.session_data import local_author
from gemapi_qgis.record import TARGETS
from gemapi_qgis.spatialite import connect, transaction
from test_simplification_901 import seed, SHAPES


def save(layer):
    assert layer.commitChanges(), layer.commitErrors()
    assert not layer.isEditable(), layer.name()


def native_guards(anchor, layers, records, db):
    """Refus atomiques, édition attributaire seule et édition de parties."""
    from uuid import uuid4
    from gemapi_qgis.linear_dialog import ensure_saved

    assert anchor.startEditing()
    try:
        ensure_saved(anchor)
    except ValueError as error:
        assert "éditions QGIS" in str(error)
    else:
        raise AssertionError("Une fiche spécialisée accepte une session native ouverte")
    for table, column, layer, fid, uid, attr, shape in records:
        if column:
            assert not layer.changeGeometry(fid, QgsGeometry()), (table, "NULL")
        if column == "geom_polygones":
            bow = QgsGeometry.fromWkt("MULTIPOLYGON(((0 0,10 10,0 10,10 0,0 0)))")
            assert not layer.changeGeometry(fid, bow), (table, "auto-intersection")
        if column == "geom_points":
            assert not layer.changeGeometry(fid, QgsGeometry.fromWkt("LINESTRING(0 0,10 0)")), table
        if table == "cheminements":
            assert not layer.changeAttributeValue(fid, layer.fields().indexOf("digue_id"), str(uuid4()))
            second = db.execute("SELECT id FROM ah").fetchone()[0]
            assert not layer.changeAttributeValue(fid, layer.fields().indexOf("ah_ouvrage_id"), second)
    assert anchor.rollBack()
    assert anchor.startEditing()
    snapshots = {}
    for table, column, layer, fid, uid, attr, shape in records:
        if not column.startswith("geom_") or column == "geom_reference":
            continue
        snapshots[uid] = db.execute(f"SELECT geometry,date_modification FROM {table} WHERE id=?", (uid,)).fetchone()
        assert layer.changeAttributeValue(fid, layer.fields().indexOf(attr), "Attribut seul")
    save(anchor)
    for table, _, _, _, uid, _, _ in records:
        if uid in snapshots:
            shape, stamp = db.execute(f"SELECT geometry,date_modification FROM {table} WHERE id=?", (uid,)).fetchone()
            assert shape == snapshots[uid][0] and stamp > snapshots[uid][1], table

    # Les trois dimensions acceptent un aller-retour à une seule composante.
    assert anchor.startEditing()
    for table, column, layer, fid, uid, attr, shape in records:
        if table == "vegetation":
            part = QgsGeometry(shape)
            assert part.deletePart(1)
            assert layer.changeGeometry(fid, part)
    save(anchor)
    for table, column, _, _, uid, _, _ in records:
        if table == "vegetation":
            assert db.execute(f"SELECT ST_NumGeometries({column}) FROM vegetation WHERE id=?", (uid,)).fetchone() == (1,)


def check_existing_layers(layers, db):
    """Enregistrer une modification native sur les treize sources historiques de la démo."""
    names = ("communes", "cours_eau", "contour_administratif", "bassin_hydrographique",
             "systemes", "ah", "ah_ouvrage", "ah_stockage", "sites_terrestres",
             "statuts_prestations", "types_prestations", "prestataires", "techniciens")
    anchor = layers["digues", "geom"]
    assert anchor.startEditing()
    checks = []
    for name in names:
        layer, = (layer for (table, _), layer in layers.items() if table == name)
        first = next(layer.getFeatures())
        fields = layer.fields().names()
        if name in ("contour_administratif", "bassin_hydrographique"):
            shape = first.geometry()
            shape.translate(.01, 0)
            assert layer.changeGeometry(first.id(), shape)
            field, value = "AsBinary(geom)", bytes(shape.asWkb())
        else:
            field = next(field for field in ("commentaire", "libelle", "nom", "designation") if field in fields)
            value = "Recette native " + name
            assert layer.changeAttributeValue(first.id(), fields.index(field), value), name
        checks.append((name, first["id"], field, value))
    save(anchor)
    for name, uid, field, value in checks:
        assert db.execute(f"SELECT {field} FROM {name} WHERE id=?", (uid,)).fetchone() == (value,), name


def run(project, database):
    p = QgsProject.instance()
    assert p.read(str(project))
    assert all(l.isValid() for l in p.mapLayers().values())
    assert all(r.isValid() for r in p.relationManager().relations().values())
    p.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
    messages = []
    native = NativeEditing(messages.append, lambda: None, p)
    try:
        with closing(connect(database, "Recette indépendante")) as db:
            srid = db.execute("SELECT srid FROM geometry_columns LIMIT 1").fetchone()[0]
            vals = seed(db, srid)
            vals["observations"] = {"digue_id": vals["desordres"]["digue_id"], "date_observation": "2026-01-15"}
            vals["photos"] = {}
            layers = {}
            for layer in p.mapLayers().values():
                if layer.providerType() == "spatialite":
                    uri = QgsDataSourceUri(layer.source())
                    layers[uri.table(), uri.geometryColumn()] = layer
            if project.name == "prestations_demo.qgz":
                check_existing_layers(layers, db)
            wanted = set(vals) - {"prestations", "ah_ouvrage", "ah_stockage", "sites_terrestres"}
            order = sorted((t, c) for t, c in layers if t in wanted and (c or t in ("observations", "photos")))
            order.sort(key=lambda pair: (pair[0] == "photos", pair[0] == "observations"))
            # Une seule session pour toutes les couches, comme dans le projet Desktop.
            anchor = layers["digues", "geom"]
            assert anchor.startEditing()
            records = []
            children = []
            visits = layers["observations", ""]
            for table, column in order:
                layer = layers[table, column]
                assert layer.isEditable(), layer.name()
                fields = dict(vals[table])
                if table == "photos":
                    fields.update(observation_id=visit_id, storage_key="photos/recette.jpg")
                if table == "ah_sections":
                    del fields["valide_par"], fields["date_validation"]
                attr = "designation" if "designation" in layer.fields().names() else "commentaire"
                if table == "digues":
                    attr = "nom"
                shapes = {"geom_points": "MULTIPOINT", "geom_lignes": "MULTILINESTRING",
                          "geom_polygones": "MULTIPOLYGON", "geom": "LINESTRING",
                          "geom_reference": "LINESTRING"}
                shape = QgsGeometry.fromWkt(SHAPES[shapes[column]]) if column else QgsGeometry()
                if column:
                    shape.translate(700000, 6600000 if srid == 2154 else 9200000)
                f = QgsVectorLayerUtils.createFeature(layer, shape)
                uid = f["id"]
                assert isinstance(uid, str) and len(uid) == 36, (table, uid)
                for key, value in fields.items():
                    f[key] = value
                f[attr] = "Recette native"
                for index, field in enumerate(layer.fields()):
                    valid, errors = QgsVectorLayerUtils.validateAttribute(layer, f, index)
                    assert valid, (table, field.name(), errors, f[index])
                assert layer.addFeature(f), (table, column, layer.dataProvider().errors(), messages)
                records.append((table, column, layer, f.id(), uid, attr, shape))
                if table == "observations":
                    visit_id = uid
                elif table != "photos":
                    visit = QgsVectorLayerUtils.createFeature(visits)
                    fk = "desordre_id" if table == "desordres" else TARGETS[table].fk
                    visit[fk] = uid
                    assert visits.addFeature(visit), visits.dataProvider().errors()
                    children.append(visit.id())
            save(anchor)
            for table, column, layer, fid, uid, attr, shape in records:
                row = db.execute(f"SELECT rowid,modifie_par,{attr} FROM {table} WHERE id=?", (uid,)).fetchone()
                assert row == (fid, local_author(), "Recette native"), (table, row, fid, messages)
            assert db.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
            assert anchor.startEditing()
            for table, _, layer, fid, _, attr, _ in records:
                assert layer.changeAttributeValue(fid, layer.fields().indexOf(attr), "Annulé")
                if table != "photos":
                    assert not layer.deleteFeature(fid), table
            assert anchor.rollBack()
            assert anchor.startEditing()
            for table, column, layer, fid, uid, attr, shape in records:
                row = db.execute(f"SELECT {attr} FROM {table} WHERE id=?", (uid,)).fetchone()
                assert row == ("Recette native",), table
                assert layer.changeAttributeValue(fid, layer.fields().indexOf(attr), "Modifié")
                if column:
                    shape.translate(10, 5)
                    assert layer.changeGeometry(fid, shape)
            with closing(connect(database, "Écrivain concurrent", timeout=0)) as other:
                try:
                    with transaction(other):
                        raise AssertionError("Deux écrivains simultanés")
                except OperationalError as error:
                    assert "locked" in str(error), error
            save(anchor)
            for table, column, layer, fid, uid, attr, shape in records:
                assert db.execute(f"SELECT {attr} FROM {table} WHERE id=?", (uid,)).fetchone() == ("Modifié",)
                if column:
                    got = db.execute(f"SELECT AsBinary({column}),ST_SRID({column}) FROM {table} WHERE id=?", (uid,)).fetchone()
                    assert got == (bytes(shape.asWkb()), srid), (table, column)
            native_guards(anchor, layers, records, db)
            assert anchor.startEditing()
            for table, _, layer, fid, _, _, shape in records:
                if table == "vegetation":
                    assert layer.changeGeometry(fid, shape)
            save(anchor)
            for table, column, _, _, uid, _, _ in records:
                if table == "vegetation":
                    assert db.execute(f"SELECT ST_NumGeometries({column}) FROM vegetation WHERE id=?", (uid,)).fetchone() == (2,)
            assert anchor.startEditing()
            for fid in children:
                assert visits.deleteFeature(fid)
            for table, _, layer, fid, _, _, _ in reversed(records):
                assert layer.deleteFeature(fid), table
            save(anchor)
            for table, column, _, _, uid, _, _ in records:
                assert db.execute(f"SELECT 1 FROM {table} WHERE id=?", (uid,)).fetchone() is None
                print(srid, table, column or "attributaire", "OK", flush=True)
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
            assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert not messages, messages
    finally:
        native.close()
        p.clear()
    assert p.read(str(project))
    assert all(l.isValid() for l in p.mapLayers().values())
    p.clear()


if __name__ == "__main__":
    app = QgsApplication([], False)
    app.initQgis()
    output = ROOT / "audits/native-edit"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        dest = Path(temp)
        for srid in (2154, 3950):
            qgz = create_project(f"Territoire {srid}", dest, srid)
            run(qgz, qgz.with_suffix(".sqlite"))
        source = Path(sys.argv[1]) if len(sys.argv) > 1 else demo_directory()
        for name in ("prestations_demo.qgz", "montagny.sqlite"):
            shutil.copyfile(source / name, dest / name)
        run(dest / "prestations_demo.qgz", dest / "montagny.sqlite")
        # Windows refuses removal while the SpatiaLite connection pool is alive.
        app.exitQgis()
