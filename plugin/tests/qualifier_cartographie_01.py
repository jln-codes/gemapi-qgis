"""Contrôler le rendu et la légende des trois projets distribués par édition."""
from contextlib import closing
import json
from shutil import copyfile
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import (
    Qgis, QgsApplication, QgsLayerTreeModel, QgsMapLayer, QgsMapRendererParallelJob,
    QgsFeatureRequest, QgsMapSettings, QgsProject, QgsRectangle, QgsExpression,
    QgsExpressionContext, QgsExpressionContextUtils,
)
from qgis.gui import QgsLayerTreeView
from qgis.PyQt.QtCore import QEventLoop, QSize
from qgis.PyQt.QtGui import QColor, QFontDatabase, QFontInfo

from gemapi_qgis.cartography import COMPONENTS, FAMILIES, GEOMETRY_ORDER, GROUPS, RENDER_ORDER, ROOT_EXTENTS, SINGLE_LAYERS, layer_family, STYLES, first_part, CHARTER
from gemapi_qgis.form_catalog import TITLES
from gemapi_qgis.spatialite import connect, transaction, EDITION
from gemapi_qgis.project_resources import resource_path
from hashlib import sha256
import jsonschema
from gemapi_qgis.terrain.preparation import qgis_selection


def check_contract():
    jsonschema.validate(CHARTER, json.loads(resource_path("charter.schema.json").read_text()))
    if EDITION == "gemapi":
        assert sha256(resource_path("charter.json").read_bytes()).hexdigest() == "cf10eb97a132556e42ac5f3b4ce665b29b646d13b6d4d7d3c34e9b455748d666"
    assert CHARTER["version"] == "0.1.2-draft.2" and CHARTER["status"] == "provisoire"


def evaluate_expression(project, layer, expression, feature):
    context = QgsExpressionContext()
    context.appendScopes([QgsExpressionContextUtils.globalScope(), QgsExpressionContextUtils.projectScope(project),
                          QgsExpressionContextUtils.layerScope(layer)])
    context.setFeature(feature)
    expression = QgsExpression(expression)
    result = expression.evaluate(context)
    assert not expression.hasEvalError(), expression.evalErrorString()
    return result


def check_classification(project, layer, family, terrain, label):
    manager = layer.styleManager()
    initial = manager.currentStyle()
    if family == "desordres":
        thematic = "Par urgence"
        if label == "terrain-selectif":
            assert thematic not in manager.styles(), manager.styles()
            assert layer.renderer().type() == "singleSymbol"
            return
        assert manager.setCurrentStyle(thematic)
        renderer = layer.renderer()
        states = {state["id"] for state in CHARTER["urgency"]["states"]}
        assert {category.value() for category in renderer.categories()} == states
        observations = next(l for l in project.mapLayers().values()
                            if ('|layername=p_observations_100' in l.source() if terrain
                                else l.id() == 'observations_gemapi'))
        visits = sorted(observations.getFeatures(), key=lambda o: o['id'])
        visits.sort(key=lambda o: str(o['date_observation']), reverse=True)
        latest = {}
        for visit in visits:
            if not terrain or visit['famille'] == 'desordres':
                latest.setdefault(visit['parent_id' if terrain else 'desordre_id'], visit['urgence_id'])
        for feature in list(layer.getFeatures()):
            value = evaluate_expression(project, layer, renderer.classAttribute(), feature)
            assert value in states, value
            assert value == latest.get(feature['id'], 'sans-observation'), (feature['id'], value)
        assert manager.setCurrentStyle('Standard')
    elif family == "prestations":
        renderer = layer.renderer()
        statuses = {status['id'] for status in CHARTER['prestations']['statuts']}
        assert {category.value() for category in renderer.categories()} == statuses
        for feature in list(layer.getFeatures()):
            assert evaluate_expression(project, layer, renderer.classAttribute(), feature) in statuses
    return initial


def check(path, output, label, terrain=False):
    check_contract()
    with ZipFile(path) as archive:
        qgs, = [name for name in archive.namelist() if name.endswith(".qgs")]
        root = ET.fromstring(archive.read(qgs))
    project = QgsProject.instance()
    assert project.read(str(path))
    tree = project.layerTreeRoot()
    assert all(layer.isValid() for layer in project.mapLayers().values())
    assert tree.findGroup("Digues et tronçons") is not None
    components = tree.findGroup("Composants du patrimoine")
    assert [n.name() for n in components.children()] == [TITLES[f] for f in COMPONENTS]
    for family, child in zip(COMPONENTS, components.children()):
        if family in SINGLE_LAYERS:
            assert child.layer().isSpatial()
            continue
        assert not child.isExpanded()
        suffixes = ["lignes", "polygones"]
        if family not in ("parties_physiques", "structures_constitutives"):
            suffixes.insert(0, "points")
        if not terrain:
            suffixes.append("fiches")
        assert [n.name() for n in child.children()] == [f"{TITLES[family]} ({s})" for s in suffixes]
    if not terrain:
        assert project.mapLayersByName("Désordres (fiches)")
        assert project.mapLayersByName("Prestations (fiches)")
    layers = {node.findtext("id"): node for node in root.findall("./projectlayers/maplayer")}
    group_order = {name: index for index, (name, _) in enumerate(GROUPS)}
    display = []
    order = []
    rendered = set()
    for layer in (node.layer() for node in tree.findLayers()):
        family = layer_family(layers[layer.id()])
        if family is None:
            continue
        group, rank, color = FAMILIES[family]
        node = tree.findLayer(layer.id())
        parent = node.parent()
        if family in COMPONENTS and family not in SINGLE_LAYERS:
            assert parent.name() == TITLES[family]
            parent = parent.parent()
        assert parent.name() == group, (layer.name(), parent.name(), group)
        order.append((group_order[group], rank, GEOMETRY_ORDER.get(layers[layer.id()].get("geometry"), 3)))
        display.append({"couche": layer.name(), "famille": family, "couleur": color, "groupe": group})
        if family != "osm" and (color or node.isVisible()):
            rendered.add(layer.id())
        if color is None:
            continue
        if family in COMPONENTS and layer.isSpatial():
            assert layer.labelsEnabled(), layer.name()
            settings = layer.labeling().settings()
            text = settings.format()
            geometry = layers[layer.id()].get("geometry")
            spec = STYLES[family]["styles"][geometry]["labels"]
            assert settings.fieldName == spec["field_or_expression"] and not settings.isExpression
            assert text.size() == float(spec["font_size"]) and text.color().name().upper() == color
            assert text.buffer().enabled() and text.buffer().size() == float(spec["buffer"]["bufferSize"])
            assert text.font().family() in (spec["font_family"], *spec["font_fallbacks"])
            if spec["font_family"] in QFontDatabase().families():
                assert QFontInfo(text.font()).family() == spec["font_family"], layer.name()
        initial = check_classification(project, layer, family, terrain, label)
        renderer = layers[layer.id()].find("renderer-v2")
        if family == "desordres" and initial == "Par urgence":
            renderer = layers[layer.id()].find("map-layer-style-manager/map-layer-style[@name='Standard']/qgis/renderer-v2")
        if family == "troncons_virtuels":
            assert layer.labelsEnabled() and layer.labeling().settings().fieldName == "designation"
            assert not layer.labeling().settings().isExpression
            style = layers[layer.id()].find("labeling/settings/text-style")
            assert style.get("fontWeight") == ("600" if terrain else "63")
            assert layer.flags() & QgsMapLayer.Identifiable
            assert [item.layerType() for item in layer.renderer().symbol().symbolLayers()] == ["MarkerLine"] * 2
            assert {item.get("value") for item in renderer.findall(".//Option[@name='placements']")} == {
                "FirstVertex", "LastVertex"}
        for part in renderer.findall("./symbols/symbol//layer"):
            properties = {item.get("name"): item.get("value") for item in part.findall("Option/Option")}
            kind = part.get("class")
            wanted = tuple(bytes.fromhex(color[1:]))
            if kind in ("SimpleMarker", "SimpleLine", "SimpleFill"):
                property_name = {"SimpleMarker": "color", "SimpleLine": "line_color",
                                 "SimpleFill": "outline_color"}[kind]
                rgba = tuple(map(int, properties[property_name].split(",")[:4]))
                assert rgba[:3] in (wanted, (255, 255, 255)), (layer.name(), rgba, wanted)
            if kind == "SimpleFill":
                fill = first_part(family, "Polygon").get("fill")
                assert properties["style"] == ("solid" if fill else "no"), layer.name()
                assert tuple(map(int, properties["color"].split(",")[:4]))[3] == (round(fill["alpha"] * 255) if fill else 0)
                assert layer.opacity() == 1
                assert all(float(symbol.get("alpha", "1")) == 1
                           for symbol in renderer.findall("./symbols/symbol"))
            if family == "troncons_virtuels" and kind == "SimpleMarker":
                assert properties["name"] == "line" and properties["angle"] == "0"
        if initial is not None:
            assert layer.styleManager().setCurrentStyle(initial)
    assert order == sorted(order), order
    paint_order = tree.layerOrder()
    ranks = [RENDER_ORDER[key] for layer in paint_order
             if (key := (layer_family(layers[layer.id()]), layers[layer.id()].get("geometry"))) in RENDER_ORDER]
    assert ranks == sorted(ranks), ranks
    assert display[-1]["famille"] == "osm"
    if terrain:
        for record in display:
            if record["famille"] in ("contour_administratif", "communes", "bassin_hydrographique", "osm"):
                layer, = project.mapLayersByName(record["couche"])
                assert not bool(layer.flags() & QgsMapLayer.Identifiable), record
        osm, = project.mapLayersByName(display[-1]["couche"])
        node = tree.findLayer(osm.id())
        assert not node.isVisible() and node.parent().itemVisibilityChecked()
        node.setItemVisibilityChecked(True)
        assert node.isVisible()
        node.setItemVisibilityChecked(False)
        initial, present = project.readEntry("qfieldsync", "initialActiveLayer")
        assert present and project.mapLayer(initial).isSpatial()
        assert bool(project.mapLayer(initial).flags() & QgsMapLayer.Identifiable)

    viewport = project.viewSettings().defaultViewExtent()
    assert not viewport.isEmpty()
    settings = QgsMapSettings()
    settings.setDestinationCrs(project.crs())
    settings.setExtent(viewport)
    settings.setOutputSize(QSize(1100, 780))
    settings.setBackgroundColor(QColor("#ffffff"))
    settings.setLayers([layer for layer in paint_order if layer.id() in rendered])
    job = QgsMapRendererParallelJob(settings)
    # Comme dans le canevas, la boucle Qt doit pouvoir traiter les lectures
    # des couches de référence demandées par les expressions du rendu terrain.
    loop = QEventLoop()
    job.finished.connect(loop.quit)
    job.start()
    if job.isActive():
        loop.exec()
    assert not job.errors(), job.errors()
    picture = job.renderedImage()
    assert picture.save(str(output / (label + "-carte.png")))
    legend = QgsLayerTreeView()
    model = QgsLayerTreeModel(tree, legend)
    model.setFlag(QgsLayerTreeModel.ShowLegend)
    legend.setModel(model)
    legend.resize(500, 1010)
    legend.expandToDepth(1)
    legend.show()
    QgsApplication.processEvents()
    assert legend.grab().save(str(output / (label + "-legende.png")))
    legend.collapseAll()
    QgsApplication.processEvents()
    assert legend.grab().save(str(output / (label + "-ordre.png")))
    legend.close()
    del legend, model
    project.clear()
    return display


def named_sectors(db):
    """Tracé fictif isolé des autres digues, avec un premier tronçon à 0 m."""
    with transaction(db):
        road, = db.execute(
            "INSERT INTO digues(date_debut,systeme_endiguement_id,designation,geom) "
            "SELECT '2024-01-01',id, 'Essai cartographique', GeomFromText("
            "'LINESTRING(870000 6500000,870550 6500000,870800 6500050,"
            "871100 6499950,871550 6500000,872000 6500000)',2154) "
            "FROM systemes LIMIT 1 RETURNING id").fetchone()
        db.execute("INSERT INTO troncons_virtuels(digue_id,debut_m,designation) VALUES(?,0,'Amont')", (road,))
    return road


def check_urgency_dimensions(demo, output):
    """Les observations de même date sont départagées par UUID croissant."""
    from uuid import UUID, uuid5
    states = [state['id'] for state in CHARTER['urgency']['states']]
    with TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        path = folder / 'prestations_demo.qgz'
        copyfile(demo / path.name, path)
        database = folder / 'montagny.sqlite'
        copyfile(demo / database.name, database)
        expected = {}
        with closing(connect(database)) as db:
            db.actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
            dike, x, y = db.execute('SELECT id,ST_X(ST_StartPoint(geom)),ST_Y(ST_StartPoint(geom)) FROM digues LIMIT 1').fetchone()
            with transaction(db):
                for dimension in ('points', 'lignes', 'polygones'):
                    for index, state in enumerate(states):
                        xx, yy = x + index * 40, y + 100
                        shape = {'points': f'MULTIPOINT({xx} {yy})',
                                 'lignes': f'MULTILINESTRING(({xx} {yy},{xx+10} {yy+10}))',
                                 'polygones': f'MULTIPOLYGON((({xx} {yy},{xx+10} {yy},{xx+10} {yy+10},{xx} {yy})))'}[dimension]
                        uid, = db.execute(f'INSERT INTO desordres(digue_id,designation,date_debut,geom_{dimension}) '
                            'VALUES(?,?,?,GeomFromText(?,2154)) RETURNING id',
                            (dike, f'Recette {dimension} {index}', '2026-01-01', shape)).fetchone()
                        expected[uid] = state
                        if state == 'sans-observation':
                            continue
                        ids = sorted(str(uuid5(UUID(uid), f'recette {j}')) for j in range(2))
                        other = 'RefUrgence:4' if state != 'RefUrgence:4' else 'RefUrgence:1'
                        for identifier, urgency in zip(ids, (state, other)):
                            db.execute('INSERT INTO observations(id,desordre_id,date_observation,urgence_id) VALUES(?,?,?,?)',
                                       (identifier, uid, '2026-01-03', urgency))
                        db.execute('INSERT INTO observations(desordre_id,date_observation,urgence_id) VALUES(?,?,?)',
                                   (uid, '2026-01-02', other))
        project = QgsProject.instance()
        assert project.read(str(path))
        seen = set()
        for dimension in ('points', 'lignes', 'polygones'):
            layer, = project.mapLayersByName(f'Désordres ({dimension})')
            assert layer.readOnly() and layer.styleManager().setCurrentStyle('Par urgence')
            for feature in layer.getFeatures():
                identifier = feature['id']
                if identifier in expected:
                    assert evaluate_expression(project, layer, layer.renderer().classAttribute(), feature) == expected[identifier]
                    seen.add(identifier)
            assert layer.styleManager().setCurrentStyle('Par urgence — carte sombre')
            assert layer.readOnly() and layer.styleManager().setCurrentStyle('Standard')
        assert seen == set(expected)
        project.clear()
    return len(seen)


def check_sector_labels(demo, output):
    # La table attributaire seule ne détecte pas un filtrage erroné par le
    # RTree des digues. Exercer le fournisseur du projet et le moteur PAL.
    with TemporaryDirectory(dir=output) as temp:
        path = Path(temp) / "prestations_demo.qgz"
        copyfile(demo / path.name, path)
        database = path.with_name("montagny.sqlite")
        copyfile(demo / database.name, database)
        project = QgsProject()
        with closing(connect(database)) as db:
            db.actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
            road = named_sectors(db)
            trace, = db.execute("SELECT geom FROM digues WHERE id=?", (road,)).fetchone()
            assert project.read(str(path))
            assert all(relation.isValid() for relation in project.relationManager().relations().values())
            results = {}

            def render(name, bounds, expected=None):
                layer, = project.mapLayersByName("Tronçons")
                dike, = project.mapLayersByName("Digues")
                layer.reload()
                layer.updateExtents(True)
                sql = "SELECT * FROM qgis_troncons_virtuels_carte ORDER BY qgis_fid"
                before = db.execute(sql).fetchall()
                features = [f for f in layer.getFeatures(QgsFeatureRequest(bounds)) if f["digue_id"] == road]
                wanted = dict(db.execute("SELECT qgis_fid,designation FROM qgis_troncons_virtuels_carte "
                                         "WHERE digue_id=? AND designation IS NOT NULL", (road,)))
                if expected is None:
                    assert {f.id(): f["designation"] for f in features if f["designation"]} == wanted
                for feature in features:
                    assert feature.id() == feature["qgis_fid"]
                    assert layer.getFeature(feature.id())["id"] == feature["id"]
                    assert feature.geometry().isGeosValid() and feature.geometry().length() > 0
                settings = QgsMapSettings()
                settings.setDestinationCrs(layer.crs())
                settings.setLayers([dike, layer])
                settings.setOutputSize(QSize(1600, 420))
                settings.setExtent(bounds)
                settings.setBackgroundColor(QColor("white"))
                job = QgsMapRendererParallelJob(settings)
                job.start()
                job.waitForFinished()
                assert not job.errors()
                labels = job.takeLabelingResults().allLabels()
                actual = [(item.featureId, item.labelText) for item in labels if item.layerID == layer.id()]
                assert job.renderedImage().save(str(output / f"troncons-{name}.png"))
                assert sorted(actual) == sorted(wanted.items() if expected is None else expected), (name, actual)
                assert db.execute(sql).fetchall() == before
                assert db.execute("SELECT geom FROM digues WHERE id=?", (road,)).fetchone() == (trace,)
                results[name] = actual

            frame = QgsRectangle(869950, 6499800, 872050, 6500200)
            render("un", frame)
            with transaction(db):
                second, = db.execute("INSERT INTO troncons_virtuels(digue_id,debut_m,designation) "
                                     "VALUES(?,550,'Canal de dérivation') RETURNING rowid", (road,)).fetchone()
            render("deux", frame)
            render("aval", QgsRectangle(870800, 6499880, 871620, 6500120), [(second, "Canal de dérivation")])
            sectors, = project.mapLayersByName("Tronçons")
            sectors.selectByIds([second])
            assert sectors.selectedFeatureIds() == [second]
            assert not qgis_selection(project, database)
            sectors.removeSelection()
            assert project.write()
            project.clear()
            assert project.read(str(path))
            render("reouverture", frame)
            with transaction(db):
                db.execute("UPDATE troncons_virtuels SET debut_m=470 WHERE rowid=?", (second,))
                db.executemany("INSERT INTO troncons_virtuels(digue_id,debut_m,designation) VALUES(?,?,?)",
                               [(road, 900, "Rive"), (road, 1150, None), (road, 1400, "Pré"), (road, 1680, "Aval")])
            render("six", frame)
            render("ensemble", QgsRectangle(855000, 6495000, 885000, 6505000), [])
            project.clear()
            return results


def check_observations(demo, output):
    from gemapi_qgis.spatialite_operations import insert
    from gemapi_qgis.feature_details import geometry_details
    from uuid import uuid4

    with TemporaryDirectory(dir=output) as temp:
        path = Path(temp) / "prestations_demo.qgz"
        copyfile(demo / path.name, path)
        database = path.with_name("montagny.sqlite")
        copyfile(demo / database.name, database)
        project = QgsProject()
        assert project.read(str(path))
        names = ('points', 'lignes', 'polygones')
        layers = [project.mapLayersByName(f'Observations localisées ({name})')[0] for name in names]
        bounds = QgsRectangle(833430, 6508480, 833510, 6508540)
        keys = [str(uuid4()) for _ in layers]
        with closing(connect(database)) as db:
            db.actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 LIMIT 1").fetchone()
            parent, = db.execute("SELECT id FROM digues LIMIT 1").fetchone()
            with transaction(db):
                for key, wkt in zip(keys, ('POINT(833450 6508500)', 'LINESTRING(833455 6508495,833470 6508530)',
                                           'POLYGON((833480 6508500,833500 6508500,833490 6508530,833480 6508500))')):
                    insert(db, 'observations', dict(id=key, digue_id=parent, date_observation='2026-03-01',
                                                    geometry=db.execute('SELECT GeomFromText(?,2154)', (wkt,)).fetchone()[0]))
            for layer, key in zip(layers, keys):
                layer.reload()
                layer.updateExtents(True)
                assert layer.readOnly() and layer.flags() & QgsMapLayer.Identifiable
                rows = list(layer.getFeatures(QgsFeatureRequest(bounds)))
                assert [r['id'] for r in rows] == [key], (layer.name(), rows)
                assert layer.getFeature(rows[0].id())['id'] == key
                assert not list(layer.getFeatures(QgsFeatureRequest(QgsRectangle(1, 1, 2, 2))))
                assert geometry_details(db, ('observations', key))[0][1] == 'Dessin de l’observation'
            settings = QgsMapSettings()
            settings.setDestinationCrs(layers[0].crs())
            settings.setLayers(layers)
            settings.setExtent(bounds)
            settings.setOutputSize(QSize(800, 600))
            job = QgsMapRendererParallelJob(settings)
            job.start()
            job.waitForFinished()
            image = job.renderedImage()
            assert image.save(str(output / 'observations.png'))
            for start, end in ((170, 230), (245, 405), (495, 710)):
                assert any(image.pixelColor(x, y).name() == '#5253b8'
                           for x in range(start, end) for y in range(70, 550)), start
            with transaction(db):
                db.execute('UPDATE observations SET geom_points=NULL WHERE id=?', (keys[0],))
            layers[0].reload()
            assert not list(layers[0].getFeatures(QgsFeatureRequest(bounds)))
            assert geometry_details(db, ('observations', keys[0]))[0][1] == 'Patrimoine'
        project.clear()


def main():
    demo, missions, output = (Path(arg).resolve() for arg in sys.argv[1:])
    output.mkdir()
    app = QgsApplication([], True)
    app.initQgis()
    records = {"qgis": Qgis.QGIS_VERSION, "desktop": check(demo / "prestations_demo.qgz", output, "desktop")}
    check_observations(demo, output)
    records["urgences_trois_dimensions"] = check_urgency_dimensions(demo, output)
    records["troncons"] = check_sector_labels(demo, output)
    for label, zip_name in (
        ("terrain-complet", "montagny-terrain-926.zip"),
        ("terrain-selectif", "montagny-terrain-926-selectif.zip"),
    ):
        with TemporaryDirectory(dir=output) as name:
            folder = Path(name)
            with ZipFile(missions / zip_name) as archive:
                archive.extractall(folder)
            qgz, = folder.glob("*.qgz")
            records[label] = check(qgz, output, label, terrain=True)
    (output / "resultat.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
