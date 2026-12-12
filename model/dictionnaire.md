# Dictionnaire SpatiaLite GEMAPI · modèle 909

Catalogue des 47 tables installées. Identifiant d’application 1195724097. Les identités UUID sont du texte canonique en minuscules. Les référentiels métier à clés textuelles conservent leurs codes.

Les types physiques, valeurs par défaut, clés et domaines ci-dessous sont lus sur l’installation neuve. Les CHECK composés et les expressions générées figurent dans le [DDL](schema.sql). Les règles de capture, d’audit, de version et de recalcul sont dans le [schéma canonique](schema.sql). La quantité des prestations conserve sa précision décimale sous forme de texte. La base calcule les surfaces des stockages et des périmètres dans leur SCR métrique de stockage.

## Tables et champs

### `_ecriture`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `auteur` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `creation_table` | TEXT | non | — | TEXT |
| `creation_id` | TEXT | non | — | TEXT |
| `instant` | TEXT | oui | — | TEXT |
| `fermeture` | INTEGER | non | — | Colonne calculée par la base → _ecriture.id (NO ACTION) |

### `_qgis_types`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |

### `ah`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `cours_eau_id` | TEXT | non | — | TEXT → cours_eau.id (RESTRICT) |
| `designation` | TEXT | oui | — | TEXT |
| `categorie` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_ouvrage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | LINESTRING ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_sections`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `designation` | TEXT | non | — | TEXT |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:2154 |
| `longueur_m` | REAL | non | — | Longueur plane virtuelle en mètres, dérivée de geom_reference dans le SCR métrique de stockage |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `valide_par` | TEXT | oui | — | Auteur fourni par la connexion locale |
| `date_validation` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `commentaire` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_stockage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `designation` | TEXT | oui | — | TEXT |
| `surface_m2` | REAL | non | — | Aire plane virtuelle en m², dans le SCR métrique de stockage |
| `surface_ha` | REAL | non | — | Aire plane virtuelle en ha, dans le SCR métrique de stockage |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | POLYGON ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `bassin_hydrographique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `nom` | TEXT | non | — | TEXT |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |

### `categories_desordre`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `libelle` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefCategorieDesordre:1` — Érosion externe
- `RefCategorieDesordre:2` — Érosion interne
- `RefCategorieDesordre:3` — Désordre affectant la structure
- `RefCategorieDesordre:4` — Brèche
- `RefCategorieDesordre:5` — Conditions d'entretien de la digue, détérioration des équipements, activités illégales, gêne à la gestion
- `RefCategorieDesordre:6` — Autre
- `RefCategorieDesordre:7` — Défaut sur dispositif de protection

### `cheminements`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `type_cheminement_id` | TEXT | oui | — | TEXT → types_cheminement.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |

### `communes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `insee` | TEXT | oui | — | TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`insee`).

### `contour_administratif`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `nom` | TEXT | non | — | TEXT |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |

### `cotes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefCote:1` — Côté eau
- `RefCote:2` — Côté terre
- `RefCote:5` — Les deux côtés
- `RefCote:99` — Indéfini

### `cours_eau`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `type_ecoulement` | TEXT | non | — | TEXT |
| `direction` | INTEGER | non | — | INTEGER |
| `section` | INTEGER | non | — | Colonne calculée par la base |
| `valide` | INTEGER | oui | — | Colonne calculée par la base |
| `source` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiLineString XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `desordres`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_desordre_id` | TEXT | non | — | TEXT → types_desordre.id (RESTRICT) |
| `categorie_desordre_id` | TEXT | non | — | TEXT → categories_desordre.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `lieu_dit` | TEXT | non | — | TEXT |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | non | — | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `structure_id` | TEXT | non | — | TEXT → structures_constitutives.id (RESTRICT) |

### `digues`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `systeme_endiguement_id` | TEXT | oui | — | TEXT → systemes.id (RESTRICT) |
| `cours_eau_id` | TEXT | non | — | TEXT → cours_eau.id (RESTRICT) |
| `designation` | TEXT | oui | — | TEXT |
| `identifiant_externe` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `geom` | BLOB | oui | — | LINESTRING ; valide, non vide, EPSG:2154 XY |
| `source_trace` | TEXT | non | — | TEXT |

### `equipements_mesure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_id` | TEXT | oui | — | TEXT → types_equipement_mesure.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `dimension_horizontale` | REAL | non | — | REAL |
| `dimension_verticale` | REAL | non | — | REAL |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | non | — | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |

### `familles_vegetation`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `ARBRES` — Arbres
- `BUISSONS_ARBUSTES` — Buissons et arbustes
- `HERBACEES` — Herbacées

### `fonctions_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefFonction:1` — Drainage
- `RefFonction:10` — Filtration
- `RefFonction:11` — Accès/gestion
- `RefFonction:2` — Protection
- `RefFonction:3` — Etanchéité
- `RefFonction:4` — Protection contre l'érosion interne
- `RefFonction:5` — Anti-fouisseur
- `RefFonction:6` — Stabilité d'ensemble
- `RefFonction:7` — Dispositif de revanche
- `RefFonction:8` — Fondation
- `RefFonction:9` — Parafouille
- `RefFonction:99` — Indéfini

### `materiaux_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `ROC` — Roche
- `RefMateriau:1` — Terre végétale
- `RefMateriau:10` — Remblai
- `RefMateriau:13` — Roche bétonnée
- `RefMateriau:15` — Tout-venant
- `RefMateriau:16` — Concassé
- `RefMateriau:17` — Déchets de carrière
- `RefMateriau:21` — Pavés
- `RefMateriau:22` — Sable
- `RefMateriau:23` — Limon
- `RefMateriau:26` — Géomembrane
- `RefMateriau:27` — Géotextile
- `RefMateriau:29` — Galets
- `RefMateriau:3` — Pierres maçonnées
- `RefMateriau:31` — Fraisat recyclé
- `RefMateriau:34` — Schiste
- `RefMateriau:35` — Bentonite-ciment
- `RefMateriau:39` — Argile
- `RefMateriau:4` — Pierres sèches
- `RefMateriau:5` — Béton
- `RefMateriau:6` — Bois
- `RefMateriau:7` — Végétalisé
- `RefMateriau:8` — Acier
- `RefMateriau:9` — Enrobé
- `RefMateriau:99` — Indéfini

### `observations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `desordre_id` | TEXT | non | — | TEXT → desordres.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `urgence_id` | TEXT | oui | 'RefUrgence:99' | TEXT → urgences.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `date_observation` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `evolution` | TEXT | non | — | TEXT |
| `suite` | TEXT | non | — | TEXT |
| `suite_apporter_id` | TEXT | non | — | TEXT → suites_apporter.id (RESTRICT) |
| `nombre_desordres` | INTEGER | non | — | INTEGER |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `structure_id` | TEXT | non | — | TEXT → structures_constitutives.id (RESTRICT) |

### `ouvrages_hydrauliques`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_id` | TEXT | non | — | TEXT → types_ouvrage_hydraulique.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `valid` | INTEGER | non | — | INTEGER |
| `longueur` | REAL | non | — | REAL |
| `largeur_max` | REAL | non | — | REAL |
| `hauteur` | REAL | non | — | REAL |
| `annee_construction` | INTEGER | non | — | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |

### `ouvrages_particuliers`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `type_id` | TEXT | non | — | TEXT → types_ouvrage_particulier.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |

### `parties_physiques`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_partie_id` | TEXT | oui | — | TEXT → types_partie_physique.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `commentaire` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |

### `photos`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `observation_id` | TEXT | non | — | TEXT → observations.id (RESTRICT) |
| `prestation_id` | TEXT | non | — | TEXT → prestations.id (RESTRICT) |
| `ordre` | INTEGER | oui | 1 | INTEGER |
| `date_photo` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `storage_key` | TEXT | non | — | Clé ou chemin photographique relatif, texte |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`storage_key`).

### `positions`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefPosition:10` — Franc-bord
- `RefPosition:11` — Berge
- `RefPosition:16` — Risberme
- `RefPosition:17` — Lit
- `RefPosition:6` — Talus
- `RefPosition:7` — Plusieurs parties
- `RefPosition:8` — Crête
- `RefPosition:99` — Indéfini

### `prestataires`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `rive_id` | TEXT | oui | 'RefRive:99' | TEXT → rives.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `cours_eau_id` | TEXT | non | — | TEXT → cours_eau.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `type_prestation_id` | TEXT | oui | — | TEXT → types_prestations.id (RESTRICT) |
| `prestataire_id` | TEXT | oui | — | TEXT → prestataires.id (RESTRICT) |
| `statut_id` | TEXT | oui | — | TEXT → statuts_prestations.id (RESTRICT) |
| `date_debut` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `quantite` | TEXT | non | — | TEXT |
| `unite` | TEXT | non | — | TEXT |
| `description` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | POINT, MULTIPOINT, LINESTRING, MULTILINESTRING, POLYGON, MULTIPOLYGON ; valide, non vide, EPSG:2154 XY |
| `technicien_id` | TEXT | oui | — | TEXT → techniciens.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `controle_rattachement` | TEXT | non | — | Colonne calculée par la base → prestations.id (NO ACTION) |
| `nombre_points` | INTEGER | non | — | INTEGER |
| `longueur_m` | REAL | non | — | REAL |
| `surface_m2` | REAL | non | — | REAL |
| `surface_ha` | REAL | non | — | Colonne calculée par la base |
| `type_geometrie` | TEXT | non | — | TEXT |
| `type_geometrie_postgis` | TEXT | non | — | TEXT |
| `origine_mesures` | TEXT | oui | — | TEXT |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `structure_id` | TEXT | non | — | TEXT → structures_constitutives.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `capture_le` | TEXT | oui | — | TEXT |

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

### `rives`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefRive:1` — Gauche
- `RefRive:2` — Droite
- `RefRive:3` — Les deux
- `RefRive:99` — Indéfini

### `sites_terrestres`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MULTIPOLYGON ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `sources_information`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefSource:0` — Non observable
- `RefSource:1` — Déduction de l'observateur sur le terrain
- `RefSource:2` — Document externe - archives
- `RefSource:3` — Témoignage externe
- `RefSource:4` — Vu sur le terrain par l'observateur
- `RefSource:99` — Indéfini

### `statuts_prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `cree_le` | TEXT | non | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`code`) et (`libelle`).

Valeurs distribuées

- `421801d8-30be-4a5a-8e18-cb2b9ac0ea37` — Terminé
- `58554fd0-fcc2-45b6-aa19-cc4a897af3fb` — Planifié
- `9ee713ca-13a1-4358-b5d8-fa79627fc256` — En cours
- `fdd48590-aace-4693-946e-80c1f4d8693f` — Annulé

### `structures_constitutives`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `fonction_id` | TEXT | non | — | TEXT → fonctions_structure.id (RESTRICT) |
| `materiau_id` | TEXT | non | — | TEXT → materiaux_structure.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `type_structure_id` | TEXT | oui | — | TEXT → types_structure.id (RESTRICT) |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |

### `suites_apporter`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefSuiteApporter:1` — Aucune
- `RefSuiteApporter:2` — Surveillance
- `RefSuiteApporter:3` — Entretien
- `RefSuiteApporter:4` — Etudes
- `RefSuiteApporter:5` — Travaux
- `RefSuiteApporter:6` — Archivé
- `RefSuiteApporter:7` — Prioritaire
- `RefSuiteApporter:8` — Constat

### `systemes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `population_protegee` | INTEGER | non | — | INTEGER |
| `classement` | TEXT | non | — | TEXT |
| `niveau_protection` | TEXT | non | — | TEXT |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `techniciens`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `prenom` | TEXT | non | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `troncons_virtuels`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `designation` | TEXT | non | — | TEXT |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `digue_id` | TEXT | oui | — | TEXT → digues.id (RESTRICT) |
| `debut_m` | REAL | oui | — | REAL |
| `fin_m` | REAL | oui | — | REAL |

Unicité supplémentaire sur (`digue_id, debut_m`).

### `types_cheminement`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `CAC` — Chemin d'accès technique
- `CHE` — Voie sur digue
- `ESC` — Escaliers
- `IND` — Indéfini
- `PAS` — Passage à gué
- `PNT` — Pont / passerelle
- `RAM` — Rampe
- `TUN` — Tunnel
- `VAC` — Voie d'accès

### `types_desordre`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `categorie_id` | TEXT | non | — | TEXT → categories_desordre.id (RESTRICT) |
| `libelle` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefTypeDesordre:1` — Erosion longitudinale diverse, autre que celle due au cours d'eau
- `RefTypeDesordre:10` — Indice de fuite (ex: zone humide, laisse de fuite)
- `RefTypeDesordre:11` — Erosion (longitudinale) due au fleuve
- `RefTypeDesordre:12` — Rupture de réseaux
- `RefTypeDesordre:13` — Crête bombée (redant)
- `RefTypeDesordre:14` — Point bas
- `RefTypeDesordre:15` — Altération des pierres ou du béton d'un ouvrage de maçonnerie, corrosion d'un ouvrage métallique
- `RefTypeDesordre:16` — Décollement, dissociation, mauvais contact entre deux éléments d'ouvrage de nature différente
- `RefTypeDesordre:17` — Déjointement, pierres enlevées sur maçonnerie
- `RefTypeDesordre:18` — Déstructuration d'un ouvrage (effondrement, démantèlement...)
- `RefTypeDesordre:19` — Prélèvement de matériau de la digue
- `RefTypeDesordre:2` — Fissure dans le terrain ou sur une structure rigide
- `RefTypeDesordre:20` — Tête de piézomètre découverte ou observée lors de la visite
- `RefTypeDesordre:21` — Sondage (en principe à la tarière manuelle) effectué dans la digue au cours de la visite
- `RefTypeDesordre:22` — Surverse directe
- `RefTypeDesordre:23` — Surverse par retour
- `RefTypeDesordre:24` — Brèche par renard direct
- `RefTypeDesordre:25` — Brèche par renard en retour
- `RefTypeDesordre:26` — Brèche par surverse directe
- `RefTypeDesordre:27` — Brèche par surverse en retour
- `RefTypeDesordre:28` — Dépôt sauvage
- `RefTypeDesordre:29` — Renard Hydraulique
- `RefTypeDesordre:3` — Fontis, indice d'activité karstique (infiltration)
- `RefTypeDesordre:30` — Canalisation hors service
- `RefTypeDesordre:31` — Brèche par cause indéterminée
- `RefTypeDesordre:32` — Corps étranger affectant l'intégrité de la structure
- `RefTypeDesordre:33` — Brèche provoquée
- `RefTypeDesordre:34` — Brèche par affouillement
- `RefTypeDesordre:35` — Arrachement d'une partie de la digue lié à une chute d'arbre
- `RefTypeDesordre:36` — Passage sauvage d'engins motorisés
- `RefTypeDesordre:37` — Fossé en pied de digue
- `RefTypeDesordre:38` — Vandalisme sur ouvrage de voirie
- `RefTypeDesordre:39` — Borne manquante
- `RefTypeDesordre:4` — Affaissement, glissement, tassement, tout indice de mouvement du terrain ou d'une structure rigide
- `RefTypeDesordre:40` — Borne détériorée
- `RefTypeDesordre:41` — Inondation par refoulement
- `RefTypeDesordre:42` — Clôture "sauvage"sur la digue
- `RefTypeDesordre:43` — Bâtiment encastré dans la digue
- `RefTypeDesordre:44` — Vide important entre blocs d'enrochement
- `RefTypeDesordre:45` — Nid de poule
- `RefTypeDesordre:46` — Canalisation traversante
- `RefTypeDesordre:47` — Canalisation longitudinale
- `RefTypeDesordre:48` — Labour
- `RefTypeDesordre:49` — Remblais non autorisé contre la digue
- `RefTypeDesordre:5` — Piétinements d'animaux sur la digue
- `RefTypeDesordre:50` — Présence de végétation gênante
- `RefTypeDesordre:51` — Piétinements anthropiques
- `RefTypeDesordre:52` — Escalier sauvage
- `RefTypeDesordre:53` — Souches
- `RefTypeDesordre:54` — Escalier maçonné dans la digue
- `RefTypeDesordre:55` — Mur de soutènement
- `RefTypeDesordre:56` — En limite de surverse
- `RefTypeDesordre:57` — Affouillement
- `RefTypeDesordre:58` — Anomalie sur matelas de gabions
- `RefTypeDesordre:59` — Enrochement gélif
- `RefTypeDesordre:6` — Indice de ravinement sur talus ou plateforme (a priori dans le sens transversal)
- `RefTypeDesordre:60` — Anomalie sur géo-grille
- `RefTypeDesordre:61` — Anomalie sur matériaux drainant
- `RefTypeDesordre:62` — Anomalie sur couvert végétal
- `RefTypeDesordre:63` — Défaut de bouclage de la digue (lien avec structure adjacente inexistant...)
- `RefTypeDesordre:64` — Défaut d'entretien de la végétation
- `RefTypeDesordre:65` — Ouvrage hydraulique privé (morceaux de digues, merlon...)
- `RefTypeDesordre:66` — Absence/désorganisation sucres bétons
- `RefTypeDesordre:67` — Dysfonctionnement d’ouvrage hydraulique
- `RefTypeDesordre:68` — Géométrie de la digue non adaptée
- `RefTypeDesordre:69` — Occupation sauvage de l’ouvrage
- `RefTypeDesordre:7` — Débouché de TERrier ou galerie d'animaux fouisseurs
- `RefTypeDesordre:70` — Végétation invasive
- `RefTypeDesordre:71` — Détérioration/dégradation de surface (trous, bauges etc.)
- `RefTypeDesordre:72` — Anomalie sur Grillage Anti-fouisseur
- `RefTypeDesordre:73` — Défaut sur batardeau et/ou glissière (manquant, dégradé, cassé etc.)
- `RefTypeDesordre:8` — Présence de Végétation dangereuse (arbustive et/ou arborescente, ou de souches)
- `RefTypeDesordre:9` — Dépression, étang, zone d'emprunt (au delà du pied de digue)
- `RefTypeDesordre:99` — Indéfini

### `types_equipement_mesure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `AUT` — Autre équipement de mesure
- `ECH` — Échelle limnimétrique
- `IND` — Équipement de mesure indéfini
- `PIE` — Piézomètre
- `RDN` — Repère de nivellement
- `STA` — Station de mesure

### `types_ouvrage_hydraulique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `BBN` — Barbacane
- `CLA` — Clapet
- `DEV` — Déversoir
- `DIF` — Dispositif fusible
- `EXR` — Exutoire
- `FOD` — Fosse de décantation
- `FOS` — Fossé ou contre-fossé
- `IND` — Indéfini
- `PAF` — Porte à flot
- `PAS` — Passe à poissons
- `PDL` — Plage de dépôt
- `POS` — Poste de refoulement
- `PRISE_D_EAU` — Prise d'eau
- `RVH` — Ouvrage de revanche
- `SEU` — Seuil de déversoir
- `SIH` — Siphon
- `SLT` — Seuil de lit
- `STP` — Station de pompage
- `TTB` — Tête de buse
- `TVI` — Tour de vidange
- `VAN` — Vanne
- `VBT` — Ouverture batardable
- `ZDP` — Zone de dissipation

### `types_ouvrage_particulier`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `BAR` — Barrière / chaîne
- `BOR` — Borne de voirie
- `CAL` — Cale
- `OBS` — Ouvrage d'obstruction du passage
- `POR` — Portail
- `RefOuvrageParticulier:12` — Borne PK
- `RefOuvrageParticulier:14` — Socle en béton
- `RefOuvrageParticulier:15` — Borne réseau d'eau
- `RefOuvrageParticulier:2` — Bâtiment ou construction
- `RefOuvrageParticulier:20` — Mobilier récréatif
- `RefOuvrageParticulier:6` — Clôture
- `RefOuvrageParticulier:7` — Ponton
- `RefOuvrageParticulier:8` — Panneau
- `RefOuvrageParticulier:99` — Indéfini

### `types_partie_physique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `BERGE` — Berge
- `CRETE` — Crête
- `FRANC_BORD` — Franc-bord
- `INDETERMINE` — Indéterminé
- `LIT` — Lit
- `RISBERME` — Risberme
- `TALUS` — Talus

### `types_prestations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `categorie_id` | TEXT | oui | — | TEXT → prestations_categorie.id (RESTRICT) |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `cree_le` | TEXT | non | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `272003ca-7006-5f4b-b5ac-f6d84281a3e2` — Curage
- `6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d` — Élagage
- `aae7d72e-377e-5cd8-a0fb-326d7bd03c5a` — Suivi de milieu
- `b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e` — Fauche
- `cf98e704-4949-54b9-aa02-b65b55e8b83d` — Retrait d’embâcles
- `d2fa2842-9125-5f4a-ad3f-0adffead207c` — Étude
- `d8737de6-7a5e-5892-afc4-b51f5e882e26` — Débroussaillage
- `da65d85b-ecf1-5481-bd2a-a47cf9b14544` — Restauration écologique
- `e2659d31-52c3-5f87-884e-56eedd7e1ee9` — Plantation

### `types_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefNature:10` — Ouvrage parafouille
- `RefNature:12` — Fondation meuble
- `RefNature:13` — Fondation rocheuse
- `RefNature:16` — Perré
- `RefNature:18` — Paroi étanche
- `RefNature:2` — Revêtement
- `RefNature:3` — Palplanches
- `RefNature:4` — Pieux
- `RefNature:6` — Mur de soutènement
- `RefNature:8` — Gabions
- `RefNature:9` — Enrochement
- `RefNature:99` — Indéfini

### `urgences`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `libelle` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefUrgence:1` — Faible
- `RefUrgence:3` — Intermédiaire
- `RefUrgence:4` — Élevée
- `RefUrgence:99` — Indéfini

### `vegetation`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `famille_vegetation` | TEXT | oui | — | TEXT → familles_vegetation.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |

## Vues métier

### `prestations_carte`

`rive_id`, `position_id`, `cote_id`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `partie_physique_id`, `cheminement_id`, `vegetation_id`, `id`, `designation`, `type_prestation_id`, `prestataire_id`, `statut_id`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `geom`, `technicien_id`, `cree_le`, `cree_par`, `modifie_par`, `date_modification`, `controle_rattachement`, `nombre_points`, `longueur_m`, `surface_m2`, `surface_ha`, `type_geometrie`, `type_geometrie_postgis`, `origine_mesures`, `ah_section_id`, `structure_id`, `ouvrage_particulier_id`, `ouvrage_hydraulique_id`, `equipement_mesure_id`, `capture_le`.

### `prestations_fiches`

`id`, `designation`, `type_prestation`, `prestataire`, `statut`, `technicien`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `type_prestation_id`, `prestataire_id`, `statut_id`, `technicien_id`, `date_modification`, `cree_le`, `cree_par`, `type_geometrie`, `type_geometrie_postgis`, `longueur_m`, `surface_m2`, `surface_ha`, `modifie_par`, `cote_id`, `position_id`, `rive_id`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `partie_physique_id`, `structure_id`, `ouvrage_particulier_id`, `ouvrage_hydraulique_id`, `equipement_mesure_id`, `capture_le`, `cheminement_id`, `vegetation_id`, `nombre_points`, `origine_mesures`, `ah_section_id`.

### `v_ah_surfaces`

`ah_id`, `surface_m2`, `surface_ha`, `surface_km2`.

### `v_liens_patrimoine`

`parent_famille`, `parent_id`, `famille`, `objet_id`.

### `v_patrimoine_administratif`

`unite`, `unite_id`, `composante`, `composante_id`, `famille`, `objet_id`.

### `v_objets_patrimoine`

`famille`, `objet_id`, `designation`.

### `v_references_photographiques`

`famille`, `objet_id`, `emplacement`, `chemin`, `commentaire`.

### `prestations__ah`

`id`, `prestation_id`, `ah_id`.

### `prestations__sites_terrestres`

`id`, `prestation_id`, `site_terrestre_id`.

## Projections QGIS

Les vues `qgis_*` ajoutent un FID entier issu du ROWID de la table source. La table vide `_qgis_types` fournit les types géométriques aux vues par dimension. Les UUID restent les clés métier et les champs des relations.

## Objets techniques et règles installées

| Objet | Nature | Table ou vue |
| --- | --- | --- |
| `ah_cours_eau_idx` | index | `ah` |
| `ah_ouvrage_ah_idx` | index | `ah_ouvrage` |
| `ah_sections_ah_idx` | index | `ah_sections` |
| `ah_stockage_ah_id_idx` | index | `ah_stockage` |
| `cheminements_ah_ouvrage_id_idx` | index | `cheminements` |
| `cheminements_ah_section_id_idx` | index | `cheminements` |
| `cheminements_ah_stockage_id_idx` | index | `cheminements` |
| `cheminements_digue_id_idx` | index | `cheminements` |
| `cheminements_site_terrestre_id_idx` | index | `cheminements` |
| `cheminements_type_cheminement_id_idx` | index | `cheminements` |
| `desordres_ah_ouvrage_id_idx` | index | `desordres` |
| `desordres_ah_section_id_idx` | index | `desordres` |
| `desordres_ah_stockage_id_idx` | index | `desordres` |
| `desordres_categorie_desordre_id_idx` | index | `desordres` |
| `desordres_cheminement_id_idx` | index | `desordres` |
| `desordres_cote_id_idx` | index | `desordres` |
| `desordres_digue_id_idx` | index | `desordres` |
| `desordres_equipement_mesure_id_idx` | index | `desordres` |
| `desordres_ouvrage_hydraulique_id_idx` | index | `desordres` |
| `desordres_ouvrage_particulier_id_idx` | index | `desordres` |
| `desordres_partie_physique_id_idx` | index | `desordres` |
| `desordres_position_id_idx` | index | `desordres` |
| `desordres_site_terrestre_id_idx` | index | `desordres` |
| `desordres_source_id_idx` | index | `desordres` |
| `desordres_structure_id_idx` | index | `desordres` |
| `desordres_type_desordre_id_idx` | index | `desordres` |
| `desordres_vegetation_id_idx` | index | `desordres` |
| `digues_cours_eau_idx` | index | `digues` |
| `digues_systeme_endiguement_idx` | index | `digues` |
| `equipements_mesure_ah_ouvrage_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_ah_section_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_ah_stockage_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_cote_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_digue_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_position_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_source_id_idx` | index | `equipements_mesure` |
| `equipements_mesure_type_id_idx` | index | `equipements_mesure` |
| `observations_ah_ouvrage_id_idx` | index | `observations` |
| `observations_ah_section_id_idx` | index | `observations` |
| `observations_ah_stockage_id_idx` | index | `observations` |
| `observations_cheminement_id_idx` | index | `observations` |
| `observations_desordre_id_idx` | index | `observations` |
| `observations_digue_id_idx` | index | `observations` |
| `observations_equipement_mesure_id_idx` | index | `observations` |
| `observations_ouvrage_hydraulique_id_idx` | index | `observations` |
| `observations_ouvrage_particulier_id_idx` | index | `observations` |
| `observations_partie_physique_id_idx` | index | `observations` |
| `observations_site_terrestre_id_idx` | index | `observations` |
| `observations_structure_id_idx` | index | `observations` |
| `observations_suite_apporter_id_idx` | index | `observations` |
| `observations_urgence_id_idx` | index | `observations` |
| `observations_vegetation_id_idx` | index | `observations` |
| `ouvrages_hydrauliques_ah_ouvrage_id_idx` | index | `ouvrages_hydrauliques` |
| `ouvrages_hydrauliques_ah_section_id_idx` | index | `ouvrages_hydrauliques` |
| `ouvrages_hydrauliques_ah_stockage_id_idx` | index | `ouvrages_hydrauliques` |
| `ouvrages_hydrauliques_digue_id_idx` | index | `ouvrages_hydrauliques` |
| `ouvrages_hydrauliques_type_id_idx` | index | `ouvrages_hydrauliques` |
| `ouvrages_particuliers_ah_ouvrage_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_ah_section_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_ah_stockage_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_digue_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_site_terrestre_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_type_id_idx` | index | `ouvrages_particuliers` |
| `parties_physiques_ah_ouvrage_id_idx` | index | `parties_physiques` |
| `parties_physiques_ah_section_id_idx` | index | `parties_physiques` |
| `parties_physiques_cote_id_idx` | index | `parties_physiques` |
| `parties_physiques_digue_id_idx` | index | `parties_physiques` |
| `parties_physiques_source_id_idx` | index | `parties_physiques` |
| `parties_physiques_type_partie_id_idx` | index | `parties_physiques` |
| `photos_observation_id_idx` | index | `photos` |
| `photos_prestation_id_idx` | index | `photos` |
| `prestations_ah_ouvrage_id_idx` | index | `prestations` |
| `prestations_ah_section_id_idx` | index | `prestations` |
| `prestations_ah_stockage_id_idx` | index | `prestations` |
| `prestations_cheminement_id_idx` | index | `prestations` |
| `prestations_cours_eau_id_idx` | index | `prestations` |
| `prestations_digue_id_idx` | index | `prestations` |
| `prestations_equipement_mesure_id_idx` | index | `prestations` |
| `prestations_ouvrage_hydraulique_id_idx` | index | `prestations` |
| `prestations_ouvrage_particulier_id_idx` | index | `prestations` |
| `prestations_partie_physique_id_idx` | index | `prestations` |
| `prestations_prestataire_idx` | index | `prestations` |
| `prestations_site_terrestre_id_idx` | index | `prestations` |
| `prestations_statut_idx` | index | `prestations` |
| `prestations_structure_id_idx` | index | `prestations` |
| `prestations_technicien_idx` | index | `prestations` |
| `prestations_type_idx` | index | `prestations` |
| `prestations_vegetation_id_idx` | index | `prestations` |
| `structures_constitutives_ah_ouvrage_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_ah_section_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_ah_stockage_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_cote_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_digue_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_fonction_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_materiau_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_position_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_source_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_type_structure_id_idx` | index | `structures_constitutives` |
| `vegetation_ah_ouvrage_id_idx` | index | `vegetation` |
| `vegetation_ah_section_id_idx` | index | `vegetation` |
| `vegetation_ah_stockage_id_idx` | index | `vegetation` |
| `vegetation_digue_id_idx` | index | `vegetation` |
| `vegetation_famille_vegetation_idx` | index | `vegetation` |
| `vegetation_site_terrestre_id_idx` | index | `vegetation` |
| `_ecriture` | table | `_ecriture` |
| `_qgis_types` | table | `_qgis_types` |
| `attribution_ah` | trigger | `ah` |
| `attribution_ah_ouvrage` | trigger | `ah_ouvrage` |
| `attribution_ah_sections` | trigger | `ah_sections` |
| `attribution_ah_stockage` | trigger | `ah_stockage` |
| `attribution_cheminements` | trigger | `cheminements` |
| `attribution_communes` | trigger | `communes` |
| `attribution_cours_eau` | trigger | `cours_eau` |
| `attribution_desordres` | trigger | `desordres` |
| `attribution_digues` | trigger | `digues` |
| `attribution_equipements_mesure` | trigger | `equipements_mesure` |
| `attribution_observations` | trigger | `observations` |
| `attribution_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `attribution_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `attribution_parties_physiques` | trigger | `parties_physiques` |
| `attribution_photos` | trigger | `photos` |
| `attribution_prestataires` | trigger | `prestataires` |
| `attribution_prestations` | trigger | `prestations` |
| `attribution_sites_terrestres` | trigger | `sites_terrestres` |
| `attribution_statuts_prestations` | trigger | `statuts_prestations` |
| `attribution_structures_constitutives` | trigger | `structures_constitutives` |
| `attribution_systemes` | trigger | `systemes` |
| `attribution_techniciens` | trigger | `techniciens` |
| `attribution_types_prestations` | trigger | `types_prestations` |
| `attribution_vegetation` | trigger | `vegetation` |
| `auteur_ah_INSERT` | trigger | `ah` |
| `auteur_ah_UPDATE` | trigger | `ah` |
| `auteur_ah_ouvrage_INSERT` | trigger | `ah_ouvrage` |
| `auteur_ah_ouvrage_UPDATE` | trigger | `ah_ouvrage` |
| `auteur_ah_sections_INSERT` | trigger | `ah_sections` |
| `auteur_ah_sections_UPDATE` | trigger | `ah_sections` |
| `auteur_ah_stockage_INSERT` | trigger | `ah_stockage` |
| `auteur_ah_stockage_UPDATE` | trigger | `ah_stockage` |
| `auteur_cheminements_INSERT` | trigger | `cheminements` |
| `auteur_cheminements_UPDATE` | trigger | `cheminements` |
| `auteur_communes_INSERT` | trigger | `communes` |
| `auteur_communes_UPDATE` | trigger | `communes` |
| `auteur_cours_eau_INSERT` | trigger | `cours_eau` |
| `auteur_cours_eau_UPDATE` | trigger | `cours_eau` |
| `auteur_creation_immuable_ah` | trigger | `ah` |
| `auteur_creation_immuable_ah_ouvrage` | trigger | `ah_ouvrage` |
| `auteur_creation_immuable_ah_sections` | trigger | `ah_sections` |
| `auteur_creation_immuable_ah_stockage` | trigger | `ah_stockage` |
| `auteur_creation_immuable_cheminements` | trigger | `cheminements` |
| `auteur_creation_immuable_communes` | trigger | `communes` |
| `auteur_creation_immuable_cours_eau` | trigger | `cours_eau` |
| `auteur_creation_immuable_desordres` | trigger | `desordres` |
| `auteur_creation_immuable_digues` | trigger | `digues` |
| `auteur_creation_immuable_equipements_mesure` | trigger | `equipements_mesure` |
| `auteur_creation_immuable_observations` | trigger | `observations` |
| `auteur_creation_immuable_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `auteur_creation_immuable_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `auteur_creation_immuable_parties_physiques` | trigger | `parties_physiques` |
| `auteur_creation_immuable_photos` | trigger | `photos` |
| `auteur_creation_immuable_prestataires` | trigger | `prestataires` |
| `auteur_creation_immuable_prestations` | trigger | `prestations` |
| `auteur_creation_immuable_sites_terrestres` | trigger | `sites_terrestres` |
| `auteur_creation_immuable_statuts_prestations` | trigger | `statuts_prestations` |
| `auteur_creation_immuable_structures_constitutives` | trigger | `structures_constitutives` |
| `auteur_creation_immuable_systemes` | trigger | `systemes` |
| `auteur_creation_immuable_techniciens` | trigger | `techniciens` |
| `auteur_creation_immuable_types_prestations` | trigger | `types_prestations` |
| `auteur_creation_immuable_vegetation` | trigger | `vegetation` |
| `auteur_desordres_INSERT` | trigger | `desordres` |
| `auteur_desordres_UPDATE` | trigger | `desordres` |
| `auteur_digues_INSERT` | trigger | `digues` |
| `auteur_digues_UPDATE` | trigger | `digues` |
| `auteur_equipements_mesure_INSERT` | trigger | `equipements_mesure` |
| `auteur_equipements_mesure_UPDATE` | trigger | `equipements_mesure` |
| `auteur_observations_INSERT` | trigger | `observations` |
| `auteur_observations_UPDATE` | trigger | `observations` |
| `auteur_ouvrages_hydrauliques_INSERT` | trigger | `ouvrages_hydrauliques` |
| `auteur_ouvrages_hydrauliques_UPDATE` | trigger | `ouvrages_hydrauliques` |
| `auteur_ouvrages_particuliers_INSERT` | trigger | `ouvrages_particuliers` |
| `auteur_ouvrages_particuliers_UPDATE` | trigger | `ouvrages_particuliers` |
| `auteur_parties_physiques_INSERT` | trigger | `parties_physiques` |
| `auteur_parties_physiques_UPDATE` | trigger | `parties_physiques` |
| `auteur_photos_INSERT` | trigger | `photos` |
| `auteur_photos_UPDATE` | trigger | `photos` |
| `auteur_prestataires_INSERT` | trigger | `prestataires` |
| `auteur_prestataires_UPDATE` | trigger | `prestataires` |
| `auteur_prestations_INSERT` | trigger | `prestations` |
| `auteur_prestations_UPDATE` | trigger | `prestations` |
| `auteur_sites_terrestres_INSERT` | trigger | `sites_terrestres` |
| `auteur_sites_terrestres_UPDATE` | trigger | `sites_terrestres` |
| `auteur_statuts_prestations_INSERT` | trigger | `statuts_prestations` |
| `auteur_statuts_prestations_UPDATE` | trigger | `statuts_prestations` |
| `auteur_structures_constitutives_INSERT` | trigger | `structures_constitutives` |
| `auteur_structures_constitutives_UPDATE` | trigger | `structures_constitutives` |
| `auteur_systemes_INSERT` | trigger | `systemes` |
| `auteur_systemes_UPDATE` | trigger | `systemes` |
| `auteur_techniciens_INSERT` | trigger | `techniciens` |
| `auteur_techniciens_UPDATE` | trigger | `techniciens` |
| `auteur_types_prestations_INSERT` | trigger | `types_prestations` |
| `auteur_types_prestations_UPDATE` | trigger | `types_prestations` |
| `auteur_vegetation_INSERT` | trigger | `vegetation` |
| `auteur_vegetation_UPDATE` | trigger | `vegetation` |
| `creation_ah` | trigger | `ah` |
| `creation_ah_ouvrage` | trigger | `ah_ouvrage` |
| `creation_ah_sections` | trigger | `ah_sections` |
| `creation_ah_stockage` | trigger | `ah_stockage` |
| `creation_cheminements` | trigger | `cheminements` |
| `creation_communes` | trigger | `communes` |
| `creation_cours_eau` | trigger | `cours_eau` |
| `creation_desordres` | trigger | `desordres` |
| `creation_digues` | trigger | `digues` |
| `creation_equipements_mesure` | trigger | `equipements_mesure` |
| `creation_observations` | trigger | `observations` |
| `creation_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `creation_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `creation_parties_physiques` | trigger | `parties_physiques` |
| `creation_photos` | trigger | `photos` |
| `creation_prestataires` | trigger | `prestataires` |
| `creation_prestations` | trigger | `prestations` |
| `creation_sites_terrestres` | trigger | `sites_terrestres` |
| `creation_statuts_prestations` | trigger | `statuts_prestations` |
| `creation_structures_constitutives` | trigger | `structures_constitutives` |
| `creation_systemes` | trigger | `systemes` |
| `creation_techniciens` | trigger | `techniciens` |
| `creation_types_prestations` | trigger | `types_prestations` |
| `creation_vegetation` | trigger | `vegetation` |
| `dernier_technicien_actif` | trigger | `techniciens` |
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
| `garde_bassin_hydrographique_DELETE` | trigger | `bassin_hydrographique` |
| `garde_bassin_hydrographique_INSERT` | trigger | `bassin_hydrographique` |
| `garde_bassin_hydrographique_UPDATE` | trigger | `bassin_hydrographique` |
| `garde_categories_desordre_DELETE` | trigger | `categories_desordre` |
| `garde_categories_desordre_INSERT` | trigger | `categories_desordre` |
| `garde_categories_desordre_UPDATE` | trigger | `categories_desordre` |
| `garde_cheminements_DELETE` | trigger | `cheminements` |
| `garde_cheminements_INSERT` | trigger | `cheminements` |
| `garde_cheminements_UPDATE` | trigger | `cheminements` |
| `garde_communes_DELETE` | trigger | `communes` |
| `garde_communes_INSERT` | trigger | `communes` |
| `garde_communes_UPDATE` | trigger | `communes` |
| `garde_contour_administratif_DELETE` | trigger | `contour_administratif` |
| `garde_contour_administratif_INSERT` | trigger | `contour_administratif` |
| `garde_contour_administratif_UPDATE` | trigger | `contour_administratif` |
| `garde_cotes_DELETE` | trigger | `cotes` |
| `garde_cotes_INSERT` | trigger | `cotes` |
| `garde_cotes_UPDATE` | trigger | `cotes` |
| `garde_cours_eau_DELETE` | trigger | `cours_eau` |
| `garde_cours_eau_INSERT` | trigger | `cours_eau` |
| `garde_cours_eau_UPDATE` | trigger | `cours_eau` |
| `garde_desordres_DELETE` | trigger | `desordres` |
| `garde_desordres_INSERT` | trigger | `desordres` |
| `garde_desordres_UPDATE` | trigger | `desordres` |
| `garde_digues_DELETE` | trigger | `digues` |
| `garde_digues_INSERT` | trigger | `digues` |
| `garde_digues_UPDATE` | trigger | `digues` |
| `garde_equipements_mesure_DELETE` | trigger | `equipements_mesure` |
| `garde_equipements_mesure_INSERT` | trigger | `equipements_mesure` |
| `garde_equipements_mesure_UPDATE` | trigger | `equipements_mesure` |
| `garde_familles_vegetation_DELETE` | trigger | `familles_vegetation` |
| `garde_familles_vegetation_INSERT` | trigger | `familles_vegetation` |
| `garde_familles_vegetation_UPDATE` | trigger | `familles_vegetation` |
| `garde_fonctions_structure_DELETE` | trigger | `fonctions_structure` |
| `garde_fonctions_structure_INSERT` | trigger | `fonctions_structure` |
| `garde_fonctions_structure_UPDATE` | trigger | `fonctions_structure` |
| `garde_materiaux_structure_DELETE` | trigger | `materiaux_structure` |
| `garde_materiaux_structure_INSERT` | trigger | `materiaux_structure` |
| `garde_materiaux_structure_UPDATE` | trigger | `materiaux_structure` |
| `garde_observations_DELETE` | trigger | `observations` |
| `garde_observations_INSERT` | trigger | `observations` |
| `garde_observations_UPDATE` | trigger | `observations` |
| `garde_ouvrages_hydrauliques_DELETE` | trigger | `ouvrages_hydrauliques` |
| `garde_ouvrages_hydrauliques_INSERT` | trigger | `ouvrages_hydrauliques` |
| `garde_ouvrages_hydrauliques_UPDATE` | trigger | `ouvrages_hydrauliques` |
| `garde_ouvrages_particuliers_DELETE` | trigger | `ouvrages_particuliers` |
| `garde_ouvrages_particuliers_INSERT` | trigger | `ouvrages_particuliers` |
| `garde_ouvrages_particuliers_UPDATE` | trigger | `ouvrages_particuliers` |
| `garde_parties_physiques_DELETE` | trigger | `parties_physiques` |
| `garde_parties_physiques_INSERT` | trigger | `parties_physiques` |
| `garde_parties_physiques_UPDATE` | trigger | `parties_physiques` |
| `garde_photos_DELETE` | trigger | `photos` |
| `garde_photos_INSERT` | trigger | `photos` |
| `garde_photos_UPDATE` | trigger | `photos` |
| `garde_positions_DELETE` | trigger | `positions` |
| `garde_positions_INSERT` | trigger | `positions` |
| `garde_positions_UPDATE` | trigger | `positions` |
| `garde_prestataires_DELETE` | trigger | `prestataires` |
| `garde_prestataires_INSERT` | trigger | `prestataires` |
| `garde_prestataires_UPDATE` | trigger | `prestataires` |
| `garde_prestations_DELETE` | trigger | `prestations` |
| `garde_prestations_INSERT` | trigger | `prestations` |
| `garde_prestations_UPDATE` | trigger | `prestations` |
| `garde_prestations_categorie_DELETE` | trigger | `prestations_categorie` |
| `garde_prestations_categorie_INSERT` | trigger | `prestations_categorie` |
| `garde_prestations_categorie_UPDATE` | trigger | `prestations_categorie` |
| `garde_rives_DELETE` | trigger | `rives` |
| `garde_rives_INSERT` | trigger | `rives` |
| `garde_rives_UPDATE` | trigger | `rives` |
| `garde_sites_terrestres_DELETE` | trigger | `sites_terrestres` |
| `garde_sites_terrestres_INSERT` | trigger | `sites_terrestres` |
| `garde_sites_terrestres_UPDATE` | trigger | `sites_terrestres` |
| `garde_sources_information_DELETE` | trigger | `sources_information` |
| `garde_sources_information_INSERT` | trigger | `sources_information` |
| `garde_sources_information_UPDATE` | trigger | `sources_information` |
| `garde_statuts_prestations_DELETE` | trigger | `statuts_prestations` |
| `garde_statuts_prestations_INSERT` | trigger | `statuts_prestations` |
| `garde_statuts_prestations_UPDATE` | trigger | `statuts_prestations` |
| `garde_structures_constitutives_DELETE` | trigger | `structures_constitutives` |
| `garde_structures_constitutives_INSERT` | trigger | `structures_constitutives` |
| `garde_structures_constitutives_UPDATE` | trigger | `structures_constitutives` |
| `garde_suites_apporter_DELETE` | trigger | `suites_apporter` |
| `garde_suites_apporter_INSERT` | trigger | `suites_apporter` |
| `garde_suites_apporter_UPDATE` | trigger | `suites_apporter` |
| `garde_systemes_DELETE` | trigger | `systemes` |
| `garde_systemes_INSERT` | trigger | `systemes` |
| `garde_systemes_UPDATE` | trigger | `systemes` |
| `garde_techniciens_DELETE` | trigger | `techniciens` |
| `garde_techniciens_INSERT` | trigger | `techniciens` |
| `garde_techniciens_UPDATE` | trigger | `techniciens` |
| `garde_troncons_virtuels_DELETE` | trigger | `troncons_virtuels` |
| `garde_troncons_virtuels_INSERT` | trigger | `troncons_virtuels` |
| `garde_troncons_virtuels_UPDATE` | trigger | `troncons_virtuels` |
| `garde_types_cheminement_DELETE` | trigger | `types_cheminement` |
| `garde_types_cheminement_INSERT` | trigger | `types_cheminement` |
| `garde_types_cheminement_UPDATE` | trigger | `types_cheminement` |
| `garde_types_desordre_DELETE` | trigger | `types_desordre` |
| `garde_types_desordre_INSERT` | trigger | `types_desordre` |
| `garde_types_desordre_UPDATE` | trigger | `types_desordre` |
| `garde_types_equipement_mesure_DELETE` | trigger | `types_equipement_mesure` |
| `garde_types_equipement_mesure_INSERT` | trigger | `types_equipement_mesure` |
| `garde_types_equipement_mesure_UPDATE` | trigger | `types_equipement_mesure` |
| `garde_types_ouvrage_hydraulique_DELETE` | trigger | `types_ouvrage_hydraulique` |
| `garde_types_ouvrage_hydraulique_INSERT` | trigger | `types_ouvrage_hydraulique` |
| `garde_types_ouvrage_hydraulique_UPDATE` | trigger | `types_ouvrage_hydraulique` |
| `garde_types_ouvrage_particulier_DELETE` | trigger | `types_ouvrage_particulier` |
| `garde_types_ouvrage_particulier_INSERT` | trigger | `types_ouvrage_particulier` |
| `garde_types_ouvrage_particulier_UPDATE` | trigger | `types_ouvrage_particulier` |
| `garde_types_partie_physique_DELETE` | trigger | `types_partie_physique` |
| `garde_types_partie_physique_INSERT` | trigger | `types_partie_physique` |
| `garde_types_partie_physique_UPDATE` | trigger | `types_partie_physique` |
| `garde_types_prestations_DELETE` | trigger | `types_prestations` |
| `garde_types_prestations_INSERT` | trigger | `types_prestations` |
| `garde_types_prestations_UPDATE` | trigger | `types_prestations` |
| `garde_types_structure_DELETE` | trigger | `types_structure` |
| `garde_types_structure_INSERT` | trigger | `types_structure` |
| `garde_types_structure_UPDATE` | trigger | `types_structure` |
| `garde_urgences_DELETE` | trigger | `urgences` |
| `garde_urgences_INSERT` | trigger | `urgences` |
| `garde_urgences_UPDATE` | trigger | `urgences` |
| `garde_vegetation_DELETE` | trigger | `vegetation` |
| `garde_vegetation_INSERT` | trigger | `vegetation` |
| `garde_vegetation_UPDATE` | trigger | `vegetation` |
| `identite_ecriture` | trigger | `_ecriture` |
| `identite_ecriture_immuable` | trigger | `_ecriture` |
| `mesures_coherentes` | trigger | `prestations` |
| `mesures_insert` | trigger | `prestations` |
| `mesures_update` | trigger | `prestations` |
| `orientation` | trigger | `cours_eau` |
| `revalider_secteurs` | trigger | `digues` |
| `revision_ah_sections` | trigger | `ah_sections` |
| `revision_cheminements` | trigger | `cheminements` |
| `revision_desordres` | trigger | `desordres` |
| `revision_equipements_mesure` | trigger | `equipements_mesure` |
| `revision_observations` | trigger | `observations` |
| `revision_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `revision_parties_physiques` | trigger | `parties_physiques` |
| `revision_photos` | trigger | `photos` |
| `revision_structures_constitutives` | trigger | `structures_constitutives` |
| `revision_systemes` | trigger | `systemes` |
| `revision_vegetation` | trigger | `vegetation` |
| `verifier_emprise_insert` | trigger | `prestations` |
| `verifier_emprise_update` | trigger | `prestations` |
| `verifier_secteurs` | trigger | `_ecriture` |
| `_axes` | view | `_axes` |
| `_emprises_rattachement` | view | `_emprises_rattachement` |
| `_mesures` | view | `_mesures` |
| `qgis_prestations__ah` | view | `qgis_prestations__ah` |
| `qgis_prestations__sites_terrestres` | view | `qgis_prestations__sites_terrestres` |
| `qgis_prestations_carte_lignes` | view | `qgis_prestations_carte_lignes` |
| `qgis_prestations_carte_points` | view | `qgis_prestations_carte_points` |
| `qgis_prestations_carte_polygones` | view | `qgis_prestations_carte_polygones` |
| `qgis_prestations_fiches` | view | `qgis_prestations_fiches` |
| `qgis_troncons_virtuels_carte` | view | `qgis_troncons_virtuels_carte` |
