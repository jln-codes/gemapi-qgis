"""Contexte GEMAPI sur la transaction du fournisseur natif de QGIS."""

from contextlib import closing
import sqlite3

from qgis.core import Qgis, QgsDataSourceUri, QgsProject, QgsVectorLayer

from .record import literal
from .session_data import _connection_info, local_author, local_profile, source_path
from .spatialite import APPLICATION_ID, VERSION, may_write, utc_now


class NativeEditing:
    def __init__(self, notify, invalidate, project=None):
        self.project = project or QgsProject.instance()
        self.notify = notify
        self.invalidate = invalidate
        self._callbacks = {}
        self._saving = None
        self._group = None
        self.project.layersAdded.connect(self._add)
        self.project.layersWillBeRemoved["QStringList"].connect(self._removed)
        self._add(self.project.mapLayers().values())

    def _add(self, layers):
        identities = {}
        profile = local_profile()
        for layer in layers:
            if not isinstance(layer, QgsVectorLayer) or layer.providerType() != "spatialite":
                continue

            uri = QgsDataSourceUri(layer.source())
            path = source_path(uri, self.project)
            if path not in identities:
                try:
                    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
                        identity = tuple(db.execute("PRAGMA " + key).fetchone()[0]
                                         for key in ("application_id", "user_version"))
                except sqlite3.Error:
                    identity = None
                identities[path] = identity
            if identities[path] != (APPLICATION_ID, VERSION):
                continue
            marker = "gemapi_legacy/lecture_profil"
            if not may_write(profile, uri.table()):
                if not layer.readOnly():
                    layer.setCustomProperty(marker, True)
                    layer.setReadOnly(True)
                continue
            if layer.customProperty(marker, False):
                layer.removeCustomProperty(marker)
                layer.setReadOnly(False)

            def editing_started(current=layer):
                self._begin(current)

            def before_commit(stop, current=layer):
                self._before_commit(current, stop)

            def after_commit(current=layer):
                self._after_commit(current)

            signals = ((layer.editingStarted, editing_started),
                       (layer.beforeCommitChanges, before_commit),
                       (layer.afterCommitChanges, after_commit))
            for signal, callback in signals:
                signal.connect(callback)
            self._callbacks[layer.id()] = signals

    def _removed(self, layer_ids):
        for identifier in layer_ids:
            for signal, callback in self._callbacks.pop(identifier, ()):
                signal.disconnect(callback)

    def close(self):
        self._watch_group(None)
        self._removed(tuple(self._callbacks))
        self.project.layersAdded.disconnect(self._add)
        self.project.layersWillBeRemoved["QStringList"].disconnect(self._removed)

    def _transaction(self, layer):
        if self.project.transactionMode() != Qgis.TransactionMode.AutomaticGroups:
            return None
        uri = QgsDataSourceUri(layer.source())
        try:
            if source_path(uri, self.project) != _connection_info(self.project):
                return None
        except ValueError:
            return None
        return layer.dataProvider().transaction()

    def _watch_group(self, group):
        if group is self._group:
            return
        if self._group is not None:
            self._group.commitError.disconnect(self._commit_refused)
            self._group.destroyed.disconnect(self._group_destroyed)
        self._group = group
        if group is not None:
            group.commitError.connect(self._commit_refused)
            group.destroyed.connect(self._group_destroyed)

    def _group_destroyed(self):
        self._group = None
        self._saving = None

    def _commit_refused(self, error):
        self._saving = None
        self.notify("Enregistrement du groupe refusé. Vérifiez les modifications encore présentes "
                    "avant de corriger et de réessayer, ou abandonnez la session. " + error)

    def _begin(self, layer):
        tx = self._transaction(layer)
        if tx is None:
            return
        self._watch_group(self.project.transactionGroup(layer.providerType(), tx.connectionString()))
        try:
            actor = literal(local_author())
            success, error = tx.executeSql(f"""
                INSERT INTO _ecriture_legacy(id,auteur,instant)
                VALUES (1,CASE WHEN (SELECT foreign_keys FROM pragma_foreign_keys)=1
                               AND (SELECT recursive_triggers FROM pragma_recursive_triggers)=1
                               AND (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)=0
                               THEN {actor} END,{literal(utc_now())})
                ON CONFLICT(id) DO NOTHING
            """)
        except (OSError, ValueError) as exc:
            success, error = False, str(exc)
        if not success:
            self.notify(f"Contexte d’écriture GEMAPI indisponible. Annulez la session d’édition. {error}")

    def _before_commit(self, layer, stop):
        if self._saving is not None:
            return
        tx = self._transaction(layer)
        if tx is None:
            return
        self._saving = (layer, stop)
        # Le groupe QGIS tentera COMMIT après ce signal. Laisser le verrou
        # différé du contexte en place si l’état final est invalide.
        success, error = tx.executeSql("""
            DELETE FROM _ecriture_legacy
            WHERE NOT EXISTS (SELECT 1 FROM pragma_foreign_key_check WHERE "table"<>'_ecriture_legacy')
        """)
        if not success:
            self.notify(f"Vérification de la transaction GEMAPI impossible. {error}")

    def _after_commit(self, layer):
        if self._saving is None or self._saving[0] is not layer:
            return
        _, stop = self._saving
        self._saving = None
        if not stop:
            self._begin(layer)
        self.invalidate()
