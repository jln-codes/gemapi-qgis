"""Contrôle du catalogue réellement chargé par QGIS depuis le ZIP installé."""
from xml.etree import ElementTree

from qgis.core import QgsDataSourceUri

from gemapi_qgis.project_resources import resource_path


def check_project(project):
    template = ElementTree.parse(resource_path("project.qgs.in"))
    from plugin.gemapi_qgis.project_template import complete_template
    complete_template(template.getroot())
    layers = project.mapLayers()
    assert set(layers) == {layer.findtext("id") for layer in template.findall("projectlayers/maplayer")}
    assert all(layer.isValid() for layer in layers.values()), [layer.name() for layer in layers.values() if not layer.isValid()]
    components = {"parties_physiques", "structures_constitutives", "ouvrages_hydrauliques",
                  "ouvrages_particuliers", "reseaux_equipements", "equipements_mesure", "cheminements", "vegetation"}
    sources = {QgsDataSourceUri(layer.source()).table() for layer in layers.values()
               if layer.providerType() == "spatialite"}
    from gemapi_qgis.cartography import SECTOR_VIEW, sector_database
    sectors, = [l for l in layers.values() if l.providerType() == "virtual"]
    assert sector_database(sectors.source()) and sectors.readOnly()
    sources.add(SECTOR_VIEW)
    required = components | {"contour_administratif", "bassin_hydrographique", "digues", "systemes",
                             "ah", "ah_ouvrage", "ah_stockage", "ah_sections", "desordres",
                             "observations", "photos", "qgis_prestations_fiches", "qgis_troncons_virtuels_carte"}
    required.update(f"qgis_prestations_carte_{geometry}" for geometry in ("points", "lignes", "polygones"))
    assert required <= sources, sorted(required - sources)
    assert {"troncons", "mobilier", "digues_reperes"}.isdisjoint(sources)
    # Les variantes éditables actuelles utilisent leurs tables physiques, filtrées par dimension.
    for table in components:
        variants = [layer for layer in layers.values() if QgsDataSourceUri(layer.source()).table() == table]
        assert any(layer.isSpatial() and not layer.readOnly() for layer in variants), table
    relations = project.relationManager().relations()
    assert relations and set(relations) == {relation.get("id") for relation in template.findall("relations/relation")}
    assert all(relation.isValid() for relation in relations.values()), [k for k, v in relations.items() if not v.isValid()]
    return len(layers), len(relations)
