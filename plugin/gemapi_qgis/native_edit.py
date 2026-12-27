"""Contexte GEMAPI sur la transaction du fournisseur natif de QGIS."""

from qgis.core import Qgis, QgsDataSourceUri, QgsExpression, QgsFeatureRequest, QgsProject

from .project_context import is_derived_database, layer_path, owns_layer
from .record import literal
from .session_data import _connection_info, business_table, local_author, source_path
from .spatialite import utc_now


EDIT_SESSION_MESSAGE = "Cette opération est gérée par l’extension. Terminez la session d’édition QGIS avant de poursuivre."
DERIVED_PROJECT_MESSAGE = "Les couches GEMAPI intégrées sont en lecture seule. Ouvrez le projet maître pour modifier les données."


def reload_saved_layer(layer, *, update_extents=False):
    """Recharger le fournisseur sans perdre la sélection des fiches persistées."""
    if layer.isEditable():
        return False
    selected = set(layer.selectedFeatureIds())
    fields = layer.fields()
    has_identity = fields.indexOf('id') >= 0
    identities = set()
    if selected and has_identity:
        request = QgsFeatureRequest().setFilterFids(list(selected))
        request.setFlags(QgsFeatureRequest.NoGeometry).setSubsetOfAttributes(['id'], fields)
        identities = {str(feature['id']) for feature in layer.getFeatures(request)}
    layer.reload()
    if identities and set(layer.selectedFeatureIds()) in (set(), selected):
        restored = []
        keys = sorted(identities)
        for offset in range(0, len(keys), 500):
            values = ','.join(QgsExpression.quotedValue(key) for key in keys[offset:offset + 500])
            request = QgsFeatureRequest().setFilterExpression(f'"id" IN ({values})')
            request.setFlags(QgsFeatureRequest.NoGeometry).setNoAttributes()
            restored.extend(feature.id() for feature in layer.getFeatures(request))
        if set(layer.selectedFeatureIds()) != set(restored):
            layer.selectByIds(restored)
    if update_extents:
        layer.updateExtents(True)
    layer.triggerRepaint()
    return True


def ensure_saved(anchor, source=None, *, for_write=True):
    """Garde commune aux services spécialisés, sans terminer l'édition native."""
    project = QgsProject.instance()
    if project.mapLayer(anchor.id()) is not anchor or (source and anchor.source() != source):
        raise ValueError('La couche ou sa source a changé. Rouvrez la fiche.')
    path = source_path(QgsDataSourceUri(anchor.source()))
    if path != _connection_info(project):
        raise ValueError('La base active a changé. Rouvrez la fiche.')
    if for_write and is_derived_database(path, project):
        raise ValueError(DERIVED_PROJECT_MESSAGE)
    if any(layer.providerType()=='spatialite' and layer.isEditable() and
           source_path(QgsDataSourceUri(layer.source()))==path for layer in project.mapLayers().values()):
        raise ValueError(EDIT_SESSION_MESSAGE)


def check_linked_write(session, db):
    if session.connection() is not db:
        raise ValueError('La base ou l’auteur a changé. Rouvrez la fiche.')
    if db.readonly:
        raise ValueError('Base en lecture seule.')
    for layer in session.project.mapLayers().values():
        if layer.providerType()=='spatialite' and layer.isEditable():
            if source_path(QgsDataSourceUri(layer.source()),session.project)==db.path:
                raise ValueError(EDIT_SESSION_MESSAGE)


def contextual_parent(form):
    """Garder la fiche source et une identité déjà enregistrée."""
    from qgis.core import QgsVariantUtils
    from qgis.gui import QgsAttributeEditorContext
    feature = form.feature()
    if (form.mode() in (QgsAttributeEditorContext.AddFeatureMode, QgsAttributeEditorContext.FixAttributeMode,
                        QgsAttributeEditorContext.MultiEditMode)
            or not feature.isValid() or feature.id() < 0 or 'id' not in feature.fields().names()
            or QgsVariantUtils.isNull(feature['id']) or not feature['id']):
        raise ValueError('Enregistrez le parent pour lui ajouter des objets.')
    return str(feature['id'])


def check_contextual_creation(form):
    from .session_data import writable_database
    uid = contextual_parent(form)
    layer = form.layer()
    if layer is None:
        raise ValueError('La couche a été retirée. Rouvrez la fiche.')
    ensure_saved(layer)
    if not writable_database(source_path(QgsDataSourceUri(layer.source()))):
        raise ValueError('La base est en lecture seule.')
    return uid


class NativeEditing:
    def __init__(self, notify, invalidate, project=None, *, committed=None):
        self.project = project or QgsProject.instance()
        self.notify = notify
        self.invalidate = invalidate
        self.committed = committed
        self._changed = set()
        self._callbacks = {}
        self._derived_readonly = set()
        self._active_transaction = None
        self._saving = None
        self._group = None
        self.project.layersAdded.connect(self._add)
        self.project.layersWillBeRemoved["QStringList"].connect(self._removed)
        self._add(self.project.mapLayers().values())

    def _add(self, layers):
        for layer in layers:
            if layer.id() in self._callbacks or not owns_layer(layer, self.project):
                continue

            def editing_started(current=layer):
                self._begin(current)

            def before_commit(stop, current=layer):
                self._before_commit(current, stop)

            def after_commit(current=layer):
                self._after_commit(current)

            def changed(*args, current=layer):
                self._changed.add(business_table(QgsDataSourceUri(current.source())))

            signals = ((layer.editingStarted, editing_started),
                       (layer.afterRollBack, self._after_rollback),
                       (layer.beforeCommitChanges, before_commit),
                       (layer.afterCommitChanges, after_commit),
                       (layer.featureAdded, changed), (layer.featureDeleted, changed),
                       (layer.geometryChanged, changed), (layer.attributeValueChanged, changed))
            for signal, callback in signals:
                signal.connect(callback)
            self._callbacks[layer.id()] = signals

    def sync_layers(self, layers):
        owned = {layer.id(): layer for layer in layers if owns_layer(layer, self.project)}
        derived = {}
        for layer in owned.values():
            path = layer_path(layer, self.project)
            if path not in derived:
                derived[path] = is_derived_database(path, self.project)
            if derived[path] and not layer.readOnly() and not layer.isEditable():
                layer.setReadOnly(True)
                self._derived_readonly.add(layer.id())
            elif not derived[path] and layer.id() in self._derived_readonly:
                layer.setReadOnly(False)
                self._derived_readonly.remove(layer.id())
        self._removed(self._callbacks.keys() - owned.keys())
        self._add(owned.values())

    def _after_rollback(self):
        self._changed.clear()
        self._active_transaction = None
        self._saving = None

    def _removed(self, layer_ids):
        for identifier in layer_ids:
            self._derived_readonly.discard(identifier)
            for signal, callback in self._callbacks.pop(identifier, ()):
                signal.disconnect(callback)

    def close(self):
        self._active_transaction = None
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
        self._changed.clear()
        self._active_transaction = None
        self._group = None
        self._saving = None

    def _commit_refused(self, error):
        self._saving = None
        self.notify("Enregistrement du groupe refusé. Vérifiez les modifications encore présentes "
                    "avant de corriger et de réessayer, ou abandonnez la session. " + error)

    def _begin(self, layer):
        # AutomaticGroups émet editingStarted pour chaque couche du même fichier.
        # L'auteur et les pragmas sont établis une seule fois sur la transaction.
        current = layer.dataProvider().transaction()
        if current is None or current is self._active_transaction:
            return
        tx = self._transaction(layer)
        if tx is None:
            return
        self._watch_group(self.project.transactionGroup(layer.providerType(), tx.connectionString()))
        try:
            actor = local_author(source_path(QgsDataSourceUri(layer.source()), self.project))
            if not actor:
                raise ValueError("Choisissez le technicien actif dans le menu gemapi-qgis.")
            success, error = tx.executeSql(f"""
                INSERT INTO _ecriture(id,auteur,instant)
                VALUES (1,CASE WHEN (SELECT foreign_keys FROM pragma_foreign_keys)=1
                               AND (SELECT recursive_triggers FROM pragma_recursive_triggers)=1
                               AND (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)=0
                               THEN {literal(actor)} ELSE '' END,{literal(utc_now())})
                ON CONFLICT(id) DO NOTHING
            """)
        except (OSError, ValueError) as exc:
            success, error = False, str(exc)
        if success:
            self._active_transaction = tx
        else:
            self.notify(f"Contexte d’écriture GEMAPI indisponible. Annulez la session d’édition. {error}")

    def _before_commit(self, layer, stop):
        if self._saving is not None:
            return
        tx = self._transaction(layer)
        if tx is None:
            return
        self._saving = (layer, stop)
        self._active_transaction = None
        # Le groupe QGIS tentera COMMIT après ce signal. Laisser le verrou
        # différé du contexte en place si l’état final est invalide.
        success, error = tx.executeSql("""
            DELETE FROM _ecriture
            WHERE NOT EXISTS (SELECT 1 FROM pragma_foreign_key_check WHERE "table"<>'_ecriture')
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
        changed = self._changed.copy()
        self._changed.clear()
        if self.committed is not None:
            self.committed(changed)
