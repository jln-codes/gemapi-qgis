"""Disponibilité des écritures selon les permissions du fichier local."""


def prestation_permissions(connection):
    writable = not connection.readonly
    return dict(select=True, insert=writable, update=writable, delete=writable)
