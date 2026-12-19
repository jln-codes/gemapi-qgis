"""Commandes du panneau compact, commune aux ouvertures de fichiers et de démos."""
from pathlib import Path

from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
                                 QPushButton)
from qgis.core import Qgis, QgsProject

from .crs import QUALIFIED_BUSINESS_CRS
from .cartography import sector_database
from .project_context import qualify
from .project_service import _read_qgz, create_associated_project, create_project, inspect_source, project_target


class NewProjectDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Créer une base")
        form = QFormLayout(self)
        self.project_name = QLineEdit(self)
        self.folder = QLineEdit(self)
        self.folder.setPlaceholderText("Choisissez un dossier existant")
        self.crs = QComboBox(self)
        for code, crs in QUALIFIED_BUSINESS_CRS.items():
            self.crs.addItem(f"EPSG:{code} · {crs.name}", code)
        browse = QPushButton("Parcourir…", self)
        browse.clicked.connect(self.browse)
        destination = QHBoxLayout()
        destination.addWidget(self.folder)
        destination.addWidget(browse)
        form.addRow("Nom du projet", self.project_name)
        form.addRow("Dossier de travail", destination)
        form.labelForField(destination).setBuddy(self.folder)
        form.addRow("SCR de stockage", self.crs)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.problem = QLabel(self)
        self.problem.setWordWrap(True)
        form.addRow(self.problem)
        form.addRow(buttons)
        self.createButton = buttons.button(QDialogButtonBox.Ok)
        self.createButton.setText("Créer le projet")
        self.project_name.textChanged.connect(self.validate_destination)
        self.folder.textChanged.connect(self.validate_destination)
        self.setMinimumWidth(505)
        self.validate_destination()

    def validate_destination(self):
        name = self.project_name.text()
        folder = self.folder.text()
        self.createButton.setEnabled(False)
        message = ""
        if name.strip() and folder.strip():
            try:
                project_target(name, folder)
            except FileExistsError:
                message = "Cette destination existe déjà. Changez de nom ou de dossier de travail."
            except (OSError, RuntimeError):
                message = "Choisissez un dossier de travail existant et accessible."
            except ValueError as error:
                message = str(error)
            else:
                self.createButton.setEnabled(True)
        self.problem.setText(message)
        self.problem.setVisible(bool(message))

    def browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Parcourir les dossiers de travail", self.folder.text())
        if folder:
            self.folder.setText(folder)

    def build(self):
        try:
            return create_project(self.project_name.text(), self.folder.text(), self.crs.currentData())
        except FileExistsError as error:
            raise ValueError("La destination existe déjà. Aucun projet n’a été remplacé.") from error
        except (FileNotFoundError, NotADirectoryError, PermissionError) as error:
            raise ValueError("Vérifiez le dossier de travail et vos droits de création.") from error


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
    # Une lecture sans résolution peut réussir même si des couches locales sont inutilisables.
    expected = {layer.findtext("id"): layer.findtext("layername")
                for layer in _read_qgz(path).findall("projectlayers/maplayer")
                if layer.findtext("provider") == "spatialite" or (
                    layer.findtext("provider") == "virtual" and sector_database(layer.findtext("datasource", "")))}
    check = QgsProject()
    flags = (Qgis.ProjectReadFlag.DontLoadLayouts | Qgis.ProjectReadFlag.DontLoad3DViews
             | Qgis.ProjectReadFlag.DontLoadProjectStyles)
    try:
        if not check.read(str(path), flags):
            raise ValueError(f"Le projet ne peut pas être lu par QGIS : {check.error()}")
        loaded = check.mapLayers()
        broken = sorted(name for identifier, name in expected.items()
                        if identifier not in loaded or not loaded[identifier].isValid())
        if broken:
            raise ValueError("QGIS ne peut pas charger les couches SpatiaLite : " + ", ".join(broken))
    finally:
        check.clear()
    previous = QgsProject.instance().fileName()
    if not iface.newProject(True):
        return False
    if not iface.addProject(str(path)):
        if previous and Path(previous).is_file():
            iface.addProject(previous)
        raise ValueError(f"QGIS n’a pas pu ouvrir le projet {Path(path).name}.")
    return Path(QgsProject.instance().fileName()).resolve() == path.resolve()
