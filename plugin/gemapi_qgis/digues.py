"""Actions des digues à tracé propre."""
from qgis.core import Qgis, QgsDataSourceUri, QgsProject
from qgis.PyQt.QtWidgets import QInputDialog
from .session_data import business_table
from .linear_dialog import ensure_saved, refresh, close_dialogs
from .linear_dialog import dispatch as dispatch_linear


def dispatch(iface, operation, layer_id, reference):
    return dispatch_linear(iface, operation, layer_id, reference, 'digues')


def create(iface):
    try:
        active = iface.activeLayer()
        layers = [layer for layer in QgsProject.instance().mapLayers().values()
                  if layer.providerType() == 'spatialite' and
                  business_table(QgsDataSourceUri(layer.source())) == 'digues_carte']
        if active in layers:
            anchor = active
        elif len(layers) == 1:
            anchor = layers[0]
        elif layers:
            labels = [f'{layer.name()} — {layer.id()}' for layer in layers]
            chosen, ok = QInputDialog.getItem(iface.mainWindow(), 'Créer une digue', 'Couche et connexion', labels, 0, False)
            if not ok:
                return None
            anchor = layers[labels.index(chosen)]
        else:
            raise ValueError('Chargez le projet gemapi-qgis avec sa couche digues_carte.')
        return dispatch(iface, 'create', anchor.id(), None)
    except Exception as exc:
        iface.messageBar().pushMessage('Digues', str(exc), level=Qgis.Warning, duration=15)
