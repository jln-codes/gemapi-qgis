"""Construire les essais A/B dans un dossier jetable distinct du paquet terrain."""
import argparse
import os
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.core import (
    Qgis, QgsApplication, QgsAttributeEditorContainer, QgsAttributeEditorField,
    QgsAttributeEditorRelation, QgsVectorLayerJoinInfo, QgsDataSourceUri, QgsDefaultValue,
    QgsEditorWidgetSetup, QgsExpression, QgsOptionalExpression, QgsProject,
    QgsReferencedRectangle, QgsRelation, QgsVectorLayer, QgsFeatureRequest,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin"))
from gemapi_qgis.record import TARGETS


def add_field(layer, container, name):
    idx = layer.fields().indexFromName(name)
    assert idx >= 0, name
    container.addChildElement(QgsAttributeEditorField(name, idx, container))


def laboratoire(destination):
    destination.mkdir(parents=True, exist_ok=False)
    db = destination / "montagny.sqlite"
    shutil.copyfile(ROOT / "dist/montagny.sqlite", db)
    project = QgsProject(None, Qgis.ProjectCapabilities())
    QgsProject.setInstance(project)
    project.setFileName(str(destination / "laboratoire.qgz"))
    project.setTitle("Laboratoire A et B · écriture directe")
    uri = QgsDataSourceUri()
    uri.setDatabase(str(db))
    for pragma in ("foreign_keys=ON", "recursive_triggers=ON", "ignore_check_constraints=OFF"):
        uri.setParam("pragma", pragma)
    def layer(table, name, geometry):
        uri.setDataSource("", table, geometry)
        result = QgsVectorLayer(uri.uri(False), name, "spatialite")
        assert result.isValid(), (result.error().summary(), table)
        project.addMapLayer(result)
        return result

    # Les colonnes composites générées ne figurent pas dans geometry_columns.
    # Le sélecteur relationnel lit toutes les lignes par leur UUID.
    parents = {}
    for family, target in TARGETS.items():
        geometry = "" if target.geometry == "geometry" else target.geometry
        parents[family] = parent = layer(family, target.label, geometry)
        parent.setReadOnly(True)
        parent.setDisplayExpression('coalesce("commentaire", "id")' if family == "ah_sections" else f'coalesce("{target.name}", "id")')
    child = layer("prestations", "A · Prestations physiques", "geom")
    # Le champ pilote réside dans une table jointe, externe à Montagny.
    selector = destination / "selecteur.sqlite"
    with sqlite3.connect(selector) as sidecar:
        sidecar.execute("CREATE TABLE choix (fid INTEGER PRIMARY KEY, prestation TEXT UNIQUE, famille TEXT)")
        with sqlite3.connect(db) as db_ro:
            for family, target in TARGETS.items():
                sidecar.executemany("INSERT INTO choix(prestation,famille) VALUES(?,?)",
                                    ((uid, family) for uid, in db_ro.execute(
                                        f"SELECT id FROM prestations WHERE {target.fk} IS NOT NULL")))
    choices = QgsVectorLayer(f"{selector}|layername=choix", "Sélecteur du laboratoire", "ogr")
    assert choices.isValid()
    project.addMapLayer(choices, False)
    join = QgsVectorLayerJoinInfo()
    join.setJoinLayer(choices)
    join.setJoinFieldName("prestation")
    join.setTargetFieldName("id")
    join.setJoinFieldNamesSubset(["famille"])
    join.setPrefix("essai_")
    join.setEditable(True)
    join.setUpsertOnEdit(True)
    assert child.addJoin(join)
    field = "essai_famille"
    idx = child.fields().indexFromName(field)
    child.setFieldAlias(idx, "Famille patrimoniale")
    child.setEditorWidgetSetup(idx, QgsEditorWidgetSetup("ValueMap", {
        "map": [{target.label: family} for family, target in TARGETS.items()]}))
    form = child.editFormConfig()
    form.setLayout(Qgis.AttributeFormLayout.DragAndDrop)
    form.setReadOnly(idx, False)
    root = form.invisibleRootContainer()
    root.clear()
    add_field(child, root, field)
    # Une contrainte explicite signale la valeur ancienne encore masquée.
    tests = []
    for family, target in TARGETS.items():
        condition = f'''"{field}" = '{family}' '''
        group = QgsAttributeEditorContainer(target.label, root)
        group.setIsGroupBox(True)
        group.setVisibilityExpression(QgsOptionalExpression(QgsExpression(condition), True))
        root.addChildElement(group)
        add_field(child, group, target.fk)
        parent = parents[family]
        label_field = "commentaire" if family == "ah_sections" else target.name
        child.setEditorWidgetSetup(child.fields().indexFromName(target.fk),
                                   QgsEditorWidgetSetup("ValueRelation", {
                                       "Layer": parent.id(), "Key": "id", "Value": label_field,
                                       "AllowNull": True, "OrderByValue": True}))
        tests.append(f'''(("{target.fk}" IS NOT NULL) = coalesce(({condition}), false))''')
        rel = QgsRelation()
        rel.setId("historique_" + family)
        rel.setName("B · Prestations de cet objet")
        rel.setReferencedLayer(parent.id())
        rel.setReferencingLayer(child.id())
        rel.addFieldPair(target.fk, "id")
        assert rel.isValid(), family
        project.relationManager().addRelation(rel)
        parent_form = parent.editFormConfig()
        parent_form.setLayout(Qgis.AttributeFormLayout.DragAndDrop)
        parent_root = parent_form.invisibleRootContainer()
        parent_root.clear()
        add_field(parent, parent_root, label_field)
        parent_root.addChildElement(QgsAttributeEditorRelation(rel, parent_root))
        parent.setEditFormConfig(parent_form)
    child.setConstraintExpression(idx, " AND ".join(tests), "Vider l’ancien parent avant de changer de famille.")
    child.setDefaultValueDefinition(idx, QgsDefaultValue("CASE " + " ".join(
        f'''WHEN "{t.fk}" IS NOT NULL THEN '{f}' ''' for f, t in TARGETS.items()) + " END"))
    add_field(child, root, "intitule")
    child.setEditFormConfig(form)
    with sqlite3.connect(db) as con:
        for name in ("type_prestation_id", "prestataire_id", "technicien_id", "statut_id"):
            value, = con.execute(f"SELECT {name} FROM prestations ORDER BY id LIMIT 1").fetchone()
            child.setDefaultValueDefinition(child.fields().indexFromName(name),
                                            QgsDefaultValue(QgsExpression.quotedString(value)))
    for name, expression in {"id": "uuid('WithoutBraces')", "capture_le": "now()",
                             "origine_mesures": "'Prestation'", "date_debut": "format_date(now(),'yyyy-MM-dd')",
                             "date_fin": "format_date(now(),'yyyy-MM-dd')"}.items():
        child.setDefaultValueDefinition(child.fields().indexFromName(name), QgsDefaultValue(expression))
    parent = parents["digues"]
    project.setCrs(parent.crs())
    box = parent.extent()
    box.scale(1.2)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(box, parent.crs()))
    assert project.write(), project.error()
    project.clear()
    assert project.read(str(destination / "laboratoire.qgz"))
    child = project.mapLayersByName("A · Prestations physiques")[0]
    assert field in child.fields().names()
    relations = project.relationManager().relations()
    assert len(relations) == 13 and all(rel.isValid() for rel in relations.values())
    for family, target in TARGETS.items():
        rel = relations["historique_" + family]
        parent = next(rel.referencedLayer().getFeatures())
        for feature in rel.getRelatedFeatures(parent):
            assert feature[target.fk] == parent["id"]
    # Rejouer le changement de parent dans le tampon, sans engager de transaction.
    feature = next(child.getFeatures(QgsFeatureRequest().setFilterExpression('"digue_id" IS NOT NULL')))
    assert feature[field] == "digues"
    check = QgsExpression(child.constraintExpression(child.fields().indexFromName(field)))
    ctx = child.createExpressionContext()
    def valid_parent():
        ctx.setFeature(feature)
        return bool(check.evaluate(ctx)) and not check.hasEvalError()
    assert valid_parent()
    feature[field] = "cours_eau"
    assert not valid_parent()
    feature["cours_eau_id"] = next(relations["historique_cours_eau"].referencedLayer().getFeatures())["id"]
    assert not valid_parent()
    feature["digue_id"] = None
    assert valid_parent()
    print(project.fileName(), "· 13 relations relues et interrogées")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Nouveau dossier jetable")
    args = parser.parse_args()
    audits = ROOT / "audits"
    audits.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=audits) as profile:
        os.environ["TMPDIR"] = profile
        app = QgsApplication([b"qgis"], False, profile)
        app.setPrefixPath("/usr", True)
        app.initQgis()
        laboratoire(args.destination.resolve())
