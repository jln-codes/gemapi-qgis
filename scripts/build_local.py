"""Construire un lot local sans remplacer une distribution existante."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def canonical_reference(edition, version, model):
    """Cache public ; le constructeur vérifie le TAR contre son empreinte figée."""
    name = f"{'gemapi' if edition == 'gemapi' else 'seah-suivi'}-qgis-{version}.zip"
    target = ROOT / "audits" / "build-references" / name
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/jln-codes/gemapi-qgis/releases/download/{edition}-{model}-{version}/{name}"
        print(f"Démonstration canonique : téléchargement de {url}", flush=True)
        with TemporaryDirectory(dir=target.parent) as work:
            download = Path(work) / name
            try:
                with urlopen(url, timeout=60) as source, download.open("xb") as output:
                    shutil.copyfileobj(source, output)
            except (OSError, URLError) as exc:
                raise ValueError("Téléchargement de la référence impossible. Fournir un ZIP local "
                                 "avec --reference-demo, ou réessayer avec le réseau disponible.") from exc
            download.rename(target)
    print(f"Réutilisation de la démonstration canonique (empreinte contrôlée à l’assemblage) : {target}\n"
          "Seule la démonstration est reprise ; le code est construit depuis ce clone.", flush=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("gemapi", "seah-suivi"))
    parser.add_argument("--output", type=Path, help="Dossier neuf (défaut : dist/EDITION)")
    reference = parser.add_mutually_exclusive_group()
    reference.add_argument("--reference-demo", type=Path, help="Dossier ou ZIP installable de la même édition")
    reference.add_argument("--rebuild-demo", action="store_true", help="Reconstruire Montagny ; contrôle d'empreinte inchangé")
    args = parser.parse_args()
    # python-qgis*.bat efface le PATH. Réinjecter Git après son initialisation.
    git = os.environ.get("GEMAPI_BUILD_GIT") or shutil.which("git")
    if not git or not Path(git).is_file():
        parser.error("Git introuvable. Sous Windows, utiliser build.cmd.")
    os.environ["PATH"] = str(Path(git).resolve().parent) + os.pathsep + os.environ.get("PATH", "")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT))
    try:
        from qgis.core import Qgis
    except ImportError as exc:
        parser.exit(2, f"PyQGIS indisponible : {exc}. Sous Windows, utiliser build.cmd ; "
                    "sous Linux, le Python de QGIS.\n")
    destination = (args.output or ROOT / "dist" / args.edition).resolve()
    if destination.exists():
        parser.error(f"Sortie déjà existante : {destination}. Aucun fichier remplacé. "
                     "Choisir --output audits/essai/EDITION dans un dossier neuf.")
    changes = subprocess.check_output([git, "status", "--porcelain", "--untracked-files=normal"], cwd=ROOT)
    if changes:
        parser.error("Le clone doit être propre (git status). Les sorties sous audits/ et dist/ sont ignorées.")
    revision = subprocess.check_output([git, "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    from plugin.tools.build_plugin import MODEL, validate_plugin
    version = validate_plugin()
    print(f"Construction LOCALE {args.edition} {version} · QGIS {Qgis.QGIS_VERSION} · source {revision}\n"
          "Ce lot ne constitue pas une distribution officiellement qualifiée.", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts/check_public_content.py")], cwd=ROOT, check=True)
    demo = args.reference_demo
    if demo is None and os.name == "nt" and not args.rebuild_demo:
        demo = canonical_reference(args.edition, version, MODEL)
    command = [sys.executable, str(ROOT / "plugin/tools/build_plugin.py"), "--edition", args.edition,
               "--distribution", str(destination), "--revision", revision]
    if demo is not None:
        command.extend(["--reference-demo", str(demo.resolve())])
    subprocess.run(command, cwd=ROOT, check=True)
    if subprocess.check_output([git, "status", "--porcelain", "--untracked-files=normal"], cwd=ROOT):
        raise ValueError("La construction a modifié les sources : examiner git status.")
    print(f"Lot local construit : {destination}\nAucune qualification officielle ni publication effectuée.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Construction interrompue : {exc}") from exc
