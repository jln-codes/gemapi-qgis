"""Parcours Qt réels du ZIP Desktop sur une copie déplacée de Montagny."""
from contextlib import closing
import gc
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import traceback
from unittest.mock import patch
from zipfile import ZipFile
from time import perf_counter
from uuid import uuid4

from qgis.PyQt import sip
from qgis.PyQt.QtCore import QCoreApplication, QEvent, QDate, QTimer, Qt
from qgis.PyQt.QtWidgets import QApplication, QMainWindow, QMessageBox, QPushButton, QTabWidget, QWidget
from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, Qgis
from qgis.gui import QgsAttributeEditorContext, QgsMapCanvas, QgsMessageBar


class Interface:
    def __init__(self):
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas(self.window)
        self.window.setCentralWidget(self.canvas)
        self.bar = QgsMessageBar(self.window)

    def mainWindow(self):
        return self.window

    def mapCanvas(self):
        return self.canvas

    def messageBar(self):
        return self.bar


def fill(form):
    for combo in (form.typeCombo, form.prestataireCombo, form.statutCombo, form.technicienCombo):
        if not combo.currentData():
            combo.setCurrentIndex(1)
        assert combo.currentData(), form.statusLabel.text()
    form.intituleEdit.setText("Recette fictive 914")


def probe(folder, output, app):
    from gemapi_qgis import plugin
    from gemapi_qgis.association_picker import ObjectPicker
    from gemapi_qgis.associations import linked_sources, linked_contributors
    from gemapi_qgis.feature_details import associated_html
    from gemapi_qgis.form_relations import Relations, request_equal
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.spatialite import connect, transaction
    from gemapi_qgis.surveillance import SurveillanceDialog, _dialogs
    assert Path(plugin.__file__).resolve().is_relative_to((folder.parent/"profil/python/plugins").resolve()), plugin.__file__
    assert 34400 <= Qgis.QGIS_VERSION_INT < 34500, Qgis.QGIS_VERSION
    project = QgsProject.instance()
    assert project.read(str(folder/'prestations_demo.qgz'))
    layers = [layer for layer in project.mapLayers().values() if layer.providerType() in ("spatialite", "virtual")]
    from gemapi_qgis.spatialite import EDITION
    assert len(layers) == (74 if EDITION == "gemapi" else 71) and all(layer.isValid() for layer in layers)
    iface = Interface()
    iface.canvas.setDestinationCrs(project.crs())
    tool = plugin.SigMilieuxUX(iface)
    # Le banc ne charge pas le panneau d’accueil de l’application hôte.
    tool._home_after_save = lambda: None
    plugin._active_plugin = tool
    errors = []
    def qt_error(kind, error, tb):
        traceback.print_exception(kind, error, tb)
        errors.append(str(error))
    sys.excepthook = qt_error

    def choose(action):
        def respond():
            widget = QApplication.activeModalWidget()
            try:
                action(widget)
            except Exception:
                errors.append(traceback.format_exc())
                if widget:
                    widget.reject()
        QTimer.singleShot(0, respond)

    def save(form):
        assert not errors, errors
        assert form.saveButton.isEnabled(), form.statusLabel.text()
        print("Enregistrement", form.mode, form.sources.mode, len(form.sources.selected), flush=True)
        form.saveButton.click()
        app.processEvents()
        assert form._save_completed, form.statusLabel.text()
        return form.saved_prestation_id

    with closing(connect(folder/'montagny.sqlite', readonly=True)) as reader:
        info = {'qgis': Qgis.QGIS_VERSION, 'moteurs': reader.execute(
            'SELECT sqlite_version(),spatialite_version(),geos_version()').fetchone()}
        print(info, flush=True)
        actor, = reader.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
        set_local_author(reader.path, actor)
        parent, = reader.execute("""SELECT patrimoine_id FROM v_prestations_objets
                                GROUP BY prestation_id HAVING count(*)=4""").fetchone()
        disorders_in_scope = [str(uuid4()), str(uuid4())]
        outside = str(uuid4())
        with closing(connect(folder/'montagny.sqlite', actor)) as writer, transaction(writer):
            other, = writer.execute('SELECT id FROM digues WHERE id<>? ORDER BY id LIMIT 1', (parent,)).fetchone()
            writer.executemany("""INSERT INTO desordres(id,digue_id,designation,date_debut,geom_points)
                SELECT ?,id,?,'2026-01-01',CastToMultiPoint(ST_Centroid(geom)) FROM digues WHERE id=?""",
                [(key, 'Désordre dans la filiation', parent) for key in disorders_in_scope]
                + [(outside, 'Désordre hors filiation', other)])
        layer = next(layer for layer in layers if QgsDataSourceUri(layer.source()).table() == 'digues')
        feature = next(layer.getFeatures(request_equal('id', parent)))
        # Le banc sans QGIS Desktop utilise un conteneur Qt. Les fiches
        # QgsAttributeForm sont exercées séparément dans l'application hôte.
        native = QWidget(iface.window)
        native.layer = lambda: layer
        native.feature = lambda: feature
        native.mode = lambda: QgsAttributeEditorContext.SingleEditMode
        tabs = QTabWidget(iface.window)
        relations = Relations(native, 'digues', tabs)
        tabs.addTab(relations, 'Relations')
        relations.family.setCurrentIndex(relations.family.findData('prestations'))
        assert relations.create.isEnabled()
        with patch('qgis.utils.iface', iface):
            relations.create.click()
        assert tool.creation and tool.creation._associations() == [('digues', parent)], errors
        form = tool.creation
        fill(form)
        panel = form.sources
        panel.combo.setCurrentIndex(panel.LINKED)

        def select_all(picker):
            assert isinstance(picker, ObjectPicker)
            assert picker.tree.topLevelItemCount() >= 3
            for i in range(picker.tree.topLevelItemCount()):
                group = picker.tree.topLevelItem(i)
                for j in range(group.childCount()):
                    if group.child(j).data(0, Qt.UserRole)[0] != 'desordres':
                        group.child(j).setCheckState(2, Qt.Checked)
            picker.search.setText("sans résultat")
            assert len(picker.selected) == 4
            picker.search.clear()
            picker.grab().save(str(output/'selection.png'))
            picker.accept()

        choose(select_all)
        panel.choose.click()
        assert not errors, errors
        assert len(panel.selected) == 4 and not form.pointButton.isEnabled()
        panel.preview.click()
        assert "Mixte" in panel.measures.text() and "m²" in panel.measures.text(), form.statusLabel.text()
        assert reader.execute("SELECT count(*) FROM prestations").fetchone() == (100,)
        form.resize(940, 780)
        app.processEvents()
        form.formScroll.ensureWidgetVisible(panel)
        form.grab().save(str(output/'mixte.png'))
        form.photos.add_files([next((folder/'photos').glob('*.jpg'))])
        uid = save(form)
        assert len(linked_sources(reader, uid)) == 4
        ref, = reader.execute("SELECT storage_key FROM photos WHERE prestation_id=?", (uid,)).fetchone()
        assert (folder/ref).is_file()
        lookup = "SELECT geom,nombre_points,longueur_m,surface_m2 FROM prestations_carte WHERE id=?"
        saved = reader.execute(lookup, (uid,)).fetchone()
        assert all(v is not None for v in saved)
        assert reader.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?", (uid,)).fetchone() == ("ASSOCIATIONS",None,None,None)
        maps = [layer for layer in layers if QgsDataSourceUri(layer.source()).table().startswith('qgis_prestations_carte_')]
        assert len(maps) == 3
        for layer in maps:
            assert any(str(f['id']) == uid for f in layer.getFeatures())
            assert plugin.dispatch_map_edit(iface, layer.id(), uid) is form
        assert form.current_prestation_id == uid
        assert set(panel.selected) == set(linked_sources(reader, uid))
        assert all(key in associated_html(reader, 'prestations', uid) for _, key in panel.selected)
        panel.preview.click()
        assert not form._save_completed and "Mixte" in panel.measures.text()
        form.descriptionEdit.setPlainText("Attribut uniquement")
        assert save(form) == uid
        assert reader.execute(lookup, (uid,)).fetchone() == saved
        tool.open_prestation(uid)
        # Changement de mode sans effacement, puis retour au mode associatif.
        panel.combo.setCurrentIndex(panel.PARENT)
        assert len(panel.selected) == 4 and not panel.contributors
        panel.combo.setCurrentIndex(panel.LINKED)
        assert panel.contributors == set(panel.selected)

        def disorders(picker):
            assert isinstance(picker, ObjectPicker)
            picker.archived.setChecked(True)
            picker.all_dates.setChecked(True)
            assert ('desordres', outside) not in picker.items
            choices = [picker.items['desordres', key] for key in disorders_in_scope]
            choices[0].setCheckState(2, Qt.Checked)
            assert choices[0].checkState(2) == Qt.Checked and len(picker.contributors) == 5
            for key, item in picker.items.items():
                if key[0] != 'desordres':
                    item.setCheckState(2, Qt.Unchecked)
            for item in choices:
                item.setCheckState(2, Qt.Checked)
            assert len(picker.selected) == 6 and len(picker.contributors) == 2
            picker.accept()

        choose(disorders)
        panel.choose.click()
        assert save(form) == uid
        assert len(linked_sources(reader, uid)) == 6
        assert all(key in associated_html(reader, 'prestations', uid) for _, key in linked_sources(reader, uid))
        assert {k[0] for k in linked_contributors(reader, uid)} == {'desordres'}
        tool.open_prestation(uid)
        while panel.tree.topLevelItemCount():
            panel.tree.setCurrentItem(panel.tree.topLevelItem(0).child(0))
            assert panel.remove.isEnabled()
            panel.remove.click()
        assert not form.saveButton.isEnabled()
        panel.combo.setCurrentIndex(panel.PARENT)
        panel.preview.click()
        assert panel.measures.text(), form.statusLabel.text()
        form.selectedList.setCurrentRow(0)
        form.removeButton.click()
        assert not panel.measures.text() and not form.saveButton.isEnabled()
        form.select_principal(('digues', parent))
        assert save(form) == uid
        assert not linked_sources(reader, uid)
        tool.open_creation_from_parent(('digues', parent))
        fill(form)
        panel.combo.setCurrentIndex(panel.LINKED)

        def one_component(picker):
            i = next(i for i in range(picker.tree.topLevelItemCount())
                     if picker.tree.topLevelItem(i).child(0).data(0, Qt.UserRole)[0] == 'equipements_mesure')
            picker.tree.topLevelItem(i).child(0).setCheckState(2, Qt.Checked)
            picker.accept()

        choose(one_component)
        panel.choose.click()
        assert not errors, errors
        key, = panel.selected
        details = associated_html(reader, *key)
        assert 'Composant secondaire (1)' in details and 'Rôle contributif' in details
        choose(lambda box: box.button(QMessageBox.Yes).click())
        panel.direct.click()
        assert form._associations() == [key] and not panel.selected
        single = save(form)
        assert single in associated_html(reader, *key)
        assert not linked_sources(reader, single)
        disorder, = reader.execute('SELECT id FROM desordres WHERE date_fin IS NOT NULL LIMIT 1').fetchone()
        anchor = next(layer for layer in layers if QgsDataSourceUri(layer.source()).table() == 'desordres')
        editor = SurveillanceDialog(iface, anchor, 'desordres', uid=disorder)
        editor.show()
        editor.tabs.setCurrentWidget(editor.associations_tab)
        editor.associations_tab.findChild(QPushButton).click()
        assert set(panel.selected) == {('desordres', disorder)}, editor.message.text()
        fill(form)
        from_surveillance = save(form)
        assert from_surveillance in associated_html(reader, 'desordres', disorder)
        assert disorder in associated_html(reader, 'prestations', from_surveillance)
        editor.close()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        assert editor not in _dialogs
        # Recette de filtrage du prototype, sur une copie de travail uniquement.
        with closing(connect(folder/'montagny.sqlite', actor)) as writer, transaction(writer):
            ids = [str(uuid4()) for _ in range(300)]
            writer.executemany("""INSERT INTO desordres(id,digue_id,designation,date_debut,geom_points)
                SELECT ?,id,?,?,CastToMultiPoint(ST_Centroid(geom)) FROM digues WHERE id=?""",
                ((key, f'Essai temporel {n:03}',
                  '2026-12-07' if n < 4 else '2026-12-15' if n < 13 else '2018-01-01', parent)
                 for n, key in enumerate(ids)))
        tool.open_creation_from_parent(('digues', parent))
        fill(form)
        form.debutDate.setDate(QDate(2026, 12, 15))
        form.finDate.setDate(QDate(2026, 12, 17))
        form.preselect_disorder(ids[-1], ('digues', parent))
        before = form._snapshot()

        def dates(picker):
            def count():
                return sum(not picker.items['desordres', key].isHidden() for key in ids)
            assert picker.start.date() == QDate(2026, 12, 8)
            assert picker.end.date() == QDate(2026, 12, 24)
            assert not picker.components.isChecked()
            assert count() == 10, count()
            picker.start.setDate(QDate(2026, 12, 7))
            assert count() == 14
            picker.start.setDate(QDate(2026, 12, 8))
            picker.undated.click()
            assert count() == 10
            picker.all_dates.click()
            assert count() == 300
            picker.all_dates.click()
            picker.start.setDate(QDate(2018, 1, 1))
            picker.end.setDate(QDate(2018, 1, 1))
            assert count() == 287
            picker.items['desordres', ids[-2]].setCheckState(0, Qt.Checked)
            picker.start.setDate(QDate(2026, 12, 8))
            picker.end.setDate(QDate(2026, 12, 24))
            assert count() == 11
            assert len(picker.selected) == 2 and not picker.contributors
            picker.grab().save(str(output/'periode.png'))
            picker.reject()

        start = perf_counter()
        choose(dates)
        panel.choose.click()
        info['filtre_300_ms'] = round((perf_counter() - start) * 1000)
        assert not errors, errors
        assert form._snapshot() == before
        with_ids = save(form)
        assert set(linked_sources(reader, with_ids)) == {('desordres', ids[-1])}
        assert not linked_contributors(reader, with_ids)
        assert reader.execute("SELECT mode,geom,origine_mesures,capture_le FROM prestations WHERE id=?", (with_ids,)).fetchone() == (
            "PARENT",None,None,None)
        info['desordres'] = reader.execute("SELECT count(*) FROM desordres").fetchone()[0]
        assert info['desordres'] >= 300
        assert not reader.execute("SELECT * FROM _ecriture").fetchall()
        assert not reader.execute("PRAGMA foreign_key_check").fetchall()
        assert reader.execute("PRAGMA integrity_check").fetchall() == [('ok',)]
        info['prestations'] = reader.execute("SELECT count(*) FROM prestations").fetchone()[0]
        assert info['prestations'] == 104
        assert not errors, errors
    plugin._active_plugin = None
    tool._release_forms()
    tool.session.close()
    app.processEvents()
    sip.delete(iface.window)
    print(json.dumps(info, ensure_ascii=False))
    (output/'formulaires.json').write_text(json.dumps(info, ensure_ascii=False), encoding='utf-8')


def qualify(archive, demo, output, work=None):
    output.mkdir(exist_ok=True, parents=True)
    # Le fournisseur SpatiaLite peut conserver un verrou sur Windows jusqu’à
    # la fin du processus QGIS. Le parent possède et retire le dossier de travail.
    if work is None:
        with TemporaryDirectory() as work:
            subprocess.run([sys.executable, "-u", "-X", "faulthandler", __file__, archive, demo, output, work], check=True)
        return
    profile = work/'profil'
    plugins = profile/'python/plugins'
    with ZipFile(archive) as package:
        package.extractall(plugins)
    folder = work/'Montagny déplacé'
    shutil.copytree(demo, folder)
    app = QgsApplication([], True, str(profile))
    app.initQgis()
    sys.path.insert(0, str(plugins))
    if sys.platform == 'win32':
        from qgis.PyQt.QtGui import QFont
        app.setFont(QFont('Arial', 10))
    try:
        probe(folder, output, app)
    except Exception:
        failure = traceback.format_exc()
        print(failure, file=sys.stderr)
    else:
        failure = None
    finally:
        sys.excepthook = sys.__excepthook__
        QgsProject.instance().clear()
        app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        gc.collect()
        app.exitQgis()
        sip.delete(app)
    if failure:
        raise AssertionError(failure)


if __name__ == '__main__':
    qualify(*(Path(arg).resolve() for arg in sys.argv[1:]))
