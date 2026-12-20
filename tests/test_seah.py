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
                           ("schema.sql", b"CREATE TABLE milieux_naturels(id)"),
                           ("help.md", b"ou le site."), ("notes.py", b"# les sites"),
                           ("legende", b"Bassin versant")]:
            with self.subTest(name=name):
                contents = BytesIO()
                with ZipFile(contents, "w") as archive:
                    archive.writestr(name, data)
                with self.assertRaises(ValueError):
                    inspect_member("projet.qgz", contents.getvalue())

    def test_designation_zone_stockage_dans_carte(self):
        title = 'Zones de stockage AH — Bassin de qualification'
        qgs = f'''<qgis><Layouts><Layout name="{title}">
        <LayoutItem id="Titre" labelText="{title}"/>
        <customproperties><Option type="Map">
        <Option name="patrimoine/layout/edition" value="seah-suivi"/>
        <Option name="patrimoine/layout/key" value="ah_stockage/12345678-1234-1234-1234-123456789abc"/>
        <Option name="patrimoine/layout/name" value="{title}"/>
        <Option name="patrimoine/layout/title" value="{title}"/>
        </Option></customproperties></Layout></Layouts></qgis>'''
        inspect_member('projet.qgs', qgs.encode())
        for invalid in (qgs.replace('ah_stockage/', 'ah_ouvrage/'),
                        qgs.replace('Bassin de qualification', 'Bassin versant'),
                        qgs.replace('</qgis>', '<layername>Bassin</layername></qgis>')):
            with self.assertRaises(ValueError):
                inspect_member('projet.qgs', invalid.encode())

    def test_bloc_incomplet(self):
        for marker in ("# BEGIN GEMAPI", "# END GEMAPI"):
            with self.assertRaises(ValueError):
                shared(marker)
