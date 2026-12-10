"""Galerie locale paginée : miniatures à la demande, références non dupliquées."""
from html import escape

from qgis.PyQt.QtCore import Qt, QSize, QUrl
from qgis.PyQt.QtGui import QImageReader, QPixmap, QTextDocument
from qgis.PyQt.QtWidgets import (QTextBrowser, QVBoxLayout, QWidget, QDialog, QLabel,
                                 QScrollArea, QPushButton, QHBoxLayout)
from .photo_paths import resolve_photo

PAGE_SIZE = 12


def thumbnail(reference, size=QSize(250, 150)):
    if not reference or not str(reference).strip():
        return None, 'Référence photographique vide'
    path = resolve_photo(reference)
    if path is None:
        return None, 'Photographie indisponible'
    reader = QImageReader(str(path))
    reader.setAutoTransform(True)
    if not reader.canRead() or not reader.size().isValid():
        return None, 'Fichier image illisible'
    reader.setScaledSize(reader.size().scaled(size, Qt.KeepAspectRatio))
    result = reader.read()
    return (result, '') if not result.isNull() else (None, 'Fichier image illisible')


def records(db, family, uid, offset):
    if family in ('observations','photos'):
        field = 'observation_id' if family == 'observations' else 'id'
        total, = db.execute(f'SELECT count(*) FROM photos WHERE {field}=?', (uid,)).fetchone()
        rows = db.execute(f'''SELECT p.id,p.designation,p.date_photo,p.commentaire,r.chemin
                              FROM photos p LEFT JOIN v_references_photographiques r
                              ON r.famille='photos' AND r.objet_id=p.id
                              WHERE p.{field}=? ORDER BY p.date_photo DESC,p.id LIMIT ? OFFSET ?''',
                          (uid, PAGE_SIZE, offset)).fetchall()
    else:
        # Conserver les deux emplacements historiques, y compris les références vides.
        row = db.execute('SELECT photo_1,photo_1_commentaire,photo_2,photo_2_commentaire FROM prestations WHERE id=?', (uid,)).fetchone()
        rows = [(None, f'Photographie {i+1}', None, row[i*2+1], row[i*2]) for i in range(2)] if row else []
        total = len(rows)
    return total, rows


class Gallery(QWidget):
    def __init__(self, form, family):
        super().__init__(form)
        self.form, self.family = form, family
        self.offset = 0
        self.rows = []
        self.dialogs = set()
        self.browser = QTextBrowser(self)
        self.browser.setObjectName('gemapi_gallery')
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self.navigate)
        layout = QVBoxLayout(self)
        layout.addWidget(self.browser)

    def reset(self):
        self.offset = 0
        self.clear()

    def clear(self):
        self.rows = []
        self.browser.clear()

    def load(self, db, uid):
        from .feature_details import date_label
        total, self.rows = records(db, self.family, uid, self.offset)
        if self.offset >= total and self.offset:
            self.offset = 0
            total, self.rows = records(db, self.family, uid, 0)
        self.browser.clear()
        parts = [f'<h3>Photographies ({total})</h3>']
        if not total:
            self.browser.setHtml('<p>Aucune photographie associée.</p>')
            return
        parts.append('<table width="98%" cellpadding="6" cellspacing="4">')
        for index, (key, name, date, comment, path) in enumerate(self.rows):
            if index % 2 == 0: parts.append('<tr>')
            image, message = thumbnail(path)
            if image is not None:
                url = QUrl(f'gemapi-thumbnail:{index}')
                self.browser.document().addResource(QTextDocument.ImageResource, url, image)
                visual = f'<a href="image/{index}"><img src="{url.toString()}"></a>'
            else:
                visual = f'<p><i>{message}</i></p>'
            parts.append(f'<td width="50%" valign="top" bgcolor="#edf3f5">{visual}<br>'
                         f'<b>{escape(name or "Photographie")}</b><br>{date_label(date)}'
                         f'<p>{escape(comment or "")}</p>')
            if key:
                parts.append(f'<a href="photos/{key}">Ouvrir la fiche photographique</a>')
            parts.append('</td>')
            if index % 2 == 1: parts.append('</tr>')
        if len(self.rows) % 2: parts.append('<td></td></tr>')
        parts.append('</table>')
        if self.offset: parts.append(f'<a href="page/{max(0,self.offset-PAGE_SIZE)}">← Précédentes</a> &nbsp; ')
        if self.offset + PAGE_SIZE < total: parts.append(f'<a href="page/{self.offset+PAGE_SIZE}">Suivantes →</a>')
        self.browser.setHtml(''.join(parts))

    def navigate(self, url):
        from .feature_details import open_object
        family, key = url.path().split('/', 1)
        if family == 'page' and key.isdigit():
            self.offset = int(key)
            self.form._gemapi_details.refresh()
        elif family == 'photos':
            open_object(self.form, family, key, self.dialogs)
        elif family == 'image' and key.isdigit() and int(key) < len(self.rows):
            self.view_image(self.rows[int(key)])

    def view_image(self, record):
        key, name, _, _, reference = record
        image, message = thumbnail(reference, QSize(2000, 1600))
        if image is None:
            self.browser.setPlainText(message)
            return
        dialog = QDialog(self)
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
        self.dialogs.add(dialog)
        dialog.finished.connect(lambda: self.dialogs.discard(dialog))
        dialog.resize(850, 650)
        dialog.show()
        fit.click()
