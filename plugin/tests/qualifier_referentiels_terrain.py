"""Tester les listes dynamiques et les écritures terrain sur une copie de Montagny 923."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil

from qgis.core import (QgsApplication, QgsExpression, QgsExpressionContext, QgsExpressionContextUtils,
                       QgsFeature, QgsProject, QgsVariantUtils)

from gemapi_qgis.spatialite import connect
from gemapi_qgis.suivi import UNDEFINED_DISORDER_TYPE
from gemapi_qgis.terrain.data import PROJECT, STORE, exchange_db
from gemapi_qgis.terrain.heritage import UNSET
from gemapi_qgis.terrain.package import prepare
from gemapi_qgis.terrain.scope import Selection
from gemapi_qgis.terrain.transfer import integrate, preview
from qualifier_qfield_02b import create_prestation, feature, with_store
from qualifier_qfield_03a import create, create_disorder
from qualifier_qfield_03b import blocked


def check_filter(layer, family, source):
    category, field = f'categorie_{family}_id', f'type_{family}_id'
    index = layer.fields().indexFromName(field)
    config = layer.editorWidgetSetup(index).config()
    options = QgsProject.instance().mapLayer(config['Layer'])
    expression = QgsExpression(config['FilterExpression'])
    test = QgsExpression(layer.constraintExpression(index))
    assert not test.hasParserError(), test.parserErrorString()
    definition = layer.defaultValueDefinition(index)
    default = QgsExpression(definition.expression())
    assert definition.applyOnUpdate() and not default.hasParserError(), default.parserErrorString()
    context = QgsExpressionContext()
    context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))
    form = QgsFeature(layer.fields())
    form.setValid(True)
    disorder = family == 'desordre'
    table = 'types_desordre' if disorder else 'types_prestations'
    rows = dict(source.execute(f'SELECT id,categorie_id FROM {table}'))
    categories = sorted(set(rows.values()))
    if disorder:
        categories.insert(0, UNSET)
    context.setFeature(form)
    fallback = default.evaluate(context)
    assert fallback == (UNDEFINED_DISORDER_TYPE if disorder else source.execute(
        "SELECT id FROM types_prestations WHERE code='INDEFINI'").fetchone()[0])
    for selected in categories:
        form[category] = selected
        current = QgsExpressionContext()
        current.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(options))
        current.appendScope(QgsExpressionContextUtils.formScope(form))
        keys = []
        for item in options.getFeatures():
            current.setFeature(item)
            if expression.evaluate(current):
                keys.append(item['id'])
            assert not expression.hasEvalError(), expression.evalErrorString()
        expected = [k for k, c in rows.items() if c == selected or disorder and k == UNDEFINED_DISORDER_TYPE]
        assert sorted(keys) == sorted(expected), (layer.name(), selected, keys, expected)
        for key in (keys[0], next(k for k in rows if k not in keys)):
            form[field] = key
            context.setFeature(form)
            assert bool(test.evaluate(context)) == (key in keys), (test.evalErrorString(), key)
            actual = default.evaluate(context)
            assert not default.hasEvalError(), default.evalErrorString()
            if key in keys:
                assert actual == key
            elif disorder or selected == rows[fallback]:
                assert actual == fallback, (selected, actual)
            else:
                assert QgsVariantUtils.isNull(actual), (selected, actual)
    if disorder:
        isolated = next(k for k in rows if k != UNDEFINED_DISORDER_TYPE)
        form[category] = UNSET
        form[field] = form['type_sans_categorie'] = isolated
        context.setFeature(form)
        assert test.evaluate(context) and default.evaluate(context) == isolated
        current = QgsExpressionContext()
        current.appendScope(QgsExpressionContextUtils.formScope(form))
        visible = []
        for item in options.getFeatures():
            current.setFeature(item)
            if expression.evaluate(current):
                visible.append(item['id'])
        assert set(visible) == {isolated, UNDEFINED_DISORDER_TYPE}
    print(layer.name(), len(categories), 'filtres vérifiés', flush=True)


def check_project(folder, source):
    project = QgsProject.instance()
    assert project.read(str(folder / (PROJECT + '.qgz')))
    try:
        layer, = project.mapLayersByName('Prestations')
        check_filter(layer, 'prestation', source)
        count = 0
        for layer in project.mapLayers().values():
            if '|layername=p_' in layer.source() and layer.fields().indexFromName('date_debut') >= 0:
                start = layer.fields().indexFromName('date_debut')
                assert not layer.defaultValueDefinition(start).applyOnUpdate()
                assert layer.defaultValueDefinition(start).expression() == "format_date(now(), 'yyyy-MM-dd')"
                assert not layer.editorWidgetSetup(start).config()['allow_null']
            if '|layername=p_observations_' in layer.source():
                index = layer.fields().indexFromName('urgence_id')
                definition = layer.defaultValueDefinition(index)
                assert definition.applyOnUpdate()
                feature = QgsFeature(layer.fields())
                feature['urgence_id'] = 'RefUrgence:4'
                for family, expected in [('desordres', 'RefUrgence:4'), ('reseaux_equipements', 'RefUrgence:99')]:
                    feature['famille'] = family
                    assert layer.defaultValue(index, feature) == expected
            if '|layername=p_desordres_' in layer.source():
                count += 1
                check_filter(layer, 'desordre', source)
        assert count == 1  # Une seule fiche de désordre, quel que soit le dessin.
    finally:
        project.clear()


def qualify(fixture, out):
    office = out / 'bureau'
    shutil.copytree(fixture, office)
    source = office / 'montagny.sqlite'
    with closing(connect(source, readonly=True)) as db:
        author, importer = [uid for uid, in db.execute('SELECT id FROM techniciens WHERE actif=1 ORDER BY nom LIMIT 2')]
        digue, = db.execute("SELECT id FROM digues WHERE designation='Digue des Saules'").fetchone()
        category, kind = db.execute("SELECT categorie_id,id FROM types_prestations WHERE libelle='Hydrocurage'").fetchone()
        other, = db.execute("SELECT categorie_id FROM types_prestations WHERE code='INDEFINI'").fetchone()
        fault_category, fault_kind = db.execute("SELECT categorie_id,id FROM types_desordre WHERE code='VEI'").fetchone()
        position, = db.execute("SELECT id FROM positions WHERE libelle='Pied de talus'").fetchone()
    selection = Selection(objects=(('digues', digue),))
    folder, receipt = prepare(source, office, out / 'terrain', author, selection=selection)
    with closing(connect(source, readonly=True)) as db:
        check_project(folder, db)
    parent = dict(famille='digues', parent_id=digue)
    ids = {}

    def fieldwork(store):
        ids['prestation'] = create_prestation(store, categorie_prestation_id=category, type_prestation_id=kind,
                                              **parent)
        ids['network'] = create(store, 'p_reseaux_equipements_4', 4, author, dict(
            nature_id='PYL', service_id='ELE', implantation_id='AER', **parent))
        ids['visit'] = create(store, 'p_observations_100', 100, author, dict(
            famille='reseaux_equipements', parent_id=ids['network'], date_observation='2026-04-04'))
        blocked(lambda: feature(store, 'p_observations_100', ids['visit'], urgence_id='RefUrgence:4'),
                'Urgence réservée')
        ids['haie'] = create(store, 'p_vegetation_4', 4, author, dict(
            famille_vegetation='HAIE', position_id=position, invasive=1, **parent))
        ids['desordre'] = create_disorder(store, 4, author, dict(
            categorie_desordre_id=fault_category, type_desordre_id=fault_kind, **parent))
        blocked(lambda: feature(store, 'collecte_prestations', ids['prestation'], categorie_prestation_id=other),
                'Type incompatible')
        blocked(lambda: feature(store, 'p_vegetation_4', ids['haie'], invasive=2), 'Végétation invasive')

    with_store(folder, fieldwork)
    with exchange_db(folder / STORE) as mobile:
        assert mobile.execute('SELECT format FROM collecte_info').fetchone()[0] == 16
    plan = preview(source, office, folder, receipt)
    assert not (plan.errors or plan.conflicts) and len(plan.steps) == 5, plan.summary()
    integrate(source, office, folder, receipt, importer, plan)
    replay = preview(source, office, folder, receipt)
    assert replay.replayed == 5 and not (replay.steps or replay.errors or replay.conflicts), replay.summary()
    with closing(connect(source, readonly=True)) as db:
        assert db.execute('SELECT type_prestation_id FROM prestations WHERE id=?',
                          (ids['prestation'],)).fetchone() == (kind,)
        assert db.execute("SELECT designation,service_id,implantation_id FROM reseaux_equipements WHERE id=?",
                          (ids['network'],)).fetchone() == ('PYL-1', 'ELE', 'AER')
        assert db.execute("SELECT reseau_equipement_id,urgence_id FROM observations WHERE id=?",
                          (ids['visit'],)).fetchone() == (ids['network'], 'RefUrgence:99')
        assert db.execute('SELECT invasive,position_id FROM vegetation WHERE id=?',
                          (ids['haie'],)).fetchone() == (1, position)
        assert db.execute('SELECT type_desordre_id FROM desordres WHERE id=?',
                          (ids['desordre'],)).fetchone() == (fault_kind,)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
    print('Retour sélectif · Hydrocurage, Haie invasive, Pied de talus et VEI · rejeu sans doublon')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('fixture', type=Path)
    cli.add_argument('sortie', type=Path)
    args = cli.parse_args()
    args.sortie.mkdir()
    app = QgsApplication([], False)
    app.initQgis()
    qualify(args.fixture.resolve(), args.sortie.resolve())
