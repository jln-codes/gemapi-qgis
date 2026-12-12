"""Extension complémentaire pour l'échange local des prestations."""


def classFactory(iface):
    from .desktop import TerrainPlugin
    return TerrainPlugin(iface)
