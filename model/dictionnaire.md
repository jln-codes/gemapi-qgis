# Dictionnaire SpatiaLite GEMAPI historique

Catalogue des 16 tables installées. L’identifiant d’application vaut 1195724108 et la version physique 1. Les géométries utilisent EPSG:3950.

Les types physiques, valeurs par défaut, clés et domaines ci-dessous sont lus sur l’installation neuve. Les CHECK composés et les expressions générées figurent dans le [DDL](schema.sql). Les règles de capture, d’audit, de version et de recalcul sont dans le [schéma canonique](schema.sql). Les champs numériques à précision décimale sont conservés sous forme de texte décimal pour éviter un arrondi binaire.

## Tables et champs

### `ah`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_ouvrage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `nom` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | LineString XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_sections`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `cours_eau_id` | TEXT | oui | — | TEXT → cours_eau.id (RESTRICT) |
| `debut_fraction` | REAL | oui | — | REAL |
| `fin_fraction` | REAL | oui | — | REAL |
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:3950 |
| `geom_cours_eau_signature` | TEXT | oui | — | TEXT |
| `revision_validation` | INTEGER | oui | 1 | 1 à l’insertion, +1 par revalidation explicite |
| `valide_par` | TEXT | oui | — | Auteur fourni par la connexion locale |
| `date_validation` | TEXT | oui | — | Horodatage avec décalage UTC |
| `commentaire` | TEXT | non | — | TEXT |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`ah_id, cours_eau_id, debut_fraction, fin_fraction`).

### `ah_stockage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `nom` | TEXT | oui | — | TEXT |
| `categorie` | TEXT | non | — | TEXT |
| `surface_ha` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | Polygon XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`ah_id`).

### `communes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `insee` | TEXT | oui | — | TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`insee`).

### `cours_eau`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `type_ecoulement` | TEXT | non | — | TEXT |
| `direction` | INTEGER | non | — | INTEGER |
| `section` | INTEGER | non | — | Colonne calculée par la base |
| `valide` | INTEGER | oui | — | Colonne calculée par la base |
| `source` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiLineString XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `digues`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `identifiant_externe` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `digues_reperes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `digue_id` | TEXT | oui | — | TEXT → digues.id (RESTRICT) |
| `riviere_id` | TEXT | oui | — | TEXT → cours_eau.id (RESTRICT) |
| `rive` | TEXT | oui | — | TEXT |
| `debut_fraction` | REAL | oui | — | REAL |
| `fin_fraction` | REAL | oui | — | REAL |
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:3950 |
| `geom_riviere_signature` | TEXT | oui | — | TEXT |
| `revision_validation` | INTEGER | oui | 1 | 1 à l’insertion, +1 par revalidation explicite |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `prestataires`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `cours_eau_id` | TEXT | non | — | TEXT → cours_eau.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `site_zone_id` | TEXT | non | — | TEXT → sites_zones.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `intitule` | TEXT | non | — | TEXT |
| `type_prestation_id` | TEXT | oui | — | TEXT → types_prestations.id (RESTRICT) |
| `prestataire_id` | TEXT | oui | — | TEXT → prestataires.id (RESTRICT) |
| `statut_id` | TEXT | oui | — | TEXT → statuts_prestations.id (RESTRICT) |
| `date_debut` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `quantite` | TEXT | non | — | TEXT |
| `unite` | TEXT | non | — | TEXT |
| `description` | TEXT | non | — | TEXT |
| `position` | TEXT | oui | 'Indéfini' | TEXT |
| `rive` | TEXT | oui | 'Indéfinie' | TEXT |
| `photo_1` | TEXT | non | — | Clé ou chemin photographique relatif, texte |
| `photo_1_commentaire` | TEXT | non | — | TEXT |
| `photo_2` | TEXT | non | — | Clé ou chemin photographique relatif, texte |
| `photo_2_commentaire` | TEXT | non | — | TEXT |
| `geom` | BLOB | non | — | Geometry XY, EPSG:3950 |
| `technicien_id` | TEXT | oui | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `nombre_points` | INTEGER | non | — | INTEGER |
| `longueur_m` | REAL | non | — | REAL |
| `surface_m2` | REAL | non | — | REAL |
| `surface_ha` | REAL | non | — | Colonne calculée par la base |
| `type_geometrie` | TEXT | non | — | TEXT |
| `type_geometrie_postgis` | TEXT | non | — | TEXT |
| `possede_geometrie` | INTEGER | oui | false | INTEGER |
| `origine_mesures` | TEXT | oui | 'Aucune géométrie' | TEXT |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `_rattachement` | INTEGER | non | — | Colonne calculée par la base → _ecriture_legacy.id (NO ACTION) |

### `prestations_categorie`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `ordre` | INTEGER | oui | — | INTEGER |

Unicité supplémentaire sur (`libelle`).

Valeurs distribuées

- `4946680e-3547-5f25-8508-2929a7f7a79e` — Entretien manuel
- `60410105-fbdd-5890-9d20-a331b4e61e88` — Génie écologique
- `ae1b972a-e127-5216-9660-7c66583eb893` — Plantations
- `cf2572fb-9365-5ac5-bdf4-0d66581d9aaa` — Entretien mécanique

### `sites_terrestres`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | Geometry XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `sites_zones`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `site_terrestre_id` | TEXT | oui | — | TEXT → sites_terrestres.id (RESTRICT) |
| `nom` | TEXT | oui | — | TEXT |
| `type_site` | TEXT | non | — | TEXT |
| `surface_ha` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | Geometry XY, EPSG:3950 |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `statuts_prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`code`) et (`libelle`).

Valeurs distribuées

- `421801d8-30be-4a5a-8e18-cb2b9ac0ea37` — Terminé
- `58554fd0-fcc2-45b6-aa19-cc4a897af3fb` — Planifié
- `9ee713ca-13a1-4358-b5d8-fa79627fc256` — En cours
- `fdd48590-aace-4693-946e-80c1f4d8693f` — Annulé

### `techniciens`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `prenom` | TEXT | non | — | TEXT |
| `login` | TEXT | non | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`login`).

### `types_prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `categorie_id` | TEXT | oui | — | TEXT → prestations_categorie.id (RESTRICT) |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`code`).

## Six vues métier

### `prestations_carte`

`id`, `intitule`, `type_prestation_id`, `prestataire_id`, `statut_id`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `photo_1`, `photo_1_commentaire`, `photo_2`, `photo_2_commentaire`, `geom`, `date_modification`, `modifie_par`, `technicien_id`, `position`, `rive`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `site_zone_id`, `nombre_points`, `longueur_m`, `surface_m2`, `surface_ha`, `type_geometrie`, `type_geometrie_postgis`, `possede_geometrie`, `origine_mesures`, `ah_section_id`.

### `prestations_fiches`

`id`, `intitule`, `type_prestation`, `prestataire`, `statut`, `technicien`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `photo_1`, `photo_1_commentaire`, `photo_2`, `photo_2_commentaire`, `type_prestation_id`, `prestataire_id`, `statut_id`, `technicien_id`, `date_modification`, `type_geometrie`, `type_geometrie_postgis`, `possede_geometrie`, `longueur_m`, `surface_m2`, `surface_ha`, `modifie_par`, `position`, `rive`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `site_zone_id`, `nombre_points`, `origine_mesures`, `ah_section_id`.

### `prestations__ah`

`id`, `prestation_id`, `ah_id`.

### `prestations__sites_terrestres`

`id`, `prestation_id`, `site_terrestre_id`.

### `digues_carte`

`id`, `digue_id`, `digue_nom`, `riviere_id`, `riviere_nom`, `rive`, `debut_fraction`, `fin_fraction`, `geom`, `etat_referentiel`.

### `ah_sections_carte`

`id`, `ah_id`, `cours_eau_id`, `debut_fraction`, `fin_fraction`, `geom_reference`, `geom_cours_eau_signature`, `revision_validation`, `valide_par`, `date_validation`, `commentaire`, `modifie_par`, `date_modification`, `geom`, `signature_conforme`, `cours_eau_qualifie`, `etat_reference`.

## Projections QGIS

Les vues `qgis_*` ajoutent un FID entier issu du ROWID de la table source. La table vide `_qgis_types` fournit les types géométriques aux vues par dimension. Les UUID restent les clés métier et les champs des relations.

## Objets techniques et règles installées

| Objet | Nature | Table ou vue |
| --- | --- | --- |
| `idx_ah_ouvrage_ah_id` | index | `ah_ouvrage` |
| `idx_ah_sections_ah_id` | index | `ah_sections` |
| `idx_ah_sections_cours_eau_id` | index | `ah_sections` |
| `idx_ah_stockage_ah_id` | index | `ah_stockage` |
| `idx_digues_reperes_digue_id` | index | `digues_reperes` |
| `idx_digues_reperes_riviere_id` | index | `digues_reperes` |
| `idx_digues_reperes_riviere_rive` | index | `digues_reperes` |
| `idx_prestations_ah_ouvrage_id` | index | `prestations` |
| `idx_prestations_ah_section_id` | index | `prestations` |
| `idx_prestations_ah_stockage_id` | index | `prestations` |
| `idx_prestations_cours_eau_id` | index | `prestations` |
| `idx_prestations_digue_id` | index | `prestations` |
| `idx_prestations_prestataire_id` | index | `prestations` |
| `idx_prestations_site_terrestre_id` | index | `prestations` |
| `idx_prestations_site_zone_id` | index | `prestations` |
| `idx_prestations_statut_id` | index | `prestations` |
| `idx_prestations_technicien_id` | index | `prestations` |
| `idx_prestations_type_prestation_id` | index | `prestations` |
| `idx_sites_zones_site_terrestre_id` | index | `sites_zones` |
| `idx_types_prestations_categorie_id` | index | `types_prestations` |
| `_controle_reperes` | table | `_controle_reperes` |
| `_ecriture_legacy` | table | `_ecriture_legacy` |
| `_qgis_types` | table | `_qgis_types` |
| `attribution_ah` | trigger | `ah` |
| `attribution_ah_ouvrage` | trigger | `ah_ouvrage` |
| `attribution_ah_sections` | trigger | `ah_sections` |
| `attribution_ah_stockage` | trigger | `ah_stockage` |
| `attribution_communes` | trigger | `communes` |
| `attribution_cours_eau` | trigger | `cours_eau` |
| `attribution_digues` | trigger | `digues` |
| `attribution_digues_reperes` | trigger | `digues_reperes` |
| `attribution_prestataires` | trigger | `prestataires` |
| `attribution_prestations` | trigger | `prestations` |
| `attribution_sites_terrestres` | trigger | `sites_terrestres` |
| `attribution_sites_zones` | trigger | `sites_zones` |
| `attribution_statuts_prestations` | trigger | `statuts_prestations` |
| `attribution_techniciens` | trigger | `techniciens` |
| `attribution_types_prestations` | trigger | `types_prestations` |
| `auteur_ah_INSERT` | trigger | `ah` |
| `auteur_ah_UPDATE` | trigger | `ah` |
| `auteur_ah_ouvrage_INSERT` | trigger | `ah_ouvrage` |
| `auteur_ah_ouvrage_UPDATE` | trigger | `ah_ouvrage` |
| `auteur_ah_sections_INSERT` | trigger | `ah_sections` |
| `auteur_ah_sections_UPDATE` | trigger | `ah_sections` |
| `auteur_ah_stockage_INSERT` | trigger | `ah_stockage` |
| `auteur_ah_stockage_UPDATE` | trigger | `ah_stockage` |
| `auteur_communes_INSERT` | trigger | `communes` |
| `auteur_communes_UPDATE` | trigger | `communes` |
| `auteur_cours_eau_INSERT` | trigger | `cours_eau` |
| `auteur_cours_eau_UPDATE` | trigger | `cours_eau` |
| `auteur_digues_INSERT` | trigger | `digues` |
| `auteur_digues_UPDATE` | trigger | `digues` |
| `auteur_digues_reperes_INSERT` | trigger | `digues_reperes` |
| `auteur_digues_reperes_UPDATE` | trigger | `digues_reperes` |
| `auteur_prestataires_INSERT` | trigger | `prestataires` |
| `auteur_prestataires_UPDATE` | trigger | `prestataires` |
| `auteur_prestations_INSERT` | trigger | `prestations` |
| `auteur_prestations_UPDATE` | trigger | `prestations` |
| `auteur_sites_terrestres_INSERT` | trigger | `sites_terrestres` |
| `auteur_sites_terrestres_UPDATE` | trigger | `sites_terrestres` |
| `auteur_sites_zones_INSERT` | trigger | `sites_zones` |
| `auteur_sites_zones_UPDATE` | trigger | `sites_zones` |
| `auteur_statuts_prestations_INSERT` | trigger | `statuts_prestations` |
| `auteur_statuts_prestations_UPDATE` | trigger | `statuts_prestations` |
| `auteur_techniciens_INSERT` | trigger | `techniciens` |
| `auteur_techniciens_UPDATE` | trigger | `techniciens` |
| `auteur_types_prestations_INSERT` | trigger | `types_prestations` |
| `auteur_types_prestations_UPDATE` | trigger | `types_prestations` |
| `compte_repere_DELETE` | trigger | `digues_reperes` |
| `compte_repere_INSERT` | trigger | `digues_reperes` |
| `controle_digue` | trigger | `digues` |
| `controle_reperes_insertion` | trigger | `_controle_reperes` |
| `controle_reperes_modification` | trigger | `_controle_reperes` |
| `controle_reperes_suppression` | trigger | `_controle_reperes` |
| `figer_ah_sections` | trigger | `ah_sections` |
| `figer_digues_reperes` | trigger | `digues_reperes` |
| `garde_ah_DELETE` | trigger | `ah` |
| `garde_ah_INSERT` | trigger | `ah` |
| `garde_ah_UPDATE` | trigger | `ah` |
| `garde_ah_ouvrage_DELETE` | trigger | `ah_ouvrage` |
| `garde_ah_ouvrage_INSERT` | trigger | `ah_ouvrage` |
| `garde_ah_ouvrage_UPDATE` | trigger | `ah_ouvrage` |
| `garde_ah_sections_DELETE` | trigger | `ah_sections` |
| `garde_ah_sections_INSERT` | trigger | `ah_sections` |
| `garde_ah_sections_UPDATE` | trigger | `ah_sections` |
| `garde_ah_stockage_DELETE` | trigger | `ah_stockage` |
| `garde_ah_stockage_INSERT` | trigger | `ah_stockage` |
| `garde_ah_stockage_UPDATE` | trigger | `ah_stockage` |
| `garde_communes_DELETE` | trigger | `communes` |
| `garde_communes_INSERT` | trigger | `communes` |
| `garde_communes_UPDATE` | trigger | `communes` |
| `garde_cours_eau_DELETE` | trigger | `cours_eau` |
| `garde_cours_eau_INSERT` | trigger | `cours_eau` |
| `garde_cours_eau_UPDATE` | trigger | `cours_eau` |
| `garde_digues_DELETE` | trigger | `digues` |
| `garde_digues_INSERT` | trigger | `digues` |
| `garde_digues_UPDATE` | trigger | `digues` |
| `garde_digues_reperes_DELETE` | trigger | `digues_reperes` |
| `garde_digues_reperes_INSERT` | trigger | `digues_reperes` |
| `garde_digues_reperes_UPDATE` | trigger | `digues_reperes` |
| `garde_prestataires_DELETE` | trigger | `prestataires` |
| `garde_prestataires_INSERT` | trigger | `prestataires` |
| `garde_prestataires_UPDATE` | trigger | `prestataires` |
| `garde_prestations_DELETE` | trigger | `prestations` |
| `garde_prestations_INSERT` | trigger | `prestations` |
| `garde_prestations_UPDATE` | trigger | `prestations` |
| `garde_prestations_categorie_DELETE` | trigger | `prestations_categorie` |
| `garde_prestations_categorie_INSERT` | trigger | `prestations_categorie` |
| `garde_prestations_categorie_UPDATE` | trigger | `prestations_categorie` |
| `garde_sites_terrestres_DELETE` | trigger | `sites_terrestres` |
| `garde_sites_terrestres_INSERT` | trigger | `sites_terrestres` |
| `garde_sites_terrestres_UPDATE` | trigger | `sites_terrestres` |
| `garde_sites_zones_DELETE` | trigger | `sites_zones` |
| `garde_sites_zones_INSERT` | trigger | `sites_zones` |
| `garde_sites_zones_UPDATE` | trigger | `sites_zones` |
| `garde_statuts_prestations_DELETE` | trigger | `statuts_prestations` |
| `garde_statuts_prestations_INSERT` | trigger | `statuts_prestations` |
| `garde_statuts_prestations_UPDATE` | trigger | `statuts_prestations` |
| `garde_techniciens_DELETE` | trigger | `techniciens` |
| `garde_techniciens_INSERT` | trigger | `techniciens` |
| `garde_techniciens_UPDATE` | trigger | `techniciens` |
| `garde_types_prestations_DELETE` | trigger | `types_prestations` |
| `garde_types_prestations_INSERT` | trigger | `types_prestations` |
| `garde_types_prestations_UPDATE` | trigger | `types_prestations` |
| `mesures_ah_ouvrage` | trigger | `ah_ouvrage` |
| `mesures_ah_stockage` | trigger | `ah_stockage` |
| `mesures_coherentes` | trigger | `prestations` |
| `mesures_insert` | trigger | `prestations` |
| `mesures_sites_zones` | trigger | `sites_zones` |
| `mesures_update` | trigger | `prestations` |
| `orientation` | trigger | `cours_eau` |
| `premiere_ah_sections` | trigger | `ah_sections` |
| `premiere_digues_reperes` | trigger | `digues_reperes` |
| `revalider_ah_sections` | trigger | `ah_sections` |
| `revalider_digues_reperes` | trigger | `digues_reperes` |
| `section_prestation_insert` | trigger | `prestations` |
| `section_prestation_update` | trigger | `prestations` |
| `_axes` | view | `_axes` |
| `_mesures` | view | `_mesures` |
| `qgis_ah_sections_carte` | view | `qgis_ah_sections_carte` |
| `qgis_digues_carte` | view | `qgis_digues_carte` |
| `qgis_prestations__ah` | view | `qgis_prestations__ah` |
| `qgis_prestations__sites_terrestres` | view | `qgis_prestations__sites_terrestres` |
| `qgis_prestations_carte_lignes` | view | `qgis_prestations_carte_lignes` |
| `qgis_prestations_carte_points` | view | `qgis_prestations_carte_points` |
| `qgis_prestations_carte_polygones` | view | `qgis_prestations_carte_polygones` |
| `qgis_prestations_fiches` | view | `qgis_prestations_fiches` |
| `qgis_sites_zones_lignes` | view | `qgis_sites_zones_lignes` |
| `qgis_sites_zones_points` | view | `qgis_sites_zones_points` |
| `qgis_sites_zones_polygones` | view | `qgis_sites_zones_polygones` |
| `qgis_zones_libelles` | view | `qgis_zones_libelles` |
