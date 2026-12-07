"""Actions des sections AH autonomes."""
from .linear_dialog import close_dialogs
from .linear_dialog import dispatch as dispatch_linear


def dispatch(iface, operation, layer_id, value):
    return dispatch_linear(iface, operation, layer_id, value, 'ah_sections')
