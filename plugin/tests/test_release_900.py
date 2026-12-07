"""Qualifier depuis le ZIP les rapports et les catalogues patrimoniaux de l'assistant."""
from contextlib import closing
import os
from pathlib import Path
import shutil
import subprocess
import sys
from unittest import TestLoader, TextTestRunner
from zipfile import ZipFile

SANDBOX = Path("/recette")


def inside(repository):
    from linux_desktop import named_temporary_files
    named_temporary_files()
    assert not Path(repository).exists()
    assert len(Path("/proc/net/route").read_text().splitlines()) == 1
    plugins = SANDBOX / "profil/profiles/default/python/plugins"
    with ZipFile(SANDBOX / "extension.zip") as archive:
        archive.extractall(plugins)
    sys.path.insert(0, str(plugins))
    from gemapi_qgis import assistant, assistant_dialog, demo_storage
    from gemapi_qgis.spatialite import connect
    from gemapi_qgis.record import TARGETS
    for module in (assistant, assistant_dialog, demo_storage):
        assert Path(module.__file__).resolve().is_relative_to(plugins)
    demo = SANDBOX / "Montagny extrait"
    demo.mkdir()
    demo_storage.extract_reference(demo)
    database = demo / "montagny.sqlite"
    with closing(connect(database, "Recette hors ligne", readonly=True)) as db:
        catalog = assistant.load_catalog(db, "digues", for_interpretation=True)
        assert set(catalog["patrimoines"]) == set(TARGETS)
        for family in TARGETS:
            ids = {row[0] for row in catalog["patrimoines"][family]}
            assert ids == {uid for uid, in db.execute(f'SELECT id FROM "{family}"')}, family
    # Le test utilise ses réponses JSON simulées sans appel distant.
    suite = TestLoader().loadTestsFromName("test_assistant.AssistantTests.test_phrase_request_and_simulated_extraction_all_fields")
    assert TextTestRunner().run(suite).wasSuccessful()
    environment = dict(os.environ, GEMAPI_PLUGIN_PARENT=str(plugins), QGIS_PREFIX_PATH="/usr")
    subprocess.run([sys.executable, str(SANDBOX / "qualifier_rapports_900.py"), str(database),
                    str(demo / "prestations_demo.qgz"), str(SANDBOX / "PDF")],
                   env=environment, check=True)


def main():
    from test_project_autonomy import sandbox_desktop
    archive, work = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    work.mkdir(parents=True)
    (work / "home").mkdir()
    tests = Path(__file__).resolve().parent
    for name in (Path(__file__).name, "linux_desktop.py", "qualifier_rapports_900.py", "test_assistant.py"):
        shutil.copyfile(tests / name, work / name)
    shutil.copyfile(archive, work / "extension.zip")
    sandbox_desktop(work, Path(__file__).name, tests.parents[1])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--inside"]:
        inside(sys.argv[2])
    else:
        main()
