"""Composants de saisie communs aux signalements et observations."""
from datetime import datetime
from pathlib import Path
from sqlite3 import Error as SqlError
from collections import Counter
from math import ceil
from qgis.PyQt.QtCore import QDate, QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QPixmap, QTextOption
from qgis.PyQt.QtWidgets import (QWidget, QFormLayout, QHBoxLayout, QVBoxLayout, QGridLayout,
    QComboBox, QLineEdit, QPlainTextEdit, QDateEdit, QCheckBox, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QFileDialog, QTextBrowser, QDialog, QDialogButtonBox, QSpinBox, QFrame, QSizePolicy)
from .suivi import FIELDS, REFS, LABELS, UNDEFINED_DISORDER_TYPE
from .record import TARGETS
from . import patrimoine
from .feature_details import context, link
from .photo_gallery import open_image, thumbnail
from .photo_records import METADATA, load_photos
from .surveillance_data import PARENTS
from .surveillance_media import image_source
from .patrimony_spatial import candidate_query
from .window_geometry import initialize_window


def acquisition_date(source):
    """Reprendre la date EXIF de prise de vue d’un original importé."""
    from osgeo import gdal
    try:
        image = gdal.OpenEx(str(source), gdal.OF_RASTER | gdal.OF_READONLY)
        if image is not None:
            taken = image.GetMetadataItem('EXIF_DateTimeOriginal')
            if taken:
                return datetime.strptime(taken, '%Y:%m:%d %H:%M:%S').date().isoformat()
    except (RuntimeError, ValueError):
        pass
    # L'import d'un fichier ne permet pas de déduire la date réelle du cliché.
    return None


class DateField(QWidget):
    def __init__(self, value=None, required=False):
        super().__init__()
        bar = QHBoxLayout(self); bar.setContentsMargins(0, 0, 0, 0)
        self.enabled = QCheckBox('Renseignée')
        self.calendar = QDateEdit()
        self.calendar.setCalendarPopup(True); self.calendar.setDisplayFormat('dd/MM/yyyy')
        self.calendar.setDate(QDate.fromString(value, 'yyyy-MM-dd') if value else QDate.currentDate())
        self.enabled.setChecked(required or bool(value)); self.enabled.setVisible(not required)
        self.calendar.setEnabled(self.enabled.isChecked())
        self.enabled.toggled.connect(self.calendar.setEnabled)
        bar.addWidget(self.calendar); bar.addWidget(self.enabled); bar.addStretch()

    def value(self):
        return self.calendar.date().toString('yyyy-MM-dd') if self.enabled.isChecked() else None


class Attributes(QWidget):
    def __init__(self, db, table, values=None):
        super().__init__()
        values = values or {}
        self.fields, self.db, self.table = {}, db, table
        grid = QGridLayout(self)
        forms = [QFormLayout(), QFormLayout()]
        for form in forms: form.setFormAlignment(Qt.AlignTop)
        grid.addLayout(forms[0], 0, 0); grid.addLayout(forms[1], 0, 1)
        names = list(FIELDS[table])
        if table == 'desordres':
            names = ['designation', 'categorie_desordre_id', 'type_desordre_id',
                     'cote_id', 'position_id', 'date_debut', 'date_fin', 'valid', 'commentaire']
        for i, key in enumerate(names):
            if key == 'storage_key': continue
            value = values.get(key, 1 if key == 'valid' else None)
            if key.startswith('date_'):
                widget = DateField(value, required=key in ('date_observation', 'date_debut'))
            elif key == 'type_desordre_id':
                widget = QComboBox()
                widget.setToolTip('Choisissez une catégorie pour voir ses types de désordre.')
            elif key in REFS or key == 'valid':
                widget = QComboBox()
                if key in ('urgence_id', 'cote_id', 'position_id'):
                    value = value or {'urgence_id':'RefUrgence:99', 'cote_id':'RefCote:99', 'position_id':'RefPosition:99'}[key]
                elif key != 'valid' or table == 'desordres': widget.addItem('Indéfini', None)
                options = ((0, 'Non'), (1, 'Oui')) if key == 'valid' else db.execute(
                    f'SELECT id,libelle FROM {REFS[key]} ORDER BY libelle,id').fetchall()
                for code, label in options: widget.addItem(label or code, code)
                if value is not None: widget.setCurrentIndex(widget.findData(value))
            elif key == 'commentaire':
                widget = QPlainTextEdit(value or ''); widget.setMaximumHeight(74)
            else:
                widget = QLineEdit('' if value is None else str(value))
            if table == 'desordres' and key == 'designation' and not values.get('id'):
                widget.setPlaceholderText('Vide pour une désignation automatique à l’enregistrement')
            self.fields[key] = widget
            label = {**LABELS, 'date_observation':'Date d’observation *', 'urgence_id':'Urgence *',
                     'cote_id':'Côté', 'date_debut':'Date de début *'}.get(key, key.removesuffix('_id').replace('_', ' ').capitalize())
            form = forms[int(i >= (len(names)+1)//2)]
            form.addRow(label, widget)
            if key == 'urgence_id':
                self.urgency_label = form.labelForField(widget)
        if table == 'desordres':
            self.fields['categorie_desordre_id'].currentIndexChanged.connect(self.filter_types)
            self.filter_types(saved=values.get('type_desordre_id'))

    def set_disorder_parent(self, enabled):
        urgency = self.fields['urgence_id']
        if not enabled:
            urgency.setCurrentIndex(urgency.findData('RefUrgence:99'))
        self.urgency_label.setVisible(enabled)
        urgency.setVisible(enabled)

    def filter_types(self, *_, saved=None):
        category = self.fields['categorie_desordre_id'].currentData()
        combo = self.fields['type_desordre_id']
        selected = saved or combo.currentData()
        combo.clear()
        # Une fiche peut porter un type sans catégorie. Conserver ce type à
        # l'ouverture, sans déduire une catégorie ni afficher le catalogue entier.
        combo.addItem('Indéfini', UNDEFINED_DISORDER_TYPE if selected == UNDEFINED_DISORDER_TYPE else None)
        for uid, name in self.db.execute(
                "SELECT id,libelle FROM types_desordre WHERE code<>'IND' AND "
                "(categorie_id=? OR id=?) ORDER BY libelle,id", (category, saved)):
            combo.addItem(name, uid)
        combo.setCurrentIndex(max(0, combo.findData(selected)))

    def values(self):
        result = {}
        for key, widget in self.fields.items():
            if isinstance(widget, QComboBox): value = widget.currentData()
            elif isinstance(widget, DateField): value = widget.value()
            elif isinstance(widget, QPlainTextEdit): value = widget.toPlainText().strip() or None
            else: value = widget.text().strip() or None
            result[key] = value
        return result


class ParentSelector(QWidget):
    changed = pyqtSignal()

    def __init__(self, db, *, disorders=False, lineage=False):
        super().__init__()
        self.db = db; self.limit = 100
        self.lineage = lineage
        form = QFormLayout(self)
        self.family, self.object = QComboBox(), QComboBox()
        self.family.addItem('Choisir une famille…', None)
        for family in PARENTS: self.family.addItem(TARGETS[family].label, family)
        if disorders: self.family.addItem('Désordre existant', 'desordres')
        self.search = QLineEdit(); self.search.setPlaceholderText('Rechercher une désignation…')
        self.more = QPushButton('Afficher davantage')
        bar = QHBoxLayout(); bar.addWidget(self.search); bar.addWidget(self.more)
        form.addRow('Famille du patrimoine', self.family)
        form.addRow('Recherche', bar); form.addRow('Patrimoine de rattachement *', self.object)
        self.context = QTextBrowser()
        self.context.setOpenLinks(False)
        if self.lineage:
            # La liste de choix ne doit pas élargir le formulaire au-delà de
            # l'espace disponible lorsque les désignations sont longues.
            self.object.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            self.object.setMinimumContentsLength(20)
            self.object.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.context.setFrameShape(QFrame.NoFrame)
            self.context.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.context.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.context.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
            self.context.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.context.setStyleSheet("QTextBrowser { background: transparent; }")
            self.context.document().documentLayout().documentSizeChanged.connect(
                self.resize_lineage)
        else:
            self.context.setMaximumHeight(85)
        form.addRow(self.context)
        self.family.currentIndexChanged.connect(self.family_changed)
        self.search.returnPressed.connect(self.load)
        self.more.clicked.connect(self.expand)
        self.object.currentIndexChanged.connect(self.selected)
        self.load()

    def family_changed(self):
        self.limit = 100; self.search.clear(); self.load()

    def expand(self):
        self.limit += 100; self.load(keep=self.object.currentData())

    def load(self, *_, keep=None):
        self.object.blockSignals(True)
        self.object.clear(); self.object.addItem('Choisir explicitement un objet…', None)
        family = self.family.currentData()
        rows = self.db.execute('SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille=? '
                               'AND casefold(designation) LIKE casefold(?) ORDER BY designation,objet_id LIMIT ?',
                               (family, '%'+self.search.text().strip()+'%', self.limit+1)).fetchall() if family else []
        self.more.setEnabled(len(rows)>self.limit)
        counts = Counter(name for _, name in rows)
        for uid, name in rows[:self.limit]:
            label = name or 'Sans désignation'
            if counts[name] > 1: label += ' · réf. ' + uid[:8]
            self.object.addItem(label, uid)
        if keep:
            if self.object.findData(keep)<0:
                row = self.db.execute('SELECT designation FROM v_objets_patrimoine WHERE famille=? AND objet_id=?', (family, keep)).fetchone()
                if row: self.object.addItem(row[0], keep)
            self.object.setCurrentIndex(max(0,self.object.findData(keep)))
        self.object.blockSignals(False); self.selected()

    def set_parent(self, parent):
        if parent:
            index = self.family.findData(parent[0])
            if index < 0:
                raise ValueError('Ce parent n’est pas autorisé pour cette fiche.')
            self.family.blockSignals(True)
            self.family.setCurrentIndex(index)
            self.family.blockSignals(False)
            self.limit = 100
            self.search.clear()
            self.load(keep=parent[1])

    def resize_lineage(self, size):
        self.context.setFixedHeight(ceil(size.height()) + 2 * self.context.frameWidth())

    def selected(self):
        parent = self.value()
        if self.lineage:
            rows = ['<p style="margin:0"><b>Filiation patrimoniale</b></p>']
            if parent:
                ancestors = patrimoine.ancetres(self.db, parent)
                chain = [row[:2] for row in reversed(ancestors)] + [parent]
                for depth, item in enumerate(chain):
                    label = link(self.db, item)
                    if item == parent:
                        label = f'<b>{label}</b>'
                    rows.append(f'<p style="margin:0; margin-left:{12 * depth}px">{label}</p>')
            else:
                rows.append('<p style="margin:0">Choisissez le véritable patrimoine concerné.</p>')
            self.context.setHtml(''.join(rows))
            self.resize_lineage(self.context.document().size())
        else:
            self.context.setHtml(context(self.db,parent)+'<br>'+link(self.db,parent) if parent else 'Choisissez le véritable patrimoine concerné.')
        self.changed.emit()

    def value(self):
        return (self.family.currentData(), self.object.currentData()) if self.object.currentData() else None


class MapParentChoice(QDialog):
    """Résultats du même rayon métrique que les prestations, par distance croissante."""

    def __init__(self, parent, db, reference, families):
        super().__init__(parent)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle('Patrimoine à proximité')
        self.db, self.reference, self.families = db, reference, families
        layout = QVBoxLayout(self)
        filters = QFormLayout()
        self.radius = QSpinBox()
        self.radius.setRange(0, 100000)
        self.radius.setValue(500)
        self.radius.setSuffix(' m')
        self.radius.setKeyboardTracking(False)
        filters.addRow('Rayon autour du clic', self.radius)
        layout.addLayout(filters)
        self.list = QListWidget()
        self.list.setAccessibleName('Patrimoines candidats')
        layout.addWidget(self.list, 1)
        self.message = QLabel()
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        self.choose = buttons.addButton('Choisir ce patrimoine', QDialogButtonBox.AcceptRole)
        self.choose.clicked.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.list.itemDoubleClicked.connect(self.accept)
        self.list.currentItemChanged.connect(lambda item, _: self.choose.setEnabled(item is not None))
        layout.addWidget(buttons)
        self.radius.valueChanged.connect(self.load)
        self.load()
        initialize_window(self, 'patrimony_choice', parent)

    def value(self):
        item = self.list.currentItem()
        return item.data(Qt.UserRole) if item else None

    def load(self, *_):
        self.list.clear()
        self.choose.setEnabled(False)
        query = candidate_query(self.reference.asWkt(17), self.radius.value(), families=self.families, details=True)
        try:
            rows = [(family, uid, (name or '').strip(), distance)
                    for family, uid, name, distance in self.db.execute(query)]
            rows.sort(key=lambda row: (row[3], row[2].casefold(), row[0], row[1]))
        except SqlError:
            self.message.setText('Recherche indisponible. Vérifiez le projet et réessayez.')
            return
        names = Counter((family, name) for family, _, name, _ in rows)
        for family, uid, name, distance in rows:
            label = TARGETS[family].label if family in TARGETS else 'Désordre'
            suffix = ' · réf. ' + uid[:8] if names[family, name] > 1 else ''
            name = name or 'Sans désignation'
            item = QListWidgetItem(f'{label} — {name} · {distance:.1f} m{suffix}')
            item.setData(Qt.UserRole, (family, uid))
            self.list.addItem(item)
        self.message.setText(f'{len(rows)} candidat(s). Sélectionnez le patrimoine concerné.' if rows
                             else 'Aucun candidat. Augmentez le rayon ou cliquez ailleurs sur la carte.')


class PendingPhotos(QWidget):
    """Le brouillon commun aux prestations et aux observations."""
    def __init__(self, db=None):
        super().__init__()
        self.db = db
        self.original, self.items, self.current = [], [], -1
        self.editable = True
        layout = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.add = QPushButton('Ajouter des photographies…')
        self.remove = QPushButton('Retirer la référence')
        for button in (self.add, self.remove):
            bar.addWidget(button)
        layout.addLayout(bar)
        body = QHBoxLayout()
        self.list = QListWidget()
        self.list.setMaximumWidth(250)
        body.addWidget(self.list)
        self.panel = QVBoxLayout()
        self.preview = QLabel('Choisissez une photographie')
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumHeight(155)
        self.panel.addWidget(self.preview)
        self.zoom = QPushButton('Agrandir')
        self.replace = QPushButton('Remplacer le fichier…')
        preview_actions = QHBoxLayout()
        preview_actions.addWidget(self.zoom)
        preview_actions.addWidget(self.replace)
        self.panel.addLayout(preview_actions)
        self.editor = Attributes(db, 'photos')
        self.panel.addWidget(self.editor)
        self.panel.addStretch()
        body.addLayout(self.panel)
        layout.addLayout(body)
        self.message = QLabel()
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        self.add.clicked.connect(self.choose)
        self.remove.clicked.connect(self.remove_current)
        self.zoom.clicked.connect(self.show_full)
        self.replace.clicked.connect(self.choose_replacement)
        self.list.currentRowChanged.connect(self.select)
        self.select(-1)

    def set_editable(self, editable):
        self.editable = editable
        self.update_actions()

    def load(self, db=None, family=None, uid=None):
        self.db = db
        self.original = load_photos(db, family, uid) if uid else []
        self.items = [{'id': row['id'], 'storage_key': row['storage_key'],
                       'values': {key: row[key] for key in METADATA}}
                      for row in self.original]
        self.relist(-1)

    def relist(self, row):
        self.current = -1
        self.list.blockSignals(True)
        self.list.clear()
        for item in self.items:
            label = item['values'].get('designation') or item.get('storage_key') or 'Photographie'
            self.list.addItem(label)
        self.list.setCurrentRow(row)
        self.list.blockSignals(False)
        self.select(row)

    def choose(self):
        files, _ = QFileDialog.getOpenFileNames(self, 'Ajouter des originaux', '',
                                                  'Images (*.jpg *.jpeg *.png *.webp *.tif *.tiff *.bmp)')
        try:
            self.add_files(files)
        except (ValueError, OSError) as error:
            self.message.setText(str(error))

    def add_files(self, files):
        additions = []
        for filename in files:
            source, _ = image_source(filename)
            additions.append({'source': str(source), 'values': {
                'designation': source.stem, 'date_photo': acquisition_date(source), 'valid': 1}})
        if additions:
            self.flush()
            self.items.extend(additions)
            self.relist(len(self.items) - 1)

    def choose_replacement(self):
        filename, _ = QFileDialog.getOpenFileName(self, 'Choisir le nouvel original', '',
                                                  'Images (*.jpg *.jpeg *.png *.webp *.tif *.tiff *.bmp)')
        if filename:
            try:
                self.replace_file(filename)
            except (ValueError, OSError) as error:
                self.message.setText(str(error))

    def replace_file(self, filename):
        source, _ = image_source(filename)
        self.flush()
        item = self.items[self.current]
        item['source'] = str(source)
        item['values']['date_photo'] = acquisition_date(source)
        if 'id' in item:
            item['values']['valid'] = 0
        self.relist(self.current)

    def flush(self):
        if 0 <= self.current < len(self.items) and self.editable:
            previous = self.items[self.current]['values']
            for key, value in self.editor.values().items():
                if self.editor_state[key] != value:
                    previous[key] = value

    def select(self, row):
        self.flush()
        self.current = row
        old = self.editor
        item = self.items[row] if row >= 0 else None
        self.editor = Attributes(self.db, 'photos', item['values'] if item else {})
        self.editor_state = self.editor.values()
        self.panel.replaceWidget(old, self.editor)
        old.deleteLater()
        self.preview.clear()
        if item:
            image, message = thumbnail(item.get('source') or item.get('storage_key'))
            if image is not None:
                self.preview.setPixmap(QPixmap.fromImage(image))
            else:
                self.preview.setText(message)
        else:
            self.preview.setText('Choisissez une photographie')
        self.update_actions()

    def update_actions(self):
        selected = self.current >= 0
        self.add.setEnabled(self.editable)
        self.editor.setEnabled(self.editable and selected)
        self.remove.setEnabled(self.editable and selected)
        self.replace.setEnabled(self.editable and selected)
        self.zoom.setEnabled(selected)

    def show_full(self):
        item = self.items[self.current]
        image, message = thumbnail(item.get('source') or item.get('storage_key'), QSize(2000, 1600))
        if image is not None:
            open_image(self, item['values'].get('designation'), image)
        else:
            self.message.setText(message)

    def remove_current(self):
        if self.current >= 0:
            row = self.current
            self.items.pop(row)
            self.relist(min(row, len(self.items) - 1))

    def values(self):
        self.flush()
        return self.items

    def edits(self):
        items = self.values()
        current = [(item.get('id'), tuple(item['values'].get(key) for key in METADATA)) for item in items]
        original = [(row['id'], tuple(row[key] for key in METADATA)) for row in self.original]
        return (self.original, items) if current != original or any('source' in item for item in items) else None
