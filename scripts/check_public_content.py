"""Contrôler les sources suivies et les archives distribuées avant publication."""
import io
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import subprocess
import sys
from zipfile import ZipFile, is_zipfile

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = re.compile(rb"cabbalr|gemapi_assistant_text_cabbalr|logo_cabbalr|/home/[^/]+/Projects/cabbalr-data", re.I)
POLICY = {".gitignore", ".dockerignore", "scripts/check_public_content.py"}
errors = []


def inspect(label, content):
    if label.lower().endswith(".tar.xz"):
        with tarfile.open(fileobj=io.BytesIO(content), mode="r|xz") as archive:
            for entry in archive:
                path = PurePosixPath(entry.name)
                if (not entry.isfile() or path.is_absolute() or ".." in path.parts or
                        "\\" in entry.name or PRIVATE.search(entry.name.encode())):
                    errors.append(label + "!" + entry.name + " : entrée TAR interdite")
                    continue
                with archive.extractfile(entry) as stream:
                    inspect(label + "!" + entry.name, stream.read())
    elif is_zipfile(io.BytesIO(content)):
        with ZipFile(io.BytesIO(content)) as archive:
            for info in archive.infolist():
                mode = info.external_attr >> 16
                path = PurePosixPath(info.filename)
                if stat.S_ISLNK(mode) or path.is_absolute() or ".." in path.parts:
                    errors.append(label + "!" + info.filename + " : entrée externe")
                if PRIVATE.search(info.filename.encode()):
                    errors.append(label + "!" + info.filename + " : nom privé")
                inspect(label + "!" + info.filename, archive.read(info))
    elif PRIVATE.search(content):
        # Inclut les chaînes non compressées des bases SQLite et GeoPackages.
        errors.append(label + " : marqueur institutionnel")


def check_source_layout(root):
    for path in (root / "demo").rglob("*"):
        if path.suffix.lower() in {".sqlite", ".sqlite3", ".qgz", ".db"} and path != root / "demo/projet/styles.db":
            errors.append(str(path.relative_to(root)) + " : produit fini dans les sources")


def check_repository():
    tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"])
    for name in sorted(set(filter(None, tracked.decode().split("\0")))):
        path = ROOT / name
        if not path.exists() and not path.is_symlink():
            continue
        if path.is_symlink():
            if not path.resolve().is_relative_to(ROOT) or not path.exists():
                errors.append(name + " : lien hors dépôt ou cassé")
                continue
        if PRIVATE.search(name.encode()):
            errors.append(name + " : chemin privé")
        if name not in POLICY:
            inspect(name, path.read_bytes())


def main():
    check_source_layout(ROOT)
    if not sys.argv[1:] or (ROOT / ".git").exists():
        check_repository()
    for arg in sys.argv[1:]:
        root = Path(arg)
        if not root.exists() or root.is_symlink():
            errors.append(str(root) + " : entrée absente ou lien")
            continue
        for path in (root.rglob("*") if root.is_dir() else [root]):
            if path.is_symlink() or PRIVATE.search(path.name.encode()):
                errors.append(str(path) + " : lien ou nom interdit")
            elif path.is_file():
                inspect(str(path), path.read_bytes())
    if errors:
        raise SystemExit("\n".join(errors))
    print("Contenu public contrôlé.")


if __name__ == "__main__":
    main()
