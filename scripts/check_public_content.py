"""Contrôler les sources suivies et les archives distribuées avant publication."""
import io
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
from zipfile import ZipFile, is_zipfile

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = re.compile(rb"cabbalr|gemapi_assistant_text_cabbalr|logo_cabbalr|/home/[^/]+/Projects/cabbalr-data", re.I)
POLICY = {".gitignore", ".dockerignore", "scripts/check_public_content.py"}
errors = []


def inspect(label, content):
    if is_zipfile(io.BytesIO(content)):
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


def main():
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
    for name in sys.argv[1:]:
        inspect(str(name), Path(name).read_bytes())
    if errors:
        raise SystemExit("\n".join(errors))
    print("Contenu public contrôlé.")


if __name__ == "__main__":
    main()
