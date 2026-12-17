"""Contrôler les sources publiables et le contenu des distributions."""
from hashlib import sha256
import io
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tarfile
from zipfile import BadZipFile, ZipFile, is_zipfile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = "scripts/ressources-publiables.sha256"
PRIVATE = re.compile(rb"cabbalr", re.I)
SECRETS = re.compile(
    rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED |PGP )?PRIVATE KEY(?: BLOCK)?-----"
    rb"|\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,}"
    rb"|AKIA[A-Z0-9]{16}|sk-(?:proj-)?[A-Za-z0-9_-]{32,})\b"
    rb"|\b(?:postgres(?:ql)?|mysql)://[^\s/@:]+:[^\s/@]+@"
)
PRIVATE_FILES = {".pgpass", "pg_service.conf", "qgis-auth.db", ".envrc", ".netrc",
                 ".pypirc", ".git-credentials"}
ARCHIVE_SUFFIXES = set(".zip .tar .xz .gz .tgz .bz2 .7z .rar .whl .deb .appimage".split())
DATA_SUFFIXES = set("""
    .db .db3 .gpkg .sqlite .sqlite3 .gdb .duckdb .parquet .feather .geojson
    .shp .shx .dbf .prj .sbn .sbx .cpg .gml .kml .kmz .gpx .las .laz .mbtiles .pmtiles
""".split())
MEDIA_SUFFIXES = set("""
    .pdf .png .jpg .jpeg .gif .svg .webp .bmp .tif .tiff .ico .heic .heif
    .mp4 .mov .avi .mkv .webm .mp3 .wav .ogg .flac .m4a .aac
""".split())
GENERATED_DIRS = set("""
    audits dist build outputs recettes qualification reports __pycache__ .pytest_cache
    .mypy_cache .ruff_cache .cache htmlcov venv env node_modules .git
""".split())
SOURCE_EXCLUDED_DIRS = set("""
    photos media medias captures screenshots secrets secret .ssh .idea .vscode
    private professional professionnel donnees_metier
""".split())
GENERATED_SUFFIXES = ARCHIVE_SUFFIXES | set(".qgs .qgz .qgd .log .pyc .pyo .pyd .tmp .bak .swp .swo".split())
POLICY = {".gitignore", ".dockerignore", "scripts/check_public_content.py"}
MAX_ENTRY = 128 * 1024 * 1024
MAX_EXPANDED = 768 * 1024 * 1024
MAX_DEPTH = 6
errors = []


def private_name(name):
    leaf = PurePosixPath(name).name.casefold()
    return (PRIVATE.search(name.encode()) or leaf in PRIVATE_FILES
            or leaf == ".env" or leaf.startswith((".env.", "mistral_api_key"))
            or leaf.endswith((".key", ".pem", ".pfx", ".p12", ".ppk", ".jks"))
            or any(marker in leaf for marker in (".local.", ".private.", ".real.")))


def member(label, name, size, budget, seen):
    path = PurePosixPath(name)
    if (not path.parts or path.is_absolute() or ".." in path.parts or "\\" in name
            or ":" in name or private_name(name) or path.as_posix().casefold() in seen):
        errors.append(label + " · chemin d’archive interdit ou dupliqué")
        return False
    seen.add(path.as_posix().casefold())
    if not 0 <= size <= MAX_ENTRY or size > budget[0]:
        errors.append(label + " · volume d’archive hors limite")
        return False
    budget[0] -= size
    return True


def inspect(label, content, depth=0, budget=None):
    if budget is None:
        budget = [MAX_EXPANDED]
    if depth > MAX_DEPTH:
        errors.append(label + " · archives trop profondément imbriquées")
        return
    seen = set()
    try:
        if is_zipfile(io.BytesIO(content)):
            with ZipFile(io.BytesIO(content)) as archive:
                for info in archive.infolist():
                    if stat.S_ISLNK(info.external_attr >> 16) or info.flag_bits & 1:
                        errors.append(label + " · lien ou entrée ZIP chiffrée")
                    elif member(label, info.filename, info.file_size, budget, seen) and not info.is_dir():
                        inspect(label + "!" + info.filename, archive.read(info), depth + 1, budget)
        elif (label.lower().endswith((".tar", ".tar.xz", ".tar.gz", ".tgz"))
              or content.startswith((b"\xfd7zXZ\x00", b"\x1f\x8b")) or content[257:262] == b"ustar"):
            with tarfile.open(fileobj=io.BytesIO(content), mode="r:*") as archive:
                for entry in archive:
                    if not (entry.isfile() or entry.isdir()):
                        errors.append(label + " · entrée TAR non ordinaire")
                    elif member(label, entry.name, entry.size, budget, seen) and entry.isfile():
                        with archive.extractfile(entry) as stream:
                            inspect(label + "!" + entry.name, stream.read(), depth + 1, budget)
        elif label.lower().endswith((".zip", ".qgz", ".7z", ".rar", ".xz", ".gz")):
            errors.append(label + " · archive invalide ou non prise en charge")
        elif PRIVATE.search(content) or SECRETS.search(content):
            errors.append(label + " · marqueur institutionnel ou signature de secret")
    except (OSError, EOFError, ValueError, RuntimeError, tarfile.TarError, BadZipFile) as exc:
        errors.append(label + f" · archive illisible ({type(exc).__name__})")


def check_source_layout(root):
    for path in (root / "demo").rglob("*"):
        if path.suffix.lower() in {".sqlite", ".sqlite3", ".qgz", ".db"} and path != root / "demo/projet/styles.db":
            errors.append(str(path.relative_to(root)) + " · produit fini dans les sources")


def generated_directory(part):
    return (part in GENERATED_DIRS or part.endswith(".egg-info")
            or part.startswith((".montagny-construction-", ".venv", ".qgis", ".qfield")))


def generated_source(name):
    path = PurePosixPath(name.casefold())
    leaf = path.name
    return (any(generated_directory(part) for part in path.parts[:-1])
            or path.suffix in GENERATED_SUFFIXES
            or leaf.endswith(("~", "-wal", "-shm", "-journal"))
            or leaf.startswith((".coverage", "rapport"))
            or (leaf.startswith("manifeste-") and leaf.endswith(".sha256")))


def source_asset(name):
    path = PurePosixPath(name.casefold())
    return (path.suffix in DATA_SUFFIXES | MEDIA_SUFFIXES
            or bool(SOURCE_EXCLUDED_DIRS.intersection(path.parts[:-1]))
            or ("real" in path.parts and path.parts[:2] == ("tests", "fixtures")))


def git(*args, **options):
    return subprocess.run(["git", "-C", str(ROOT), *args], stdout=subprocess.PIPE, **options)


def nul_records(payload):
    return filter(None, payload.split(b"\0"))


def manifest(content):
    result = {}
    for line in content.decode("utf-8").splitlines():
        if line and not line.startswith("#"):
            digest, name = line.split("  ", 1)
            if name in result or not re.fullmatch(r"[a-f0-9]{64}", digest) or not source_asset(name):
                raise ValueError(f"Entrée invalide ou dupliquée dans {ASSETS}")
            result[name] = digest
    return result


def allowed_source(name, approved):
    if private_name(name):
        errors.append("Source privée dans l’inventaire")
    elif generated_source(name):
        errors.append(name + " · produit généré ou temporaire dans l’inventaire des sources")
    elif source_asset(name) and name not in approved:
        errors.append(name + " · ressource non qualifiée")
    else:
        return True
    return False


def check_sources(sources, approved):
    seen = set()
    for name, read in sources:
        if not allowed_source(name, approved):
            continue
        if name in POLICY:
            continue
        content = read()
        if name in approved:
            seen.add(name)
            if sha256(content).hexdigest() != approved[name]:
                errors.append(name + " · ressource qualifiée modifiée")
        elif (is_zipfile(io.BytesIO(content)) or content.startswith(b"SQLite format 3\x00")
              or content.startswith((b"\xfd7zXZ\x00", b"\x1f\x8b", b"BZh"))
              or content[257:262] == b"ustar"):
            errors.append(name + " · produit binaire interdit sous cette extension")
            continue
        inspect(name, content)
    for name in sorted(approved.keys() - seen):
        errors.append(name + " · ressource qualifiée absente")


def indexed_sources():
    records = git("ls-files", "--stage", "-z", check=True).stdout
    for record in nul_records(records):
        metadata, raw_name = record.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        name = raw_name.decode("utf-8")
        if mode not in (b"100644", b"100755") or stage != b"0":
            errors.append(name + " · entrée Git non ordinaire ou non résolue")
        else:
            yield name, oid.decode("ascii")


def check_repository():
    approved = manifest((ROOT / ASSETS).read_bytes())
    if (ROOT / ".git").exists():
        index = dict(indexed_sources())
        if ASSETS not in index:
            errors.append(ASSETS + " · manifeste absent de l’index")
        else:
            indexed_manifest = git("cat-file", "blob", index[ASSETS], check=True).stdout
            indexed_approved = manifest(indexed_manifest)
            check_sources(((name, lambda oid=oid: git("cat-file", "blob", oid, check=True).stdout)
                           for name, oid in index.items()), indexed_approved)
        # Git applique également les exclusions aux entrées suivies, dont celles forcées.
        ignored = git("ls-files", "--cached", "--ignored", "--exclude-standard", "-z", check=True)
        for name in nul_records(ignored.stdout):
            errors.append(name.decode("utf-8") + " · chemin ignoré présent dans l’index")
        others = git("ls-files", "--others", "--exclude-standard", "-z", check=True)
        paths = sorted(set(index) | {name.decode("utf-8") for name in nul_records(others.stdout)})
    else:
        paths = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                       if (p.is_file() or p.is_symlink())
                       and not any(generated_directory(part.casefold())
                                   for part in p.relative_to(ROOT).parts[:-1]))

    def working_sources():
        for name in paths:
            path = ROOT / name
            if path.is_symlink():
                errors.append(name + " · lien symbolique dans les sources")
            elif path.is_file():
                yield name, path.read_bytes

    check_sources(working_sources(), approved)


def main():
    check_source_layout(ROOT)
    check_repository()
    for arg in sys.argv[1:]:
        root = Path(arg)
        if not root.exists() or root.is_symlink():
            errors.append(str(root) + " · entrée absente ou lien")
            continue
        for path in (root.rglob("*") if root.is_dir() else [root]):
            if path.is_symlink() or private_name(path.name):
                errors.append("Entrée de distribution privée ou symbolique")
            elif path.is_file():
                inspect(str(path), path.read_bytes())
    if errors:
        raise SystemExit("\n".join(errors))
    print("Contenu public contrôlé.")


if __name__ == "__main__":
    main()
