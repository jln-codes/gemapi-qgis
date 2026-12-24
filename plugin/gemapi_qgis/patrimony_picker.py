"""Recherche et pagination des sélecteurs de patrimoine à choix unique."""
from collections import Counter
from sqlite3 import Error as SqlError

from qgis.PyQt.QtCore import QEvent, QSignalBlocker, QTimer, Qt, pyqtSignal
from qgis.PyQt.QtWidgets import QAbstractItemView, QComboBox
from qgis.core import Qgis, QgsMessageLog
from .patrimoine import contexte_designation, libelle_metier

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
