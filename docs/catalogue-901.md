# Catalogue 901 — différences avec le modèle 900

Inventaire lu sur les catalogues SQLite installés. Les index internes et les objets SpatiaLite associés aux géométries supprimées sont inclus. Les contraintes anonymes disparaissent avec leurs colonnes ou leur table ; les contraintes nommées sont détaillées ci-dessous.

## Tables supprimées

- `digues_reperes`

## Colonnes supprimées

- `ah_sections.cours_eau_id`
- `ah_sections.debut_fraction`
- `ah_sections.fin_fraction`
- `ah_sections.geom_cours_eau_signature`
- `ah_sections.revision_validation`
- `digues_reperes.cree_le`
- `digues_reperes.date_modification`
- `digues_reperes.debut_fraction`
- `digues_reperes.digue_id`
- `digues_reperes.fin_fraction`
- `digues_reperes.geom_reference`
- `digues_reperes.geom_riviere_signature`
- `digues_reperes.id`
- `digues_reperes.modifie_par`
- `digues_reperes.revision_validation`
- `digues_reperes.rive`
- `digues_reperes.riviere_id`
- `parties_physiques.geometry_reperage`

## Contraintes nommées supprimées

- `ah_sections.ah_sections_intervalle`
- `ah_sections.ah_sections_intervalle_unique`
- `digues_reperes.digues_reperes_digue_unique`
- `digues_reperes.digues_reperes_geom_valide`
- `digues_reperes.digues_reperes_ordre`
- `parties_physiques.ck_troncons_axe_reperage`
- `parties_physiques.ck_troncons_geometry_b4`
- `prestations.prestations_site_multi_geometry`

## Contraintes nommées ajoutées

- `ah_ouvrage.ah_ouvrage_geometry_901`
- `ah_sections.ah_sections_geometry_901`
- `ah_stockage.ah_stockage_geometry_901`
- `cheminements.cheminements_geometry_901`
- `desordres.desordres_geometry_901`
- `digues.digues_geometry_901`
- `equipements_mesure.equipements_mesure_geometry_901`
- `ouvrages_hydrauliques.ouvrages_hydrauliques_geometry_901`
- `ouvrages_particuliers.ouvrages_particuliers_geometry_901`
- `parties_physiques.parties_physiques_geometry_901`
- `prestations.prestations_geometry_901`
- `sites_terrestres.sites_terrestres_geometry_901`
- `structures_constitutives.structures_constitutives_geometry_901`
- `vegetation.vegetation_geometry_901`

## Objets supprimés : index

- `ah_sections_cours_eau_idx`
- `digues_reperes_digue_idx`
- `digues_reperes_riviere_rive_idx`
- `sqlite_autoindex_ah_sections_2`
- `sqlite_autoindex_digues_reperes_1`
- `sqlite_autoindex_digues_reperes_2`

## Objets supprimés : trigger

- `attribution_digues_reperes`
- `auteur_digues_reperes_INSERT`
- `auteur_digues_reperes_UPDATE`
- `creation_digues_reperes`
- `figer_ah_sections`
- `figer_digues_reperes`
- `garde_digues_reperes_DELETE`
- `garde_digues_reperes_INSERT`
- `garde_digues_reperes_UPDATE`
- `ggi_digues_reperes_geom_reference`
- `ggi_parties_physiques_geometry_reperage`
- `ggu_digues_reperes_geom_reference`
- `ggu_parties_physiques_geometry_reperage`
- `gid_digues_reperes_geom_reference`
- `gid_parties_physiques_geometry_reperage`
- `gii_digues_reperes_geom_reference`
- `gii_parties_physiques_geometry_reperage`
- `giu_digues_reperes_geom_reference`
- `giu_parties_physiques_geometry_reperage`
- `premiere_ah_sections`
- `premiere_digues_reperes`
- `revalider_ah_sections`
- `revalider_digues_reperes`
- `section_prestation_insert`
- `section_prestation_update`
- `tmd_digues_reperes_geom_reference`
- `tmd_parties_physiques_geometry_reperage`
- `tmi_digues_reperes_geom_reference`
- `tmi_parties_physiques_geometry_reperage`
- `tmu_digues_reperes_geom_reference`
- `tmu_parties_physiques_geometry_reperage`

## Objets supprimés : view

- `qgis_cheminements_points`
- `qgis_cheminements_polygones`
- `qgis_equipements_mesure_lignes`
- `qgis_equipements_mesure_polygones`
- `qgis_parties_physiques_points`
- `qgis_structures_constitutives_points`

## Objets supprimés : table

- `idx_digues_reperes_geom_reference`
- `idx_digues_reperes_geom_reference_node`
- `idx_digues_reperes_geom_reference_parent`
- `idx_digues_reperes_geom_reference_rowid`
- `idx_parties_physiques_geometry_reperage`
- `idx_parties_physiques_geometry_reperage_node`
- `idx_parties_physiques_geometry_reperage_parent`
- `idx_parties_physiques_geometry_reperage_rowid`

## Colonnes ajoutées

- `ah.cours_eau_id`
- `ah_sections.version`
- `digues.cours_eau_id`
