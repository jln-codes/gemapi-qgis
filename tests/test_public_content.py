"""Contrôles de réintroduction, y compris ressources imbriquées."""
import io
from pathlib import Path
import runpy
import sqlite3
import subprocess
import tarfile
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MARKER = b"cab" + b"balr"


class PublicContentTests(unittest.TestCase):
    def setUp(self):
        self.checker = runpy.run_path(str(ROOT / "scripts/check_public_content.py"))

    def check_bytes(self, content):
        self.checker["inspect"]("fixture", content)
        return self.checker["errors"]

    def test_demo_refuses_final_products(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            nested = root / "demo/sous-dossier"
            nested.mkdir(parents=True)
            for name in ("test.QGZ", "montagny.sqlite", "source.gpkg"):
                (nested / name).touch()
            self.checker["check_source_layout"](root)
            self.assertEqual(len(self.checker["errors"]), 2)

    def test_generated_sources(self):
        for name in ("audits/local.py", "dist/lot.zip", "build/result.txt",
                     "docs/archive.TAR.XZ", "tests/__pycache__/test.pyc",
                     "foo.sqlite-wal", "manifeste-921.sha256", "profil.qgs~"):
            with self.subTest(name=name):
                self.assertTrue(self.checker["generated_source"](name))
        for name in ("model/catalogue.sha256", "docs/construction.md", "demo/projet/styles.db"):
            self.assertFalse(self.checker["generated_source"](name))

    def test_ignore_policy_and_exact_asset_exceptions(self):
        manifest = ROOT / "scripts/ressources-publiables.sha256"
        approved = self.checker["manifest"](manifest.read_bytes())
        rules = (ROOT / ".gitignore").read_text().splitlines()
        reopened = {line[2:] for line in rules if line.startswith("!/") and not line.endswith("/")}
        self.assertEqual(reopened, set(approved))
        def ignored(name):
            result = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "--no-index", "-q", "--", name])
            self.assertIn(result.returncode, {0, 1})
            return result.returncode == 0
        for name in (*approved, "model/schema.sql", "demo/projet/montagny.qgs.in", "demo/data/14_patrimoine.json"):
            self.assertFalse(ignored(name), name)
        for name in ("dist/lot/notices.md", "sub/dist/lot/rapport-final.md", "sub/audits/config.json",
                     "demo/photos/inconnue.jpg", "demo/gpkg/inconnu.gpkg", "partie/MISSION.ZIP",
                     "partie/champ.GPKG", "partie/temp.QGS", "partie/VIDEO.MP4",
                     "partie/trace.PDF", "partie/rapport-final.md", "partie/.env",
                     "partie/.venv/bin/tool", "projet/medias/original.jpg", "jeu.private.csv",
                     "captures/carte.png", "partie/donnees_metier/fiches.json"):
            self.assertTrue(ignored(name), name)

    def test_forced_git_entries_and_actual_staged_bytes(self):
        script = ROOT / "scripts/check_public_content.py"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").mkdir()
            (root / "scripts/ressources-publiables.sha256").touch()
            checker = root / "scripts/check_public_content.py"
            checker.write_bytes(script.read_bytes())
            (root / ".gitignore").write_bytes((ROOT / ".gitignore").read_bytes())
            def git(*args):
                subprocess.run(["git", "-C", folder, *args], check=True)
            def run():
                return subprocess.run(["python3", str(checker)], capture_output=True, text=True)
            git("init", "-q")
            git("add", "--", "scripts", ".gitignore")
            self.assertEqual(run().returncode, 0)
            for name in ("lot.zip", "sub/audits/note.md", "sub/dist/manifest.txt",
                         "photo.JPG", "projet.qgs", "donnees.gpkg", "media/fiche.txt", ".envrc"):
                unwanted = root / name
                unwanted.parent.mkdir(parents=True, exist_ok=True)
                unwanted.touch()
                git("add", "-f", "--", name)  # Simuler un contournement de la politique.
                unwanted.unlink()
            staged = root / "notes.md"
            staged.write_bytes(MARKER)
            git("add", "--", staged.name)
            staged.write_bytes(b"Contenu de travail publiable")
            result = run()
            self.assertEqual(result.returncode, 1)
            for name in ("lot.zip", "sub/audits/note.md", "sub/dist/manifest.txt",
                         "photo.JPG", "projet.qgs", "donnees.gpkg", "media/fiche.txt"):
                self.assertIn(name + " · chemin ignoré présent dans l’index", result.stderr)
            self.assertIn("notes.md · marqueur institutionnel", result.stderr)

    def test_generic_project_is_allowed(self):
        self.assertFalse(self.check_bytes(b"<qgis>dbname='./montagny.sqlite'</qgis>"))

    def test_professional_text_is_rejected(self):
        self.assertTrue(self.check_bytes(MARKER.upper()))

    def test_nested_project_is_inspected(self):
        project = io.BytesIO()
        with ZipFile(project, "w") as archive:
            archive.writestr("projet.qgs", MARKER)
        bundle = io.BytesIO()
        with ZipFile(bundle, "w") as archive:
            archive.writestr("demo/projet.qgz", project.getvalue())
        self.assertTrue(self.check_bytes(bundle.getvalue()))

    def test_nested_tar_xz_is_inspected(self):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:xz") as archive:
            entry = tarfile.TarInfo("photos/fixture.jpg")
            entry.size = len(MARKER)
            archive.addfile(entry, io.BytesIO(MARKER))
        bundle = io.BytesIO()
        with ZipFile(bundle, "w") as archive:
            archive.writestr("resources/montagny.tar.xz", buffer.getvalue())
        self.assertTrue(self.check_bytes(bundle.getvalue()))

    def test_database_text_is_inspected(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "fixture.sqlite"
            with sqlite3.connect(database) as db:
                db.execute("create table exemple(libelle text)")
                db.execute("insert into exemple values(?)", (MARKER.decode(),))
            db.close()
            self.assertTrue(self.check_bytes(database.read_bytes()))

    def test_duplicate_archive_members_are_rejected(self):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("photo.jpg", "fixture")
            archive.writestr("PHOTO.JPG", "fixture")
        self.assertTrue(self.check_bytes(stream.getvalue()))

    def test_invalid_archive_is_rejected(self):
        self.checker["inspect"]("fixture.zip", b"archive endommagee")
        self.assertTrue(self.checker["errors"])

    def test_literal_private_connection_is_rejected(self):
        uri = "postgres" + "ql://utilisateur:mot-de-passe@exemple.invalid/test"
        self.assertTrue(self.check_bytes(uri.encode()))

    def test_archive_external_path_is_rejected(self):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("../fichier.txt", "fixture")
        self.assertTrue(self.check_bytes(stream.getvalue()))


if __name__ == "__main__":
    unittest.main()
