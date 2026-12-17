"""Contrôles négatifs de composition et d’inspection récursive."""
from io import BytesIO
import unittest
from zipfile import ZipFile

from plugin.tools.seah import inspect_member, shared


class Exclusions(unittest.TestCase):
    def test_injections(self):
        for name, data in [("renomme.py", b"from .voice import Speaker"),
                           ("helper.py", b"import wave"), ("cache.pyc", b""),
                           ("home.ui", b'<widget name="assistantButton"/>'),
                           ("schema.sql", b"CREATE TABLE sites_terrestres(id)"),
                           ("help.md", b"ou le site."), ("notes.py", b"# les sites"),
                           ("legende", b"Bassin versant")]:
            with self.subTest(name=name):
                contents = BytesIO()
                with ZipFile(contents, "w") as archive:
                    archive.writestr(name, data)
                with self.assertRaises(ValueError):
                    inspect_member("projet.qgz", contents.getvalue())

    def test_bloc_incomplet(self):
        for marker in ("# BEGIN GEMAPI", "# END GEMAPI"):
            with self.assertRaises(ValueError):
                shared(marker)
