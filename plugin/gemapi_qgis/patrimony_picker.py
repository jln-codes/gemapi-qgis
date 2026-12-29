"""Recherche et pagination des sélecteurs de patrimoine à choix unique."""
from collections import Counter
import re
from sqlite3 import Error as SqlError
import unicodedata

from qgis.PyQt.QtCore import QEvent, QSignalBlocker, QTimer, Qt, pyqtSignal
from qgis.PyQt.QtWidgets import QAbstractItemView, QComboBox
from qgis.core import Qgis, QgsMessageLog
from .patrimoine import contexte_designation, libelle_metier
from .linked_objects import CLASSIFICATION

PAGE_SIZE = 100
MORE_ROLE = Qt.UserRole + 1


def catalog_rows(db, family, text, limit):
    rows = db.execute('SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille=? '
                      "AND instr(casefold(coalesce(designation,'')),casefold(?)) > 0 "
                      'ORDER BY designation,objet_id LIMIT ?', (family, text, limit)).fetchall()
    counts = Counter(libelle_metier(name) for _, name in rows)
    result = []
    for uid, name in rows:
        name = libelle_metier(name)
        if counts[name] > 1 and (context := contexte_designation(db, (family, uid))):
            name = f'{name} · {context}'
        result.append((uid, name))
    return result


def catalog_label(db, family, uid):
    row = db.execute('SELECT designation FROM v_objets_patrimoine WHERE famille=? AND objet_id=?',
                     (family, uid)).fetchone()
    return libelle_metier(row[0]) if row else None


def search_text(text):
    return ''.join(char for char in unicodedata.normalize('NFKD', text.casefold())
                   if not unicodedata.combining(char))


def origin_rows(db, family, text='', limit=None, *, identity=None):
    """Un catalogue de travail pour trier les numéros et présenter la filiation."""
    catalog = {(table, uid): libelle_metier(label) for table, uid, label in db.execute(
        "SELECT famille,objet_id,designation FROM v_objets_patrimoine WHERE famille NOT IN ('photos','prestations')")}
    parents = {(table, uid): (parent, pid) for parent, pid, table, uid in db.execute(
        "SELECT parent_famille,parent_id,famille,objet_id FROM v_liens_patrimoine WHERE famille NOT IN ('photos','prestations')")}
    classification = (('type_desordre_id', 'types_desordre') if family == 'desordres'
                      else CLASSIFICATION.get(family))
    kinds = {}
    if classification:
        field, ref = classification
        kinds = dict(db.execute(f'SELECT o.id,r.libelle FROM {family} o JOIN {ref} r ON r.id=o.{field}'))
    default_kind = 'Indéfini' if family == 'desordres' else ''
    words = search_text(text).split()
    matches = []
    for (table, uid), name in catalog.items():
        if table != family or identity is not None and uid != identity:
            continue
        trail = []
        key = (table, uid)
        visited = {key}
        while (parent := parents.get(key)) is not None and parent not in visited:
            if label := catalog.get(parent):
                trail.append(label)
            visited.add(parent)
            key = parent
        context = ' › '.join(reversed(trail))
        kind = kinds.get(uid) or default_kind
        parts = (name or 'Sans désignation', kind if search_text(kind) != search_text(name) else '', context)
        label = ' · '.join(filter(None, parts))
        searchable = search_text(label)
        if all(word in searchable for word in words):
            number = tuple(int(part) if i % 2 else part
                           for i, part in enumerate(re.split(r'([0-9]+)', search_text(parts[0]))))
            matches.append((number, search_text(context), uid, label))
    matches.sort()
    return [(uid, label) for _, _, uid, label in matches[:limit]]


class PatrimonyResults(QComboBox):
    chosen = pyqtSignal(str)

    def __init__(self, search, rows, label, parent=None):
        super().__init__(parent)
        self.search, self.rows, self.label = search, rows, label
        self.family, self.selected, self.selected_label = None, None, None
        self.limit = PAGE_SIZE
        search.setPlaceholderText('Rechercher une désignation…')
        search.setClearButtonEnabled(True)
        self.timer = QTimer(self, interval=180, singleShot=True)
        self.timer.timeout.connect(self.filter)
        search.textChanged.connect(self.search_changed)
        search.returnPressed.connect(self.filter)
        search.installEventFilter(self)
        self.currentIndexChanged.connect(self.index_changed)
        self.activated.connect(self.activate)
        self.set_family(None)

    def eventFilter(self, watched, event):
        if watched is self.search and event.type() == QEvent.KeyPress and event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.filter()
            return True
        return super().eventFilter(watched, event)

    def set_family(self, family, selected=None):
        self.family, self.selected = family, str(selected) if selected else None
        self.selected_label = None
        with QSignalBlocker(self.search):
            self.search.clear()
        self.setEnabled(bool(family))
        self.search.setEnabled(bool(family))
        self.filter()

    def search_changed(self, text):
        if text.strip():
            self.timer.start()
        else:
            self.filter()

    def filter(self):
        self.timer.stop()
        self.limit = PAGE_SIZE
        self.refresh()

    def refresh(self):
        text = self.search.text().strip()
        unavailable = False
        try:
            rows = self.rows(self.family, text, self.limit + 1) if self.family else []
            if self.selected and self.selected_label is None:
                self.selected_label = self.label(self.family, self.selected)
        except SqlError as error:
            QgsMessageLog.logMessage(f'Recherche du catalogue · {self.family} · {error}', 'gemapi-qgis', Qgis.Warning)
            unavailable = True
            rows = []
        with QSignalBlocker(self):
            self.clear()
            placeholder = 'Aucun résultat' if not rows and self.family else 'Choisir explicitement un objet…'
            self.addItem('Recherche indisponible' if unavailable else placeholder, None)
            self.model().item(0).setEnabled(False)
            for uid, name in rows[:self.limit]:
                label = libelle_metier(name) or 'Sans désignation'
                self.addItem(label, str(uid))
            if self.selected and self.findData(self.selected) < 0:
                label = libelle_metier(self.selected_label) or 'Rattachement à vérifier'
                self.addItem(f'{label} · choix conservé', self.selected)
            if len(rows) > self.limit:
                self.insertSeparator(self.count())
                self.addItem(f'Afficher jusqu’à {PAGE_SIZE} résultats supplémentaires…', None)
                self.setItemData(self.count() - 1, True, MORE_ROLE)
                font = self.font()
                font.setItalic(True)
                self.setItemData(self.count() - 1, font, Qt.FontRole)
            self.setCurrentIndex(max(0, self.findData(self.selected)))

    def index_changed(self, index):
        uid = self.itemData(index) if index >= 0 else None
        if uid is not None and uid != self.selected:
            self.selected = uid
            self.selected_label = self.itemText(index)
            self.chosen.emit(uid)

    def activate(self, index):
        if not self.itemData(index, MORE_ROLE):
            return
        self.timer.stop()
        first = self.limit + 1
        self.limit += PAGE_SIZE
        self.refresh()
        self.showPopup()
        self.view().scrollTo(self.model().index(first, 0), QAbstractItemView.PositionAtTop)
