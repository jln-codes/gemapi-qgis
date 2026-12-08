"""Relit une copie du paquet et vérifie les valeurs proposées par le moteur QGIS."""

import argparse
from hashlib import sha256
from datetime import date, datetime, timedelta, timezone
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from uuid import UUID

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject, QgsExpression, QgsExpressionContext, QgsExpressionContextUtils, QgsVectorLayerUtils

from collecte import DIMENSIONS, REFERENCES, ROOT, TARGETS


def verify(project):
    catalog, = project.mapLayersByName('Catalogue patrimonial')
    items = list(catalog.getFeatures())
    for suffix, (_, label) in DIMENSIONS.items():
        layer, = project.mapLayersByName(f'Saisie · {label}')
        assert layer.isValid() and not layer.readOnly()
        feature = QgsVectorLayerUtils.createFeature(layer)
        assert str(UUID(feature['id'])) == feature['id']
        stamp = datetime.fromisoformat(feature['capture_le'])
        assert abs(stamp - datetime.now(timezone.utc)) < timedelta(seconds=10), stamp
        assert feature['date_debut'] == feature['date_fin'] == date.today().isoformat()
        assert feature['position'] == 'Indéfini' and feature['rive'] == 'Indéfinie'
        parent = layer.fields().indexFromName('parent_id')
        config = layer.editorWidgetSetup(parent).config()
        for family in TARGETS:
            feature['famille'] = family
            expected = {item['id'] for item in items if item['famille'] == family}
            context = QgsExpressionContext(QgsExpressionContextUtils.globalProjectLayerScopes(catalog))
            context.appendScope(QgsExpressionContextUtils.formScope(feature))
            expr = QgsExpression(config['FilterExpression'])
            selected = set()
            for item in items:
                context.setFeature(item)
                if expr.evaluate(context):
                    assert item[config['Value']] and item[config['Value']] != item[config['Key']]
                    selected.add(item[config['Key']])
            assert selected == expected, family
            feature['parent_id'] = next(iter(selected))
            valid, errors = QgsVectorLayerUtils.validateAttribute(layer, feature, parent)
            assert valid, (family, errors)
            feature['parent_id'] = next(item['id'] for item in items if item['famille'] != family)
            assert not QgsVectorLayerUtils.validateAttribute(layer, feature, parent)[0], family
        for field in REFERENCES.values():
            index = layer.fields().indexFromName(field)
            config = layer.editorWidgetSetup(index).config()
            reference = project.mapLayer(config['Layer'])
            assert reference.isValid() and reference.readOnly()
            options = {item[config['Key']]: item[config['Value']] for item in reference.getFeatures()}
            assert options and all(name and name != key for key, name in options.items()), field
            if field == 'statut_id':
                assert feature[field] in options
        page_names = [page.name() for page in layer.editFormConfig().tabs()]
        assert page_names == ['Prestation', 'Détails', 'Photos'], page_names
        for field in ('photo_1', 'photo_2'):
            setup = layer.editorWidgetSetup(layer.fields().indexFromName(field))
            assert setup.type() == 'ExternalResource' and setup.config()['RelativeStorage'] == 1
    for layer in project.mapLayers().values():
        if layer.providerType() == 'spatialite':
            uri = QgsDataSourceUri(layer.source())
            assert layer.isValid() and layer.readOnly() and 'query_only=ON' in uri.params('pragma')
            assert 0 < layer.featureCount() == sum(1 for _ in layer.getFeatures()), layer.name()
    print(f'{len(items)} objets · 13 familles × 3 couches · listes, contraintes et défauts vérifiés (PyQGIS)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dossier', type=Path, help='Dossier terrain décompressé')
    args = parser.parse_args()
    with TemporaryDirectory(dir=ROOT / 'audits') as tmp:
        folder = Path(tmp) / 'Copie déplacée'
        shutil.copytree(args.dossier, folder)
        os.environ['TMPDIR'] = tmp
        app = QgsApplication([b'qgis'], False, tmp)
        app.setPrefixPath('/usr', True)
        app.initQgis()
        project = QgsProject.instance()
        database = folder / 'montagny.sqlite'
        before = sha256(database.read_bytes()).digest()
        assert project.read(str(folder / 'montagny_terrain.qgz'))
        verify(project)
        project.clear()
        assert sha256(database.read_bytes()).digest() == before
        print('Lecture complète du patrimoine et des fiches ; SHA-256 de Montagny identique.')
        app.exitQgis()
