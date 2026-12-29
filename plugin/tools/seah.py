"""Composition hors ligne du candidat SEAH-Suivi dans un arbre neuf."""
import ast
from hashlib import sha256
import json
from io import BytesIO
import tarfile
from zipfile import ZipFile
from pathlib import Path
import re
import shutil
import subprocess
import sys
from uuid import UUID, uuid5
from xml.etree import ElementTree as ET

from model.profils import APPLICATIONS, SEAH, specialise
from plugin.gemapi_qgis.database_builder import SCHEMA, statements

ROOT = Path(__file__).resolve().parents[2]
EXCLUSIVE = {"assistant.py", "assistant_dialog.py", "voice.py"}
FORBIDDEN = (b"milieu_naturel", b"milieux_naturels", b"milieu naturel", b"milieux naturels", b"bassin_hydrographique", b"bassin hydrographique", b"bassin_versant",
             b"bassin versant", b"assistant", b"mistral", b"voxtral", b"qtmultimedia", b"voice.py",
             b"load_draft", b"open_creation_draft", b"brouillon ia", b"transcription_endpoint")


def write_text(path, text):
    """Les sources composées ont les mêmes octets sur Windows et Linux."""
    path.write_text(text, encoding="utf-8", newline="\n")


def forbidden(content):
    lower = content.lower()
    return next((word for word in FORBIDDEN if word in lower), None)


def project(path):
    tree = ET.parse(path)
    root = tree.getroot()
    excluded = re.compile("milieux[ _]naturels|milieu[ _]naturel|bassin_hydrographique|bassin versant", re.I)
    layers = root.find("projectlayers")
    removed = {layer.findtext("id") for layer in layers if excluded.search(layer.findtext("id"))}
    if len(removed) != 3:
        raise ValueError(f"Couches à exclure inattendues {removed}")
    for layer in list(layers):
        if layer.findtext("id") in removed:
            layers.remove(layer)
    term = 'if("milieu_naturel_id" IS NULL,0,1)'
    for parent in root.iter():
        for node in list(parent):
            if node.tag == "constraint" and term in node.get("exp", ""):
                node.set("exp", node.get("exp").replace(term + " + ", "").replace(" + " + term, ""))
            if excluded.search(" ".join([node.text or "", *node.attrib.values()])):
                parent.remove(node)
    tree.write(path, encoding="utf-8", xml_declaration=True)
    write_text(path, identity(brand(path.read_text(encoding="utf-8"))))


def montagny(root):
    """Les cinq dessins fictifs représentent ici des zones de stockage indépendantes."""
    from osgeo import ogr
    data = root / "demo/data"
    for path in sorted(data.glob("1[456]_*.json")):
        result = []
        for table, record in json.loads(path.read_text(encoding="utf-8")):
            if table == "milieux_naturels":
                shape = ogr.CreateGeometryFromWkb(bytes.fromhex(record["geom"]["wkb_hex"]))
                if shape.GetGeometryCount() != 1:
                    raise ValueError("Dessin de stockage Montagny inattendu")
                ref = UUID(record["id"])
                ah = str(uuid5(ref, "aménagement fictif"))
                result.append(("ah", dict(id=ah, designation="ZEC · " + record["designation"],
                                          categorie="ZEC", date_debut=record["date_debut"], cree_le=record["cree_le"],
                                          geom={"wkb_hex": shape.ExportToWkb(ogr.wkbNDR).hex()})))
                record.update(id=str(uuid5(ref, "stockage fictif")), ah_id=ah,
                              geom={"wkb_hex": shape.GetGeometryRef(0).ExportToWkb(ogr.wkbNDR).hex()})
                table = "ah_stockage"
            if ref_id := record.pop("milieu_naturel_id", None):
                if record.get("ah_stockage_id"):
                    raise ValueError("Double rattachement dans le scénario Montagny")
                record["ah_stockage_id"] = str(uuid5(UUID(ref_id), "stockage fictif"))
            result.append((table, record))
        write_text(path, json.dumps(result, ensure_ascii=False))
    subprocess.run([sys.executable, str(data / "generer_patrimoine.py")], check=True, cwd=root)


def brand(text):
    return re.sub(r"\bGEMAPI(?:-QGIS)?\b", "SEAH-Suivi",
                  text.replace("gemapi-qgis", "seah-suivi-qgis"))


def identity(text):
    return text.replace("gemapi_qgis", "seah_suivi_qgis")


def green_icon(source, path):
    # Exchange the green and blue channels in both representations.
    if path.suffix == ".svg":
        text = source.read_text(encoding="utf-8").replace("fond bleu", "fond vert")
        write_text(path, text.replace("#2a4863", "#2a6348"))
    else:
        from PIL import Image
        with Image.open(source) as image:
            red, green, blue = image.split()
            Image.merge("RGB", (red, blue, green)).save(path)


def shared(text):
    """Sélectionner les blocs communs sans tolérer un marqueur orphelin."""
    result = []
    inside = False
    for line in text.splitlines(keepends=True):
        if line.strip() in ("# BEGIN GEMAPI", "# END GEMAPI"):
            opening = line.strip() == "# BEGIN GEMAPI"
            if inside == opening:
                raise ValueError(f"Délimitation incorrecte {line}")
            inside = opening
        elif not inside:
            result.append(line)
    if inside:
        raise ValueError("Bloc GEMAPI non terminé")
    return "".join(result)


EXCLUDED_KEYS = {
    "milieux_naturels", "milieu_naturel", "milieu_naturel_id", "prestations__milieux_naturels",
    "qgis_prestations__milieux_naturels", "bassin_hydrographique", "Milieux naturels", "assistant",
}


def optional_item(item):
    if isinstance(item, ast.Tuple) and item.elts:
        item = item.elts[0]
    return (isinstance(item, ast.Constant) and item.value in EXCLUDED_KEYS
            or isinstance(item, ast.Attribute) and item.attr in {"assistant", "assistantButton"})


def catalogues(text):
    """Retirer des entrées entières, y compris les paires et les tuples à un élément."""
    lines = text.encode().splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    changes = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Dict):
            pairs = [(key, value) for key, value in zip(node.keys, node.values) if not optional_item(key)]
            if len(pairs) == len(node.keys):
                continue
            node.keys = [k for k, _ in pairs]
            node.values = [v for _, v in pairs]
        elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            keep = [item for item in node.elts if not optional_item(item)]
            if len(keep) == len(node.elts):
                continue
            node.elts = keep
        elif (isinstance(node, ast.IfExp) and isinstance(node.test, ast.Compare)
              and len(node.test.comparators) == 1 and optional_item(node.test.comparators[0])):
            changes.append((offsets[node.lineno-1]+node.col_offset,
                            offsets[node.end_lineno-1]+node.end_col_offset, ast.unparse(node.orelse).encode()))
            continue
        else:
            continue
        changes.append((offsets[node.lineno-1]+node.col_offset,
                        offsets[node.end_lineno-1]+node.end_col_offset, ast.unparse(node).encode()))
    data = text.encode()
    result = []
    offset = 0
    for start, end, replacement in sorted(changes):
        if start >= offset:
            result.extend((data[offset:start], replacement))
            offset = end
    return b"".join([*result, data[offset:]]).decode()


# Expressions SQL, QML et règles de présentation propres au socle complet.
CLAUSES = {
    "disorder_names.py": [("la digue, l’AH et le site.", "la digue et l’AH.")],
    "surveillance_report_data.py": [("    # La clé de l'ancien rapport est au singulier pour les sites.\n", "")],
    "creation.py": [("A site and its children", "A parent and its children")],
    "permanent.py": [("main.assistant is not None or ", "")],
    "heritage_transfer.py": [("spec.table == 'milieux_naturels' or ", "")],
    "photo_paths.py": [("|milieux_naturels", "")],
    "report_scope.py": [("CASE a.famille WHEN 'milieux_naturels' THEN 'milieu_naturel' ELSE a.famille END", "a.famille")],
    "report_data.py": [(",'milieu_naturel','digues'", ",'digues'")],
}


def application(name, text):
    text = shared(text)
    for fragment, replacement in CLAUSES.get(name, ()):
        if text.count(fragment) != 1:
            raise ValueError(f"{name} · expression à vérifier {fragment!r}")
        text = text.replace(fragment, replacement)
    if name.endswith(".py") and forbidden(text.encode()):
        text = catalogues(text)
    text = text.replace('EDITION = "gemapi"', 'EDITION = "seah-suivi"')
    return brand(text.replace("APPLICATION_ID = 1195724097", f"APPLICATION_ID = {APPLICATIONS[SEAH]}"))


def notice(text):
    text = re.sub(r"^# Assistant IA\n.*?(?=^# Aide)", "", text, flags=re.M | re.S)
    text = re.sub(r" Le contour du bassin versant .*?sélective\.", "", text)
    text = re.sub(r"^\| bassin_versant.*\n", "", text, flags=re.M)
    return brand(text.replace(", l’assistant", "").replace("Assistant IA et ", "")
                 .replace(" et milieux naturels", "").replace(", un milieu naturel", "")
                 .replace(" ou le milieu naturel", "").replace("la digue, l’AH ou le site.", "la digue ou l’AH.").replace(", le bassin versant", "")
                 .replace(", sites,", ",").replace(" et `bassin_versant.gpkg`", "")
                 .replace("les deux contours dérivés", "le contour dérivé")
                 .replace("Les trois fichiers", "Les deux fichiers")
                 .replace(" et le bassin de surveillance sont des assemblages", " est un assemblage"))


def layout_designations(content):
    """Le nom métier d'une zone de stockage peut contenir le mot « Bassin ».

    Écarter uniquement ce mot des quatre attributs du titre automatique
    vérifié. Les termes des familles exclues restent contrôlés sur le XML brut.
    """
    try:
        root = ET.fromstring(content)
    except ET.ParseError as error:
        raise ValueError("Document QGIS illisible.") from error
    for layout in root.findall('./Layouts/Layout'):
        properties = {node.get('name'): node for node in layout.findall('./customproperties/Option/Option')}
        edition = properties.get('patrimoine/layout/edition')
        key = properties.get('patrimoine/layout/key')
        name = properties.get('patrimoine/layout/name')
        title = properties.get('patrimoine/layout/title')
        label = layout.find('./LayoutItem[@id="Titre"]')
        if any(node is None for node in (edition, key, name, title, label)):
            continue
        value = title.get('value', '')
        if (edition.get('value') == 'seah-suivi' and re.fullmatch(r'ah_stockage/[a-f0-9-]{36}', key.get('value', ''))
                and value.startswith('Zones de stockage AH — Bassin ')
                and value == layout.get('name') == name.get('value') == label.get('labelText')):
            checked = re.sub(r'\bbassin\b', '', value, flags=re.I)
            layout.set('name', checked)
            name.set('value', checked)
            title.set('value', checked)
            label.set('labelText', checked)
    return ET.tostring(root, encoding='unicode')


def inspect_member(name, content):
    """Complément du contrôle public, après vérification des tailles et chemins."""
    if name.endswith((".zip", ".qgz")):
        with ZipFile(BytesIO(content)) as archive:
            for info in archive.infolist():
                inspect_member(info.filename, archive.read(info))
    elif name.endswith(".tar.xz"):
        with tarfile.open(fileobj=BytesIO(content), mode="r:xz") as archive:
            for member in archive:
                if member.isfile():
                    inspect_member(member.name, archive.extractfile(member).read())
    else:
        if name.endswith((".py", ".md", ".txt", ".ui", ".qml", ".qgs", ".sql")):
            wording = layout_designations(content) if name.endswith(".qgs") else content.decode("utf-8")
            if name.endswith(".qgs"):
                root = ET.fromstring(wording)
                for layer in root.findall('projectlayers/maplayer'):
                    if (layer.findtext('id') == 'plan_ign_epure'
                            and layer.findtext('provider') == 'xyzvectortiles'
                            and 'https://data.geopf.fr/tms/1.0.0/PLAN.IGN/' in layer.findtext('datasource', '')):
                        # Les catégories du fond IGN ne sont pas des familles GEMAPI.
                        for tag in ('renderer', 'labeling'):
                            node = layer.find(tag)
                            if node is not None:
                                layer.remove(node)
                wording = ET.tostring(root, encoding="unicode")
            if re.search(r"\b(?:sites?|bassin)\b", wording, re.I):
                raise ValueError(f"Famille inattendue dans SEAH-Suivi · {name}")
        if name.endswith((".pyc", ".pyo")) or forbidden(name.encode()) or forbidden(content):
            raise ValueError(f"Élément interdit dans SEAH-Suivi · {name}")
        if name.endswith(".py"):
            tree = ast.parse(content, filename=name)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    modules = [node.module]
                elif isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                else:
                    continue
                if any(mod in {"array", "difflib", "wave", "voice"} for mod in modules):
                    raise ValueError(f"Dépendance exclusive dans {name}")


def cartography_projection(target):
    """Projeter le référentiel commun sans embarquer les familles exclues."""
    directory = target / "plugin/charter"
    path = directory / "charter.json"
    charter = json.loads(path.read_text(encoding="utf-8"))
    charter["families"] = [family for family in charter["families"] if "seah-suivi" in family["editions"]]
    allowed = {family["id"] for family in charter["families"]}
    charter["legend"]["groups"] = [group for group in charter["legend"]["groups"]
                                 if not group["families"] or allowed.intersection(group["families"])]
    for group in charter["legend"]["groups"]:
        group["families"] = [family for family in group["families"] if family in allowed]
    charter["render_order"]["levels"] = [level for level in charter["render_order"]["levels"]
        if "families" not in level or set(level["families"]) <= allowed]
    for context in ("light_context", "dark_context"):
        charter["backgrounds"][context] = {family: color for family, color in charter["backgrounds"][context].items()
                                             if family in allowed}
    write_text(path, json.dumps(charter, ensure_ascii=False, indent=2) + "\n")
    legacy = directory / "legacy-cartography.json"
    signatures = json.loads(legacy.read_text(encoding="utf-8"))
    write_text(legacy, json.dumps({"seah-suivi": signatures["seah-suivi"]}, indent=2, sort_keys=True) + "\n")
    write_text(directory / "charter.sha256", "".join(
        f"{sha256((directory / name).read_bytes()).hexdigest()}  {name}\n"
        for name in ("charter.json", "charter.schema.json")))


def compose(target):
    if not target.is_relative_to(ROOT / "audits"):
        raise ValueError("Les sources temporaires doivent rester sous audits/")
    subprocess.run([sys.executable, "scripts/check_public_content.py"], check=True, cwd=ROOT)
    target.mkdir(parents=True)
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    icons = {}
    for name in filter(None, names):
        source = ROOT / name
        if source.name in EXCLUSIVE or name.startswith(("gemapi_assistant_", "plugin/tests/test_assistant", "plugin/tests/test_voice")):
            continue
        path = target / identity(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if name in ("plugin/gemapi_qgis/icons/icon.png", "plugin/gemapi_qgis/icons/icon.svg"):
            green_icon(source, path)
            icons[identity(name)] = sha256(path.read_bytes()).hexdigest()
        elif name == "model/schema.sql":
            write_text(path, specialise(statements(SCHEMA, template=True)))
        elif name == "demo/projet/montagny.qgs.in":
            shutil.copyfile(source, path)
            project(path)
        elif name.startswith("plugin/gemapi_qgis/") and path.suffix in (".py", ".qml", ".ui", ".md", ".txt"):
            text = source.read_text(encoding="utf-8")
            if path.name == "home.ui":
                tree = ET.fromstring(text)
                for layout in tree.iter("layout"):
                    for item in layout.findall("item"):
                        if item.find("widget[@name='assistantButton']") is not None:
                            layout.remove(item)
                text = ET.tostring(tree, encoding="unicode")
            text = notice(text) if path.suffix == ".md" else application(path.name, text)
            if path.name == "demo_storage.py":
                text = re.sub(r"^TAR_SIZE = .*", "TAR_SIZE = 10536960", text, flags=re.M)
                text = re.sub(r'^TAR_SHA256 = .*', 'TAR_SHA256 = "dc036872c9abc28f0ecf88054896e78ea7bd6d93fe204895edefeaab4a9fd45e"', text, flags=re.M)
            if match := forbidden(text.encode()):
                raise ValueError(f"{name} · résidu {match}")
            write_text(path, identity(text))
        elif name == "plugin/tools/build_plugin.py":
            text = (shared(source.read_text(encoding="utf-8"))
                    .replace("gemapi-qgis", "seah-suivi-qgis")
                    .replace("# GEMAPI |", "# SEAH-Suivi |"))
            write_text(path, identity(text))
        elif name == "NOTICE":
            write_text(path, source.read_text(encoding="utf-8").replace("Communes, contour administratif et bassin versant", "Communes et contour administratif"))
        elif name == "demo/data/SOURCES.md":
            write_text(path, notice(source.read_text(encoding="utf-8")))
        elif name == "model/generer.py":
            write_text(path, identity(source.read_text(encoding="utf-8").replace(' "07_bassin_hydrographique.sql",', '')))
        elif name == "plugin/tests/test_referentiels_desktop.py":
            write_text(path, identity(shared(source.read_text(encoding="utf-8"))))
        elif name == "plugin/tests/qualifier_coexistence_01.py":
            shutil.copyfile(source, path)
        elif path.suffix in (".py", ".md", ".txt", ".sh", ".sha256"):
            write_text(path, identity(source.read_text(encoding="utf-8")))
        else:
            shutil.copyfile(source, path)
    approval = target / "scripts/ressources-publiables.sha256"
    lines = approval.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        digest, sep, name = line.partition("  ")
        if name in icons:
            lines[index] = icons[name] + sep + name
    write_text(approval, "\n".join(lines) + "\n")
    cartography_projection(target)
    montagny(target)
