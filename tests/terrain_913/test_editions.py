"""Refus des éléments étrangers avant la lecture des médias."""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from gemapi_qgis.terrain import package
from gemapi_qgis.terrain.data import EDITION, FORMAT, PROJECT, STORE, digest, payload
from gemapi_qgis.spatialite import connect


class Missions(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.other = "gemapi" if EDITION == "seah-suivi" else "seah-suivi"
        self.path = self.folder / "autre.sqlite"
        self.receipt = self.folder / "depart.json"
        self.db = sqlite3.connect(self.folder / STORE)
        self.addCleanup(self.db.close)
        self.db.execute("""CREATE TABLE collecte_info(edition,format,identifiant,srid,auteur_id,
                         bordereau_sha256,bordereau_surveillance_sha256)""")
        content = payload({"edition": self.other})
        self.receipt.write_bytes(content)
        self.db.execute("INSERT INTO collecte_info VALUES(?,?,?,2154,?,NULL,?)",
                        (EDITION, FORMAT, str(uuid4()), str(uuid4()), digest(content)))
        self.db.commit()
        self.project(EDITION)

    def project(self, edition):
        with ZipFile(self.folder / (PROJECT + ".qgz"), "w") as archive:
            archive.writestr(PROJECT + ".qgs", "<qgis><properties><Patrimoine><edition>"
                             + edition + "</edition></Patrimoine></properties></qgis>")

    def test_modele_incompatible(self):
        with patch.object(package, "VERSION", 918), self.assertRaisesRegex(ValueError, "réservé au modèle 925"):
            package.require_exchange_model()

    def test_base(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA user_version=925")
        db.execute("PRAGMA application_id=" + ("1195724097" if self.other == "gemapi" else "1397047624"))
        db.close()
        with self.assertRaisesRegex(ValueError, "édition incompatible"):
            connect(self.path)

    def test_collecte(self):
        for edition in (self.other, None):
            with self.db:
                self.db.execute("UPDATE collecte_info SET edition=?", (edition,))
            with self.assertRaisesRegex(ValueError, "Édition de mission"):
                package.mobile_header(self.folder)

    def test_zip_16_sans_colonne_edition(self):
        with self.db:
            self.db.execute("ALTER TABLE collecte_info DROP COLUMN edition")
        project = self.folder / (PROJECT + ".qgz")
        with ZipFile(project, "w") as archive:
            archive.writestr(PROJECT + ".qgs", "<qgis/>")
        legacy = self.folder / "format-16-sans-edition.zip"
        with ZipFile(legacy, "w") as archive:
            archive.write(self.folder / STORE, STORE)
            archive.write(project, project.name)
        with package.open_return(legacy) as returned:
            with self.assertRaisesRegex(ValueError, "Édition de mission incompatible.*édition de départ"):
                package.locate_receipt(self.folder, returned)

    def test_projet(self):
        self.project(self.other)
        with self.assertRaisesRegex(ValueError, "Édition du projet"):
            package.mobile_header(self.folder)

    def test_zip_autre_edition_avant_les_medias(self):
        self.project(self.other)
        project = self.folder / (PROJECT + ".qgz")
        returned = self.folder / "autre-edition.zip"
        with ZipFile(returned, "w") as archive:
            archive.write(self.folder / STORE, STORE)
            archive.write(project, project.name)
            archive.writestr(f"medias/autre_famille/Exemple/{uuid4()}.jpg", b"non lu")
        with self.assertRaisesRegex(ValueError, "Édition de mission incompatible.*édition de départ"):
            with package.open_return(returned):
                self.fail("Le contenu de la mission étrangère ne doit pas être extrait.")

    def test_bordereau_meme_avec_empreinte_correcte(self):
        with self.assertRaisesRegex(ValueError, "Édition du bordereau"):
            package.read_reference(self.folder, self.receipt, self.path)

    def test_mission_923(self):
        token = {'edition': EDITION, 'modele': 923, 'surveillance': True}
        content = payload(token)
        self.receipt.write_bytes(content)
        with patch.object(package, 'mobile_header', return_value=(None, 2154, None, digest(content), FORMAT, True, False)):
            with self.assertRaisesRegex(ValueError, "autre modèle"):
                package.read_reference(self.folder, self.receipt, self.path)
