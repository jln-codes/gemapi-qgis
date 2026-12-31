"""Contrôler le dossier distribuable et ses index spatiaux sur une copie jetable."""
import argparse
import configparser
import csv
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
import lzma
import shutil
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sqlite3
import sys
import tarfile
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from qualifier_sqlite04 import compare_fixture
from montagny_witnesses import check_witnesses
from plugin.tools.build_plugin import (ARCHIVE_NAME, DEMO_MEMBER, DEMO_STORAGE, NOTICES, mobile_names, PHOTO_MANIFEST, check_files,
                                      extract_demo, validate_archive, validate_plugin, verify_manifest)
from plugin.gemapi_qgis.spatialite import EDITION, VERSION, connect, transaction

FULL = EDITION == "gemapi"
TERRITORIES = ("contour_administratif", "bassin_hydrographique") if FULL else ("contour_administratif",)
ROOT = Path(__file__).resolve().parents[2]
PRIVATE = re.compile(rb"(?:/home/|/Users/|/mnt/[a-z]/|/tmp/|[A-Za-z]:[\\/]Users[\\/]|"
                     rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
                     rb"(?:postgres(?:ql)?://)[^\s/@]+:[^\s/@]+@|"
                     rb"(?:MISTRAL_API_KEY|password)\s*=\s*[\"']?[A-Za-z0-9_-]{16,})", re.I)


def check_observation_photo_counts(db):
    counts = db.execute("""SELECT n, COUNT(*) FROM (
        SELECT COUNT(p.id) n FROM observations o LEFT JOIN photos p ON p.observation_id=o.id
        GROUP BY o.id) GROUP BY n ORDER BY n""").fetchall()
    # Les cinq visites de l'érosion ajoutées dans Montagny 02 n'ont pas de photo.
    assert counts == [(0, 144), (1, 16), (2, 4), (3, 2)], counts


def check_content(package):
    names = package.namelist()
    assert len(names) == len(set(names)) and package.testzip() is None
    for name in names:
        assert not PureWindowsPath(name).drive and not name.startswith(("/", "\\")) and ".." not in PurePosixPath(name).parts
        assert not PRIVATE.search(package.read(name)), f"Chemin privé ou valeur sensible dans {name}"


def check_invasive(layer):
    widget = layer.find("fieldConfiguration/field[@name='invasive']/editWidget")
    assert widget is not None and widget.get('type') == 'CheckBox', layer.findtext('layername')
    options = {o.get('name'): o.get('value') for o in widget.findall('config/Option/Option')}
    assert (options['CheckedState'], options['UncheckedState']) == ('1', '0')
    assert options.get('AllowNullState', options.get('AllowNull')) == 'false'
    default = layer.find("defaults/default[@field='invasive']")
    assert (default.get('expression'), default.get('applyOnUpdate')) == ('0', '0')
    assert layer.find(".//attributeEditorField[@name='invasive']") is not None
    assert layer.find("aliases/alias[@field='invasive']").get('name') == 'Végétation invasive'


def check_mobile_choices(layers, owner, db):
    """Contrôler les widgets réellement livrés dans les deux projets mobiles."""
    for kind in (4, 5, 6):
        source = f'|layername=p_vegetation_{kind}|option:NOLOCK=NO'
        check_invasive(next(layer for layer in layers if layer.findtext('datasource', '').endswith(source)))
    for layer in layers:
        for field in layer.findall('./fieldConfiguration/field'):
            name = field.get('name')
            widget = field.find('editWidget')
            if widget is None:
                continue
            if widget.get('type') == 'ValueMap':
                labels = [node.get('name') for node in widget.findall('./config/Option/Option/Option/Option')]
                assert labels and 'NULL' not in labels and labels.count('Indéfini') <= 1, (name, labels)
                if name == 'famille':
                    assert 'Indéfini' not in labels
            elif widget.get('type') == 'ValueRelation':
                options = {o.get('name'): o.get('value') for o in widget.findall('./config/Option/Option')}
                assert options.get('AllowNull') == 'false', name
                if name == 'type_desordre_id':
                    assert 'RefTypeDesordre:99' in options['FilterExpression']
                    assert "current_value('categorie_desordre_id')" in options['FilterExpression']
                    default = layer.find("defaults/default[@field='type_desordre_id']")
                    assert "'RefTypeDesordre:99'" in default.get('expression')
    for table in ('cotes', 'rives', 'positions', 'urgences', 'types_desordre', 'types_cheminement',
                  'types_structure', 'types_partie_physique', 'types_equipement_mesure',
                  'types_ouvrage_hydraulique', 'types_ouvrage_particulier', 'fonctions_structure',
                  'materiaux_structure', 'types_prestations', 'familles_vegetation'):
        labels = [r[0] for r in db.execute(f'SELECT libelle FROM {table}')]
        assert labels.count('Indéfini') == 1 and 'NULL' not in labels, table
    for table, count in (('types_prestations', 63), ('types_desordre', 69)):
        assert db.execute(f'SELECT count(DISTINCT id) FROM {table}').fetchone() == (count,)
    assert db.execute("SELECT id,libelle,categorie_id FROM types_desordre WHERE code='DPP'").fetchone() == (
        'RefTypeDesordre:88', 'Dégradation de palplanches', 'RefCategorieDesordre:7')
    category = owner.find("fieldConfiguration/field[@name='categorie_prestation_id']/editWidget")
    assert category.get('type') == 'ValueMap'
    kind = owner.find("fieldConfiguration/field[@name='type_prestation_id']/editWidget")
    assert kind.get('type') == 'ValueRelation'
    condition = kind.find("config/Option/Option[@name='FilterExpression']").get('value')
    assert "current_value('categorie_prestation_id')" in condition
    category_id, type_id = db.execute(
        "SELECT categorie_id, id FROM types_prestations WHERE libelle='Indéfini'").fetchone()
    category_default = owner.find("defaults/default[@field='categorie_prestation_id']")
    assert (category_default.get('expression'), category_default.get('applyOnUpdate')) == (repr(category_id), '0')
    type_default = owner.find("defaults/default[@field='type_prestation_id']")
    assert repr(type_id) in type_default.get('expression')


def verify_qfield(missions):
    sys.path.insert(0, str(ROOT / 'plugin'))
    from gemapi_qgis.photo_paths import MEDIA_DIRECTORY_PATTERN, valid_photo_reference
    from gemapi_qgis.terrain.association_store import COMMAND, OWNER, TABLE
    from gemapi_qgis.terrain.data import DIMENSIONS, FORMAT, PROJECT, STORE
    from gemapi_qgis.terrain.package import mobile_header, open_return

    assert (VERSION, FORMAT) == (926, 16)
    check_files(missions, set(mobile_names()))
    baseline = None
    full_shapes = {}
    for selective, name in enumerate(mobile_names()):
        with open_return(missions / name) as folder:
            _, srid, _, _, exchange, surveillance, scoped = mobile_header(folder)
            assert (srid, exchange, surveillance, scoped) == (2154, FORMAT, True, bool(selective))
            assert not (folder / 'patrimoine.sqlite').exists()
            assert (folder / (PROJECT + '.qml')).read_bytes() == (
                ROOT / 'plugin/gemapi_qgis/terrain' / (PROJECT + '.qml')).read_bytes()
            with ZipFile(folder / (PROJECT + '.qgz')) as archive:
                root = ElementTree.fromstring(archive.read(PROJECT + '.qgs'))
            assert root.findtext("properties/Patrimoine/edition") == EDITION
            layers = root.findall('./projectlayers/maplayer')
            assert layers and all(not (layer.findtext('datasource') or '').startswith('/') for layer in layers)
            for layer in layers:
                if layer.findtext('provider') == 'ogr':
                    assert layer.findtext('datasource').endswith('|option:NOLOCK=NO')
                if layer.find("fieldConfiguration/field[@name='valid']") is not None:
                    assert layer.find("fieldConfiguration/field[@name='valid']/editWidget").get('type') == 'Hidden'
                    default = layer.find("defaults/default[@field='valid']")
                    assert default.get('expression') == '0' and default.get('applyOnUpdate') == '0'
                assert 'tronçon virtuel' not in layer.findtext('layername', '').lower()
                assert 'tronçons virtuels' not in layer.findtext('layername', '').lower()
                context = layer.findtext('layername') in ('Contour administratif', 'Communes', 'Bassin versant')
                background = layer.get('type') == 'raster'
                private = layer.findtext('flags/Private') == '1'
                if private:
                    assert layer.findtext('flags/Searchable') == '0'
                    assert root.find(f"layer-tree-group//layer-tree-layer[@id='{layer.findtext('id')}']") is None
                assert layer.findtext('flags/Identifiable') == ('0' if context or background or private else '1'), layer.findtext('layername')
                if context or layer.findtext('layername') in ('Systèmes d’endiguement', 'Tronçons'):
                    assert layer.get('readOnly') == '1', layer.findtext('layername')
            tree = root.find('layer-tree-group')
            groups = [group.get('name') for group in tree.findall('layer-tree-group')]
            assert 'Suivi du patrimoine' in groups and groups[-1] == 'Fonds de carte'
            osm = tree.find("layer-tree-group[@name='Fonds de carte']/layer-tree-layer[@name='OpenStreetMap']")
            assert osm.get('checked') == 'Qt::Unchecked'
            assert any('tile.openstreetmap.org/' in layer.findtext('datasource', '') for layer in layers)
            owner, = [layer for layer in layers if layer.findtext('datasource', '').endswith(f'|layername={OWNER}|option:NOLOCK=NO')]
            related = {r.get('referencingLayer') for r in root.findall('relations/relation')
                       if r.get('referencedLayer') == owner.findtext('id')}
            roles = {l.findtext('datasource', '').partition('|layername=')[2].partition('|')[0]: l for l in layers}
            assert related == {roles['collecte_photos'].findtext('id')}
            assert owner.get('readOnly') == '1'
            for table in (OWNER, TABLE, 'collecte_validation', 'collecte_photos', 'catalogue',
                          'p_desordres_100', 'p_observations_100'):
                assert roles[table].findtext('flags/Private') == '1'
            for suffix in DIMENSIONS:
                for prefix in ('dessin', 'observation_geom', 'desordre_geom'):
                    shape = roles[f'{prefix}_{suffix}']
                    assert shape.findtext('flags/Private') == '1' and shape.get('readOnly') == '0'
                for prefix in ('suivi', 'visites', 'interventions'):
                    view = roles[f'{prefix}_{suffix}']
                    assert view.findtext('flags/Private') == '0' and view.get('readOnly') == '1'
            naming = roles['collecte_photos'].find(".//Option[@name='QFieldSync/attachment_naming']")
            expression = json.loads(naming.get('value'))['storage_key']
            assert "'medias/'" in expression and "'.{extension}'" in expression
            assert not (folder / 'photos').exists()
            assert all((folder / item).is_file() for item in ('NOTICE', 'LICENSE', 'SOURCES.md'))
            with closing(sqlite3.connect(folder / STORE)) as db:
                assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
                db.enable_load_extension(True)
                db.load_extension('mod_spatialite')
                db.enable_load_extension(False)
                assert not db.execute("SELECT 1 FROM gpkg_geometry_columns WHERE table_name='p_ah_100'").fetchone()
                for family in ('systemes', 'ah'):
                    name = f'carte_{family}'
                    if name not in roles:
                        assert scoped
                        continue
                    assert roles[name].get('readOnly') == '1'
                    assert db.execute('SELECT geometry_type_name FROM gpkg_geometry_columns WHERE table_name=?', (name,)).fetchone() == ('MULTIPOLYGON',)
                    assert db.execute(f'SELECT count(*) FROM {name} WHERE geom IS NULL').fetchone() == (0,)
                    try:
                        db.execute(f'UPDATE {name} SET designation=designation')
                    except sqlite3.IntegrityError as e:
                        assert 'Emprise patrimoniale consultative' in str(e)
                    else:
                        raise AssertionError(name)
                check_mobile_choices(layers, owner, db)
                assert db.execute('SELECT format FROM collecte_info').fetchall() == [(FORMAT,)]
                assert db.execute(f'SELECT count(*), count(DISTINCT id), count(verrou) FROM {OWNER}').fetchone() == (
                    (7, 7, 1) if scoped else (100, 100, 0))
                assert not db.execute("SELECT 1 FROM gpkg_geometry_columns WHERE table_name=?", (OWNER,)).fetchall()
                assert not db.execute(f"""SELECT 1 FROM {TABLE} a LEFT JOIN {OWNER} p ON p.id=a.prestation_id
                                           LEFT JOIN catalogue c ON c.famille=a.famille AND c.id=a.objet_id
                                           WHERE p.id IS NULL OR c.id IS NULL""").fetchall()
                assert db.execute(f'SELECT DISTINCT contribue_emprise FROM {TABLE}').fetchall() == [(1,)]
                couples = db.execute(f"SELECT objet_id,prestation_id FROM {TABLE} WHERE famille='desordres'").fetchall()
                assert len(couples) == len(set(couples)) == 3
                assert len({pair[0] for pair in couples}) == len({pair[1] for pair in couples}) == 2
                components = db.execute(f"""SELECT prestation_id,count(*),count(DISTINCT famille) FROM {TABLE}
                                             WHERE famille<>'desordres' GROUP BY prestation_id ORDER BY 2""").fetchall()
                assert [(n, families) for _, n, families in components] == (
                    [(1, 1), (4, 3)] if scoped else [(2, 2), (2, 2), (4, 3)])
                if scoped:
                    assert db.execute(f'SELECT id FROM {OWNER} WHERE verrou IS NOT NULL').fetchall() == [(components[0][0],)]
                representations = {}
                for prefix in ('dessin', 'carte'):
                    for suffix in DIMENSIONS:
                        table = f'{prefix}_{suffix}'
                        assert not {'designation', 'quantite'}.intersection(
                            row[1] for row in db.execute(f'PRAGMA table_info({table})'))
                        assert not db.execute(f"""SELECT 1 FROM {table} t LEFT JOIN {OWNER} p ON p.id=t.prestation_id
                                                  WHERE p.id IS NULL OR t.geom IS NULL""").fetchall()
                        origin = 'Prestation' if prefix == 'dessin' else 'Objets associés'
                        assert not db.execute(f'''SELECT 1 FROM {table} t JOIN {OWNER} p ON p.id=t.prestation_id
                            WHERE p.origine<>? OR (?='carte' AND p.verrou IS NULL)''', (origin,prefix)).fetchall()
                for suffix in DIMENSIONS:
                    for uid, geom in db.execute(f'SELECT id,GeomFromGPB(geom) FROM interventions_{suffix}'):
                        forms = representations.setdefault(uid, {})
                        assert geom and suffix not in forms
                        forms[suffix] = geom
                assert representations.keys() == {uid for uid, in db.execute(f'SELECT id FROM {OWNER}')}
                assert {uid for uid, shapes in representations.items() if len(shapes) > 1} == {
                    uid for uid, _, _ in components}
                if scoped:
                    # Même cliché complet pour la fiche dont une source n'a pas été embarquée.
                    for uid, shapes in representations.items():
                        assert shapes.keys() == full_shapes[uid].keys()
                        for dim, geom in shapes.items():
                            assert db.execute('SELECT ST_Equals(?,?)', (geom,full_shapes[uid][dim])).fetchone() == (1,)
                else:
                    full_shapes = representations
                assert not db.execute(f'SELECT 1 FROM {COMMAND}').fetchone()
                assert not db.execute('SELECT 1 FROM collecte_validation').fetchone()
                photo_count, = db.execute('SELECT count(*) FROM collecte_photos').fetchone()
                for key, in db.execute('SELECT storage_key FROM collecte_photos WHERE storage_key IS NOT NULL'):
                    assert valid_photo_reference(key) and MEDIA_DIRECTORY_PATTERN.fullmatch(str(PurePosixPath(key).parent))
                photos = sum(path.is_file() for path in (folder / 'medias').rglob('*'))
            if scoped:
                assert (photo_count, photos) == (8, 5)
                assert photo_count < baseline[0] and photos < baseline[1]
            else:
                baseline = photo_count, photos
                assert baseline == (143, 123)
            print(f'{name} · format {exchange} · {photo_count} fiches photo · {photos} fichiers')


def verify_other_edition(missions):
    """Examiner les missions de qualification de l’autre édition."""
    from gemapi_qgis.terrain.package import open_return

    check_files(missions, set(mobile_names()))
    for name in mobile_names():
        try:
            with open_return(missions / name):
                raise ValueError(f"Mission d’une autre édition acceptée · {name}")
        except ValueError as error:
            if not str(error).startswith("Édition de mission incompatible."):
                raise
            print(f"{EDITION} · {name} de l’autre édition refusé")


def verify(distribution, folder, reference, *, desktop_candidate=False, revision=None, missions=None):
    version = validate_plugin()
    if desktop_candidate:
        check_files(distribution, {f"{ARCHIVE_NAME}-{version}.zip"})
    else:
        verify_manifest(distribution, version, revision=revision)
        if missions is not None:
            verify_qfield(missions)
        if not FULL:
            from plugin.tools.seah import inspect_member
            for member in distribution.iterdir():
                inspect_member(member.name, member.read_bytes())
    plugin = distribution / f"{ARCHIVE_NAME}-{version}.zip"
    validate_archive(plugin)
    with ZipFile(plugin) as package:
        check_content(package)
        metadata = configparser.ConfigParser(interpolation=None)
        metadata.read_string(package.read("gemapi_qgis/metadata.txt").decode("utf-8"))
        assert metadata["general"]["qgisMinimumVersion"] == "3.44"
        assert metadata["general"]["version"] == version
        assert "plugin_dependencies" not in metadata["general"]
        assert [p for p in package.namelist() if p.endswith("/metadata.txt")] == ["gemapi_qgis/metadata.txt"]
        assert "gemapi_qgis/terrain/transfer.py" in package.namelist()
        payload = package.read("gemapi_qgis/" + DEMO_MEMBER)
    with tarfile.open(fileobj=BytesIO(lzma.decompress(payload))) as archive:
        names = archive.getnames()
        media = [name for name in names if name.endswith('.jpg')]
        assert len(names) == 39 and len(media) == 36
        mapping = DEMO_STORAGE["photo_manifest"](archive.extractfile(PHOTO_MANIFEST.name).read())
        assert all(archive.extractfile(name).read() == (ROOT / 'demo/photos' / Path(name).name).read_bytes()
                   for name in media)
    demo = folder / "Montagny"
    extract_demo(plugin, demo)
    with ZipFile(demo / "prestations_demo.qgz") as project:
        check_content(project)
        xml = ElementTree.fromstring(project.read("prestations_demo.qgs"))
    assert xml.findtext("properties/Patrimoine/edition") == EDITION
    layers = xml.findall("./projectlayers/maplayer")
    assert any(layer.findtext('layername') == 'Tronçons' for layer in layers)
    for layer in layers:
        default = layer.find("defaults/default[@field='valid']")
        if default is not None:
            expression = '' if layer.findtext('id') == 'patrimoine_digues_impression' else '1'
            if not expression:
                assert layer.get('readOnly') == '1'
            assert default.get('expression') == expression and default.get('applyOnUpdate') == '0'
        assert 'tronçons virtuels' not in layer.findtext('layername', '').lower()
    vectors = [layer for layer in layers if layer.findtext("provider") == "spatialite"]
    template = ElementTree.parse(ROOT / "demo/projet/montagny.qgs.in")
    from plugin.gemapi_qgis.project_template import complete_template
    complete_template(template.getroot())
    expected_ids = {layer.findtext("id") for layer in template.findall("./projectlayers/maplayer")}
    from plugin.gemapi_qgis.project_template import IGN_BACKGROUND_ORDER, OSM_ID, OSM_LICENSE
    ign = set(IGN_BACKGROUND_ORDER)
    assert {layer.findtext("id") for layer in layers if layer.findtext("id") != "patrimoine_digues_impression"} == expected_ids | ign
    backgrounds = xml.find("layer-tree-group/layer-tree-group[@name='Fonds de carte']")
    assert backgrounds.get("mutually-exclusive") == '1'
    nodes = backgrounds.findall("layer-tree-layer")
    assert tuple(node.get("id") for node in nodes) == (*IGN_BACKGROUND_ORDER, OSM_ID)
    assert nodes[-1].get("checked") == "Qt::Unchecked" and nodes[-1].get("name") == "OpenStreetMap"
    osm = next(layer for layer in layers if layer.findtext("id") == OSM_ID)
    assert osm.find("attribution").get("href") == OSM_LICENSE
    assert OSM_ID in xml.findtext("properties/CopyrightLabel/Label")
    epure = next(layer for layer in layers if layer.findtext("id") == "plan_ign_epure")
    assert epure.findtext("provider") == "xyzvectortiles" and epure.find("renderer") is not None
    assert {r.get("id") for r in xml.findall("relations/relation")} == {r.get("id") for r in template.findall("relations/relation")}
    for shape in ('points', 'lignes', 'polygones'):
        check_invasive(next(layer for layer in vectors if layer.findtext("id") == f"vegetation_{shape}_gemapi"))
    for table in ("prestataires", "techniciens", "types_prestations"):
        layer = next(layer for layer in vectors if f'table="{table}"' in layer.findtext("datasource"))
        title = "libelle" if table == "types_prestations" else "nom"
        assert layer.find(f"fieldConfiguration/field[@name='{title}']/editWidget").get("type") == "GemapiFeatureForm"
        widget = layer.find("fieldConfiguration/field[@name='actif']/editWidget")
        assert widget.get("type") == "CheckBox"
        assert {item.get("name"): item.get("value") for item in widget.findall("config/Option/Option")} == {
            "CheckedState": "1", "UncheckedState": "0", "AllowNull": "false"}
        default = layer.find("defaults/default[@field='actif']")
        assert (default.get("expression"), default.get("applyOnUpdate")) == ("1", "0")
        form = layer.find("attributeEditorForm")
        assert form.find(".//attributeEditorField[@name='id']") is None
        assert form.find(".//attributeEditorRelation") is None
        for field in ("cree_le", "cree_par", "date_modification", "modifie_par"):
            assert layer.find(f"editable/field[@name='{field}']").get("editable") == "0"
    for table in TERRITORIES:
        layer = next(layer for layer in layers if layer.findtext("id") == f"montagny_{table}")
        assert layer.find("fieldConfiguration/field[@name='nom']") is not None
        assert layer.find("aliases/alias[@field='nom']") is not None
        page = layer.find("attributeEditorForm/attributeEditorContainer[@name='Fiche']")
        trace = layer.find("attributeEditorForm/attributeEditorContainer[@name='Traçabilité']")
        assert [f.get('name') for f in trace.findall('attributeEditorField')] == [
            'version', 'cree_le_affichage', 'cree_par', 'date_modification_affichage', 'modifie_par']
        from plugin.gemapi_qgis.date_display import timestamp_expression
        for field in ('cree_le', 'date_modification'):
            formatted = layer.find(f"expressionfields/field[@name='{field}_affichage']")
            assert formatted.get('expression') == timestamp_expression(field)
            assert layer.find(f"editable/field[@name='{field}_affichage']").get('editable') == "0"
        note = page.find("attributeEditorTextElement[@name='Note :']")
        assert note is not None and note.text == "Un seul multipolygone autorisé."
        assert page.find("attributeEditorField[@name='nom']") is not None
        assert [f.get('name') for f in page.findall('attributeEditorField')] == [
            'nom', 'surface_km2_numerique']
        assert layer.find("attributetableconfig/columns/column[@name='surface_km2_numerique']").get("hidden") == "0"
        tree_layer = xml.find(f"./layer-tree-group//layer-tree-layer[@id='montagny_{table}']")
        assert tree_layer is not None and tree_layer.get("checked") == "Qt::Checked"
        assert layer.find("attributetableconfig/columns/column[@name='nom']") is not None
    assert all(layer.findtext("datasource").startswith("dbname='./montagny.sqlite' ") for layer in vectors)
    sectors, = [layer for layer in layers if layer.findtext("provider") == "virtual"]
    assert sectors.findtext("layername") == "Tronçons" and sectors.get("readOnly") == "1"
    assert sectors.findtext("datasource") == (
        "?layer=ogr:.%2Fmontagny.sqlite%7Clayername%3Dqgis_troncons_virtuels_carte:troncons:"
        "&query=SELECT%20*%20FROM%20troncons&uid=qgis_fid&geometry=geometry:LineString:2154")
    vectors.append(sectors)
    private, = [layer for layer in layers if layer.findtext("id") == "patrimoine_digues_impression"]
    assert private.findtext("provider") == "ogr" and private.findtext("flags/Private") == "1"
    assert xml.find("./layer-tree-group//layer-tree-layer[@id='patrimoine_digues_impression']") is None
    other = {layer.findtext("id"): layer for layer in layers if layer not in vectors and layer is not private}
    osm, = other.keys() - ign
    assert other[osm].findtext("provider") == "wms"
    assert "https://tile.openstreetmap.org/" in other[osm].findtext("datasource")
    for key, name in (("plan_ign_raster", "GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2"),
                      ("orthophotographies_ign", "ORTHOIMAGERY.ORTHOPHOTOS")):
        assert other[key].findtext("provider") == "wms"
        assert name in other[key].findtext("datasource")
    for element in xml.iter():
        for value in (element.text or "", *element.attrib.values()):
            assert not re.match(r"^(?:file:|/[^/]|[a-zA-Z]:[\\/]|\\\\)", value.strip()), element.tag

    db_path = demo / "montagny.sqlite"
    if reference:
        compare_fixture(db_path, reference)
    with closing(connect(db_path, "Distribution", readonly=True)) as db:
        check_witnesses(db.cursor(), sqlite=True)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        catalogue = db.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema "
                               "WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        payload = "".join("\t".join("" if value is None else str(value) for value in row) + "\n"
                          for row in catalogue).encode("utf-8")
        with (ROOT / "model/catalogues_926.csv").open(encoding="ascii") as stream:
            expected, = [r["sha256"] for r in csv.DictReader(stream) if r["profil"] == EDITION and r["srid"] == "2154"]
        assert sha256(payload).hexdigest() == expected, "Signature du catalogue installé"
        for table in TERRITORIES:
            fields = {row[1]: row for row in db.execute(f"PRAGMA table_xinfo({table})")}
            column = fields["nom"]
            assert column[2] == "TEXT" and column[3] == 0 and column[4] is None
            assert db.execute(f"SELECT COUNT(*) FROM {table} WHERE nom IS NOT NULL").fetchone() == (0,)
            assert fields["surface_km2"][6] == 2
            assert db.execute(f"SELECT surface_km2=ST_Area(geom)/1000000.0 FROM {table}").fetchall() == [(1,)]
        assert db.execute("PRAGMA user_version").fetchone() == (VERSION,)
        links = db.execute("SELECT desordre_id,prestation_id FROM prestations_objets WHERE desordre_id IS NOT NULL").fetchall()
        assert len(links) == len(set(links)) == 3
        assert len({pair[0] for pair in links}) == len({pair[1] for pair in links}) == 2
        assert all("prestations_objets" not in layer.findtext("datasource", default="")
                   for layer in vectors)

        sections = {row[1]: row for row in db.execute('PRAGMA table_xinfo(ah_sections)')}
        assert sections['longueur_m'][6] == 2
        assert sections['valid'][2:5] == ('INTEGER', 1, 'false')
        assert not {'valide_par', 'date_validation'}.intersection(sections)
        assert db.execute('SELECT DISTINCT valid FROM ah_sections').fetchall() == [(0,)]
        assert db.execute('SELECT count(*) FROM ah_sections WHERE longueur_m IS NOT ST_Length(geom_reference)').fetchone() == (0,)
        assert db.execute("SELECT categorie, count(*) FROM ah GROUP BY categorie ORDER BY categorie").fetchall() == [
            ("RC", 2), ("ZEC", 3 if FULL else 8)]
        storage = {row[1]: row for row in db.execute("PRAGMA table_xinfo(ah_stockage)")}
        assert "categorie" not in storage and all(storage[f"surface_{u}"][6] == 2 for u in ("m2", "ha", "km2"))
        assert db.execute("SELECT COUNT(*) FROM ah_stockage WHERE surface_ha IS NOT ST_Area(geom)/10000.0").fetchone() == (0,)
        urgency = next(row for row in db.execute("PRAGMA table_info(observations)") if row[1] == "urgence_id")
        assert urgency[3:5] == (1, "'RefUrgence:99'")
        assert db.execute("SELECT COUNT(*) FROM prestations__ah").fetchone() == (36 if FULL else 51,)
        assert db.execute("SELECT CheckSpatialMetaData()").fetchone() == (3,)
        originals = {p.name: p for p in (ROOT / "demo/photos").glob("*.jpg")}
        assert len(originals) == 36
        assert db.execute("SELECT count(*), count(DISTINCT storage_key) FROM photos").fetchone() == (143, 143)
        check_observation_photo_counts(db)
        missing, present = {}, set()
        for photo, uid, path in db.execute("SELECT id,prestation_id,storage_key FROM photos"):
            if path not in mapping:
                slot = int(Path(path).stem.rsplit("-", 1)[-1])
                assert path == f"photos/absente-test-pdf-{uid}-{slot}.jpg"
                assert not (demo / path).exists() and uid not in missing
                missing[uid] = slot
            else:
                assert path == f"photos/{photo}.jpg"
                present.add(path)
        assert list(missing.values()).count(1) == list(missing.values()).count(2) == 10
        assert len(present) == 123 and present == set(mapping)
        if not desktop_candidate:
            for name, source in NOTICES.items():
                assert (distribution / name).read_bytes() == source.read_bytes(), name
        assert {file.relative_to(demo).as_posix() for file in (demo / "photos").iterdir()} == present
        files = [demo / path for path in present]
        assert len({path.stat().st_ino for path in files}) == 123
        for path, name in mapping.items():
            file = demo / path
            assert not file.is_symlink() and file.stat().st_nlink == 1
            assert file.read_bytes() == originals[name].read_bytes(), path
        assert db.execute("SELECT count(*) FROM _ecriture").fetchone() == (0,)
        views = dict(db.execute("SELECT view_name,read_only FROM views_geometry_columns"))
        assert views and all(views.values())
        for name in views:
            assert db.execute("SELECT 1 FROM sqlite_schema WHERE name=? AND type='view'", (name,)).fetchone()
        geometry = db.execute("SELECT f_table_name,f_geometry_column,srid,coord_dimension,spatial_index_enabled FROM geometry_columns").fetchall()
        assert (len(geometry), sum(row[4] for row in geometry)) == ((39, 34) if FULL else (37, 33))
        for table, field, srid, dimension, _ in geometry:
            assert srid == 2154 and dimension == 2
            assert not db.execute(f'SELECT 1 FROM "{table}" WHERE "{field}" IS NOT NULL AND '
                                  f'(ST_SRID("{field}")<>2154 OR ST_IsValid("{field}")<>1) LIMIT 1').fetchone(), (table, field)
    # CheckSpatialIndex utilise une table temporaire de travail sur la copie extraite.
    with closing(sqlite3.connect(db_path)) as db:
        db.enable_load_extension(True)
        db.load_extension("mod_spatialite")
        db.enable_load_extension(False)
        for table, field, _, _, indexed in geometry:
            if indexed:
                assert db.execute("SELECT CheckSpatialIndex(?,?)", (table, field)).fetchone() == (1,), (table, field)
    # Vérifier les permissions et la saisie des libellés sur une copie jetable.
    named_path = folder / "nom-test.sqlite"
    shutil.copyfile(db_path, named_path)
    with closing(sqlite3.connect(named_path)) as raw:
        raw.enable_load_extension(True)
        raw.load_extension("mod_spatialite")
        raw.enable_load_extension(False)
        try:
            raw.execute("UPDATE contour_administratif SET nom='refusé'")
        except sqlite3.DatabaseError:
            raw.rollback()
        else:
            raise AssertionError("Modification sans contexte GEMAPI acceptée")
    names = {"contour_administratif": "Contour de recette",
             "bassin_hydrographique": "Bassin de recette"}
    with closing(connect(named_path, readonly=True)) as db:
        actor, = db.execute("SELECT id FROM techniciens WHERE actif=1 ORDER BY id LIMIT 1").fetchone()
    with closing(connect(named_path, actor)) as db:
        with transaction(db):
            for table in TERRITORIES:
                name = names[table]
                db.execute(f"UPDATE {table} SET nom=?", (name,))
    with closing(connect(named_path, readonly=True)) as db:
        for table in TERRITORIES:
            name = names[table]
            assert db.execute(f"SELECT nom FROM {table}").fetchone() == (name,)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    print(f"Modèle {VERSION}, {len(geometry)} colonnes géométriques, {sum(row[4] for row in geometry)} index spatiaux, "
          f"{len(views)} vues spatiales en lecture seule, {len(media)} JPEG sources, "
          f"{len(present)} JPEG matérialisés, {len(vectors)} couches locales.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("--reference", type=Path, help="Base témoin pour les tables de la démonstration et le catalogue")
    parser.add_argument("--candidat-desktop", action="store_true",
                        help="Contrôler le ZIP Desktop seul avant la qualification coordonnée QField")
    parser.add_argument("--revision", help="SHA Git attendu dans le manifeste de distribution")
    parser.add_argument("--missions", type=Path, help="Dossier des deux missions de qualification, hors distribution")
    parser.add_argument("--missions-autre-edition", type=Path, help="Missions de qualification de l’autre édition pour les essais croisés")
    args = parser.parse_args()
    if args.revision and args.candidat_desktop:
        parser.error("--revision nécessite le lot complet")
    (ROOT / "audits").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / "audits") as folder:
        verify(args.distribution, Path(folder), args.reference, desktop_candidate=args.candidat_desktop,
               revision=args.revision, missions=args.missions)
        if args.missions_autre_edition:
            verify_other_edition(args.missions_autre_edition)
