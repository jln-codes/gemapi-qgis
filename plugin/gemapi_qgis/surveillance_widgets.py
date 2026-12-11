"""Composants de saisie communs aux signalements et observations."""
from datetime import date
from pathlib import Path
from sqlite3 import Error as SqlError
from collections import Counter
from qgis.PyQt.QtCore import QDate, Qt, pyqtSignal
from qgis.PyQt.QtGui import QPixmap
from qgis.PyQt.QtWidgets import (QWidget, QFormLayout, QHBoxLayout, QVBoxLayout, QGridLayout,
    QComboBox, QLineEdit, QPlainTextEdit, QDateEdit, QCheckBox, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QFileDialog, QTextBrowser, QDialog, QDialogButtonBox, QSpinBox)
from .suivi import FIELDS, REFS, LABELS
from .record import TARGETS
from .feature_details import context, link
from .photo_gallery import thumbnail
from .surveillance_data import PARENTS
from .surveillance_media import image_source
from .patrimony_spatial import candidate_query
from .window_geometry import initialize_window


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
            names = ['designation', 'categorie_desordre_id', 'type_desordre_id', 'lieu_dit',
                     'cote_id', 'position_id', 'source_id', 'date_debut', 'date_fin', 'valid', 'commentaire']
        for i, key in enumerate(names):
            if key == 'storage_key': continue
            value = values.get(key)
            if key.startswith('date_'):
                widget = DateField(value, required=key == 'date_observation')
            elif key in REFS or key == 'valid':
                widget = QComboBox()
                if key in ('urgence_id', 'cote_id', 'position_id'):
                    value = value or {'urgence_id':'RefUrgence:99', 'cote_id':'RefCote:99', 'position_id':'RefPosition:99'}[key]
                elif key != 'valid' or table == 'desordres': widget.addItem('Non renseigné', None)
                options = ((0, 'Non'), (1, 'Oui')) if key == 'valid' else db.execute(
                    f'SELECT id,libelle FROM {REFS[key]} ORDER BY libelle,id').fetchall()
                for code, label in options: widget.addItem(label or code, code)
                if value is not None: widget.setCurrentIndex(widget.findData(value))
            elif key in ('commentaire', 'suite', 'evolution'):
                widget = QPlainTextEdit(value or ''); widget.setMaximumHeight(74)
            else:
                widget = QLineEdit('' if value is None else str(value))
            self.fields[key] = widget
            label = {**LABELS, 'date_observation':'Date d’observation *', 'urgence_id':'Urgence *',
                     'lieu_dit':'Lieu-dit', 'cote_id':'Côté', 'source_id':'Source de l’information',
                     'nombre_desordres':'Nombre de désordres'}.get(key, key.removesuffix('_id').replace('_', ' ').capitalize())
            forms[int(i >= (len(names)+1)//2)].addRow(label, widget)
        if table == 'desordres':
            self.fields['categorie_desordre_id'].currentIndexChanged.connect(self.filter_types)
            self.filter_types(preserve=True)

    def filter_types(self, *_, preserve=False):
        category = self.fields['categorie_desordre_id'].currentData()
        combo = self.fields['type_desordre_id']; selected = combo.currentData() if preserve else None
        combo.clear(); combo.addItem('Non renseigné', None)
        for uid, name in self.db.execute('SELECT id,libelle FROM types_desordre WHERE ? IS NULL OR categorie_id=? OR categorie_id IS NULL ORDER BY libelle,id', (category, category)):
            combo.addItem(name, uid)
        if selected and combo.findData(selected) < 0:
            combo.addItem('Type enregistré hors catégorie — à vérifier', selected)
        combo.setCurrentIndex(max(0, combo.findData(selected)))

    def values(self):
        result = {}
        for key, widget in self.fields.items():
            if isinstance(widget, QComboBox): value = widget.currentData()
            elif isinstance(widget, DateField): value = widget.value()
            elif isinstance(widget, QPlainTextEdit): value = widget.toPlainText().strip() or None
            else: value = widget.text().strip() or None
            if key == 'nombre_desordres' and value is not None:
                try: value = int(value)
                except ValueError: raise ValueError('Le nombre de désordres doit être un entier.') from None
            result[key] = value
        return result


class ParentSelector(QWidget):
    changed = pyqtSignal()

    def __init__(self, db, *, disorders=False):
        super().__init__()
        self.db = db; self.limit = 100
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
        self.context = QTextBrowser(); self.context.setMaximumHeight(85); self.context.setOpenLinks(False)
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

    def selected(self):
        parent = self.value()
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
            suffix = ' · réf. ' + uid[:8] if not name or names[family, name] > 1 else ''
            name = name or 'Sans désignation'
            item = QListWidgetItem(f'{label} — {name} · {distance:.1f} m{suffix}')
            item.setData(Qt.UserRole, (family, uid))
            self.list.addItem(item)
        self.message.setText(f'{len(rows)} candidat(s). Sélectionnez le patrimoine concerné.' if rows
                             else 'Aucun candidat. Augmentez le rayon ou cliquez ailleurs sur la carte.')


class PendingPhotos(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db, self.items, self.current = db, [], -1
        layout = QVBoxLayout(self)
        bar = QHBoxLayout(); self.add = QPushButton('Ajouter des photographies…'); self.remove = QPushButton('Retirer du brouillon')
        bar.addWidget(self.add); bar.addWidget(self.remove); bar.addStretch(); layout.addLayout(bar)
        body = QHBoxLayout(); self.list = QListWidget(); self.list.setMaximumWidth(250); body.addWidget(self.list)
        panel = QVBoxLayout(); self.preview = QLabel('Aucune photographie en attente'); self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumHeight(155); panel.addWidget(self.preview)
        self.editor = Attributes(db, 'photos'); panel.addWidget(self.editor); panel.addStretch(); body.addLayout(panel); layout.addLayout(body)
        self.message = QLabel(); self.message.setWordWrap(True); layout.addWidget(self.message)
        self.add.clicked.connect(self.choose); self.remove.clicked.connect(self.remove_current)
        self.list.currentRowChanged.connect(self.select)
        self.editor.setEnabled(False)

    def choose(self):
        files, _ = QFileDialog.getOpenFileNames(self, 'Ajouter des originaux', '', 'Images (*.jpg *.jpeg *.png *.webp *.tif *.tiff *.bmp)')
        try: self.add_files(files)
        except (ValueError, OSError) as error: self.message.setText(str(error))

    def add_files(self, files):
        for filename in files:
            source, _ = image_source(filename)
            self.items.append({'source':str(source), 'values':{'designation':source.stem, 'valid':0}})
            self.list.addItem(source.name)
        if files: self.list.setCurrentRow(len(self.items)-1)

    def flush(self):
        if 0 <= self.current < len(self.items): self.items[self.current]['values'] = self.editor.values()

    def select(self, row):
        self.flush(); self.current = row
        old = self.editor
        self.editor = Attributes(self.db, 'photos', self.items[row]['values'] if row>=0 else {})
        self.layout().itemAt(1).layout().itemAt(1).layout().replaceWidget(old, self.editor)
        old.deleteLater(); self.editor.setEnabled(row>=0)
        self.preview.clear()
        if row>=0:
            image, message = thumbnail(self.items[row]['source'])
            if image is not None: self.preview.setPixmap(QPixmap.fromImage(image))
            else: self.preview.setText(message)
        else: self.preview.setText('Aucune photographie en attente')

    def remove_current(self):
        row = self.current
        if row<0: return
        self.current = -1; self.items.pop(row); self.list.takeItem(row)
        self.select(self.list.currentRow())

    def values(self):
        self.flush(); return self.items
