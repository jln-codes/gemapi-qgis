"""Contrats multiplateformes de l'outillage de construction."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from plugin.tools import build_plugin as builder
from plugin.tools.seah import write_text


class BuildToolingTests(unittest.TestCase):
    def test_child_keeps_runtime_and_isolates_sources(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            target, runtime = root / "edition", root / "runtime"
            target.mkdir()
            runtime.mkdir()
            (runtime / "runtime_probe.py").write_text("VALUE = 'runtime'", encoding="utf-8")
            (target / "edition_probe.py").write_text("VALUE = 'specialisee'", encoding="utf-8")
            inherited = os.pathsep.join((str(builder.ROOT), str(runtime), "", str(builder.ROOT / "plugin")))
            with patch.dict(os.environ, {"PYTHONPATH": inherited}):
                env = builder.edition_environment(target)
            self.assertEqual(env["PYTHONPATH"].split(os.pathsep), [str(target.resolve()), str(runtime)])
            self.assertEqual(env["PATH"], os.environ["PATH"])
            result = subprocess.check_output(
                [sys.executable, "-c", "import runtime_probe, edition_probe; "
                 "print(runtime_probe.VALUE, edition_probe.VALUE)"], cwd=target, env=env, text=True)
            self.assertEqual(result.strip(), "runtime specialisee")

    def test_absent_pythonpath_does_not_add_current_directory(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(builder.edition_environment(builder.ROOT / "audits/sources")["PYTHONPATH"],
                             str((builder.ROOT / "audits/sources").resolve()))

    def test_composed_text_is_utf8_lf(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "source.txt"
            write_text(path, "Démonstration\nÉdition\n")
            self.assertEqual(path.read_bytes(), "Démonstration\nÉdition\n".encode("utf-8"))

    def test_corrupted_reference_is_refused(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "reference.zip"
            with ZipFile(path, "w") as archive:
                archive.writestr(f"{builder.PACKAGE_NAME}/{builder.DEMO_MEMBER}", b"damaged")
            with self.assertRaisesRegex(ValueError, "endommagée"):
                builder.demo_payload(path)

    def test_other_edition_reference_is_refused(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "other.zip"
            with ZipFile(path, "w") as archive:
                archive.writestr("seah_suivi_qgis/resources/montagny.tar.xz", b"damaged")
            with self.assertRaisesRegex(ValueError, "autre édition"):
                builder.demo_payload(path)


if __name__ == "__main__":
    unittest.main()
