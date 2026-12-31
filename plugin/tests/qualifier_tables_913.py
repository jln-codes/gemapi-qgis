"""Entrée --code du lanceur qualifier_formulaires_02.py pour QGIS Desktop 3.44."""
from contextlib import closing
import json
import os
from pathlib import Path
import sys
import traceback

os.environ['GEMAPI_FORM03'] = '1'
sys.path.insert(0, str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
from qgis.core import QgsApplication, QgsDataSourceUri, QgsSettings, QgsVectorLayerUtils
from qgis.PyQt.QtCore import QMetaObject, Qt
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import (QApplication, QMessageBox, QAction, QWidget, QDialogButtonBox, QToolBar,
                                QLabel, QPlainTextEdit, QComboBox)
from qualifier_formulaires_02 import (Qgis, QTimer, errors, grab, iface, layer_for, monitor,
                                      out, project, report, settle, sip, step, utils)

from qgis.gui import QgsDualView, QgsAttributeDialog, QgsAttributeEditorContext


def feature_count(layer):
    return sum(1 for _ in layer.getFeatures())


def exercise(action, layer, fields, accepted):
    assert action.isEnabled(), action.objectName()
    count = feature_count(layer)
    additions = set(layer.editBuffer().addedFeatures())
    trace = []
    def answer():
        widget = QApplication.activeModalWidget()
        if widget is None or not widget.inherits('QgsAttributeDialog'):
            widget = next((w for w in QApplication.topLevelWidgets()
                           if w.inherits('QgsAttributeDialog') and w.isVisible()), None)
        if widget is None:
            return
        timer.stop()
        step("Formulaire détecté · " + widget.windowTitle())
        try:
            dialog = sip.cast(widget, QgsAttributeDialog)
            form = dialog.attributeForm()
            assert form.layer() is layer and form.mode() == QgsAttributeEditorContext.AddFeatureMode
            # Pendant le dialogue, le tampon suffit à vérifier l’absence d’insertion.
            # Le nombre de lignes est relu une fois le dialogue fermé.
            assert set(layer.editBuffer().addedFeatures()) == additions
            if 'categorie_id' in fields:
                category = form.findChild(QComboBox, 'categorie_id')
                labels = [category.itemText(i) for i in range(category.count())]
                assert labels.count('Indéfini') == 1 and not {'NULL', '(NULL)'}.intersection(labels), labels
            if layer.fields().indexOf('valid') >= 0:
                value = form.currentFormFeature()['valid']
                assert value in (1, '1'), (repr(value), layer.name())
            for field, value in fields.items():
                form.changeAttribute(field, value)
            if fields:
                settle()
            # Pendant le dialogue, le tampon suffit à vérifier l’absence d’insertion.
            # Le nombre de lignes est relu une fois le dialogue fermé.
            assert set(layer.editBuffer().addedFeatures()) == additions
            buttons = dialog.findChild(QDialogButtonBox)
            button = buttons.button(QDialogButtonBox.Ok if accepted else QDialogButtonBox.Cancel)
            assert button.isEnabled(), str(fields)
            trace.append(True)
            button.click()
            if not sip.isdeleted(dialog) and dialog.isVisible():
                step(str(layer.dataProvider().errors()))
                dialog.reject()
        except Exception:
            errors.append(traceback.format_exc())
            widget.reject()
    timer = QTimer()
    timer.timeout.connect(answer)

    def expire():
        timer.stop()
        widget = QApplication.activeModalWidget()
        errors.append(f"Le formulaire d’ajout de {layer.name()} n’a pas pu être piloté.")
        if widget and widget.inherits("QDialog"):
            widget.reject()

    deadline = QTimer()
    deadline.setSingleShot(True)
    deadline.timeout.connect(expire)
    deadline.start(15000)
    timer.start(200)
    try:
        if action.objectName() == "gemapi_table_add":
            bar = action.parent()
            assert isinstance(bar, QToolBar)
            assert not any(a.objectName() == "mActionAddFeature" for a in bar.actions())
            bar.widgetForAction(action).click()
        else:
            action.trigger()
        # Qt peut ouvrir la fiche au tour d’événements suivant, notamment pour les statuts.
        while timer.isActive() and deadline.isActive():
            QTest.qWait(50)
        settle()
    finally:
        deadline.stop()
        timer.stop()
    assert trace and not errors, errors
    assert feature_count(layer) == count + int(accepted), layer.dataProvider().errors()


def test_table(db, selection):
    assert project.transactionMode() == Qgis.TransactionMode.AutomaticGroups
    settings = QgsSettings()
    settings.setValue('/qgis/attributeTableLastAddFeatureMethod', 'attributeTable')
    category, = db.execute("SELECT id FROM prestations_categorie ORDER BY id LIMIT 1").fetchone()
    cases = [('prestataires', {'nom': 'Entreprise de recette'}),
             ('techniciens', {'nom': 'Agent de recette'}),
             ('types_prestations', {'code': 'ESSAI913', 'libelle': 'Essai', 'categorie_id': category}),
             ('ah', {'designation': 'AH de recette'}),
             ('systemes', {'designation': 'Système de recette'}),
             ('statuts_prestations', {})]
    if selection == "statuts":
        cases = cases[-1:]
    elif selection == "hors-statuts":
        cases = cases[:-1]
    report['tables'] = []
    for name, fields in cases:
        step(name)
        layer = layer_for(name)
        iface.setActiveLayer(layer)
        docked = name == 'techniciens'
        settings.setValue('/attribute-table/attribute-table-default-docked', docked)
        table = iface.showAttributeTable(layer)
        settle()
        assert table.parentWidget().inherits('QDockWidget') == docked
        dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
        add = table.findChild(QAction, 'gemapi_table_add')
        assert add and not add.isEnabled(), (name, add, errors)
        assert layer.startEditing()
        settle()
        assert layer.dataProvider().transaction() is not None
        before = feature_count(layer)
        modes = (QgsDualView.AttributeTable, QgsDualView.AttributeEditor) if name == 'prestataires' else (QgsDualView.AttributeTable,)
        for mode in modes:
            dual.setView(mode)
            settle()
            step("Annulation " + str(mode))
            exercise(add, layer, fields, False)
            if fields:
                step("Validation " + str(mode))
                exercise(add, layer, fields, True)
        if name == 'prestataires':
            step("Barre principale")
            exercise(iface.actionAddFeature(), layer, fields, False)
            exercise(iface.actionAddFeature(), layer, fields, True)
            assert feature_count(layer) == before + 3
        if name == 'systemes':
            exercise(add, layer, {'designation': 'Système à vérifier', 'valid': 0}, True)
        assert db.execute(f'SELECT count(*) FROM {name}').fetchone()[0] == before
        expected = feature_count(layer)
        assert not layer.dataProvider().errors(), layer.dataProvider().errors()
        if fields:
            assert layer.commitChanges(), layer.commitErrors()
        else:
            assert layer.rollBack()
        settle()
        assert db.execute(f'SELECT count(*) FROM {name}').fetchone()[0] == expected
        if fields:
            conditions = ' AND '.join(f'{key}=?' for key in fields)
            assert db.execute(f'SELECT count(*) FROM {name} WHERE {conditions}', tuple(fields.values())).fetchone()[0] == expected - before - int(name == 'systemes')
            if name in ('systemes', 'ah'):
                assert db.execute(f'SELECT geom FROM {name} WHERE designation=?', (fields['designation'],)).fetchall() == [(None,)]
            if name == 'systemes':
                assert db.execute('SELECT valid FROM systemes WHERE designation=?', (fields['designation'],)).fetchall() == [(1,)]
                assert db.execute('SELECT valid FROM systemes WHERE designation=?', ('Système à vérifier',)).fetchall() == [(0,)]
        assert not db.execute("SELECT * FROM _ecriture").fetchall()
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        table.close()
        settle()
        report['tables'].append([name, expected - before])
    assert settings.value('/qgis/attributeTableLastAddFeatureMethod') == 'attributeTable'


def test_project():
    from gemapi_qgis.project_open import NewProjectDialog
    from gemapi_qgis.cartography import sector_database
    layer, = (layer for layer in project.mapLayers().values()
              if layer.providerType() == 'virtual' and sector_database(layer.source()))
    assert layer.providerType() == 'virtual' and layer.readOnly()
    dialog = iface.getFeatureForm(layer, next(layer.getFeatures()))
    dialog.show()
    settle()
    for combo in dialog.findChildren(QComboBox):
        labels = [combo.itemText(i) for i in range(combo.count())]
        assert not {'NULL', '(NULL)'}.intersection(labels), labels
    dialog.close()
    dialog.deleteLater()
    settle()
    step("Création du projet")
    form = NewProjectDialog(iface.mainWindow())
    form.show()
    form.folder.setText(str(out))
    form.project_name.setText("Montagny de recette")
    settle()
    assert not form.createButton.isEnabled() and 'existe déjà' in form.problem.text()
    form.project_name.setText("Projet été")
    settle()
    path = out / "Projet été" / "Projet été.qgz"
    assert not form.findChildren(QPlainTextEdit)
    labels = {item.text() for item in form.findChildren(QLabel)}
    assert {"Nom du projet", "Dossier de travail", "SCR de stockage"} <= labels
    assert "Projet à créer" not in labels
    assert form.createButton.isEnabled() and not path.exists()
    grab(form, "projet")
    form.createButton.click()
    assert form.result() == form.Accepted
    assert form.build() == path.resolve() and path.is_file()
    assert (out/'Montagny de recette'/'prestations_demo.qgz').is_file()
    form.deleteLater()


def test_spatial():
    step("Catalogue et carte")
    catalog = next(layer for layer in project.mapLayers().values()
                   if not layer.isSpatial() and QgsDataSourceUri(layer.source()).table() == 'ouvrages_particuliers')
    spatial, = project.mapLayersByName("Ouvrages particuliers (points)")
    assert catalog.startEditing()
    for layer in (catalog, spatial):
        before = feature_count(layer)
        table = iface.showAttributeTable(layer)
        settle()
        add = table.findChild(QAction, 'gemapi_table_add')
        assert add and add.isEnabled(), (layer.name(), errors)
        add.trigger()
        settle()
        if layer.isSpatial():
            assert iface.activeLayer() == spatial and iface.actionAddFeature().isChecked()
            iface.actionPan().trigger()
        else:
            assert 'couche' in iface.messageBar().currentItem().text()
        assert feature_count(layer) == before and not layer.dataProvider().errors()
        table.close()
        settle()
    assert catalog.rollBack()
    table = iface.showAttributeTable(layer_for("desordres"))
    settle()
    assert not table.findChild(QAction, 'gemapi_table_add')
    table.close()
    settle()


def reproduce():
    """Diagnostic sur le seul ZIP de départ, chaque essai repart d’un groupe neuf."""
    layer = layer_for('prestataires')
    iface.setActiveLayer(layer)
    QgsSettings().setValue('/qgis/attributeTableLastAddFeatureMethod', 'attributeTable')
    for mode in (QgsDualView.AttributeTable, QgsDualView.AttributeEditor):
        assert layer.startEditing()
        table = iface.showAttributeTable(layer)
        settle()
        dual = next(sip.cast(w, QgsDualView) for w in table.findChildren(QWidget) if w.inherits('QgsDualView'))
        dual.setView(mode)
        settle()
        layer.dataProvider().clearErrors()
        before = feature_count(layer)
        action = table.findChild(QAction, 'mActionAddFeature')
        assert action.isEnabled()
        action.trigger()
        settle()
        error = layer.dataProvider().lastError()
        assert 'NOT NULL constraint failed: prestataires.nom' in error, error
        assert feature_count(layer) == before
        step(f"Vue {mode} — {error}")
        table.close()
        settle()
        assert layer.rollBack()
    assert layer.startEditing()
    exercise(iface.actionAddFeature(), layer, {'nom': 'Entreprise de recette'}, True)
    assert layer.rollBack()


def run():
    try:
        from gemapi_qgis import plugin
        from gemapi_qgis.native_layouts import PRINT_DIKE_ID
        from gemapi_qgis.session_data import set_local_author
        from gemapi_qgis.spatialite import connect
        assert 34400 <= Qgis.QGIS_VERSION_INT < 34500
        assert Path(plugin.__file__).resolve().is_relative_to((out/'profiles').resolve())
        step('Projet')
        folder = out/'Montagny de recette'
        # Simuler un QGZ 925 enregistré avant la nouvelle politique.
        from zipfile import ZipFile
        from xml.etree import ElementTree as ET
        qgz = folder / 'prestations_demo.qgz'

        def validation_rows():
            with closing(connect(folder / 'montagny.sqlite', readonly=True)) as reader:
                names = [name for name, in reader.execute("SELECT name FROM sqlite_master WHERE type='table'")]
                return {name: reader.execute(f'SELECT id,valid,version FROM "{name}" ORDER BY id').fetchall()
                        for name in names if {'id', 'valid', 'version'}.issubset(
                            row[1] for row in reader.execute(f'PRAGMA table_info("{name}")'))}

        original = validation_rows()
        with ZipFile(qgz) as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        xml = ET.fromstring(members['prestations_demo.qgs'])
        for layer in xml.findall('./projectlayers/maplayer'):
            default = layer.find("defaults/default[@field='valid']")
            if default is not None and layer.findtext('id') != PRINT_DIKE_ID:
                default.set('expression', '0')
        xml_text = ET.tostring(xml, encoding='unicode')
        # Des libellés personnalisés du même modèle doivent rester tels quels.
        xml_text = (xml_text.replace('Digues et tronçons"', 'Digues et tronçons virtuels"')
                    .replace('name="Tronçons"', 'name="Tronçons virtuels"')
                    .replace('>Tronçons</layername>', '>Tronçons virtuels</layername>')
                    .replace('Gestion des tronçons…', 'Éditer le tracé et les tronçons virtuels…'))
        xml_text = xml_text.replace("'Cours d’eau AH'", "'Section AH'").replace("'Zones de stockage AH'", "'Stockage AH'")
        expressions = {(layer.findtext('id'), field.get('name')): field.get('expression')
                       for layer in ET.fromstring(xml_text).findall('projectlayers/maplayer')
                       for field in layer.findall('expressionfields/field')
                       if field.get('name') in ('gemapi_parent', 'gemapi_parent_family')}
        members['prestations_demo.qgs'] = xml_text.encode('utf-8')
        with ZipFile(qgz, 'w') as archive:
            for name, content in members.items():
                archive.writestr(name, content)
        assert project.read(str(qgz))
        # La lecture du QGZ précède le rafraîchissement différé du contexte Desktop.
        tool = utils.plugins['gemapi_qgis']
        for _ in range(250):
            settle()
            if tool.context is not None and tool.context.path == (folder / 'montagny.sqlite').resolve():
                break
            QTest.qWait(20)
        assert tool.context is not None and tool.context.path == (folder / 'montagny.sqlite').resolve()
        assert validation_rows() == original
        assert project.mapLayersByName('Tronçons virtuels')
        assert project.layerTreeRoot().findGroup('Digues et tronçons virtuels')
        assert any('tronçons virtuels' in action.name().lower()
                   for layer in project.mapLayers().values() if hasattr(layer, 'actions')
                   for action in layer.actions().actions())
        for layer in project.mapLayers().values():
            if not hasattr(layer, 'fields'):
                continue
            for field in ('gemapi_parent', 'gemapi_parent_family'):
                index = layer.fields().indexOf(field)
                if index >= 0:
                    expression = layer.expressionField(index)
                    assert expression == expressions[layer.id(), field], (layer.name(), field)
            if layer.fields().indexOf('valid') >= 0:
                index = layer.fields().indexOf('valid')
                default = layer.defaultValueDefinition(index)
                assert not default.applyOnUpdate(), layer.name()
                if layer.id() == PRINT_DIKE_ID:
                    assert layer.readOnly() and not default.expression(), layer.name()
                else:
                    assert default.expression() == '1', layer.name()
                    if not layer.readOnly():
                        assert QgsVectorLayerUtils.createFeature(layer)['valid'] == 1, layer.name()
        assert 'gemapi_qgis' in utils.plugins
        baseline = 'version=0.9.30' in Path(plugin.__file__).with_name('metadata.txt').read_text(encoding="utf-8")
        selection = os.environ.get("GEMAPI_RECETTE_TABLES", "toutes")
        assert selection in {"toutes", "hors-statuts", "statuts"}
        if not baseline and selection != "statuts":
            test_project()

        with closing(connect(folder/'montagny.sqlite', readonly=True)) as db:
            report['moteurs'] = db.execute('SELECT sqlite_version(),spatialite_version(),geos_version()').fetchone()
            actor, = db.execute("SELECT id FROM techniciens WHERE actif ORDER BY id LIMIT 1").fetchone()
            set_local_author(db.path, actor)
            if baseline:
                reproduce()
            else:
                if selection != "statuts":
                    test_spatial()
                test_table(db, selection)
                if selection != 'statuts':
                    for table, expected in (('systemes', 0), ('vegetation', 1), ('equipements_mesure', None)):
                        uid, = db.execute(f'SELECT id FROM {table} WHERE valid IS ? LIMIT 1', (expected,)).fetchone()
                        layer, feature = next((layer, feature) for layer in project.mapLayers().values()
                                              if hasattr(layer, 'fields') and not layer.readOnly()
                                              and QgsDataSourceUri(layer.source()).table() == table
                                              and (layer.isSpatial() or table == 'systemes')
                                              for feature in layer.getFeatures() if feature['id'] == uid)
                        assert layer.startEditing()
                        from qgis.core import QgsVariantUtils
                        dialog = iface.getFeatureForm(layer, feature)
                        dialog.show()
                        settle()
                        form = dialog.attributeForm()
                        value = form.currentFormFeature()['valid']
                        assert QgsVariantUtils.isNull(value) if expected is None else int(value) == expected, (table, repr(value))
                        form.changeAttribute('commentaire', 'Précision de recette')
                        settle()
                        value = form.currentFormFeature()['valid']
                        assert QgsVariantUtils.isNull(value) if expected is None else int(value) == expected, (table, repr(value))
                        button = dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok)
                        assert button.isEnabled(), table
                        button.click()
                        settle()
                        dialog.deleteLater()
                        assert layer.commitChanges(), layer.commitErrors()
                        assert db.execute(f'SELECT commentaire FROM {table} WHERE id=?', (uid,)).fetchone() == ('Précision de recette',)
                        assert db.execute(f'SELECT valid FROM {table} WHERE id=?', (uid,)).fetchone() == (expected,)
        assert not errors, errors
        assert not report['demandes_python']
        (out/'resultat.json').write_text(json.dumps(report, ensure_ascii=False), encoding='utf-8')
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc() + str(errors), encoding='utf-8')
    finally:
        for layer in project.mapLayers().values():
            if hasattr(layer, 'isEditable') and layer.isEditable():
                layer.rollBack()
        iface.mapCanvas().stopRendering()
        iface.actionPan().trigger()
        QgsApplication.taskManager().cancelAll()
        QTimer.singleShot(500, finish)


def finish():
    if QgsApplication.taskManager().countActiveTasks():
        QTimer.singleShot(500, finish)
        return
    project.setDirty(False)
    timer.setProperty("fin_recette", True)
    step("Fermeture de Desktop")
    QMetaObject.invokeMethod(iface.mainWindow(), "close", Qt.QueuedConnection)


def check_dialogs():
    monitor()
    widget = QApplication.activeModalWidget()
    if widget and not widget.property("gemapi_logged"):
        widget.setProperty("gemapi_logged", True)
        step(widget.windowTitle())
        if isinstance(widget, QMessageBox) and not timer.property('fin_recette'):
            errors.append(widget.text())
            widget.reject()
        # Le profil et le projet appartiennent au lanceur. Ne répondre qu'à
        # la confirmation finale du projet de recette, jamais en cours de saisie.
        if (timer.property("fin_recette") and isinstance(widget, QMessageBox)
                and widget.windowTitle() == "Fermer le projet"
                and Path(project.fileName()).resolve().is_relative_to(out.resolve())):
            if "couches temporaires" in widget.text():
                widget.button(QMessageBox.Yes).click()


timer = QTimer(iface.mainWindow())
timer.timeout.connect(check_dialogs)
timer.start(100)
QTimer.singleShot(1000, run)
