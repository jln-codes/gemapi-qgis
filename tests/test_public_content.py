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
                     "foo.sqlite-wal", "manifeste-917.sha256", "profil.qgs~"):
            with self.subTest(name=name):
                self.assertTrue(self.checker["generated_source"](name))
        for name in ("model/catalogue.sha256", "docs/construction.md", "demo/projet/styles.db"):
            self.assertFalse(self.checker["generated_source"](name))

    def test_forced_git_entry_is_rejected_even_without_a_working_copy(self):
        script = ROOT / "scripts/check_public_content.py"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").mkdir()
            (root / "scripts/ressources-publiables.sha256").touch()
            checker = root / "scripts/check_public_content.py"
            checker.write_bytes(script.read_bytes())
            (root / ".gitignore").write_text("*.zip\n")
            unwanted = root / "lot.zip"
            unwanted.touch()
            subprocess.run(["git", "init", "-q", folder], check=True)
            subprocess.run(["git", "-C", folder, "add", "-f", unwanted.name], check=True)
            unwanted.unlink()
            result = subprocess.run(["python3", str(checker)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Produit généré ou temporaire", result.stderr)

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
