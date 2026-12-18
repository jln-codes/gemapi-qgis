"""Galerie locale paginée : miniatures à la demande, références non dupliquées."""
from html import escape

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QSize, QTimer, QUrl
from qgis.PyQt.QtGui import QImageIOHandler, QImageReader, QPixmap, QTextDocument
from qgis.PyQt.QtWidgets import (QTextBrowser, QVBoxLayout, QWidget, QDialog, QLabel,
                                 QScrollArea, QPushButton, QHBoxLayout, QSizePolicy)
from .photo_paths import photo_root, project_root, resolve_photo, resolve_reference

PAGE_SIZE = 12


def thumbnail(reference, size=QSize(250, 150), *, resolve=resolve_photo):
    if not reference or not str(reference).strip():
        return None, 'Référence photographique vide'
    path = resolve(reference)
    if path is None:
        return None, 'Photographie indisponible'
    reader = QImageReader(str(path))
    reader.setAutoTransform(True)
    if not reader.canRead() or not reader.size().isValid():
        return None, 'Fichier image illisible'
    if reader.transformation() & QImageIOHandler.TransformationRotate90:
        size = QSize(size.height(), size.width())
    bounds = reader.size().boundedTo(size)
    reader.setScaledSize(reader.size().scaled(bounds, Qt.KeepAspectRatio))
    result = reader.read()
    return (result, '') if not result.isNull() else (None, 'Fichier image illisible')


def records(db, family, uid, offset):
    """Page de consultation. Les clés d'écriture des photos restent inchangées."""
    from .form_catalog import FORM_SUPPORTS, FORM_TARGETS
    from .photo_records import PARENT_FIELDS, PHOTO_ORDER
    if family in PARENT_FIELDS:
        scope = f"{PARENT_FIELDS[family]}=?"
    elif family in FORM_SUPPORTS['observations']:
        field = FORM_TARGETS[family].fk
        scope = f"observation_id IN (SELECT id FROM observations WHERE {field}=?)"
    else:
        raise ValueError("Famille sans galerie photographique.")
    total, = db.execute(f'SELECT count(*) FROM photos WHERE {scope}', (uid,)).fetchone()
    rows = db.execute(f"""SELECT id,designation,date_photo,commentaire,storage_key,observation_id
                          FROM photos WHERE {scope} ORDER BY {PHOTO_ORDER} LIMIT ? OFFSET ?""",
                      (uid, PAGE_SIZE, offset)).fetchall()
    return total, rows


class SinglePhoto(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.record = None
        self.preview = QLabel(alignment=Qt.AlignCenter)
        self.preview.setObjectName('gemapi_single_photo')
        self.preview.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.zoom = QPushButton('Agrandir…')
        self.zoom.clicked.connect(self.view_image)
        layout = QVBoxLayout(self)
        layout.addWidget(self.preview, 1)
        layout.addWidget(self.zoom, alignment=Qt.AlignHCenter)
        self.resize_timer = QTimer(self, singleShot=True, interval=100)
        self.resize_timer.timeout.connect(self.render)
        self.clear()

    def clear(self):
        self.record = None
        self.resize_timer.stop()
        self.preview.setText('Photographie indisponible')
        self.zoom.setEnabled(False)

    reset = clear

    def load(self, db, uid):
        self.record = db.execute('SELECT designation,storage_key FROM photos WHERE id=?', (uid,)).fetchone()
        self.resize_timer.stop()
        self.render()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.record:
            self.resize_timer.start()

    def render(self):
        if not self.record:
            self.clear()
            return
        bounds = self.preview.contentsRect().size().boundedTo(QSize(1100, 850))
        if bounds.isEmpty():
            return
        image, message = thumbnail(self.record[1], bounds)
        self.zoom.setEnabled(image is not None)
        if image is None:
            self.preview.setText(message)
        else:
            self.preview.setPixmap(QPixmap.fromImage(image))

    def view_image(self):
        if self.record:
            name, reference = self.record
            image, message = thumbnail(reference, QSize(2000, 1600))
            if image is not None:
                open_image(self, name, image)
            else:
                self.preview.setText(message)
                self.zoom.setEnabled(False)


class Gallery(QWidget):
    def __init__(self, form, family):
        super().__init__(form)
        self.form, self.family = form, family
        self.root = self.legacy_root = None
        self.offset = 0
        self.rows = []
        self.total = 0
        self.dialogs = set()
        self.browser = QTextBrowser(self)
        self.browser.setObjectName('gemapi_gallery')
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self.navigate)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8,8,8,8);layout.setSpacing(8)
        layout.addWidget(self.browser)
        self.resize_timer = QTimer(self)
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.render)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.isVisible() and self.rows:
            self.resize_timer.start(100)

    def reset(self):
        self.offset = 0
        self.clear()

    def clear_document(self):
        # QTextDocument conserve ses ressources image lors des changements de HTML.
        previous = self.browser.document()
        self.browser.setDocument(QTextDocument(self.browser))
        if not sip.isdeleted(previous):
            previous.deleteLater()

    def clear(self):
        self.resize_timer.stop()
        self.rows = []
        self.total = 0
        self.clear_document()

    def resolve(self, reference):
        return resolve_reference(self.root, reference, legacy_root=self.legacy_root)

    def read_page(self, db, uid):
        self.root, self.legacy_root = project_root(), photo_root()
        self.total, self.rows = records(db, self.family, uid, self.offset)
        if self.offset >= self.total and self.offset:
            self.offset = 0
            self.total, self.rows = records(db, self.family, uid, 0)

    def load(self, db, uid):
        self.read_page(db, uid)
        self.render()

    def render(self):
        from .feature_details import date_label
        total = self.total
        self.resize_timer.stop()
        self.clear_document()
        parts = [f'<h3>Photographies ({total})</h3>']
        if not total:
            self.browser.setHtml('<p>Aucune photographie associée.</p>')
            return
        parts.append('<table width="98%" cellpadding="6" cellspacing="4">')
        columns = 2 if self.browser.viewport().width() >= 520 else 1
        width = min(390, max(120, self.browser.viewport().width() // columns - 42))
        size = QSize(width, 265)
        thumbnails = {}
        for index, (key, name, date, comment, path, observation) in enumerate(self.rows):
            if index % columns == 0: parts.append('<tr>')
            if path not in thumbnails:
                thumbnails[path] = thumbnail(path, size, resolve=self.resolve)
            image, message = thumbnails[path]
            if image is not None:
                url = QUrl(f'gemapi-thumbnail:{index}')
                self.browser.document().addResource(QTextDocument.ImageResource, url, image)
                visual = f'<a href="image/{index}"><img src="{url.toString()}"></a>'
            else:
                visual = f'<p><i>{message}</i></p>'
            date_line = f'<br>{date_label(date)}' if date else ''
            parts.append(f'<td width="{100 // columns}%" valign="top" align="center" bgcolor="#edf3f5">{visual}<br>'
                         f'<b>{escape(name or "Photographie")}</b>{date_line}'
                         f'<p>{escape(comment or "")}</p>')
            if key:
                parts.append(f'<a href="photos/{key}">Ouvrir la fiche photographique</a>')
            if observation and self.family not in ('observations', 'prestations'):
                parts.append(f'<br><small><a href="observations/{observation}">Observation d’origine</a></small>')
            parts.append('</td>')
            if index % columns == columns - 1: parts.append('</tr>')
        if len(self.rows) % columns: parts.append('<td></td></tr>')
        parts.append('</table>')
        if self.offset: parts.append(f'<a href="page/{max(0,self.offset-PAGE_SIZE)}">← Précédentes</a> &nbsp; ')
        if self.offset + PAGE_SIZE < total: parts.append(f'<a href="page/{self.offset+PAGE_SIZE}">Suivantes →</a>')
        self.browser.setHtml(''.join(parts))

    def navigate(self, url):
        from .feature_details import open_object
        parts = url.path().split('/', 1)
        if len(parts) != 2:
            return
        family, key = parts
        if family == 'page' and key.isdigit():
            self.offset = int(key)
            self.form._gemapi_details.refresh()
        elif family in ('photos', 'observations'):
            open_object(self.form, family, key, self.dialogs)
        elif family == 'image' and key.isdigit() and int(key) < len(self.rows):
            self.view_image(self.rows[int(key)])

    def view_image(self, record):
        _, name, _, _, reference, _ = record
        image, message = thumbnail(reference, QSize(2000, 1600), resolve=self.resolve)
        if image is None:
            from qgis.PyQt.QtWidgets import QMessageBox
            QMessageBox.information(self, "Photographie", message)
            self.render()
            return
        dialog = open_image(self, name, image)
        self.dialogs.add(dialog)
        dialog.finished.connect(lambda: self.dialogs.discard(dialog))


def open_image(parent, name, image):
    dialog = QDialog(parent)
    dialog.setObjectName('gemapi_photo_viewer')
    dialog.setWindowTitle(name or 'Photographie')
    dialog.setAttribute(Qt.WA_DeleteOnClose)
    label = QLabel()
    pixmap = QPixmap.fromImage(image)
    label.setAlignment(Qt.AlignCenter)
    scroll = QScrollArea(dialog)
    scroll.setWidget(label)
    layout = QVBoxLayout(dialog)
    layout.addWidget(scroll)
    bar = QHBoxLayout()
    def resize(factor):
        size = pixmap.size() * factor
        label.setPixmap(pixmap.scaled(size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        label.resize(size)
    fit = QPushButton('Adapter à la fenêtre', dialog)
    fit.clicked.connect(lambda: resize(min(scroll.viewport().width()/pixmap.width(), scroll.viewport().height()/pixmap.height())))
    full = QPushButton('Taille de lecture', dialog)
    full.clicked.connect(lambda: resize(1))
    bar.addWidget(fit); bar.addWidget(full); bar.addStretch()
    layout.addLayout(bar)
    dialog.resize(850, 650)
    dialog.show()
    fit.click()
    return dialog
