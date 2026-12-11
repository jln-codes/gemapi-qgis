"""Créer un équipement et modifier sa digue dans le formulaire natif du projet installé."""
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

if 'GEMAPI_FORM02' not in os.environ:
    launcher = Path(__file__).with_name('qualifier_formulaires_02.py')
    raise SystemExit(subprocess.call([sys.executable, str(launcher), *sys.argv[1:],
                                     '--script', str(Path(__file__).resolve())]))

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from contextlib import closing
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QComboBox, QDialogButtonBox, QPushButton
from qualifier_formulaires_02 import (QTimer, close, errors, grab, iface, layer_for, monitor, out,
                                     project, report, select, settle, tabs_of, utils)
from gemapi_qgis.spatialite import connect


def edit_dike(database, layer, feature):
    previous = feature['designation']
    updated = previous + ' — édition native de recette'
    assert layer.startEditing()
    dialog = iface.getFeatureForm(layer, feature)
    dialog.show()
    settle()
    form = dialog.attributeForm()
    assert select(tabs_of(form), 'Fiche')
    form.changeAttribute('designation', updated)
    grab(dialog, 'digue-edition-native')
    assert form.save()
    close(dialog)
    assert layer.getFeature(feature.id())['designation'] == updated
    sql = 'SELECT designation, geom FROM digues WHERE id=?'
    with closing(connect(database, 'Contrôle indépendant', readonly=True)) as db:
        before, geometry = db.execute(sql, (feature['id'],)).fetchone()
    assert before == previous
    assert layer.commitChanges(), layer.commitErrors()
    with closing(connect(database, 'Relecture indépendante', readonly=True)) as db:
        after, stored_geometry = db.execute(sql, (feature['id'],)).fetchone()
    assert after == updated and stored_geometry == geometry
    report['edition_native_digue'] = {'id': feature['id'], 'avant_commit': before,
                                     'apres_commit': after, 'geometrie_conservee': True}


def qualify():
    try:
        folder = out / 'Montagny de recette'
        assert project.read(str(folder / 'prestations_demo.qgz'))
        plugin = utils.plugins['gemapi_qgis']
        layer = layer_for('digues')
        parent = next(layer.getFeatures())
        dialog = iface.getFeatureForm(layer, parent)
        dialog.show()
        settle()
        form = dialog.attributeForm()
        assert select(tabs_of(form), 'Relations')
        family = form.findChild(QComboBox, 'gemapi_child_family')
        family.setCurrentIndex(family.findData('equipements_mesure'))
        assert form.findChild(QPushButton, 'gemapi_attach_child') is None
        form.findChild(QPushButton, 'gemapi_add_child').click()
        settle()
        child = plugin.linked_dialog
        assert child.parent_object.currentData() == parent['id']
        designation = 'Échelle limnimétrique de recette'
        child.name.setText(designation)
        child.classification.setCurrentIndex(1)
        for key, default, chosen in [('cote_id','RefCote:99','RefCote:2'),
                                     ('position_id','RefPosition:99','RefPosition:6')]:
            combo = child.extra_widgets[key]
            assert combo.currentData() == default
            combo.setCurrentIndex(combo.findData(chosen))
        child.kind.setCurrentIndex(child.kind.findData('point'))
        child.draw.click()
        canvas = iface.mapCanvas()
        assert child.capture and canvas.mapTool() is child.capture.tool
        view = canvas.viewport()
        QTest.mouseClick(view, Qt.LeftButton, pos=view.rect().center())
        settle()
        assert child.isVisible() and child.geometry and child.geometry_changed
        child.resize(810, 760)
        grab(child, 'equipement-localisation')
        child.buttons.button(QDialogButtonBox.Save).click()
        with closing(connect(folder / 'montagny.sqlite', 'Recette', readonly=True)) as db:
            row = db.execute(
                'SELECT digue_id, cote_id, position_id, GeometryType(geometry) '
                'FROM equipements_mesure WHERE designation=?', (designation,)
            ).fetchall()
            assert row == [(parent['id'], 'RefCote:2', 'RefPosition:6', 'POINT')], row
            report['lecture_independante'] = dict(zip(('digue_id', 'cote_id', 'position_id', 'geometrie'), row[0]))
        close(dialog)
        edit_dike(folder / 'montagny.sqlite', layer, parent)
        assert not errors, errors
        assert not report['demandes_python'], report['demandes_python']
        report['creation_depuis_digue'] = True
        (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        project.setDirty(False)
        iface.actionExit().trigger()
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc(),encoding='utf-8')
        os._exit(1)


timer = QTimer(iface.mainWindow())
timer.timeout.connect(monitor)
timer.start(100)
QTimer.singleShot(1000, qualify)
