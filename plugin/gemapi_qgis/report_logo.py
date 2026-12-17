"""Logo des rapports, conservé dans le profil QGIS courant."""

from pathlib import Path

from qgis.core import QgsApplication, QgsLayoutItemPicture, QgsLayoutPoint, QgsLayoutSize
from qgis.PyQt.QtCore import QBuffer, QByteArray, QIODevice, QSaveFile
from qgis.PyQt.QtGui import QImageReader
from qgis.PyQt.QtWidgets import QFileDialog, QMessageBox


from .spatialite import EDITION


DEFAULT_LOGO = Path(__file__).with_name("assets") / "votre_logo.webp"
worker_profile = None


def profile_logo():
    profile = worker_profile or Path(QgsApplication.qgisSettingsDirPath())
    return profile / EDITION / "logo-rapports"


def save_logo(source):
    data = QByteArray(Path(source).read_bytes())
    buffer = QBuffer(data)
    buffer.open(QIODevice.ReadOnly)
    reader = QImageReader(buffer)
    if reader.format() not in (b"png", b"jpeg", b"webp") or reader.read().isNull():
        raise ValueError("Choisissez une image PNG, JPEG ou WebP lisible.")
    target = profile_logo()
    target.parent.mkdir(parents=True, exist_ok=True)
    file = QSaveFile(str(target))
    if not file.open(QIODevice.WriteOnly) or file.write(data) != data.size() or not file.commit():
        raise OSError(file.errorString())


def choose_logo(parent):
    filename, _ = QFileDialog.getOpenFileName(
        parent, "Choisir le logo des rapports", "",
        "Images (*.png *.jpg *.jpeg *.webp)",
    )
    if filename:
        try:
            save_logo(filename)
        except (OSError, ValueError) as error:
            QMessageBox.warning(parent, "Logo des rapports", str(error))


def add_logo(layout, x, y, width, height):
    custom = profile_logo()
    path = custom if QImageReader(str(custom)).canRead() else DEFAULT_LOGO
    picture = QgsLayoutItemPicture(layout)
    picture.setId("logo_rapports")
    picture.setPicturePath(str(path))
    picture.setResizeMode(QgsLayoutItemPicture.Zoom)
    picture.setPictureAnchor(QgsLayoutItemPicture.Middle)
    layout.addLayoutItem(picture)
    picture.attemptMove(QgsLayoutPoint(x, y))
    picture.attemptResize(QgsLayoutSize(width, height))
