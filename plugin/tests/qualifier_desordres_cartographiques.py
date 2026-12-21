"""Non-régression du SIGSEGV des éditeurs natifs sur les vues de désordres."""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QApplication, QComboBox, QAction, QWidget
from qgis.core import QgsSettings, QgsVectorLayer, QgsFeature, QgsRectangle, QgsDataSourceUri
from qgis.gui import QgsAttributeForm, QgsDualView, QgsAttributeDialog
from qualifier_formulaires_02 import (QTimer, close, errors, grab, iface, monitor, out,
                                      project, report, select, settle, step, utils)
def feature_for(table, uid):
    from gemapi_qgis.form_relations import request_equal
    for layer in project.mapLayers().values():
        if QgsDataSourceUri(layer.source()).table() == table:
            feature = next(layer.getFeatures(request_equal('id', uid)), None)
            if feature is not None:
                return layer, feature
    raise AssertionError((table, uid))


def tracked(form):
    return utils.plugins['gemapi_qgis']._forms_presentation.forms[sip.unwrapinstance(form)]


def seed(root):
    from gemapi_qgis.spatialite import connect, transaction
    with closing(connect(root / 'montagny.sqlite', readonly=True)) as db:
        actor, = db.execute('SELECT id FROM techniciens WHERE actif LIMIT 1').fetchone()
        source = next(ref for ref, in db.execute('SELECT storage_key FROM photos')
                      if ref and (root / ref).is_file())
    with closing(connect(root / 'montagny.sqlite', actor)) as db, transaction(db):
        dike, x, y = db.execute('SELECT id,ST_X(ST_StartPoint(geom)),ST_Y(ST_StartPoint(geom)) FROM digues LIMIT 1').fetchone()
        secondary, = db.execute('SELECT id FROM reseaux_equipements LIMIT 1').fetchone()
        cases = []
        for dimension, fk, parent, geometry in (
            ('points', 'digue_id', dike, f'MULTIPOINT({x+100} {y+100})'),
            ('lignes', 'digue_id', dike, None),
            ('polygones', 'reseau_equipement_id', secondary,
             f'MULTIPOLYGON((({x+200} {y+200},{x+240} {y+200},{x+240} {y+240},{x+200} {y+200})))'),
        ):
            columns = f'{fk},designation,date_debut'
            parameters = [parent, f'Recette {dimension}', '2026-01-01']
            values = '?,?,?'
            if geometry:
                columns += f',geom_{dimension}'
                values += ',GeomFromText(?,2154)'
                parameters.append(geometry)
            uid, = db.execute(f'INSERT INTO desordres({columns}) VALUES({values}) RETURNING id', parameters).fetchone()
            observation, = db.execute("INSERT INTO observations(desordre_id,date_observation,commentaire) VALUES(?,'2026-01-02','Visite de recette') RETURNING id", (uid,)).fetchone()
            path = f'photos/recette-crash-{dimension}.jpg'
            shutil.copyfile(root / source, root / path)
            photo, = db.execute('INSERT INTO photos(observation_id,storage_key) VALUES(?,?) RETURNING id', (observation,path)).fetchone()
            cases.append((dimension, uid, parent, photo))
        return actor, cases


def wait():
    QTest.qWait(250)
    settle()


def inspect_form(form, parent, photo):
    from gemapi_qgis.patrimony_forms import ParentSelector
    selector = form.findChild(ParentSelector)
    assert selector is not None
    assert selector.parent_object.currentData() == parent, selector.parent_object.currentData()
    assert not selector.isEnabled()
    controller = tracked(form)._gemapi_details
    assert controller.family == 'desordres'
    assert select(controller.tabs, 'Historique')
    wait()
    assert 'Visite de recette' in controller.history_page.toPlainText()
    assert select(controller.tabs, 'Photographies')
    wait()
    assert controller.page.total == 1 and controller.page.rows[0][0] == photo
    return controller


def run():
    from gemapi_qgis.session_data import set_local_author
    from gemapi_qgis.patrimony_forms import ParentWrapper
    try:
        root = out / 'Montagny de recette'
        qgz = root / 'prestations_demo.qgz'
        initial = sha256(qgz.read_bytes()).hexdigest()
        actor, cases = seed(root)
        QgsSettings().setValue('/Map/identifyAutoFeatureForm', True)
        QgsSettings().setValue('/Map/identifyMode', 'ActiveLayer')
        assert project.read(str(qgz))
        set_local_author(root / 'montagny.sqlite', actor)
        wait()
        canvas = iface.mapCanvas()
        for dimension, uid, parent, photo in cases:
            step(dimension)
            layer, feature = feature_for('qgis_desordres_effectifs_' + dimension, uid)
            assert layer.readOnly()
            iface.setActiveLayer(layer)
            layer.selectByIds([feature.id()])
            wait()
            assert layer.selectedFeatureIds() == [feature.id()]
            project.layerTreeRoot().findLayer(layer.id()).setItemVisibilityCheckedParentRecursive(True)
            # Locate a point on the feature rather than using the bounding box centre.
            location = feature.geometry().pointOnSurface().asPoint()
            from qgis.core import QgsCoordinateTransform
            location = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(), project).transform(location)
            canvas.setExtent(QgsRectangle(location.x()-10, location.y()-10, location.x()+10, location.y()+10))
            layer.removeSelection()
            iface.actionSelect().trigger()
            wait()
            QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
            wait()
            assert layer.selectedFeatureIds() == [feature.id()]
            iface.actionIdentify().trigger()
            wait()
            for action in iface.mainWindow().findChildren(QAction, 'mActionAutoFeatureForm'):
                if not action.isChecked():
                    action.trigger()
            for combo in iface.mainWindow().findChildren(QComboBox, 'cmbIdentifyMode'):
                combo.setCurrentIndex(0)
            QTest.mouseClick(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, canvas.viewport().rect().center())
            wait()
            dialogs = [w for w in QApplication.topLevelWidgets()
                       if w.inherits('QgsAttributeDialog') and w.isVisible()]
            assert len(dialogs) == 1, dialogs
            dialog = sip.cast(dialogs[0], QgsAttributeDialog)
            assert dialog.attributeForm().feature()['id'] == uid
            inspect_form(dialog.attributeForm(), parent, photo)
            grab(dialog, 'carte-' + dimension)
            close(dialog)
            table = iface.showAttributeTable(layer)
            wait()
            dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
            dual.setView(QgsDualView.AttributeEditor)
            dual.setCurrentEditSelection([feature.id()])
            wait()
            form = next(sip.cast(w, QgsAttributeForm) for w in dual.findChildren(QWidget)
                        if w.inherits('QgsAttributeForm') and w.isVisibleTo(dual))
            inspect_form(form, parent, photo)
            if dimension == 'points':
                other = next(f for f in layer.getFeatures() if f.id() != feature.id())
                dual.setCurrentEditSelection([other.id()])
                wait()
                dual.setCurrentEditSelection([feature.id()])
                wait()
                inspect_form(form, parent, photo)
            table.close()
            settle()
            for name in ('desordres', 'qgis_desordres_effectifs_' + dimension):
                dialog = iface.getFeatureForm(*feature_for(name, uid))
                dialog.show()
                wait()
                inspect_form(dialog.attributeForm(), parent, photo)
                close(dialog)
            report.setdefault('dimensions', []).append(dimension)
        for family in ('digues', 'qgis_prestations_fiches', 'reseaux_equipements', 'ouvrages_particuliers'):
            layer = next(l for l in project.mapLayers().values()
                         if l.providerType() == 'spatialite' and
                         QgsDataSourceUri(l.source()).table() == family
                         and l.featureCount() > 0)
            dialog = iface.getFeatureForm(layer, next(layer.getFeatures()))
            dialog.show()
            wait()
            close(dialog)
        unknown = QgsVectorLayer('None?field=parent:string', 'Inconnu', 'memory')
        wrapper = ParentWrapper(unknown, 0, None, iface.mainWindow())
        label = wrapper.widget()
        assert label and not label.isEnabled() and 'indisponible' in label.text()
        assert not wrapper.valid()
        feature = QgsFeature(unknown.fields())
        feature['parent'] = 'conservé'
        wrapper.setFeature(feature)
        assert wrapper.value() == 'conservé'
        assert not errors and not report['demandes_python'], (errors, report)
        assert sha256(qgz.read_bytes()).hexdigest() == initial
        report.update(qgz_sha256=initial, repli=True, temoins=True)
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False))
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + repr(errors))
    finally:
        project.setDirty(False)
        QTimer.singleShot(100, iface.actionExit().trigger)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, run)
