"""Photo controls in the shared creation/edit dialog (QGIS offscreen)."""

import sys
from pathlib import Path

from qgis.PyQt.QtWidgets import QMainWindow
from qgis.core import QgsApplication, QgsProject
from qgis.gui import QgsMapCanvas

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin"))
from plugin.tools.demo_reference import demo_directory
from gemapi_qgis.creation import CreationDialog  # noqa: E402


class Interface:
    def __init__(self):
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas()

    def mainWindow(self):
        return self.window

    def mapCanvas(self):
        return self.canvas


def main():
    app = QgsApplication([], True)
    app.initQgis()
    iface = Interface()
    folder = demo_directory() / 'photos'
    output = ROOT / 'audits/qgis-tests'
    output.mkdir(exist_ok=True)
    for mode in ('create', 'edit'):
        dialog = CreationDialog(iface, mode=mode)
        dialog.resize(900, 800)
        dialog.show()
        widget = dialog.photos
        assert not widget.remove.isEnabled()
        widget.add_files([folder / 'photo_9x16.jpg', folder / 'photo_16x9.jpg'])
        pixmap = widget.preview.pixmap()
        assert pixmap and pixmap.width() > pixmap.height()
        widget.list.setCurrentRow(0)
        pixmap = widget.preview.pixmap()
        assert pixmap and pixmap.width() < pixmap.height()
        widget.editor.fields['commentaire'].setPlainText('Vue avant travaux')
        widget.list.setCurrentRow(1)
        assert widget.values()[0]['values']['commentaire'] == 'Vue avant travaux'
        widget.remove.click()
        assert len(widget.values()) == 1
        widget.set_editable(False)
        assert not widget.remove.isEnabled() and widget.zoom.isEnabled()
        dialog.formScroll.verticalScrollBar().setValue(dialog.formScroll.verticalScrollBar().maximum())
        app.processEvents()
        assert dialog.grab().save(str(output / f'medias_907_{mode}.png'))
        dialog.deleteLater()
        app.processEvents()
    QgsProject.instance().clear()


if __name__ == '__main__':
    main()
