"""Mocked import and QAction smoke check without a QGIS installation."""

import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from tempfile import TemporaryDirectory
from zipfile import ZipFile


class Signal:
    def __getitem__(self, _): return self

    def connect(self, callback):
        self.callback = callback

    def disconnect(self, _callback):
        self.callback = None


class Watcher:
    def __init__(self, parent):
        self.directoryChanged = Signal()
        self.fileChanged = Signal()

    def deleteLater(self): pass


class Timer:
    def __init__(self, parent):
        self.timeout = Signal()

    def setSingleShot(self, value): pass
    def start(self, delay): pass
    def stop(self): pass
    def deleteLater(self): pass


class Project:
    def __init__(self):
        self.cleared = Signal()
        self.aboutToBeCleared = Signal()
        self.layersRemoved = Signal()
        self.readProject = Signal()
        self.fileNameChanged = Signal()
        self.layersAdded = Signal()
        self.layersWillBeRemoved = Signal()

    def mapLayers(self): return {}

    @classmethod
    def instance(cls):
        return cls()


class Icon:
    def __init__(self, path):
        self.path = path


class Action:
    def __init__(self, *args):
        self.icon = args[0] if isinstance(args[0], Icon) else None
        self.text = args[1] if self.icon else args[0]
        self.triggered = Signal()
        self.tooltip = ""

    def setCheckable(self, value):
        self.checkable = value

    def setChecked(self, value):
        self.checked = value

    def setToolTip(self, text):
        self.tooltip = text

    def deleteLater(self):
        pass


class FeatureAction(Action):
    def __init__(self, *args):
        super().__init__(*args)
        self.triggeredForFeatureV2 = Signal()


class Toolbar:
    def __init__(self, *args):
        self.entries = []

    def setObjectName(self, name):
        self.name = name

    def setToolButtonStyle(self, style):
        self.style = style

    def show(self):
        self.visible = True

    def addAction(self, action):
        self.entries.append(action)

    def removeAction(self, action):
        self.entries.remove(action)

    def actions(self):
        return self.entries

    def setParent(self, parent):
        pass

    def deleteLater(self):
        pass


class Interface:
    def __init__(self):
        self.toolbar = None

    def mainWindow(self):
        return self

    def findChild(self, cls, name):
        return self.toolbar

    def addToolBar(self, toolbar):
        self.toolbar = toolbar

    def removeToolBar(self, toolbar):
        self.toolbar = None

    def addPluginToMenu(self, _, action):
        self.menu_actions = getattr(self, "menu_actions", []) + [action]

    def addToolBarIcon(self, action):
        self.toolbar_action = action

    def removePluginMenu(self, *_):
        pass

    def removeToolBarIcon(self, *_):
        pass


def module(name, **members):
    result = ModuleType(name)
    result.__dict__.update(members)
    sys.modules[name] = result
    return result


def main(package_root=None, package_name="gemapi_qgis"):
    import importlib
    dummy = type("Dummy", (), {})
    module("qgis")
    module("qgis.PyQt", uic=SimpleNamespace(loadUi=None))
    module("qgis.PyQt.QtCore", QObject=dummy, QPoint=dummy, QDate=dummy, QEvent=dummy, QFileSystemWatcher=Watcher, QTimer=Timer, QUrl=dummy, QSignalBlocker=dummy,
           Qt=SimpleNamespace(UserRole=32, RightDockWidgetArea=2, ToolButtonIconOnly=0),
           pyqtSignal=lambda *args: Signal())
    module("qgis.PyQt.QtGui", QDesktopServices=dummy, QIcon=Icon, QImageReader=dummy,
           QPixmap=dummy, QColor=dummy, QCursor=dummy, QGuiApplication=dummy)
    module("qgis.PyQt.QtWidgets", QAction=Action, QToolBar=Toolbar, QPushButton=dummy, QDialog=dummy, QFileDialog=dummy,
           QScrollArea=dummy, QWidget=dummy, QGroupBox=dummy, QFormLayout=dummy, QHBoxLayout=dummy, QToolButton=dummy, QLabel=dummy, QLayout=dummy,
           QListWidgetItem=dummy, QMessageBox=dummy, QInputDialog=dummy, QSizePolicy=dummy,
           QAbstractItemView=dummy, QLineEdit=dummy, QComboBox=dummy,
           QListWidget=dummy, QVBoxLayout=dummy, QDockWidget=dummy, QTextBrowser=dummy,
           QToolTip=dummy, QPlainTextEdit=dummy, QDialogButtonBox=dummy, QCheckBox=dummy)
    module("qgis.core", Qgis=SimpleNamespace(
        MapLayerActionTarget=SimpleNamespace(SingleFeature=1), GeometryOperationResult=SimpleNamespace(Success=0), Info=0, Warning=1, Critical=2),
           QgsMessageLog=SimpleNamespace(logMessage=lambda *_: None),
           **{name: dummy for name in (
        "QgsCoordinateTransform", "QgsGeometry", "QgsDataSourceUri",
        "QgsProviderRegistry", "QgsCoordinateReferenceSystem", "QgsPointXY", "QgsWkbTypes",
        "QgsRectangle", "QgsSpatialIndex", "QgsVectorLayer", "QgsUnitTypes",
    )}, QgsProject=Project, QgsApplication=dummy, QgsSettings=dummy)
    registered_actions = []
    registry = SimpleNamespace(addMapLayerAction=registered_actions.append, removeMapLayerAction=registered_actions.remove)
    module("qgis.gui", QgsGui=SimpleNamespace(mapLayerActionRegistry=lambda: registry), QgsMapLayerAction=FeatureAction, QgsMapCanvasTracer=dummy, QgsMapTool=dummy, QgsRubberBand=dummy,
           QgsVertexMarker=dummy)
    sys.path.insert(0, str(package_root or Path(__file__).resolve().parents[1]))
    gemapi_qgis = importlib.import_module(package_name)
    report_data = importlib.import_module(package_name + ".report_data")
    build_management_query = report_data.build_management_query
    filter_option_queries = report_data.filter_option_queries

    options = filter_option_queries(include_statuses=True, include_providers=True)
    assert set(("ah_stockage", "ah_ouvrage", "ah_sections", "digues", "cours_eau", "sites_terrestres",
                "parties_physiques", "structures_constitutives", "ouvrages_particuliers",
                "ouvrages_hydrauliques", "equipements_mesure", "cheminements", "vegetation")) <= set(options)
    assert "type_ecoulement" not in options["cours_eau"]
    assert options["cours_eau"] == "SELECT c.id,c.designation FROM cours_eau c ORDER BY 2,1"
    assert "FROM prestations" in build_management_query({})

    iface = Interface()
    module(package_name + ".demo_lifetime", lifetime=lambda: SimpleNamespace(refresh=lambda: None))
    # Le cycle de vie des widgets réels est qualifié dans QGIS Desktop.
    module(package_name + ".patrimony_forms", activate=lambda: None, deactivate=lambda: None)
    module(package_name + ".surveillance",
           SurveillanceAction=lambda iface, operation: FeatureAction(operation, iface.mainWindow()),
           close_dialogs=lambda: None)
    plugin = gemapi_qgis.classFactory(iface)
    plugin.initGui()
    assert plugin.action.text == ""
    assert plugin.action.tooltip == "gemapi-qgis"
    assert plugin.action.triggered.callback == plugin._toggle_interface
    assert Path(plugin.action.icon.path).is_file()
    assert iface.toolbar.actions() == [plugin.action]
    assert [action.text for action in iface.menu_actions] == [
        "Auteur local…", "gemapi-qgis", "Créer un rapport", "Créer une digue…", "Créer un objet lié…",
        "Ouvrir l’objet lié sélectionné…", "Afficher la base dans l’explorateur"]
    assert [action.text for action in plugin.surveillance_actions] == ["signaler", "visiter", "éditer"]
    assert registered_actions == [*plugin.surveillance_actions, plugin.linked_feature]
    plugin.unload()
    assert not registered_actions
    print("Imports simulés, classFactory et bouton à icône seule : OK")


if __name__ == "__main__":
    plugin_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(plugin_root / "tools"))
    from build_plugin import validate_archive, validate_plugin, write_archive

    archive = write_archive(validate_plugin())
    validate_archive(archive)
    with TemporaryDirectory() as directory, ZipFile(archive) as package:
        if package.testzip() is not None:
            raise AssertionError("ZIP du plugin corrompu")
        assert all(name.startswith("gemapi_qgis/") for name in package.namelist())
        package.extractall(directory)
        main(Path(directory))
