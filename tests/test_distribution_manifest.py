"""Contrôler le manifeste d’un lot avant son utilisation."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plugin.tools import build_plugin as builder

from plugin.tools.build_plugin import CHECKSUMS, REPORT, checksum_manifest, distribution_payload, mobile_names, verify_manifest


class DistributionManifestTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.version = "0.9.68"
        self.revision = "a" * 40
        self.payload = distribution_payload(self.version)
        for name in self.payload:
            (self.root / name).write_bytes(name.encode("ascii"))
        self.manifest = self.root / CHECKSUMS
        self.manifest.write_bytes(checksum_manifest(self.root, self.version, self.revision))

    def test_hashes_and_revision(self):
        self.assertEqual(len(self.payload), 5)
        self.assertEqual(sum(name.endswith(".zip") for name in self.payload), 1)
        verify_manifest(self.root, self.version, revision=self.revision)
        hashes = {f"{sha256(name.encode('ascii')).hexdigest()}  {name}" for name in self.payload}
        self.assertEqual(set(self.manifest.read_text().splitlines()[2:]), hashes)

    def test_qualification_appended_after_archive_controls(self):
        report = self.root / REPORT
        report.write_text("Contrôles réussis")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_manifest(self.root, self.version, revision=self.revision)
        with self.manifest.open("a", encoding="ascii", newline="\n") as output:
            print(sha256(report.read_bytes()).hexdigest(), REPORT, sep="  ", file=output)
        verify_manifest(self.root, self.version, revision=self.revision)
        report.write_text("Retouche après qualification")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_manifest(self.root, self.version, revision=self.revision)

    def test_without_history(self):
        self.manifest.write_bytes(checksum_manifest(self.root, self.version))
        verify_manifest(self.root, self.version)
        with self.assertRaisesRegex(ValueError, "autre révision"):
            verify_manifest(self.root, self.version, revision=self.revision)

    def test_changed_release_file(self):
        (self.root / "NOTICE").write_text("contenu modifié")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_manifest(self.root, self.version)

    def test_missing_or_additional_file(self):
        (self.root / "NOTICE").unlink()
        (self.root / "indesirable.txt").touch()
        with self.assertRaisesRegex(ValueError, "fichiers supplémentaires"):
            verify_manifest(self.root, self.version)

    def test_qualification_missions_not_distributable(self):
        for name in mobile_names():
            with self.subTest(name=name):
                self.assertNotIn(name, self.payload)
                mission = self.root / name
                mission.touch()
                try:
                    with self.assertRaisesRegex(ValueError, "fichiers supplémentaires"):
                        verify_manifest(self.root, self.version)
                finally:
                    mission.unlink()
        verify_manifest(self.root, self.version, revision=self.revision)

    def test_construction_and_qualification_separated(self):
        # Le contenu QGIS est qualifié dans les bancs dédiés ; ce test vérifie
        # l’orchestration et la liste fermée du lot indépendamment du moteur.
        lot = self.root / "lot"
        missions = self.root / "missions"

        def desktop_zip(version, target, *, demo):
            target.write_bytes(b"extension")
            return target

        def mission_zips(destination, desktop, work):
            self.assertEqual(desktop.parent, lot)
            self.assertEqual(destination, missions)
            for name in mobile_names():
                (destination / name).write_bytes(b"mission")

        with (patch.object(builder, "write_archive", side_effect=desktop_zip),
              patch.object(builder, "validate_archive"),
              patch.object(builder, "subprocess") as commands,
              patch.object(builder, "demo_zips", side_effect=mission_zips) as generate):
            builder.build_distribution(lot, self.version, reference=self.root, revision=self.revision)
            generate.assert_not_called()
            desktop, = lot.glob("*.zip")
            builder.build_qualification_missions(desktop, missions)
            generate.assert_called_once()
            self.assertEqual(commands.run.call_count, 2)
        self.assertEqual({p.name for p in missions.iterdir()}, set(mobile_names()))
        verify_manifest(lot, self.version, revision=self.revision)

    def test_symbolic_link(self):
        target = self.root / "NOTICE"
        target.unlink()
        try:
            target.symlink_to(self.manifest)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Création de liens symboliques non autorisée par Windows (1314).")
            raise
        with self.assertRaisesRegex(ValueError, "Lien symbolique"):
            verify_manifest(self.root, self.version)

    def test_path_outside_manifest(self):
        with self.manifest.open("ab") as stream:
            stream.write(b"0" * 64 + b"  ../hors-lot.zip\n")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_manifest(self.root, self.version)

    def test_invalid_revision(self):
        with self.assertRaisesRegex(ValueError, "SHA Git complet"):
            checksum_manifest(self.root, self.version, "HEAD")
        with self.assertRaisesRegex(ValueError, "autre révision"):
            verify_manifest(self.root, self.version, revision="b" * 40)


if __name__ == "__main__":
    unittest.main()
