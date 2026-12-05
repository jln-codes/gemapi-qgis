"""Recette Desktop Linux du ZIP dans un profil vierge et un projet déplacé."""
import argparse
from contextlib import closing
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import traceback
from zipfile import ZipFile


def run(iface, folder):
    from qgis.core import QgsApplication, QgsProject
    from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer
    from qgis.PyQt.QtWidgets import QApplication, QMessageBox
    from qgis.utils import plugins
    from gemapi_app.spatialite import connect
    project = QgsProject.instance()
    try:
        assert 'gemapi_app' in plugins
        assert project.crs().authid() == 'EPSG:3950'
        relations = project.relationManager().relations()
        assert len(relations) == 66 and all(r.isValid() for r in relations.values())
        layers = [l for l in project.mapLayers().values() if l.providerType() == 'spatialite']
        assert len(layers) == 25 and all(l.isValid() for l in layers)
        iface.mapCanvas().setRenderFlag(False)
        def feature(layer):
            return next(layer.getFeatures())
        def release(dialog):
            dialog.close()
            dialog.deleteLater()
            QCoreApplication.sendPostedEvents(dialog, QEvent.DeferredDelete)
        for name in ('ah_ouvrage', 'prestations-points', 'prestations_fiches','ah_sections_carte'):
            layer = project.mapLayersByName(name)[0]
            dialog = iface.getFeatureForm(layer, feature(layer))
            assert dialog.attributeForm()
            release(dialog)
        layer = project.mapLayersByName('ah')[0]
        iface.setActiveLayer(layer)
        original = feature(layer)
        assert layer.startEditing()
        editor = iface.getFeatureForm(layer, original)
        editor.attributeForm().changeAttribute('nom','Recette Desktop')
        assert editor.attributeForm().save()
        release(editor)
        layer.commitChanges()
        dbpath = Path(project.fileName()).parent / 'legacy.sqlite'
        with closing(connect(dbpath,'Contrôle indépendant',readonly=True)) as db:
            assert db.execute('SELECT nom FROM ah WHERE id=?',(original['id'],)).fetchone() == ('Recette Desktop',)
            assert not db.execute('PRAGMA foreign_key_check').fetchall()
        from gemapi_app.report_data import build_report_query, prepare_rows
        from gemapi_app.report_pdf import export_detailed_report
        from gemapi_app.photo_paths import resolve_photo
        plugin = plugins["gemapi_app"]
        with closing(connect(dbpath,"Photos",readonly=True)) as db:
            records = prepare_rows(db.executeSql(build_report_query({},include_geometry=True)))
        missing, present, shapes = [], 0, []
        for record in records:
            references = [record["photo_1"],record["photo_2"]]
            lost = [v for v in references if v and resolve_photo(v) is None]
            present += sum(bool(v and resolve_photo(v)) for v in references)
            if not lost:
                continue
            shapes.append((sum(bool(v) for v in references), len(lost)))
            missing.extend(lost)
            dialog = plugin.open_prestation(record["id"])
            for index, value in enumerate(references, 1):
                preview = getattr(dialog, f"photo{index}Preview")
                if value in lost:
                    assert preview.text() == "Photographie indisponible" and preview.toolTip() == value
                elif value:
                    assert dialog._photo_paths[index - 1].is_file()
                else:
                    assert preview.text() == "Aucune photographie"
            plugin._dispose_creation()
        assert present == 75 and len(set(missing)) == len(missing) == 10
        assert sorted(shapes) == sorted([(1,1)]*3 + [(2,2)]*2 + [(2,1)]*3)
        subset = [r for r in records if r["photo_1"] in missing or r["photo_2"] in missing]
        pdf = folder / "photos-incompletes.pdf"
        export_detailed_report(subset, pdf, include_photos=True, _shared_basemap=None)
        rendered = subprocess.check_output(["pdftotext","-layout",str(pdf),"-"],text=True)
        assert rendered.count("Photographie indisponible") == 10, rendered.count("Photographie indisponible")
        assert all(Path(ref).name in rendered for ref in missing)
        print("75 photos résolues, 10 absences attendues, 8 fiches du plugin et rendu PDF vérifiés",flush=True)
        details = 'PASS'
        print(QgsApplication.qgisSettingsDirPath(),len(layers),len(relations),details,flush=True)
    except Exception:
        details = traceback.format_exc()
        print(details,flush=True)
    (folder/'resultat').write_text(details)
    project.setDirty(False)
    timer = QTimer(iface.mainWindow())
    def confirm():
        d = QApplication.activeModalWidget()
        if isinstance(d,QMessageBox) and d.standardButtons() == (QMessageBox.Yes | QMessageBox.Cancel):
            d.button(QMessageBox.Yes).click()
    timer.timeout.connect(confirm)
    timer.start(150)
    QTimer.singleShot(0,iface.actionExit().trigger)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin',type=Path)
    parser.add_argument('demonstration',type=Path,help='ZIP de démonstration ou répertoire de travail local')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        profile=folder/'profiles/profiles/default'
        with ZipFile(args.plugin) as archive:
            archive.extractall(profile/'python/plugins')
        demo=folder/'Projet déplacé'
        if args.demonstration.is_dir():
            demo.mkdir()
            for name in ('prestations_demo.qgz','legacy.sqlite'):
                shutil.copyfile(args.demonstration/name,demo/name)
            pictures=demo/'photos'
            pictures.mkdir()
            for photo in (args.demonstration/'photos').glob('*.jpg'):
                shutil.copyfile(photo,pictures/photo.name)
        else:
            with ZipFile(args.demonstration) as archive:
                archive.extractall(folder)
            (folder/'GEMAPI-legacy').rename(demo)
        (profile/'QGIS').mkdir()
        (profile/'QGIS/QGIS3.ini').write_text('[gemapi_legacy]\nprofil=patrimoine\n[PythonPlugins]\ngemapi_app=true\n[core]\nconnection-pool-maximum-concurrent-connections=16\n')
        shutil.copyfile(__file__,folder/'recette.py')
        entry=folder/'demarrer.py'
        entry.write_text("import sys\nfrom pathlib import Path\nfrom qgis.utils import iface\n"
                         "from qgis.PyQt.QtCore import QTimer\n"+f"sys.path.insert(0,{temp!r})\n"+
                         f"from recette import run\nQTimer.singleShot(0,lambda:run(iface,Path({temp!r})))\n")
        env={k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','QGIS_PLUGINPATH','QGIS_CUSTOM_CONFIG_PATH')}
        subprocess.run(['qgis','--nologo','--noversioncheck','--profiles-path',str(folder/'profiles'),
                        '--project',str(demo/'prestations_demo.qgz'),'--code',str(entry)],cwd=folder,
                       env=env,check=True,timeout=300)
        result=(folder/'resultat').read_text()
        if result!='PASS':
            raise RuntimeError(result)


if __name__ == '__main__':
    main()
