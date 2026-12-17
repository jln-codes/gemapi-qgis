"""Suivre les usages du projet même après déchargement du panneau GEMAPI."""
import os
from pathlib import Path
import subprocess

from qgis.PyQt.QtCore import QObject, QTimer
from qgis.core import Qgis, QgsApplication, QgsMessageLog, QgsProject

from . import demo_storage as store
from .pdf_runtime import select_python, worker_environment
from .project_context import layer_path


class DemoLifetime(QObject):
    def __init__(self, project, *, activate=True):
        super().__init__(QgsApplication.instance())
        self.project = project
        self.leases = {}
        self.prepared = set()
        self.worker = None
        self.timer = QTimer(self)
        self.timer.setInterval(5000)
        self.update_timer = QTimer(self)
        self.update_timer.setSingleShot(True)
        if activate:
            self.activate()

    def activate(self):
        self.timer.timeout.connect(self.refresh)
        self.update_timer.timeout.connect(self.refresh)
        for signal in project_signals(self.project):
            signal.connect(self.schedule)
        QgsApplication.instance().aboutToQuit.connect(self.quit)
        self.timer.start()
        self.schedule()

    def schedule(self, *_):
        self.update_timer.start(0)

    def prepare(self):
        try:
            folder, lease = store.prepare()
        except Exception:
            self.schedule()
            raise
        self.leases[folder] = lease
        self.prepared.add(folder)
        return folder / "prestations_demo.qgz"

    def finish(self, project):
        self.prepared.discard(project.parent)
        self.refresh()

    def refresh(self):
        root = store.root_path()
        if not root.exists():
            return
        try:
            root = store.private_root()
            tickets = list(root.glob("montagny-*.owner"))
            if not tickets:
                return
            used = set(self.prepared)
            paths = [Path(self.project.fileName())]
            for layer in self.project.mapLayers().values():
                path = layer_path(layer, self.project)
                if path is None:
                    source = layer.source().split("|", 1)[0]
                    if not source or not os.path.isabs(source):
                        continue
                    path = Path(source)
                paths.append(path)
            for path in paths:
                if path.is_absolute():
                    relative = path.resolve().relative_to(root) if path.resolve().is_relative_to(root) else None
                    if relative and relative.parts:
                        used.add(root / relative.parts[0])
            with store.coordinated(root, wait=0):
                for folder in used - self.leases.keys():
                    if store.recognized(folder):
                        self.leases[folder] = store.acquire(folder)
                for folder in self.leases.keys() - used:
                    self.leases.pop(folder).unlock()
                abandoned = any(folder not in used and store.recognized(folder) and not store.has_user(folder)
                                for folder in (marker.with_suffix("") for marker in tickets))
            if abandoned:
                self.start_worker()
        except (OSError, ValueError) as error:
            QgsMessageLog.logMessage(str(error), "gemapi-qgis", Qgis.Warning)

    def start_worker(self, exiting=False):
        if self.worker and self.worker.poll() is None:
            return
        prefix = QgsApplication.prefixPath()
        python = select_python(prefix)
        self.worker = subprocess.Popen([python, store.__file__, "--exit"],
                                       env=worker_environment(prefix, python),
                                       cwd=store.private_root(),
                                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       start_new_session=os.name != "nt",
                                       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)

    def quit(self):
        self.timer.stop()
        self.update_timer.stop()
        if store.root_path().is_dir() and any(store.root_path().glob("montagny-*.owner")):
            try:
                self.start_worker(exiting=True)
            except (OSError, ValueError) as error:
                QgsMessageLog.logMessage(str(error), "gemapi-qgis", Qgis.Warning)


def project_signals(project):
    return (project.cleared, project.readProject, project.layersAdded, project.layersRemoved,
            project.fileNameChanged)


def retire(manager):
    """Détacher aussi les gestionnaires 0.9.0/0.9.1 dépourvus de méthode de retrait."""
    for timer in (manager.timer, manager.update_timer):
        timer.stop()
        timer.blockSignals(True)
        timer.timeout.disconnect(manager.refresh)
    for signal in project_signals(manager.project):
        signal.disconnect(manager.schedule)
    QgsApplication.instance().aboutToQuit.disconnect(manager.quit)
    # Les baux ont déjà changé de propriétaire ; détruire ce QObject ne les libère pas.
    manager.setParent(None)
    manager.deleteLater()


def lifetime():
    # qgis.utils survit à unloadPlugin, contrairement aux modules du package.
    from qgis import utils
    manager = getattr(utils, "_gemapi_qgis_demo_lifetime", None)
    if manager is None:
        manager = utils._gemapi_qgis_demo_lifetime = DemoLifetime(QgsProject.instance())
    elif type(manager) is not DemoLifetime:
        # Le chargeur QGIS a retiré les anciens modules, mais qgis.utils garde le
        # QObject. Comparer les classes par identité détecte aussi un rechargement
        # de la même version. Aucun traitement d'événements pendant la passation.
        replacement = DemoLifetime(manager.project, activate=False)
        replacement.leases, manager.leases = manager.leases, {}
        replacement.prepared, manager.prepared = manager.prepared, set()
        replacement.worker, manager.worker = manager.worker, None
        retire(manager)
        utils._gemapi_qgis_demo_lifetime = manager = replacement
        manager.activate()
    return manager
