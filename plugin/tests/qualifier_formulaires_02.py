"""Parcours et mesures dans l'exécutable QGIS Desktop sur une démo déplacée."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import time
import traceback
from io import BytesIO
from zipfile import ZipFile


def launch():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('sortie', type=Path)
    cli.add_argument('--avant', action='store_true')
    cli.add_argument('--navigation', action='store_true', help='Rejouer le cas du volet des entités replié')
    cli.add_argument('--qgis', default='qgis')
    cli.add_argument('--delai', type=int, default=600, help='Délai maximal du scénario QGIS en secondes')
    cli.add_argument('--connexions', type=int, help='Taille explicite du pool dans le seul profil jetable')
    cli.add_argument('--terrain', type=Path, help='ZIP de GEMAPI QField à installer également')
    cli.add_argument('--ancien-terrain', type=Path, help='ZIP historique pour éprouver le remplacement')
    cli.add_argument('--script', type=Path, default=Path(__file__), help='Parcours Desktop utilisant ce lanceur')
    args = cli.parse_args()
    if args.delai <= 0:
        cli.error("--delai doit être positif")
    output = args.sortie.resolve()
    output.mkdir(parents=True, exist_ok=False)
    profiles = output / 'profiles'
    profile = profiles / 'profiles/default'
    demo = output / 'Montagny de recette'
    demo.mkdir()
    with ZipFile(args.archive) as z:
        extensions = profile / 'python/plugins'
        z.extractall(extensions)
        payload = z.read('gemapi_qgis/resources/montagny.tar.xz')
        with tarfile.open(fileobj=BytesIO(lzma.decompress(payload))) as tar:
            if 'photos_montagny.json' in tar.getnames():
                from runpy import run_path
                store = run_path(str(extensions / 'gemapi_qgis/demo_storage.py'))
                store['extract_payload'](payload, demo)
            else:
                tar.extractall(demo, filter='data')
    if args.terrain:
        with ZipFile(args.terrain) as z:
            z.extractall(extensions)
    if args.ancien_terrain:
        with ZipFile(args.ancien_terrain) as z:
            z.extractall(extensions)
    (profile / 'QGIS').mkdir()
    # La référence 0.9.5 peut interrompre QGIS pendant son démarrage sous Linux.
    enabled = 'false' if args.avant else 'true'
    pool = f'[core]\nconnection-pool-maximum-concurrent-connections={args.connexions}\n' if args.connexions else ''
    terrain = 'gemapi_qfield=true\n' if args.terrain else ''
    if args.ancien_terrain:
        terrain += 'gemapi_terrain=true\n'
    (profile / 'QGIS/QGIS3.ini').write_text(
        f'[PythonPlugins]\ngemapi_qgis={enabled}\n{terrain}[locale]\noverrideFlag=true\nuserLocale=fr_FR\n'
        '[proxy]\nproxyEnabled=true\nproxyType=HttpProxy\nproxyHost=127.0.0.1\nproxyPort=9\n'+pool)
    temp = output / 'tmp'
    temp.mkdir()
    env = dict(os.environ, TMPDIR=str(temp), GEMAPI_FORM02=str(output), GEMAPI_FORM02_AVANT=str(int(args.avant)),
               GEMAPI_TEST_SCRIPT=str(args.script.resolve()),
               GEMAPI_TEST_REPLACEMENT=str(int(bool(args.ancien_terrain))),
               GEMAPI_FORM02_NAV=str(int(args.navigation)), GEMAPI_FORM02_ZIP=sha256(args.archive.read_bytes()).hexdigest())
    subprocess.run([args.qgis, '--nologo', '--noversioncheck', '--profiles-path', str(profiles),
                    '--code', str(args.script.resolve())], env=env, cwd=output, check=True, timeout=args.delai)
    assert (output/'resultat.json').is_file(), output


if __name__ == '__main__' and 'GEMAPI_FORM02' not in os.environ:
    launch()
    raise SystemExit(0)

from qgis import utils
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QCoreApplication, QEvent, QTimer, Qt
from qgis.PyQt.QtWidgets import QApplication, QMessageBox, QWidget, QTabWidget, QTableWidget, QComboBox, QAbstractButton, QLabel, QSplitter
from qgis.core import (QgsProject, QgsFeatureRequest, QgsExpression, QgsDataSourceUri, Qgis, QgsSettings,
                       QgsVectorLayerUtils)
from qgis.gui import QgsDualView, QgsAttributeDialog, QgsAttributeEditorContext, QgsAttributeForm
from qgis.utils import iface

out = Path(os.environ['GEMAPI_FORM02'])
avant = os.environ['GEMAPI_FORM02_AVANT'] == '1'
project = QgsProject.instance()
report = {'qgis': Qgis.QGIS_VERSION, 'archive_sha256': os.environ['GEMAPI_FORM02_ZIP'],
          'demandes_python': [], 'secondes': {}, 'captures': []}
errors = []


def async_error(kind, error, tb):
    errors.append(''.join(traceback.format_exception(kind, error, tb)))


sys.excepthook = async_error


def monitor():
    for widget in QApplication.topLevelWidgets():
        if isinstance(widget, QMessageBox) and widget.isVisible():
            if 'python' in (widget.windowTitle() + widget.text()).casefold():
                report['demandes_python'].append(widget.text())
                widget.reject()


def step(name):
    (out/'etapes.txt').open('a').write(name+'\n')


def settle():
    QApplication.processEvents()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    QApplication.processEvents()


def close(dialog):
    dialog.reject()
    dialog.deleteLater()
    settle()


def grab(widget, name):
    settle()
    assert widget.grab().save(str(out/(name+'.png')))
    report['captures'].append(name)


def tabs_of(form):
    return next((w for w in form.findChildren(QTabWidget) if w.isVisibleTo(form)), None)


def select(tabs, text):
    if tabs:
        for i in range(tabs.count()):
            if tabs.tabText(i) == text:
                tabs.setCurrentIndex(i)
                settle()
                return True
    return False


def follow_summary_link(browser, expected):
    from qgis.PyQt.QtCore import QPoint
    from qgis.PyQt.QtTest import QTest
    view = browser.viewport()
    link = next(((pos, browser.anchorAt(pos)) for y in range(0, view.height(), 4)
                 for x in range(0, view.width(), 6) if browser.anchorAt(pos := QPoint(x,y))),None)
    if link is None:
        return False
    pos,target = link
    if not target.startswith(expected+'/'):
        return False
    opened = []
    def inspect():
        dialog = QApplication.activeModalWidget()
        if dialog is not None and dialog.inherits('QgsAttributeDialog'):
            form = sip.cast(dialog,QgsAttributeDialog).attributeForm()
            opened.append(form.feature()['id'])
            dialog.reject()
    timer = QTimer()
    timer.timeout.connect(inspect)
    timer.start(50)
    activated = []
    browser.anchorClicked.connect(lambda url: activated.append(url.toString()))
    QTest.mouseMove(view,pos)
    QTest.mouseClick(view,Qt.LeftButton,pos=pos)
    settle()
    timer.stop()
    assert opened == [target.split('/',1)[1]],(opened,target,activated,errors)
    return True


def layer_for(table):
    layers = [l for l in project.mapLayers().values()
              if QgsDataSourceUri(l.source()).table() == table and l.featureCount() > 0]
    return next((l for l in layers if l.isSpatial()), layers[0])


def benchmark():
    for table in ('systemes', 'ah', 'digues', 'ah_sections', 'parties_physiques', 'desordres', 'observations', 'photos'):
        step('Formulaire '+table)
        layer = layer_for(table)
        features = list(layer.getFeatures())
        start = time.perf_counter()
        dialog = iface.getFeatureForm(layer, features[0])
        dialog.resize(1040, 740)
        dialog.show()
        settle()
        timing = report['secondes'][table] = {'ouverture': time.perf_counter()-start}
        form = dialog.attributeForm()
        tabs = tabs_of(form)
        if table in ('systemes','ah') and not avant:
            assert tabs and tabs.tabText(tabs.currentIndex()) == 'Synthèse', (
                table, [tabs.tabText(i) for i in range(tabs.count())] if tabs else [], errors)
            from gemapi_qgis.admin_dashboard import render
            from gemapi_qgis.spatialite import connect
            from qgis.PyQt.QtWidgets import QTextBrowser
            start = time.perf_counter()
            with closing(connect(Path(project.fileName()).parent/'montagny.sqlite',
                                 'Mesure', readonly=True)) as db:
                markup = render(db,table,features[0])
            timing['calcul_et_html'] = time.perf_counter()-start
            browser = tabs.currentWidget().findChild(QTextBrowser)
            if isinstance(tabs.currentWidget(),QTextBrowser):
                browser = tabs.currentWidget()
            assert browser is not None
            start = time.perf_counter()
            browser.setHtml(markup)
            settle()
            timing['affichage_html'] = time.perf_counter()-start
        grab(dialog, table)
        if table=='systemes' and not avant:
            try:
                assert follow_summary_link(browser,'digues'), 'Lien de la première digue hors de la vue initiale'
                report['ouverture_depuis_synthese'] = True
            except AssertionError:
                errors.append(traceback.format_exc())
        if len(features)>1:
            start = time.perf_counter()
            form.setFeature(features[1])
            settle()
            timing['changement'] = time.perf_counter()-start
            if table in ('systemes','ah') and not avant:
                expected = str(features[1]['libelle' if table=='systemes' else 'nom'])
                assert expected in browser.toPlainText(), (table,expected,browser.toPlainText()[:90])

        start = time.perf_counter()
        if select(tabs, 'Relations'):
            timing['relations'] = time.perf_counter()-start
            grab(dialog,table+'-relations')
        close(dialog)
        if table in ('systemes','ah') and not avant:
            blank = iface.getFeatureForm(layer,QgsVectorLayerUtils.createFeature(layer))
            blank.attributeForm().setMode(QgsAttributeEditorContext.AddFeatureMode)
            blank.show()
            settle()
            tabs = tabs_of(blank.attributeForm())
            assert tabs and tabs.tabText(tabs.currentIndex())=='Fiche'
            close(blank)
        (out/'progression.json').write_text(json.dumps(report,indent=2))


def navigation(fold=False):
    layer = layer_for('digues')
    sample = list(layer.getFeatures())[:2]
    selected = ','.join("'"+f['id']+"'" for f in sample)
    dialog = iface.showAttributeTable(layer, f'"id" IN ({selected})')
    dialog.resize(1040,740)
    settle()
    dual = next(sip.cast(w,QgsDualView) for w in dialog.findChildren(QWidget) if w.inherits('QgsDualView'))
    dual.setView(QgsDualView.AttributeTable)
    grab(dialog,'table')
    if fold:
        feature_list = next(w for w in dual.findChildren(QWidget) if w.inherits('QgsFeatureListView'))
        pane = feature_list
        while pane.parentWidget() is not None and not isinstance(pane.parentWidget(), QSplitter):
            pane = pane.parentWidget()
        splitter = pane.parentWidget()
        assert isinstance(splitter,QSplitter) and splitter.count()==2
        index = splitter.indexOf(pane)
        sizes = [400,400]
        sizes[index] = 0
        splitter.setSizes(sizes)
        report['largeurs_avant_ouverture'] = splitter.sizes()
        assert splitter.sizes()[index]==0
    dual.setView(QgsDualView.AttributeEditor)
    assert dual.filteredFeatureCount()==2
    dual.setCurrentEditSelection([sample[1].id()])
    grab(dialog,'navigation')
    lists = [w for w in dual.findChildren(QWidget) if w.inherits('QgsFeatureListView')]
    report['navigation'] = {'objets_filtres':dual.filteredFeatureCount(),
                            'largeurs_visibles':[w.width() for w in lists if w.isVisibleTo(dialog)]}
    if not avant:
        assert any(width >= 80 for width in report['navigation']['largeurs_visibles'])
        assert layer.startEditing()
        settle()
        embedded = next(sip.cast(w,QgsAttributeForm) for w in dual.findChildren(QWidget)
                        if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
        assert embedded.feature().id() == sample[1].id()
        label = 'Digue de recette — modification en cours'
        embedded.changeAttribute('nom', label)
        dual.setCurrentEditSelection([sample[0].id()])
        settle()
        assert layer.getFeature(sample[1].id())['nom'] == label
        assert embedded.feature()['id'] == sample[0]['id']
        assert layer.rollBack()
        assert layer.getFeature(sample[1].id())['nom'] == sample[1]['nom']
        report['navigation']['modification_conservee_avant_rollback'] = True
    close(dialog)


def exercise_route():
    from gemapi_qgis.spatialite import connect, transaction
    database = Path(project.fileName()).parent/'montagny.sqlite'
    with closing(connect(database, 'Recette graphique')) as conn:
        se, digue, desordre, observation = conn.execute("""
            SELECT s.id,g.id,d.id,o.id FROM observations o
            JOIN desordres d ON d.id=o.desordre_id JOIN digues g ON g.id=d.digue_id
            JOIN systemes s ON s.id=g.systeme_endiguement_id
            ORDER BY g.nom,d.designation,o.date_observation LIMIT 1""").fetchone()
        photo, = conn.execute("SELECT id FROM photos ORDER BY id LIMIT 1").fetchone()
        # Aucune chaîne complète avec photo dans Montagny. Préparer la copie de recette.
        with transaction(conn):
            conn.execute('UPDATE photos SET observation_id=? WHERE id=?',(observation,photo))
    layer = layer_for('systemes')
    item = next(layer.getFeatures(QgsFeatureRequest().setFilterExpression(QgsExpression.createFieldEqualityExpression('id',se))))
    dialog = iface.getFeatureForm(layer,item)
    dialog.show()
    settle()
    chain = [dialog]
    report['ouverture_enfant_s'] = {}
    for family,key in [('digues',digue),('desordres',desordre),('observations',observation),('photos',photo)]:
        step('Navigation vers '+family)
        form = dialog.attributeForm()
        assert select(tabs_of(form), 'Relations')
        kinds = form.findChild(QComboBox,'gemapi_child_family')
        index = kinds.findData(family)
        assert index >= 0,(family,kinds.count())
        kinds.setCurrentIndex(index)
        settle()
        listing = form.findChild(QTableWidget,'gemapi_children')
        assert listing and listing.rowCount(),family
        if family=='photos':
            assert not listing.item(0,0).icon().isNull()
            grab(dialog,'observation-photos')
        if family == 'observations':
            from gemapi_qgis.suivi import Fiche
            form.findChild(QAbstractButton,'gemapi_add_child').click()
            settle()
            create = next(w for w in QApplication.topLevelWidgets()
                          if isinstance(w,Fiche) and w.isVisible())
            assert create.fk == 'desordre_id' and create.uid == desordre
            assert create.fields['urgence_id'].currentData() == 'RefUrgence:99'
            label = 'Observation de recette depuis le désordre'
            create.fields['designation'].setText(label)
            create.save()
            settle()
            with closing(connect(database,'Qualification',readonly=True)) as reader:
                row = reader.execute(
                    'SELECT desordre_id,urgence_id FROM observations WHERE designation=?',(label,)).fetchone()
            assert row == (desordre,'RefUrgence:99'),row
            report['creation_observation_depuis_desordre'] = True
        index = next(i for i in range(listing.rowCount()) if listing.item(i,0).data(Qt.UserRole)==key)
        listing.selectRow(index)
        start = time.perf_counter()
        form.findChild(QAbstractButton,'gemapi_open_child').click()
        settle()
        dialog = next(sip.cast(w,QgsAttributeDialog) for w in QApplication.topLevelWidgets()
                      if w.objectName()=='gemapi_child_dialog' and w.isVisible()
                      and all(sip.unwrapinstance(w) != sip.unwrapinstance(ancestor) for ancestor in chain))
        report['ouverture_enfant_s'][family] = time.perf_counter()-start
        assert dialog.attributeForm().feature()['id']==key
        assert not any(w.inherits('QgsAttributeForm') for w in form.findChildren(QWidget) if w.isVisibleTo(form))
        chain.append(dialog)
    for dialog in reversed(chain):
        close(dialog)


def volume():
    from gemapi_qgis.spatialite import connect, transaction
    with closing(connect(Path(project.fileName()).parent/'montagny.sqlite','Recette de charge')) as db:
        se,digue = db.execute('SELECT systeme_endiguement_id,id FROM digues ORDER BY id LIMIT 1').fetchone()
        ah,stockage = db.execute('SELECT ah_id,id FROM ah_stockage ORDER BY id LIMIT 1').fetchone()
        with transaction(db):
            for fk,uid in [('digue_id',digue),('ah_stockage_id',stockage)]:
                db.executemany(f"INSERT INTO observations({fk},date_observation) VALUES(?,'2026-01-01')",
                               ((uid,) for _ in range(5000)))
        counts = {table: db.execute("""SELECT count(DISTINCT objet_id)
                   FROM v_patrimoine_administratif WHERE unite=? AND unite_id=? AND famille='observations'""",
                   (table,uid)).fetchone()[0] for table,uid in [('systemes',se),('ah',ah)]}
    report['volume_10000'] = {}
    for table,key in [('systemes',se),('ah',ah)]:
        step('Mesure avec 10 000 observations supplémentaires '+table)
        layer = layer_for(table)
        query = QgsFeatureRequest().setFilterExpression(QgsExpression.createFieldEqualityExpression('id',key))
        item = next(layer.getFeatures(query))
        start = time.perf_counter()
        dialog = iface.getFeatureForm(layer,item)
        dialog.show()
        settle()
        timing = report['volume_10000'][table] = {'ouverture':time.perf_counter()-start}
        tabs = tabs_of(dialog.attributeForm())
        assert tabs.tabText(tabs.currentIndex()) == 'Synthèse'
        assert counts[table] >= 5000 and str(counts[table]) in tabs.currentWidget().toPlainText()
        start = time.perf_counter()
        assert select(tabs,'Relations')
        timing['relations'] = time.perf_counter()-start
        close(dialog)


def reassign_monitoring():
    from gemapi_qgis.form_catalog import FORM_TARGETS
    from gemapi_qgis.spatialite import connect
    database = Path(project.fileName()).parent/'montagny.sqlite'
    for table in ('desordres','observations'):
        step('Modifier le rattachement '+table)
        layer = layer_for(table)
        feature = next(layer.getFeatures())
        assert layer.startEditing(),table
        dialog = iface.getFeatureForm(layer,feature)
        dialog.show()
        settle()
        form = dialog.attributeForm()
        families = form.findChild(QComboBox,'gemapi_parent_family')
        objects = form.findChild(QComboBox,'gemapi_parent_object')
        assert families.count() >= (13 if table == 'desordres' else 14)
        assert objects.currentData(), (table,families.currentText(),objects.currentText())
        original = families.currentData()
        priority = ['desordres','digues','ah_stockage'] if table=='observations' else ['digues','ah_stockage']
        new = next(name for name in priority if name != original)
        families.setCurrentIndex(families.findData(new))
        assert objects.currentData() is None
        objects.setCurrentIndex(1)
        target = objects.currentData()
        assert target
        assert form.save(),table
        close(dialog)
        assert layer.commitChanges(), layer.commitErrors()
        with closing(connect(database,'Qualification',readonly=True)) as reader:
            row = reader.execute(
                f'SELECT {FORM_TARGETS[original].fk},{FORM_TARGETS[new].fk} FROM {table} WHERE id=?',
                (feature['id'],)).fetchone()
            assert row == (None,target),(table,row)
            assert reader.execute('PRAGMA integrity_check').fetchone()==('ok',)
            assert not reader.execute('PRAGMA foreign_key_check').fetchall()
        report.setdefault('rattachements_persistes',{})[table] = [original,new]


def summary_transaction():
    step('Synthèse et session native')
    digues = layer_for('digues')
    child = next(digues.getFeatures())
    systems = layer_for('systemes')
    owner = QgsExpression.createFieldEqualityExpression('id',child['systeme_endiguement_id'])
    parent = next(systems.getFeatures(QgsFeatureRequest().setFilterExpression(owner)))
    dialog = iface.getFeatureForm(systems,parent)
    dialog.show()
    settle()
    browser = tabs_of(dialog.attributeForm()).currentWidget()
    key = digues.fields().indexOf('nom')
    label = 'Digue de recette — nom enregistré'
    assert child['nom'] in browser.toPlainText()
    for commit in (False,True):
        assert digues.startEditing()
        assert digues.changeAttributeValue(child.id(),key,label)
        settle()
        assert label not in browser.toPlainText()
        if commit:
            assert digues.commitChanges(),digues.commitErrors()
        else:
            assert digues.rollBack()
        settle()
        assert (label in browser.toPlainText()) == commit
    close(dialog)
    report['synthese_rafraichie_apres_commit_et_rollback'] = True


def storage_area():
    from math import isclose
    from gemapi_qgis.spatialite import connect
    storage = layer_for('ah_stockage')
    with closing(connect(Path(project.fileName()).parent/'montagny.sqlite','Recette',readonly=True)) as db:
        values = dict(db.execute('SELECT id,surface_ha FROM ah_stockage'))
    assert storage.fields().indexOf('surface_ha_numerique') >= 0
    for item in storage.getFeatures():
        assert isclose(item['surface_ha_numerique'],values.pop(item['id']),rel_tol=1e-10)
    assert not values
    report['surface_qgis_conforme_au_stockage_sql'] = True
    if report['extension'] == '0.9.7':
        for table in ('contour_administratif', 'bassin_hydrographique'):
            layer = layer_for(table)
            item = next(layer.getFeatures())
            expected = round(item.geometry().area() / 1000000, 2)
            assert item['surface_km2_numerique'] == expected
            dialog = iface.getFeatureForm(layer, item)
            dialog.show()
            settle()
            labels = {label.text() for label in dialog.findChildren(QLabel) if label.isVisibleTo(dialog)}
            assert any('Surface (km²)' in label for label in labels), labels
            assert any('Un seul multipolygone autorisé.' in label for label in labels), labels
            grab(dialog, table)
            close(dialog)


def run():
    try:
        step('Démarrage')
        if avant:
            assert utils.loadPlugin('gemapi_qgis') and utils.startPlugin('gemapi_qgis')
        assert 'gemapi_qgis' in utils.plugins
        report['extension'] = utils.pluginMetadata('gemapi_qgis','version')
        assert report['extension'] in (('0.9.5',) if avant else ('0.9.6', '0.9.7', '0.9.43'))
        assert QgsSettings().enumValue('qgis/enablePythonEmbedded',Qgis.PythonEmbeddedMode.Ask)==Qgis.PythonEmbeddedMode.Ask
        assert project.read(str(out/'Montagny de recette/prestations_demo.qgz'))
        step('Projet chargé')
        fold = os.environ.get('GEMAPI_FORM02_NAV') == '1'
        if report['extension'] == '0.9.7' and not fold:
            storage_area()
        if not fold:
            benchmark()
        navigation(fold)
        if not avant and not fold:
            if report['extension'] in ('0.9.6', '0.9.43'):
                storage_area()
            exercise_route()
            summary_transaction()
            volume()
            reassign_monitoring()
        assert not errors, errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
        project.setDirty(False)
        iface.actionExit().trigger()
    except Exception:
        (out/'progression.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
        (out/'echec.txt').write_text(traceback.format_exc())
        os._exit(1)


if os.environ.get('GEMAPI_FORM03') != '1':
    timer = QTimer(iface.mainWindow())
    timer.timeout.connect(monitor)
    timer.start(100)
    QTimer.singleShot(1000,run)
