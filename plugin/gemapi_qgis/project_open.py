"""Ouverture, création et régénération explicite des projets QGIS."""
import os
from pathlib import Path
import sqlite3
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
                                 QPushButton)
from qgis.core import Qgis, QgsProject

from .crs import QUALIFIED_BUSINESS_CRS
from .cartography import sector_database
from .project_context import canonical_layer, current, is_derived_database, qualify
from .project_service import (_read_qgz, create_associated_project, create_project, inspect_source,
                              local_database_path, project_target, project_layers, staged_associated_project,
                              write_qgz_temporary)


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
    name, _ = QFileDialog.getSaveFileName(parent, "Créer un projet standard",
                                        str(database.with_name(database.stem + "-standard.qgz")), "Projet QGIS (*.qgz)",
                                        options=QFileDialog.DontConfirmOverwrite)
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


def _regeneration_ready(project, check_drafts):
    if project.isDirty() or any(layer.isEditable() for layer in project.mapLayers().values()
                                if hasattr(layer, 'isEditable')):
        raise ValueError("Enregistrez le projet et terminez les sessions d’édition avant de régénérer le maître.")
    check_drafts()


def _file_identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino


def _master(project):
    path = Path(project.fileName())
    if path.suffix.lower() != ".qgz" or not path.is_file() or path.is_symlink():
        raise ValueError("Ouvrez d’abord le fichier QGZ original du projet maître.")
    path = path.resolve()
    root = _read_qgz(path)
    context = current(project)
    if context.path is None:
        raise ValueError(context.reason or "Le projet ne référence aucune base GEMAPI compatible.")
    database = context.path
    sources = project_layers(root, path)
    local_sources = [(owner, local_database_path(layer.findtext("provider"),
                                                 layer.findtext("datasource") or "", owner))
                     for layer, owner in sources.values()]
    if is_derived_database(database, project) or any(owner != path and source == database
                                                    for owner, source in local_sources):
        raise ValueError("Ouvrez le projet maître. La régénération est indisponible depuis un projet dérivé.")
    if qualify({source for _, source in local_sources if source is not None}, project=True).path != database or not any(
        canonical_layer(layer, project, database) for layer in project.mapLayers().values()
        if layer.providerType() == "spatialite"
    ):
        raise ValueError("Les sources métier du QGZ maître ne correspondent pas au projet ouvert.")
    return path, database


def recreate_project(iface, *, before_switch=lambda: True):
    """Construire un QGZ standard à partir d'une base compatible existante."""
    parent = iface.mainWindow()
    try:
        name, _ = QFileDialog.getOpenFileName(parent, "Base GEMAPI existante", "",
                                             "Base SQLite (*.sqlite *.sqlite3 *.db)")
        if not name:
            return
        source = inspect_source(name, find_projects=False)
        if source.kind != "database":
            raise ValueError(source.reason or "Base GEMAPI compatible requise.")
        rebuilt = choose_recreation(parent, source.path)
        if rebuilt is not None and before_switch():
            open_in_qgis(iface, rebuilt)
    except (ValueError, OSError, RuntimeError, BadZipFile, ET.ParseError, sqlite3.Error) as error:
        QMessageBox.warning(parent, "Créer un projet depuis une base existante", str(error))


def _save_master(path, original, mode):
    backup = write_qgz_temporary(path.parent, original, prefix=path.stem[:60] + "-",
                                 suffix=".qgz.bak", mode=mode)
    try:
        if backup.read_bytes() != original:
            raise OSError("La sauvegarde du QGZ ne correspond pas au fichier original.")
        with ZipFile(backup) as archive:
            if archive.testzip() is not None:
                raise ValueError("La sauvegarde contient un membre QGZ illisible.")
        return backup
    except BaseException:
        backup.unlink(missing_ok=True)
        raise


def _restore_master(path, backup, original, mode):
    if backup.read_bytes() != original:
        raise OSError("La sauvegarde du maître a changé depuis sa vérification.")
    staged = write_qgz_temporary(path.parent, original, mode=mode)
    try:
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def _reopen_master(iface, path, database, expected):
    if not iface.addProject(str(path)):
        raise ValueError("QGIS n’a pas pu lire le projet régénéré.")
    project = QgsProject.instance()
    valid = {layer.id() for layer in project.mapLayers().values() if layer.isValid()}
    if (Path(project.fileName()).resolve() != path or current(project).path != database
            or not expected <= valid):
        raise ValueError("Le projet régénéré ne se charge pas intégralement dans QGIS.")


def regenerate_project(iface, *, check_drafts):
    """Remplacer le maître au même chemin, avec retour arrière si l’ouverture échoue."""
    parent = iface.mainWindow()
    project = QgsProject.instance()
    title = "Régénérer le projet maître"
    try:
        _regeneration_ready(project, check_drafts)
        path, database = _master(project)
        project_id, database_id = _file_identity(path), _file_identity(database)
        original = path.read_bytes()
        mode = path.stat().st_mode & 0o777
        prompt = (
            f"Remplacer le projet maître {path.name} au même emplacement à partir de {database.name} ?\n\n"
            "Les personnalisations du maître ne seront pas reprises dans le projet régénéré. "
            "Elles resteront disponibles dans une sauvegarde intégrale du QGZ original."
        )
        if QMessageBox.question(parent, title, prompt, QMessageBox.Yes | QMessageBox.Cancel,
                                QMessageBox.Cancel) != QMessageBox.Yes:
            return

        def verify_original():
            if (path.is_symlink() or _file_identity(path) != project_id or path.read_bytes() != original
                    or _file_identity(database) != database_id):
                raise ValueError("Le QGZ original ou l’identité de sa base a changé depuis la confirmation.")

        _regeneration_ready(project, check_drafts)
        if Path(project.fileName()).resolve() != path:
            raise ValueError("Le projet ouvert a changé depuis la confirmation.")
        verify_original()
        backup = _save_master(path, original, mode)
        # Libérer les couches et mises en page du maître avant de créer le
        # projet temporaire du générateur. L’original est encore sur disque.
        if not iface.newProject(True):
            return
        replaced = False
        try:
            verify_original()
            with staged_associated_project(path, database) as staged:
                expected = {layer.findtext("id") for layer in _read_qgz(staged).findall("projectlayers/maplayer")}
                os.chmod(staged, mode)
                if project.fileName():
                    raise ValueError("Le projet ouvert a changé pendant la préparation.")
                _regeneration_ready(project, check_drafts)
                verify_original()
                os.replace(staged, path)
                replaced = True
            _reopen_master(iface, path, database, expected)
            if _file_identity(database) != database_id:
                raise ValueError("L’identité de la base a changé pendant la réouverture.")
        except Exception as failure:
            if replaced:
                try:
                    _restore_master(path, backup, original, mode)
                except OSError as error:
                    raise OSError(f"{failure}\nRestauration impossible : {error}\nSauvegarde : {backup}") from error
            message = f"{failure}\nSauvegarde : {backup}"
            if not project.fileName() or Path(project.fileName()).resolve() == path:
                try:
                    reopened = (not path.is_symlink() and path.read_bytes() == original
                                and iface.addProject(str(path)))
                except (OSError, RuntimeError):
                    reopened = False
                if not reopened:
                    message += "\nOuvrez le QGZ original manuellement."
            raise ValueError(message) from failure
        QMessageBox.information(parent, title, f"Projet maître régénéré.\nSauvegarde : {backup}")
    except (ValueError, OSError, RuntimeError, BadZipFile, ET.ParseError, sqlite3.Error) as error:
        QMessageBox.warning(parent, title, str(error))
