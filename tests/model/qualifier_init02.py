"""Recetter la migration sur un projet autonome 0.8.11, dans un dossier temporaire."""
import argparse
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from qgis.core import QgsApplication, QgsExpression, QgsProject
from model.migrer_init02 import DIMENSIONS, migrate
from plugin.gemapi_qgis.spatialite import connect


def hashes(directory):
    return {p.relative_to(directory): sha256(p.read_bytes()).digest()
            for p in directory.rglob('*') if p.is_file()}


def project_xml(path):
    with ZipFile(path) as z:
        return ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.qgs'))))


def qualify(project, work):
    original = hashes(project.parent)
    target = migrate(project, work / "Projet déplacé")
    dbname = Path(next(n for n in original if n.suffix == ".sqlite"))
    # Même schéma installé à neuf sauf la définition des neuf vues ciblées.
    with closing(connect(project.parent / dbname, 'Lecture', readonly=True)) as a, closing(
            connect(target.parent / dbname, 'Lecture', readonly=True)) as b:
        catalogue = "SELECT name,sql FROM sqlite_schema"
        before, after = dict(a.execute(catalogue)), dict(b.execute(catalogue))
        assert before.keys() == after.keys()
        assert {k for k in before if before[k] != after[k]} == set(DIMENSIONS)
        for table, in a.execute("SELECT name FROM sqlite_schema WHERE type='table' AND sql LIKE '%) STRICT'"):
            assert a.execute(f'SELECT * FROM "{table}" ORDER BY rowid').fetchall() == b.execute(
                f'SELECT * FROM "{table}" ORDER BY rowid').fetchall(), table
    copied = hashes(target.parent)
    assert original.keys() == copied.keys()
    assert {k for k in original if original[k] != copied[k]} == {dbname, Path(project.name)}

    p = QgsProject.instance()
    assert p.read(str(target))
    assert len(p.mapLayers()) == 36 and all(l.isValid() for l in p.mapLayers().values())
    assert len(p.relationManager().relations()) == 71 and all(r.isValid() for r in p.relationManager().relations().values())
    for name in ('Contour administratif', 'Bassin versant'):
        layer, = p.mapLayersByName(name)
        assert not layer.readOnly() and layer.defaultValueDefinition(layer.fields().indexOf('id')).expression() == '1'
    for family, count in (('Mobilier', 6), ('Cheminements', 8), ('Végétation', 6)):
        catalog, = p.mapLayersByName(family + ' (catalogue)')
        preview = QgsExpression(catalog.displayExpression())
        context = catalog.createExpressionContext()
        ids = set()
        for f in catalog.getFeatures():
            ids.add(f['id'])
            context.setFeature(f)
            label = str(preview.evaluate(context))
            assert f['designation'] in label and not preview.hasEvalError(), (family, label)
        assert len(ids) == count
        listed = [f['id'] for dim in ('points', 'lignes', 'polygones')
                  for f in p.mapLayersByName(f'{family} ({dim})')[0].getFeatures()]
        assert sorted(listed) == sorted(ids)
    p.clear()
    second = migrate(target, work / "Deuxième copie")
    assert ET.tostring(project_xml(target)) == ET.tostring(project_xml(second))
    try:
        migrate(project, target.parent)
    except ValueError:
        pass
    else:
        raise AssertionError("Destination existante acceptée")
    assert hashes(project.parent) == original
    print("Neuf vues migrées, lignes STRICT et médias conservés, 36 couches et 71 relations valides, "
          "20 objets visibles, libellés, rejeu, refus d’écrasement et empreintes source vérifiés.")


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('projet', type=Path)
    source = args.parse_args().projet.resolve()
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / 'audits') as tmp:
        app = QgsApplication([], False, tmp)
        app.initQgis()
        qualify(source, Path(tmp))
