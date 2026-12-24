"""Shared window presentation for the plugin dialogs."""

from qgis.PyQt import sip
from qgis.PyQt.QtCore import QEvent, QObject, QPoint, QTimer, Qt
from qgis.PyQt.QtGui import QGuiApplication
from qgis.PyQt.QtWidgets import (QAbstractSpinBox, QCheckBox, QComboBox, QLayout, QLineEdit,
                                 QPlainTextEdit, QPushButton, QScrollArea)


INITIAL_SIZES = {
    # BEGIN GEMAPI
    "assistant": (760, 800),
    # END GEMAPI
    "manage": (1000, 800),
    "prestation": (1000, 800),
    "report": (1000, 800),
    "transfer": (650, 750),
    "surveillance_editor": (900, 690),
    "surveillance_home": (900, 670),
    "surveillance_photo": (760, 470),
    "patrimony_choice": (640, 480),
}


def window_alive(window):
    return window is not None and not sip.isdeleted(window)


def reveal(window, *, activate=True):
    if not window_alive(window):
        return
    if window.isMinimized():
        window.setWindowState(window.windowState() & ~Qt.WindowMinimized)
    window.show()
    window.raise_()
    if activate:
        window.activateWindow()


def freeze_fields(root):
    for kind in (QLineEdit, QPlainTextEdit, QAbstractSpinBox):
        for field in root.findChildren(kind):
            field.setReadOnly(True)
    for kind in (QPushButton, QComboBox, QCheckBox):
        for field in root.findChildren(kind):
            field.setEnabled(False)


def show_recovered_coordinates(dialog, coordinates):
    if coordinates:
        field = QPlainTextEdit(coordinates, dialog)
        field.setReadOnly(True)
        field.setMaximumHeight(110)
        dialog.layout().insertWidget(0, field)


def initialize_window(dialog, kind, parent=None):
    """Fit the opening size to the screen and centre it over QGIS."""
    screen = parent.screen() if parent is not None else QGuiApplication.primaryScreen()
    available = screen.availableGeometry() if screen is not None else None
    width, height = INITIAL_SIZES[kind]
    if available is not None:
        width = min(width, available.width())
        frame_margin = 48 if kind in ("transfer", "surveillance_editor", "surveillance_home",
                                       "surveillance_photo", "patrimony_choice") else 0
        height = min(height, available.height() - frame_margin)
    dialog.resize(width, height)
    centre = parent.frameGeometry().center() if parent is not None else available.center()
    frame = dialog.frameGeometry()
    frame.moveCenter(centre)
    if available is not None:
        frame.moveLeft(max(available.left(), min(frame.left(), available.right() - frame.width() + 1)))
        frame.moveTop(max(available.top(), min(frame.top(), available.bottom() - frame.height() + 1)))
    dialog.move(frame.topLeft())


def scroll_page(page):
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QScrollArea.NoFrame)
    scroll.setWidget(page)
    return scroll


class CompactHomePositioner(QObject):
    """A canvas child overlay, with no native window or draggable frame."""

    def __init__(self, home, canvas, window):
        super().__init__(home)
        self.home = home
        self.canvas = canvas
        self.window = window
        home.setParent(canvas, Qt.Widget)
        home.setAttribute(Qt.WA_ShowWithoutActivating, True)
        home.setStyleSheet("#HomeDialog { background: palette(window); border: 1px solid palette(mid); } "
                           "QPushButton { padding: 0px 8px; }")
        for button in home.findChildren(QPushButton):
            button.setFixedHeight(31)
        home.layout().setSizeConstraint(QLayout.SetFixedSize)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.reposition)
        for widget in (home, canvas, window):
            widget.installEventFilter(self)
        home.adjustSize()

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.Resize, QEvent.Hide, QEvent.Show, QEvent.FontChange, QEvent.ApplicationFontChange):
            self.timer.start(0)
        return False

    def reposition(self):
        surface = self.canvas if self.canvas.isVisibleTo(self.window) else self.window.centralWidget()
        surface = surface or self.canvas
        if self.home.parentWidget() is not surface:
            shown = not self.home.isHidden()
            self.home.setParent(surface, Qt.Widget)
            self.home.setVisible(shown)
        self.home.adjustSize()
        x = max(0, surface.width() - self.home.width() - 10)
        y = min(10, max(0, surface.height() - self.home.height()))
        self.home.move(x, y)
        self.home.raise_()
