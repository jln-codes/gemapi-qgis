"""Essai d'édition native du SQLite original sur une copie de travail jetable."""
import json
import os
from contextlib import closing
from pathlib import Path
from shutil import copyfile
import sqlite3
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.core import (Qgis, QgsApplication, QgsDataSourceUri, QgsFeature, QgsGeometry,
                       QgsVectorLayer, QgsWkbTypes)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from plugin.gemapi_qgis.record import FIELDS, TARGETS
from plugin.gemapi_qgis.spatialite import connect, utc_now


def probe(path):
    results = []
    uri = QgsDataSourceUri()
    uri.setDatabase(str(path))
    uri.setDataSource("", "prestations", "geom", "", "rowid")
    generic = QgsVectorLayer(uri.uri(False), "Toutes les prestations", "spatialite")
    results.append(dict(couche="générique", valide=generic.isValid(),
                        wkb=QgsWkbTypes.displayString(generic.wkbType()), total=generic.featureCount()))
    for kind in ("Point", "LineString", "Polygon", "MultiPoint", "MultiLineString", "MultiPolygon"):
        uri.setWkbType(getattr(QgsWkbTypes, kind))
        uri.setSql(f"GeometryType(geom)='{kind.upper()}'")
        layer = QgsVectorLayer(uri.uri(False), kind, "spatialite")
        with closing(connect(path, "Lecture", readonly=True)) as db:
            fields = (*FIELDS, *(item.fk for item in TARGETS.values()))
            record = db.execute(
                f"SELECT {','.join(fields)}, AsBinary(geom) FROM prestations "
                "WHERE GeometryType(geom)=? LIMIT 1", (kind.upper(),)).fetchone()
        ogr = QgsVectorLayer(f"{path}|layername=prestations|geometrytype={kind}", kind, "ogr")
        for layer in (layer, ogr):
            attributes = {key: value for key, value in zip(fields, record) if value is not None}
            identifier = str(uuid4())
            attributes.update(id=identifier, origine_mesures="Prestation", capture_le=utc_now(), cree_le=utc_now())
            feat = QgsFeature(layer.fields())
            for key, value in attributes.items():
                feat[key] = value
            geom = QgsGeometry()
            geom.fromWkb(record[-1])
            feat.setGeometry(geom)
            started = layer.startEditing()
            added = started and layer.addFeature(feat)
            committed = added and layer.commitChanges()
            errors = layer.commitErrors() + layer.dataProvider().errors()
            if layer.isEditable():
                layer.rollBack()
            direct = None
            if layer.providerType() == "spatialite":
                direct = layer.dataProvider().addFeatures([feat])[0]
                errors.extend(layer.dataProvider().errors())
            with closing(connect(path, "Lecture", readonly=True)) as db:
                persisted, = db.execute("SELECT COUNT(*) FROM prestations WHERE id=?", (identifier,)).fetchone()
                assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                assert not db.execute("PRAGMA foreign_key_check").fetchall()
                assert db.execute("SELECT COUNT(*) FROM _ecriture").fetchone() == (0,)
            results.append(dict(couche=kind, valide=layer.isValid(), fournisseur=layer.providerType(), wkb=QgsWkbTypes.displayString(layer.wkbType()),
                                visibles=layer.featureCount(), edition=started, ajoute=added, commit=committed,
                                persiste=persisted, ajout_par_fournisseur=direct, erreurs=errors))
            if committed or persisted:
                raise RuntimeError(f"Écriture inattendue via {kind}, examiner le contrat")
    # Témoins SQL : modèle natif, attributs et géométrie prélevés sur la même ligne valide.
    fields = (*FIELDS, *(item.fk for item in TARGETS.values()), "geom", "origine_mesures", "capture_le")
    columns = ",".join(fields)
    with closing(connect(path, "Recette SQL")) as db:
        try:
            db.execute(f"INSERT INTO prestations ({columns}) SELECT {columns} FROM prestations LIMIT 1")
        except sqlite3.IntegrityError as exc:
            if "intégrité active" not in str(exc):
                raise
            results.append(dict(couche="SQL sans contexte", erreur=str(exc)))
        else:
            raise RuntimeError("Écriture hors contexte acceptée")
    with closing(connect(path, "Lecture", readonly=True)) as db:
        assert db.execute("SELECT COUNT(*) FROM prestations").fetchone() == (100,)
    return results


if __name__ == "__main__":
    app = QgsApplication([], False)
    app.setPrefixPath("/usr", True)
    app.initQgis()
    folder = ROOT / "audits" / "qfield-direct"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / "montagny.sqlite"
        copyfile(ROOT / "dist" / path.name, path)
        print(json.dumps(dict(qgis=Qgis.QGIS_VERSION, essais=probe(path)), indent=2, ensure_ascii=False))
    app.exitQgis()
