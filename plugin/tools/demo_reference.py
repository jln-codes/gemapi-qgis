"""Dossier autonome de qualification extrait du ZIP installé."""
import atexit
from functools import lru_cache
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from .build_plugin import ARCHIVE_NAME, DIST_DIR, ROOT, extract_demo


@lru_cache(maxsize=1)
def demo_directory():
    override = os.environ.get("GEMAPI_RECETTE_DIST")
    if override:
        return Path(override).resolve()
    archives = sorted(DIST_DIR.glob(f"{ARCHIVE_NAME}-*.zip"))
    if len(archives) != 1:
        raise ValueError("Construisez le ZIP candidat ou indiquez la démonstration extraite dans GEMAPI_RECETTE_DIST.")
    work = ROOT / "audits"
    work.mkdir(exist_ok=True)
    temporary = TemporaryDirectory(prefix="montagny-reference-", dir=work)
    destination = Path(temporary.name) / "Montagny"
    extract_demo(archives[0], destination)
    atexit.register(temporary.cleanup)
    return destination
