"""Targeted Windows Desktop qualification on fictional, isolated projects.

Run with the QGIS Python environment. Pass the test ZIP, an empty local output
directory, and an explicitly authorized mapped network directory. No real data.
"""
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback
from zipfile import ZipFile
from contextlib import closing


def launch():
    import argparse
    from uuid import uuid4
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('network', type=Path)
    cli.add_argument('--qgis', type=Path, required=True)
    args = cli.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    profile_root = output / 'profiles'
    profile = profile_root / 'profiles/default'
    plugins = profile / 'python/plugins'
    with ZipFile(args.archive) as z:
        z.extractall(plugins)
        package = next(n.split('/')[0] for n in z.namelist() if n.endswith('/metadata.txt'))
        import runpy
        storage = runpy.run_path(str(plugins/package/'demo_storage.py'))
        local = output / 'Montagny espace été Ω # %'
        local.mkdir()
        storage['extract_payload'](z.read(package+'/resources/montagny.tar.xz'), local)
    network = args.network / ('GEMAPI-WINDOWS-01B-' + uuid4().hex)
    shutil.copytree(local, network)
    assert network.resolve().drive.startswith('\\\\'), 'A real Windows share is required'
    (profile/'QGIS').mkdir()
    (profile/'QGIS/QGIS3.ini').write_text('[PythonPlugins]\n'+package+'=true\n', encoding='utf-8')
    env = dict(os.environ, GEMAPI_WINDOWS_OUTPUT=str(output), GEMAPI_WINDOWS_PACKAGE=package,
               GEMAPI_WINDOWS_NETWORK=str(network), GEMAPI_WINDOWS_LOCAL=str(local),
               GEMAPI_WINDOWS_PYTHON=sys.executable)
    subprocess.run([str(args.qgis), '--nologo', '--noversioncheck', '--profiles-path', str(profile_root),
                    '--code', str(Path(__file__).resolve())], env=env, timeout=600, check=True)
    assert (output/'result.json').is_file(), 'Desktop did not finish; inspect local failure.txt'


def desktop():
    from qgis.core import QgsProject, QgsDataSourceUri, Qgis
    from qgis.PyQt.QtCore import QTimer
    from qgis.PyQt.QtTest import QTest
    from qgis.PyQt.QtWidgets import QTabWidget, QApplication
    from qgis import utils
    from qgis.utils import iface
    output = Path(os.environ['GEMAPI_WINDOWS_OUTPUT'])
    package = os.environ['GEMAPI_WINDOWS_PACKAGE']
    module = lambda name: importlib.import_module(package+'.'+name)
    report = {'qgis': Qgis.QGIS_VERSION, 'package': package, 'cases': []}

    def stage(value):
        (output/'stage.txt').write_text(value, encoding='utf-8')

    def watch():
        dialogs = [w for w in QApplication.topLevelWidgets() if w.isVisible() and w.isModal()]
        (output/'modal.txt').write_text('\n'.join(w.windowTitle() for w in dialogs), encoding='utf-8')

    desktop.monitor = QTimer(iface.mainWindow())
    desktop.monitor.timeout.connect(watch)
    desktop.monitor.start(1000)

    def run():
        project = QgsProject.instance()
        try:
            if package not in utils.plugins:
                assert utils.loadPlugin(package) and utils.startPlugin(package)
            for label, root in [('local', Path(os.environ['GEMAPI_WINDOWS_LOCAL'])),
                                ('mapped', Path(os.environ['GEMAPI_WINDOWS_NETWORK'])),
                                ('UNC', Path(os.environ['GEMAPI_WINDOWS_NETWORK']).resolve())]:
                case = {'location': label}
                stage(label+' read project')
                qgz = root/'prestations_demo.qgz'
                from hashlib import sha256
                before = sha256(qgz.read_bytes()).hexdigest()
                assert project.read(str(qgz))
                QTest.qWait(500)
                context = module('project_context').current(project)
                stage(label+' layers and forms')
                assert context.path == (root/'montagny.sqlite').resolve(), context.reason
                layers = [l for l in project.mapLayers().values() if l.providerType() == 'spatialite']
                assert layers and all(l.isValid() for l in layers)
                case['layers'] = len(layers)
                forms = []
                for table in ('digues', 'qgis_desordres_effectifs_points', 'qgis_prestations_fiches'):
                    layer = next(l for l in layers if QgsDataSourceUri(l.source()).table() == table)
                    feature = next(layer.getFeatures())
                    dialog = iface.getFeatureForm(layer, feature)
                    dialog.show()
                    QTest.qWait(300)
                    for tabs in dialog.findChildren(QTabWidget):
                        for index in range(tabs.count()):
                            if 'Photograph' in tabs.tabText(index):
                                tabs.setCurrentIndex(index)
                                QTest.qWait(300)
                    dialog.grab().save(str(output/(label+'-'+table+'.png')))
                    dialog.close()
                    dialog.deleteLater()
                    QTest.qWait(100)
                    forms.append(table)
                case['forms'] = forms
                sp = module('spatialite')
                stage(label+' photos and transactions')
                with closing(sp.connect(context.path, readonly=True)) as db:
                    actor, = db.execute('SELECT id FROM techniciens WHERE actif=1 LIMIT 1').fetchone()
                    references = [r for r, in db.execute('SELECT storage_key FROM photos') if r]
                    available = [r for r in references if module('photo_paths').resolve_reference(root, r)]
                    assert available
                    assert module('photo_paths').project_root() == root.resolve()
                    case['photos_available'] = len(available)
                with closing(sp.connect(context.path, actor)) as db:
                    key, original = db.execute('SELECT id,designation FROM prestations LIMIT 1').fetchone()
                    try:
                        with sp.transaction(db):
                            db.execute("UPDATE prestations SET designation='Rollback fictif' WHERE id=?", (key,))
                            raise RuntimeError('intentional rollback')
                    except RuntimeError:
                        pass
                    assert db.execute('SELECT designation FROM prestations WHERE id=?',(key,)).fetchone() == (original,)
                    with sp.transaction(db):
                        db.execute('UPDATE prestations SET designation=? WHERE id=?', (original,key))
                project.clear()
                with closing(sp.connect(context.path, readonly=True)) as db:
                    assert not db.execute('SELECT * FROM _ecriture').fetchall()
                    assert not db.execute('PRAGMA foreign_key_check').fetchall()
                    assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
                case['transactions'] = 'commit, rollback, independent reopen OK'
                # Prepare and return a format-16 mission through the installed modules.
                terrain, receipt = module('terrain.package').prepare(context.path, root, root/('mission-'+label), actor)
                stage(label+' terrain return')
                assert module('terrain.package').mobile_header(terrain)[4] == 16
                plan = module('terrain.transfer').preview(context.path, root, terrain, receipt)
                assert not (plan.errors or plan.conflicts), plan.summary()
                module('terrain.transfer').integrate(context.path, root, terrain, receipt, actor, plan)
                case['terrain'] = 'format 16 prepare, preview, integrate OK (unchanged mission)'
                assert project.read(str(qgz))
                assert module('project_context').current(project).path == context.path
                assert sha256(qgz.read_bytes()).hexdigest() == before
                case['reopen'] = True
                report['cases'].append(case)
                (output/'progress.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
            # One representative detailed PDF reads the network project and photos.
            data = module('report_data')
            with closing(sp.connect(context.path, readonly=True)) as db:
                sql = data.build_report_query({}, include_geometry=True)
                records = data.prepare_rows(db.execute(sql).fetchall())[:1]
            request = output/'report.json'
            request.write_text(json.dumps({'records':records, 'report_kind':'detailed', 'map_background':'sans'}), encoding='utf-8')
            worker = Path(module('report_worker').__file__)
            pdf = output/'representative.pdf'
            result = subprocess.run([os.environ['GEMAPI_WINDOWS_PYTHON'], str(worker), str(request), str(pdf)],
                                    capture_output=True, text=True, timeout=120,
                                    env=dict(os.environ, GEMAPI_QGIS_PROJECT_FILE=str(qgz)))
            (output/'pdf.log').write_text(result.stdout+'\n'+result.stderr, encoding='utf-8')
            assert result.returncode == 0 and pdf.stat().st_size > 1000
            report['pdf_bytes'] = pdf.stat().st_size
            (output/'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        except Exception:
            (output/'failure.txt').write_text(traceback.format_exc(), encoding='utf-8')
        finally:
            project.setDirty(False)
            project.clear()
            QTimer.singleShot(100, iface.actionExit().trigger)

    QTimer.singleShot(3000, run)


if os.environ.get('GEMAPI_WINDOWS_OUTPUT'):
    desktop()
elif __name__ == '__main__':
    launch()
