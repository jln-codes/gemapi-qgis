"""Recette Desktop des coordonnées, des captures et des mesures sur trois territoires fictifs."""
import argparse
from contextlib import closing
from hashlib import md5
import json
from math import isclose
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
from zipfile import ZipFile

# Méridien central, origine de grille et quatre sommets transformés en amont avec GDAL/OSR.
# Le test confronte les clics géographiques à un rectangle métrique de 300 × 400 m.
WITNESSES = {
    2154: (700000, 6600000, [(3,46.5),(3.003911865558,46.499999933086),
                             (3.003912123971,46.503601731391),(3,46.503601798309)]),
    3946: (1700000,5200000, [(3,46),(3.003873132493,45.999999934370),
                             (3.003873383633,46.003598938321),(3,46.003599003955)]),
    3950: (1700000,9200000, [(3,50),(3.004184705755,49.999999924540),
                             (3.004185017963,50.003596413065),(3,50.003596488531)]),
}


def prepare(folder, srid):
    from model.generer import build
    from plugin.gemapi_qgis.spatialite import connect, transaction

    folder.mkdir(parents=True)
    (folder / "photos").mkdir()
    path = build(folder / "Patrimoine.sqlite", srid=srid)
    x, y, _ = WITNESSES[srid]
    zone = f"POLYGON(({x+200} {y-50},{x+500} {y-50},{x+500} {y+50},{x+200} {y+50},{x+200} {y-50}))"
    with closing(connect(path, "Recette")) as db, transaction(db):
        for table in ("ah","prestataires","techniciens"):
            db.execute(f"INSERT INTO {table}(nom) VALUES('Témoin')")
        db.execute("INSERT INTO systemes(date_debut,libelle) VALUES('2024-01-01','Système témoin')")
        db.execute("INSERT INTO cours_eau(nom,source,direction,geom) VALUES('Axe témoin','Synthétique',1,GeomFromText(?,?))",
                   (f"MULTILINESTRING(({x} {y},{x+1000} {y}))", srid))
        db.execute("INSERT INTO ah_stockage(date_debut,nom,ah_id,geom) SELECT '2024-01-01','Stockage témoin',id,GeomFromText(?,?) FROM ah",
                   (zone,srid))
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "tools/projet_qgis.py"), "--generer",
                    "--base", str(path), str(folder / "Territoire.qgz")], check=True)


def exercise(iface, folder, srid, *, database_name="Patrimoine.sqlite"):
    from qgis.PyQt.QtCore import QDate, Qt
    from qgis.core import (QgsCoordinateReferenceSystem, QgsDataSourceUri, QgsFeature, QgsGeometry, QgsLineSymbol, QgsPointXY,
                           QgsProject, QgsSettings, QgsVectorLayer, QgsVectorLayerUtils)
    from qgis.utils import plugins
    from gemapi_qgis import ah_sections, digues
    from gemapi_qgis.digitize import geometry_from_vertices
    from gemapi_qgis.patrimony_spatial import candidate_query, projected_fraction
    from gemapi_qgis.report_data import build_report_query, prepare_rows
    from gemapi_qgis.report_maps import location_layers
    from gemapi_qgis.report_pdf import export_detailed_report
    from gemapi_qgis.report_synthetic_portrait import export_synthetic_portrait_report, group_layers_and_extent
    from gemapi_qgis.session_data import business_table
    from gemapi_qgis.spatialite import connect, installed_srid, transaction

    x, y, positions = WITNESSES[srid]
    points = [QgsPointXY(*p) for p in positions]
    project, canvas = QgsProject.instance(), iface.mapCanvas()
    plugin = plugins["gemapi_qgis"]
    assert "profiles" in Path(sys.modules["gemapi_qgis"].__file__).parts
    QgsSettings().setValue("gemapi_qgis/local_author", "Recette SCR")
    storage = project.crs()
    path = folder / database_name
    assert installed_srid(plugin.session.connection()) == storage.postgisSrid() == srid
    assert path == plugin.session.connection().path
    display = QgsCoordinateReferenceSystem("EPSG:4326")
    original_axis = plugin.session.connection().execute("SELECT AsBinary(geom) FROM cours_eau").fetchone()
    project.setCrs(display)
    canvas.setDestinationCrs(display)
    snap = project.snappingConfig()
    snap.setEnabled(False)
    project.setSnappingConfig(snap)

    class Click:
        def __init__(self, point, button):
            self.mapPoint = lambda: point
            self.button = lambda: button

    def draw(tool, kind, vertices):
        assert tool is canvas.mapTool()
        for point in vertices:
            tool.canvasReleaseEvent(Click(point, Qt.LeftButton))
        if kind != "point":
            tool.canvasReleaseEvent(Click(vertices[-1], Qt.RightButton))

    def near(value, expected, tolerance=.001):
        assert isclose(value, expected, rel_tol=0, abs_tol=tolerance), (value,expected)

    def layer(table):
        return next(v for v in project.mapLayers().values()
                    if v.providerType() == "spatialite" and business_table(QgsDataSourceUri(v.source())) == table)

    with closing(connect(path, "Contrôle indépendant")) as db:
        def row(sql, args=()):
            return db.execute(sql,args).fetchone()

        assert row("SELECT AsBinary(geom) FROM cours_eau") == original_axis
        polygon = geometry_from_vertices("polygon",points,display,storage)
        assert polygon.convertToMultiType()
        for table in ("contour_administratif", "bassin_hydrographique", "milieux_naturels"):
            vector = layer(table)
            assert vector.startEditing()
            attrs = {vector.fields().indexOf("nom"): "Site témoin"} if table == "milieux_naturels" else {}
            f = QgsVectorLayerUtils.createFeature(vector,polygon,attrs)
            assert vector.addFeature(f) and vector.commitChanges(), vector.commitErrors()
            actual, area = row(f"SELECT ST_SRID(geom), ST_Area(geom) FROM {table}")
            assert actual == srid
            near(area,120000,.01)

        for table, kind, vertices in (("ouvrages_particuliers","point",points[1:2]), ("cheminements","line",points[::2]),
                                      ("vegetation","polygon",points)):
            form = plugin.open_linked(table)
            form.name.setText(table)
            form.classification.setCurrentIndex(1)
            form.parent_kind.setCurrentIndex(form.parent_kind.findData("milieux_naturels"))
            form.parent_object.setCurrentIndex(1)
            form.kind.setCurrentIndex(form.kind.findData(kind))
            form.draw.click()
            draw(form.capture.tool,kind,vertices)
            form.save()
            assert plugin.linked_dialog is None, form.status.text()
            form = plugin.open_linked(table,form.uid)
            form.name.setText(table + " vérifié")
            if kind == "point":
                form.draw.click()
                draw(form.capture.tool,kind,points[2:3])
            form.save()
            assert plugin.linked_dialog is None, form.status.text()
            actual, version, minx, maxy, length, area = row(
                f"SELECT ST_SRID(geometry),version,MbrMinX(geometry),MbrMaxY(geometry),"
                f"ST_Length(geometry),ST_Area(geometry) FROM {table}")
            assert (actual, version) == (srid,2)
            near(minx,x+300 if kind == "point" else x)
            near(maxy,y+400)
            if kind == "line":
                near(length,500)
            if kind == "polygon":
                near(area,120000,.01)

        ah, = row("SELECT id FROM ah")
        anchor = layer("ah")
        proposal = ah_sections.open_candidates(iface,anchor,ah)
        assert proposal and proposal.crs() == storage
        feature = next(proposal.getFeatures())
        near(feature["debut_fraction"],.2)
        near(feature["fin_fraction"],.5)
        near(feature.geometry().length(),300)
        near(canvas.extent().center().x(),3,.02)
        project.removeMapLayer(proposal.id())
        section = ah_sections.dispatch(iface,"create",anchor.id(),ah)
        section.courseCombo.setCurrentIndex(1)
        dike = digues.create(iface)
        dike.name.setText("Digue témoin")
        dike.system.setCurrentIndex(1)
        dike.course.setCurrentIndex(1)
        for dialog in (dike,section):
            dialog.start.setValue(.1)
            dialog.end.setValue(.4)
            dialog.preview()
            assert dialog.signature, dialog.status.text()
            dialog.save()
            assert dialog.result() == dialog.Accepted, dialog.status.text()
        signature = md5(row("SELECT lower(AsEWKB(geom)) FROM cours_eau")[0].encode("ascii")).hexdigest()
        assert signature == row("SELECT signature FROM _axes")[0]
        for table, field in (("ah_sections","geom_cours_eau_signature"),("digues_reperes","geom_riviere_signature")):
            actual, revision, digest, start, end, size = row(
                f"SELECT ST_SRID(geom_reference),revision_validation,{field},X(StartPoint(geom_reference)),"
                f"X(EndPoint(geom_reference)),ST_Length(geom_reference) FROM {table}")
            assert (actual,revision,digest) == (srid,1,signature)
            near(start,x+100)
            near(end,x+400)
            near(size,300)
        with transaction(db):
            db.execute("INSERT INTO parties_physiques(date_debut,type_partie_id,digue_id,geometry_reperage) "
                       "SELECT '2024-01-01','TALUS',digue_id,geom_reference FROM digues_reperes")
        axis_wkt, = row("SELECT AsText(geometry_reperage) FROM parties_physiques")
        station = QgsGeometry.fromWkt(f"POINT({x+250} {y+25})")
        near(projected_fraction(QgsGeometry.fromWkt(axis_wkt),station),.5)
        # Revalider sur un second tracé en conservant le cliché jusqu’à confirmation.
        with transaction(db):
            db.execute("UPDATE cours_eau SET geom=ST_Translate(geom,0,10,0)")
            db.execute("UPDATE cours_eau SET direction=1")
        assert signature != row("SELECT signature FROM _axes")[0]
        for table, view, action in (("ah_sections","ah_sections_carte","edit"),
                                   ("digues_reperes","digues_carte","revalidate")):
            # La carte des digues expose la clé du tracé physique ; la section garde sa propre clé.
            identifier, = row(f"SELECT id FROM {view}")
            old_y, = row(f"SELECT Y(StartPoint(geom_reference)) FROM {table}")
            near(old_y,y)
            dialog = (ah_sections if table == "ah_sections" else digues).dispatch(
                iface,action,layer(view).id(),identifier)
            assert dialog is not None, (view, identifier, action)
            dialog.preview()
            assert dialog.signature, dialog.status.text()
            dialog.save()
            assert dialog.result() == dialog.Accepted, dialog.status.text()
            revision, new_y = row(f"SELECT revision_validation,Y(StartPoint(geom_reference)) FROM {table}")
            assert revision == 2
            near(new_y,y+10)

        witness = f"POINT({x+250} {y+410})"
        for radius, expected in ((399.99, False),(400.01,True)):
            assert any(r[0]=="cours_eau" for r in db.execute(candidate_query(witness,radius))) == expected

        plugin.show_creation()
        form = plugin.creation
        for combo in (form.typeCombo,form.prestataireCombo,form.statutCombo,form.technicienCombo):
            combo.setCurrentIndex(1)
        form.intituleEdit.setText("Contrôle métrique")
        form.debutDate.setDate(QDate(2026,1,1))
        form.finDate.setDate(QDate(2026,1,2))
        site, = row("SELECT id FROM milieux_naturels")
        form._begin_capture("line")
        draw(form._capture.tool,"line",points[::2])
        form._add_selection("milieux_naturels",(site,),"Site témoin")
        form._save()
        assert form._save_completed, form.statusLabel.text()
        uid, actual, length = row("SELECT id,ST_SRID(geom),longueur_m FROM prestations")
        assert actual == srid
        near(length,500)
        plugin.open_prestation(uid)
        form = plugin.creation
        form._begin_capture("polygon")
        draw(form._capture.tool,"polygon",points)
        form._save()
        assert form._save_completed, form.statusLabel.text()
        actual, area, hectares = row("SELECT ST_SRID(geom),surface_m2,surface_ha FROM prestations")
        assert actual == srid
        near(area,120000,.01)
        near(hectares,12)

        records = json.loads(json.dumps(prepare_rows(db.execute(build_report_query({},True)).fetchall())))
        assert records[0]["storage_srid"] == srid
        detailed, extent, _ = location_layers(records[0])
        grouped, grouped_extent = group_layers_and_extent(records)
        assert all(v.crs()==storage for v in detailed + grouped)
        for bounds in (extent,grouped_extent):
            assert bounds.contains(QgsPointXY(x+150,y+200))
        background = QgsVectorLayer("LineString?crs=EPSG:4326","Diagonale témoin WGS84","memory")
        control = QgsFeature(background.fields())
        control.setGeometry(QgsGeometry.fromPolylineXY([points[1],points[3]]))
        assert background.dataProvider().addFeatures([control])[0]
        background.updateExtents()
        background.renderer().setSymbol(QgsLineSymbol.createSimple({"line_color":"0,70,200","line_width":"0.8"}))
        export_detailed_report(records,folder / "Fiche.pdf",export_dpi=120,_shared_basemap=background)
        export_synthetic_portrait_report(records,{},folder / "Registre.pdf",basemap_layer=background)
        for filename in ("Fiche.pdf", "Registre.pdf"):
            assert (folder / filename).stat().st_size > 5000
        # Un deuxième changement d’affichage doit laisser les données déjà enregistrées intactes.
        before = row("SELECT AsBinary(geom),surface_m2,date_modification FROM prestations")
        project.setCrs(storage)
        canvas.setDestinationCrs(storage)
        assert before == row("SELECT AsBinary(geom),surface_m2,date_modification FROM prestations")
        project.setCrs(display)
        canvas.setDestinationCrs(display)
        assert project.crs() == display and installed_srid(db) == srid
        assert row("PRAGMA integrity_check") == ("ok",) and not db.execute("PRAGMA foreign_key_check").fetchall()
        assert row("SELECT count(*) FROM _ecriture") == (0,)


def run(iface, folder, srid, result):
    from qgis.PyQt.QtCore import QTimer
    from qgis.core import QgsProject
    try:
        exercise(iface,folder,srid)
        result.write_text("OK")
    except Exception:
        result.write_text(traceback.format_exc())
    finally:
        iface.mapCanvas().stopRendering()
        QgsProject.instance().setDirty(False)
        QTimer.singleShot(0,iface.actionExit().trigger)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zip",type=Path)
    cli.add_argument("sortie",type=Path)
    cli.add_argument("--srid",type=int,choices=WITNESSES,action="append")
    args = cli.parse_args()
    output = args.sortie.resolve()
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
    for srid in args.srid or WITNESSES:
        folder = output / str(srid)
        prepare(folder,srid)
        with tempfile.TemporaryDirectory(dir=output) as temp:
            work = Path(temp)
            profile = work / "profiles/default"
            with ZipFile(args.zip) as package:
                package.extractall(profile / "python/plugins")
            (profile / "QGIS").mkdir()
            (profile / "QGIS/QGIS3.ini").write_text("[PythonPlugins]\ngemapi_qgis=true\n[proxy]\nproxyEnabled=true\n"
                                                    "proxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n")
            result = work / "result"
            entry = work / "recette.py"
            entry.write_text("import sys\nfrom pathlib import Path\nfrom qgis.utils import iface\n"
                             "from qgis.PyQt.QtCore import QTimer\n"
                             f"sys.path.insert(0,{str(Path(__file__).resolve().parent)!r})\n"
                             "from test_storage_crs_desktop import run\n"
                             f"QTimer.singleShot(0,lambda:run(iface,Path({str(folder)!r}),{srid},Path({str(result)!r})))\n")
            env = os.environ.copy()
            env.pop("PYTHONPATH",None)
            try:
                subprocess.run(["qgis","--nologo","--noversioncheck","--profiles-path",temp,"--project",
                                str(folder/"Territoire.qgz"),"--code",str(entry)], cwd=work,env=env,timeout=150,check=True)
            finally:
                if result.exists() and result.read_text() != "OK":
                    raise RuntimeError(result.read_text())
            assert result.read_text() == "OK"
            print(f"EPSG:{srid} · parcours Desktop, coordonnées, mesures, références et deux PDF vérifiés",flush=True)


if __name__ == "__main__":
    main()
