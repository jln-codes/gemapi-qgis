"""Commandes du panneau compact, commune aux ouvertures de fichiers et de démos."""
from pathlib import Path
import sqlite3
from xml.etree import ElementTree as ET
from zipfile import BadZipFile

from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
                                 QPushButton)
from qgis.core import Qgis, QgsProject

from .crs import QUALIFIED_BUSINESS_CRS
from .cartography import sector_database
from .project_context import qualify
from .project_service import _read_qgz, create_associated_project, create_project, inspect_source, project_target, project_layers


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
            return choose_recreation(parent, source.path) if source.path.with_suffix(".qgz").exists() else create_associated_project(source.path)
        return None
    project = source.projects[0]
    if len(source.projects) > 1:
        names = [p.name for p in source.projects] + ["Recréer un projet standard dans un nouveau QGZ…"]
        choice, accepted = QInputDialog.getItem(parent, "Ouvrir une base", "Projet associé", names, 0, False)
        if not accepted:
            return None
        if choice == names[-1]:
            return choose_recreation(parent, source.path)
        project = source.path.parent / choice
    context = qualify(inspect_source(project).databases)
    if context.path != source.path:
        raise ValueError(context.reason or "Le projet ne correspond plus à la base sélectionnée.")
    return project


def choose_recreation(parent, database):
    name, _ = QFileDialog.getSaveFileName(parent, "Recréer un projet standard",
                                        str(database.with_name(database.stem + "-standard.qgz")), "Projet QGIS (*.qgz)")
    if not name:
        return None
    if QMessageBox.question(parent, "Recréer un projet",
            "Construire un QGZ standard à partir de la base existante ? Les personnalisations d’un QGZ perdu "
            "nécessitent sa sauvegarde.", QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) != QMessageBox.Yes:
        return None
    return create_associated_project(database, name)


def open_in_qgis(iface, path):
    # newProject(True) protège les buffers d’édition, les tâches et le projet
    # modifié. addProject() seul ne demande pas l’accord de les abandonner.
    # Une lecture sans résolution peut réussir même si des couches locales sont inutilisables.
    expected = {layer.findtext("id"): layer.findtext("layername")
                for layer, _ in project_layers(_read_qgz(path), path).values()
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


def _maintenance_ready(project):
    if project.isDirty() or any(layer.isEditable() for layer in project.mapLayers().values()
                                if hasattr(layer, 'isEditable')):
        raise ValueError("Enregistrez le projet et terminez les sessions d’édition avant son actualisation.")
    if not project.fileName() or not Path(project.fileName()).is_file():
        raise ValueError("Ouvrez d’abord le QGZ à actualiser.")


def maintain_project(iface, *, before_switch=lambda: True):
    """Deux opérations explicites sur les QGZ ; les bases restent en place."""
    from .project_maintenance import analyse, restore_copy, digest
    from tempfile import NamedTemporaryFile
    import os
    parent = iface.mainWindow()
    project = QgsProject.instance()
    operation, accepted = QInputDialog.getItem(parent, "Maintenance du projet",
        "Opération", ["Actualiser le projet enregistré", "Actualiser le projet et harmoniser les longueurs", "Restaurer une sauvegarde dans un nouveau QGZ",
                      "Recréer un projet standard depuis une base"], 0, False)
    if not accepted:
        return
    try:
        if operation.startswith("Recréer"):
            name, _ = QFileDialog.getOpenFileName(parent, "Base GEMAPI existante", "",
                                                 "Base SQLite (*.sqlite *.sqlite3 *.db)")
            if name:
                source = inspect_source(name)
                if source.kind != "database":
                    raise ValueError(source.reason or "Base GEMAPI compatible requise.")
                rebuilt = choose_recreation(parent, source.path)
                if rebuilt is not None and before_switch():
                    open_in_qgis(iface, rebuilt)
            return
        if operation.startswith("Restaurer"):
            backup, _ = QFileDialog.getOpenFileName(parent, "Sauvegarde du projet", "",
                                                  "Sauvegarde QGIS (*.qgz.bak *.qgz *.qgz~)")
            if not backup:
                return
            path = Path(backup).resolve()
            destination, _ = QFileDialog.getSaveFileName(parent, "Nouveau projet restauré",
                str(path.with_name(path.name.partition('.qgz')[0] + '-restaure.qgz')), "Projet QGIS (*.qgz)")
            if not destination:
                return
            if QMessageBox.question(parent, "Restaurer le projet",
                    "Restaurer la sauvegarde dans le nouveau fichier choisi ?",
                    QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel) == QMessageBox.Yes:
                restored = restore_copy(path, destination)
                if before_switch():
                    open_in_qgis(iface, restored)
            return

        _maintenance_ready(project)
        path = Path(project.fileName()).resolve()
        plan = analyse(path, longueurs=operation == "Actualiser le projet et harmoniser les longueurs")
        if plan.report['conflits']:
            box = QMessageBox(QMessageBox.Warning, "Actualisation du projet",
                "Des configurations sont à examiner avant toute modification.", parent=parent)
            box.setDetailedText("\n".join(plan.report['conflits']))
            box.exec()
            return
        if not plan.pending:
            box = QMessageBox(QMessageBox.Information, "Actualisation du projet",
                "Aucune modification de configuration proposée. Le QGZ est conservé.", parent=parent)
            if plan.report['personnalisations_conservees']:
                box.setDetailedText("\n".join(plan.report['personnalisations_conservees']))
            box.exec()
            return
        optional = plan.report['longueurs_facultatives']
        warnings = plan.report['personnalisations_conservees']
        box = QMessageBox(QMessageBox.Question, "Actualisation du projet",
            f"{len(plan.report['changements'])} adaptations métier et {len(optional)} adaptations facultatives de présentation sont proposées. "
            "Les réglages graphiques et éléments personnels sont conservés. Une sauvegarde du QGZ "
            "sera créée à côté de l’original. Examiner le détail avant confirmation.",
            QMessageBox.Yes | QMessageBox.Cancel, parent)
        box.setDetailedText("\n".join(plan.report['changements'] + optional + warnings))
        box.setDefaultButton(QMessageBox.Cancel)
        if box.exec() != QMessageBox.Yes:
            return
        _maintenance_ready(project)
        if Path(project.fileName()).resolve() != path or digest(path) != plan.destination['hash']:
            raise ValueError("Le projet a changé depuis l’aperçu. Recommencez.")
        if not before_switch() or not iface.newProject(True):
            return
        backup = None
        try:
            backup = plan.apply(path.parent, backup_suffix='.qgz.bak')
            if not open_in_qgis(iface, path):
                raise ValueError("La réouverture du projet actualisé a échoué.")
        except (ValueError, OSError, RuntimeError):
            if backup is not None:
                # Remettre les octets sauvegardés, sans consommer la sauvegarde.
                with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
                    staged = Path(temporary.name)
                    temporary.write(backup.read_bytes())
                try:
                    os.replace(staged, path)
                finally:
                    staged.unlink(missing_ok=True)
            iface.addProject(str(path))
            raise
        QMessageBox.information(parent, "Actualisation du projet", f"Projet actualisé. Sauvegarde : {backup.name}")
    except (ValueError, OSError, RuntimeError, BadZipFile, ET.ParseError, sqlite3.Error) as error:
        QMessageBox.warning(parent, "Maintenance du projet", str(error))
