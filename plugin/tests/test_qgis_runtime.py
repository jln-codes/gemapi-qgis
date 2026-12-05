"""Interface QGIS minimale partagée par les recettes de capture."""
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.core import QgsCoordinateReferenceSystem
from qgis.gui import QgsMapCanvas,QgsMapToolPan

class Interface:
    def __init__(self):
        self.window = QMainWindow()
        self.canvas = QgsMapCanvas()
        self.window.setCentralWidget(self.canvas)
        self.window.show()
        self.canvas.setDestinationCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
        self.previous_tool = QgsMapToolPan(self.canvas)
        self.canvas.setMapTool(self.previous_tool)

    def mainWindow(self):
        return self.window

    def mapCanvas(self):
        return self.canvas

    def addPluginToMenu(self, *_):
        pass

    def addToolBarIcon(self, action):
        self.toolbar_action = action

    def removePluginMenu(self, *_):
        pass

    def removeToolBarIcon(self, *_):
        pass
