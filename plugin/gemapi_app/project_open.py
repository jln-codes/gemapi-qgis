"""Commandes du panneau compact, commune aux ouvertures de fichiers et de démos."""
from pathlib import Path

from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QInputDialog, QLineEdit, QMessageBox, QPushButton)
from qgis.core import Qgis, QgsProject

from .crs import QUALIFIED_BUSINESS_CRS
from .project_context import qualify
from .project_service import create_associated_project, create_project, inspect_source


class NewProjectDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Créer une base")
        form = QFormLayout(self)
        self.project_name = QLineEdit(self)
        self.folder = QLineEdit(self)
        self.crs = QComboBox(self)
        for code, crs in QUALIFIED_BUSINESS_CRS.items():
            self.crs.addItem(f"EPSG:{code} · {crs.name}", code)
        browse = QPushButton("Parcourir…", self)
        browse.clicked.connect(self.browse)
        destination = QHBoxLayout()
        destination.addWidget(self.folder)
        destination.addWidget(browse)
        form.addRow("Nom du projet", self.project_name)
        form.addRow("Dossier parent", destination)
        form.addRow("SCR de stockage", self.crs)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Dossier parent", self.folder.text())
        if folder:
            self.folder.setText(folder)

    def build(self):
        if not self.folder.text().strip():
            raise ValueError("Choisissez le dossier parent du nouveau projet.")
        return create_project(self.project_name.text(), self.folder.text(), self.crs.currentData())


def choose_project(parent):
    name, _ = QFileDialog.getOpenFileName(parent, "Ouvrir une base", "", "Projet ou base GEMAPI (*.qgz *.sqlite *.sqlite3 *.db);;Tous les fichiers (*)")
    if not name:
        return None
    source = inspect_source(name)
    if source.kind == "qgz":
        context = qualify(source.databases)
        if not context.path:
            raise ValueError(context.reason or "Ce projet ne référence aucune base GEMAPI compatible.")
        return source.path
    if source.kind != "database":
        raise ValueError(source.reason or "Ce fichier SQLite ne contient pas une base GEMAPI.")
    if not source.projects:
        if QMessageBox.question(parent, "Projet GEMAPI", "Construire le projet QGIS à côté de cette base ?",
                                QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) == QMessageBox.Yes:
            return create_associated_project(source.path)
        return None
    project = source.projects[0]
    if len(source.projects) > 1:
        names = [p.name for p in source.projects]
        choice, accepted = QInputDialog.getItem(parent, "Ouvrir une base", "Projet associé", names, 0, False)
        if not accepted:
            return None
        project = source.path.parent / choice
    context = qualify(inspect_source(project).databases)
    if context.path != source.path:
        raise ValueError(context.reason or "Le projet ne correspond plus à la base sélectionnée.")
    return project


def open_in_qgis(iface, path):
    # newProject(True) protège les buffers d’édition, les tâches et le projet
    # modifié. addProject() seul ne demande pas l’accord de les abandonner.
    check = QgsProject()
    if not check.read(str(path), Qgis.ProjectReadFlag.DontResolveLayers):
        raise ValueError(f"Le projet ne peut pas être lu par QGIS : {check.error()}")
    check.clear()
    previous = QgsProject.instance().fileName()
    if not iface.newProject(True):
        return False
    if not iface.addProject(str(path)):
        if previous and Path(previous).is_file():
            iface.addProject(previous)
        raise ValueError(f"QGIS n’a pas pu ouvrir le projet {Path(path).name}.")
    return Path(QgsProject.instance().fileName()).resolve() == path.resolve()
