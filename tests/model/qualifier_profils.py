"""Contrôle des privilèges des couches dans un projet legacy ouvert par PyQGIS."""
from pathlib import Path
import tempfile
import shutil
import sys
from unittest.mock import patch

from qgis.core import QgsApplication, QgsDataSourceUri, QgsProject

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin"))
from gemapi_app.native_edit import NativeEditing
from gemapi_app.spatialite import may_write


def main():
    app = QgsApplication([], False)
    app.initQgis()
    project = QgsProject.instance()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for name in ("prestations_demo.qgz", "legacy.sqlite"):
            shutil.copyfile(ROOT / "demo" / name, path / name)
        assert project.read(str(path / "prestations_demo.qgz"))
        layers = [layer for layer in project.mapLayers().values()
                  if layer.providerType() == "spatialite"]
        assert len(layers) == 25
        original = {layer.id(): layer.readOnly() for layer in layers}
        for profile in ("consultation", "prestations", "patrimoine", "consultation"):
            with patch("gemapi_app.native_edit.local_profile", return_value=profile):
                manager = NativeEditing(print, lambda *args: None, project)
                try:
                    for layer in layers:
                        table = QgsDataSourceUri(layer.source()).table()
                        writable = may_write(profile, table) and not original[layer.id()]
                        assert layer.readOnly() == (not writable), (profile, table)
                        if not writable:
                            assert not layer.startEditing(), (profile, table)
                    print(profile, sum(not layer.readOnly() for layer in layers), "couches éditables")
                finally:
                    manager.close()
        project.clear()
    del layers, layer, manager
    app.exitQgis()


if __name__ == "__main__":
    main()
