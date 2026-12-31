# Dictionnaire SpatiaLite GEMAPI · modèle 926

Catalogue des 53 tables installées. Identifiant d’application 1195724097. Les identités UUID sont du texte canonique en minuscules. Les référentiels métier à clés textuelles conservent leurs codes.

Les types physiques, valeurs par défaut, clés et domaines ci-dessous sont lus sur l’installation neuve. Les CHECK composés et les expressions générées figurent dans le [DDL](schema.sql). Les règles de capture, d’audit, de version et de recalcul sont dans le [schéma canonique](schema.sql). La quantité des prestations conserve sa précision décimale sous forme de texte. La base calcule les surfaces des stockages et des périmètres dans leur SCR métrique de stockage.

## Tables et champs

### `_ecriture`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `auteur` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `creation_table` | TEXT | non | — | TEXT |
| `creation_id` | TEXT | non | — | TEXT |
| `digue_revalidee` | TEXT | non | — | TEXT |
| `reclassement` | TEXT | non | — | Mandat JSON transitoire, identité et empreinte géométrique de la source |
| `instant` | TEXT | oui | — | TEXT |
| `emprises_a_controler` | TEXT | oui | '[]' | Liste JSON des UUID de prestations dont l’emprise effective doit être vérifiée à la fermeture |
| `fermeture` | INTEGER | non | — | Colonne calculée par la base → _ecriture.id (NO ACTION) |
| `designation_famille` | TEXT | non | — | TEXT |
| `designation_perimetre` | TEXT | non | — | TEXT |

### `_qgis_types`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |

### `_unicode_compositions`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `premier` | TEXT | oui | — | Clé primaire, TEXT |
| `suivant` | TEXT | oui | — | Clé primaire, TEXT |
| `compose` | TEXT | oui | — | TEXT |

### `_unicode_designations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `cp` | INTEGER | oui | — | Clé primaire, INTEGER |
| `ccc` | INTEGER | oui | — | INTEGER |
| `decomposition` | TEXT | non | — | TEXT |
| `casefold` | TEXT | non | — | TEXT |

### `ah`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `cours_eau_id` | TEXT | non | — | TEXT → cours_eau.id (RESTRICT) |
| `designation` | TEXT | oui | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `categorie` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `geom` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `ah_ouvrage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `designation` | TEXT | oui | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom` | BLOB | oui | — | LINESTRING ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `ah_sections`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `designation` | TEXT | oui | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:2154 |
| `longueur_m` | REAL | non | — | Longueur plane virtuelle en mètres, dérivée de geom_reference dans le SCR métrique de stockage |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `valid` | INTEGER | oui | false | INTEGER |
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
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `surface_m2` | REAL | non | — | Aire plane virtuelle en m², dans le SCR métrique de stockage |
| `surface_ha` | REAL | non | — | Aire plane virtuelle en ha, dans le SCR métrique de stockage |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | POLYGON ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `bassin_hydrographique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | non | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `nom` | TEXT | non | — | TEXT |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |

### `categories_desordre`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefCategorieDesordre:1` — Érosion externe
- `RefCategorieDesordre:10` — Faune
- `RefCategorieDesordre:11` — Dégradations et occupations anthropiques
- `RefCategorieDesordre:2` — Érosion interne
- `RefCategorieDesordre:3` — Désordres structurels
- `RefCategorieDesordre:4` — Brèches et surverses
- `RefCategorieDesordre:6` — Autres désordres
- `RefCategorieDesordre:7` — Dégradation des matériaux et protections
- `RefCategorieDesordre:8` — Dysfonctionnement des équipements
- `RefCategorieDesordre:9` — Végétation

### `cheminements`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `type_cheminement_id` | TEXT | oui | — | TEXT → types_cheminement.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |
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
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | non | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `nom` | TEXT | non | — | TEXT |
| `surface_km2` | REAL | non | — | Aire plane virtuelle en km², dans le SCR métrique de stockage |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |

### `cotes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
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
| `source` | TEXT | non | — | Origine de la donnée, texte libre facultatif |
| `type_ecoulement` | TEXT | non | — | TEXT |
| `direction` | INTEGER | non | — | INTEGER |
| `section` | INTEGER | non | — | Colonne calculée par la base |
| `valide` | INTEGER | oui | — | Colonne calculée par la base |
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
| `reseau_equipement_id` | TEXT | non | — | TEXT → reseaux_equipements.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_desordre_id` | TEXT | non | — | TEXT → types_desordre.id (RESTRICT) |
| `categorie_desordre_id` | TEXT | non | — | TEXT → categories_desordre.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | non | — | Colonne calculée par la base |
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
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `commentaire` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `geom` | BLOB | oui | — | LINESTRING ; valide, non vide, EPSG:2154 XY |
| `longueur_m` | REAL | non | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `equipements_mesure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_id` | TEXT | oui | — | TEXT → types_equipement_mesure.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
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

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `ARBRES` — Arbres
- `BUISSONS_ARBUSTES` — Buissons et arbustes
- `HAIE` — Haie
- `HERBACEES` — Herbacées
- `INDEFINI` — Indéfini
- `VEGETATION_AQUATIQUE` — Végétation aquatique
- `VEGETATION_MIXTE` — Végétation mixte

### `fonctions_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefFonction:1` — Drainage
- `RefFonction:10` — Filtration
- `RefFonction:11` — Accès / gestion
- `RefFonction:2` — Protection
- `RefFonction:3` — Étanchéité
- `RefFonction:4` — Protection contre l'érosion interne
- `RefFonction:5` — Anti-fouisseur
- `RefFonction:6` — Stabilité d'ensemble
- `RefFonction:7` — Dispositif de revanche
- `RefFonction:8` — Fondation
- `RefFonction:9` — Parafouille
- `RefFonction:99` — Indéfini

### `implantations_reseau`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `AER` — Aérienne
- `ENT` — Enterrée
- `IND` — Indéfinie
- `SUP` — Superficielle

### `materiaux_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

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
- `RefMateriau:8` — Acier
- `RefMateriau:9` — Enrobé
- `RefMateriau:99` — Indéfini

### `milieux_naturels`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom` | BLOB | oui | — | MULTIPOLYGON ; valide, non vide, EPSG:2154 XY |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `natures_reseau`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `ARM` — Armoire ou coffret
- `BOR` — Borne
- `CAB` — Ligne ou câble
- `CAN` — Canalisation
- `CDL` — Candélabre
- `FOU` — Fourreau
- `IND` — Indéfini
- `POT` — Poteau
- `PYL` — Pylône
- `REG` — Chambre ou regard
- `TRF` — Transformateur
- `VAN` — Vanne ou robinet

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
| `reseau_equipement_id` | TEXT | non | — | TEXT → reseaux_equipements.id (RESTRICT) |
| `urgence_id` | TEXT | oui | 'RefUrgence:99' | RefUrgence:99 obligatoire hors désordre → urgences.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `date_observation` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `commentaire` | TEXT | non | — | TEXT |
| `suite_apporter_id` | TEXT | non | — | TEXT → suites_apporter.id (RESTRICT) |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | non | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |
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
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `valid` | INTEGER | non | — | INTEGER |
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
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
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
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |

### `parties_physiques`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_partie_id` | TEXT | oui | — | TEXT → types_partie_physique.id (RESTRICT) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `commentaire` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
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
| `date_photo` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `storage_key` | TEXT | non | — | Clé ou chemin photographique relatif, texte non vide et non exclusivement Unicode White_Space |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`storage_key`).

### `positions`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefPosition:10` — Franc-bord
- `RefPosition:11` — Berge
- `RefPosition:16` — Risberme
- `RefPosition:17` — Lit
- `RefPosition:18` — Pied de talus
- `RefPosition:19` — Sommet de talus
- `RefPosition:20` — Corps de digue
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

Valeurs distribuées

- `105ef01b-f14d-558e-b1a9-f6e485b82821` — Écologie Terrain
- `1298d81f-9032-56c4-9190-e18451901145` — Paysages et Milieux
- `4af6bff4-6d57-5dd4-bc7e-e056c3b4424d` — Atelier des Eaux
- `aebba0c1-bc1e-54f1-96e6-04fdb65983e0` — Indéfini
- `b864047f-285e-579d-b11e-1b1d6f83ce9a` — Entreprise Rivage Nord
- `ead882ea-af61-56c7-8f07-2c1ad85a98c2` — Régie technique des milieux
- `fc0f12f2-ff8c-54ac-a505-ce3617b8098d` — Travaux hydrauliques du bassin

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
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `type_prestation_id` | TEXT | oui | — | TEXT → types_prestations.id (RESTRICT) |
| `prestataire_id` | TEXT | oui | — | TEXT → prestataires.id (RESTRICT) |
| `statut_id` | TEXT | oui | — | TEXT → statuts_prestations.id (RESTRICT) |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `quantite` | TEXT | non | — | TEXT |
| `unite` | TEXT | non | — | TEXT |
| `description` | TEXT | non | — | TEXT |
| `geom` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `mode` | TEXT | oui | 'PROPRE' | TEXT |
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
| `origine_mesures` | TEXT | non | — | Prestation, Patrimoine de rattachement, ou Objets associés |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `structure_id` | TEXT | non | — | TEXT → structures_constitutives.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `reseau_equipement_id` | TEXT | non | — | TEXT → reseaux_equipements.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `capture_le` | TEXT | non | — | Instant d’acquisition de la géométrie propre, UTC ISO 8601, années 0001 à 9999, jusqu’à six décimales de seconde |
| `valid` | INTEGER | oui | 0 | INTEGER |

### `prestations_categorie`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `ordre` | INTEGER | oui | — | INTEGER |

Unicité supplémentaire sur (`libelle`).

Valeurs distribuées

- `201d4529-4053-5002-b96f-3c2ed1c846e9` — Maintenance et exploitation
- `324d1f9d-f9de-537e-9ff9-65dd09e65efd` — Indéfini
- `324e9306-b81b-54fa-be90-d05495939b28` — Travaux
- `577b2e19-8506-5d9d-833e-d1d69dcb292a` — Entretien
- `5f7e9a66-2b36-5a7f-856a-d731555af2cc` — Études et investigations
- `60410105-fbdd-5890-9d20-a331b4e61e88` — Génie écologique
- `9c35773b-275f-5d24-a335-de716c53c1c9` — Surveillance

### `prestations_objets`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `desordre_id` | TEXT | non | — | TEXT → desordres.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `prestation_id` | TEXT | oui | — | TEXT → prestations.id (RESTRICT) |
| `partie_physique_id` | TEXT | non | — | TEXT → parties_physiques.id (RESTRICT) |
| `structure_id` | TEXT | non | — | TEXT → structures_constitutives.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `reseau_equipement_id` | TEXT | non | — | TEXT → reseaux_equipements.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `cree_le` | TEXT | oui | — | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `contribue_emprise` | INTEGER | oui | — | 0 lien informatif, 1 contributeur en mode ASSOCIATIONS. Composants et désordres peuvent contribuer ensemble |

Unicité supplémentaire sur (`cheminement_id, prestation_id`) et (`desordre_id, prestation_id`) et (`equipement_mesure_id, prestation_id`) et (`ouvrage_hydraulique_id, prestation_id`) et (`ouvrage_particulier_id, prestation_id`) et (`partie_physique_id, prestation_id`) et (`reseau_equipement_id, prestation_id`) et (`structure_id, prestation_id`) et (`vegetation_id, prestation_id`).

### `reseaux_equipements`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `nature_id` | TEXT | oui | 'IND' | TEXT → natures_reseau.id (RESTRICT) |
| `service_id` | TEXT | oui | 'IND' | TEXT → services_reseau.id (RESTRICT) |
| `implantation_id` | TEXT | oui | 'IND' | TEXT → implantations_reseau.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |

### `rives`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefRive:1` — Gauche
- `RefRive:2` — Droite
- `RefRive:3` — Les deux
- `RefRive:99` — Indéfini

### `services_reseau`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `AEP` — Eau potable
- `CHA` — Chauffage urbain
- `DRA` — Drainage
- `EBR` — Eau brute
- `ELE` — Électricité
- `EPL` — Eaux pluviales
- `EPU` — Éclairage public
- `EUN` — Eaux usées
- `GAZ` — Gaz
- `HYD` — Hydrocarbures
- `IND` — Indéfini
- `IRR` — Irrigation
- `TEL` — Télécommunications
- `UNI` — Assainissement unitaire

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
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `fonction_id` | TEXT | non | — | TEXT → fonctions_structure.id (RESTRICT) |
| `materiau_id` | TEXT | non | — | TEXT → materiaux_structure.id (RESTRICT) |
| `position_id` | TEXT | oui | 'RefPosition:99' | TEXT → positions.id (RESTRICT) |
| `cote_id` | TEXT | oui | 'RefCote:99' | TEXT → cotes.id (RESTRICT) |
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
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefSuiteApporter:1` — Aucune
- `RefSuiteApporter:2` — Surveillance
- `RefSuiteApporter:3` — Entretien
- `RefSuiteApporter:4` — Études
- `RefSuiteApporter:5` — Travaux
- `RefSuiteApporter:6` — Archivé
- `RefSuiteApporter:8` — Constat

### `systemes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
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
| `geom` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |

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
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | non | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `cree_par` | TEXT | non | — | TEXT → techniciens.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale → techniciens.id (RESTRICT) |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `digue_id` | TEXT | oui | — | TEXT → digues.id (RESTRICT) |
| `debut_m` | REAL | oui | — | Début métrique sur la digue orientée. Fin calculée dans v_bornes_troncons |

Unicité supplémentaire sur (`digue_id, debut_m`).

### `types_cheminement`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `ESC` — Escaliers
- `IND` — Indéfini
- `PAS` — Passage à gué
- `PED` — Cheminement pédestre
- `PNT` — Pont / passerelle
- `RAM` — Rampe
- `TUN` — Tunnel
- `VAC` — Voie d'accès

### `types_desordre`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `categorie_id` | TEXT | non | — | TEXT → categories_desordre.id (RESTRICT) |
| `libelle` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefTypeDesordre:1` — Érosion de surface
- `RefTypeDesordre:10` — Indice de fuite
- `RefTypeDesordre:11` — Érosion fluviale
- `RefTypeDesordre:12` — Rupture de réseau
- `RefTypeDesordre:13` — Crête bombée
- `RefTypeDesordre:14` — Point bas
- `RefTypeDesordre:16` — Décollement / dissociation
- `RefTypeDesordre:17` — Déjointement
- `RefTypeDesordre:18` — Déstructuration d'ouvrage
- `RefTypeDesordre:19` — Prélèvement de matériaux
- `RefTypeDesordre:2` — Fissure
- `RefTypeDesordre:22` — Surverse
- `RefTypeDesordre:24` — Brèche par érosion interne
- `RefTypeDesordre:26` — Brèche par surverse
- `RefTypeDesordre:28` — Dépôt sauvage
- `RefTypeDesordre:29` — Renard hydraulique
- `RefTypeDesordre:3` — Fontis
- `RefTypeDesordre:30` — Canalisation hors service
- `RefTypeDesordre:31` — Brèche de cause indéterminée
- `RefTypeDesordre:32` — Corps étranger
- `RefTypeDesordre:33` — Brèche provoquée
- `RefTypeDesordre:34` — Brèche par affouillement
- `RefTypeDesordre:36` — Circulation motorisée non autorisée
- `RefTypeDesordre:38` — Vandalisme
- `RefTypeDesordre:39` — Équipement manquant
- `RefTypeDesordre:4` — Mouvement de terrain ou de structure
- `RefTypeDesordre:40` — Équipement détérioré
- `RefTypeDesordre:41` — Inondation par refoulement
- `RefTypeDesordre:46` — Canalisation traversante
- `RefTypeDesordre:47` — Canalisation longitudinale
- `RefTypeDesordre:48` — Labour
- `RefTypeDesordre:49` — Remblai non autorisé
- `RefTypeDesordre:5` — Piétinement animal
- `RefTypeDesordre:50` — Végétation gênante
- `RefTypeDesordre:51` — Piétinement anthropique
- `RefTypeDesordre:53` — Souches
- `RefTypeDesordre:57` — Affouillement
- `RefTypeDesordre:58` — Dégradation de gabions
- `RefTypeDesordre:59` — Dégradation d'enrochements
- `RefTypeDesordre:6` — Ravinement
- `RefTypeDesordre:60` — Dégradation de géogrille
- `RefTypeDesordre:61` — Dégradation de dispositif drainant
- `RefTypeDesordre:62` — Défaut de couverture végétale
- `RefTypeDesordre:63` — Défaut de bouclage
- `RefTypeDesordre:67` — Dysfonctionnement d'ouvrage hydraulique
- `RefTypeDesordre:68` — Géométrie inadaptée
- `RefTypeDesordre:69` — Occupation non autorisée
- `RefTypeDesordre:7` — Terrier / galerie
- `RefTypeDesordre:70` — Végétation invasive
- `RefTypeDesordre:71` — Dégradation de surface
- `RefTypeDesordre:72` — Dégradation de grillage anti-fouisseur
- `RefTypeDesordre:73` — Défaut de batardeau ou de glissière
- `RefTypeDesordre:74` — Embâcle
- `RefTypeDesordre:75` — Suintement
- `RefTypeDesordre:76` — Fuite
- `RefTypeDesordre:77` — Entraînement de matériaux
- `RefTypeDesordre:78` — Altération de matériau
- `RefTypeDesordre:79` — Corrosion
- `RefTypeDesordre:8` — Végétation dangereuse
- `RefTypeDesordre:80` — Obstruction d'ouvrage hydraulique
- `RefTypeDesordre:81` — Défaut d'étanchéité
- `RefTypeDesordre:82` — Arbre tombé
- `RefTypeDesordre:83` — Arbre mort ou dépérissant
- `RefTypeDesordre:84` — Dégradation d'origine animale
- `RefTypeDesordre:85` — Obstruction par la faune
- `RefTypeDesordre:86` — Construction non autorisée
- `RefTypeDesordre:88` — Dégradation de palplanches
- `RefTypeDesordre:9` — Dépression de terrain
- `RefTypeDesordre:99` — Indéfini

### `types_equipement_mesure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `DEB` — Débitmètre
- `ECH` — Échelle limnimétrique
- `FIS` — Fissuromètre
- `INC` — Inclinomètre
- `IND` — Indéfini
- `PIE` — Piézomètre
- `PLU` — Pluviomètre
- `RDN` — Repère de nivellement
- `STA` — Station de mesure

### `types_ouvrage_hydraulique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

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
- `PRISE_D_EAU` — Prise d'eau
- `RVH` — Ouvrage de revanche
- `SEU` — Seuil de déversoir
- `SIH` — Siphon
- `SLT` — Seuil de lit
- `STP` — Station de pompage
- `TTB` — Buse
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

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `BAR` — Barrière / chaîne
- `BOR` — Borne de voirie
- `CAL` — Cale
- `POR` — Portail
- `RefOuvrageParticulier:12` — Borne PK
- `RefOuvrageParticulier:14` — Socle en béton
- `RefOuvrageParticulier:2` — Bâtiment ou construction
- `RefOuvrageParticulier:20` — Mobilier extérieur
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

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `BERGE` — Berge
- `CRETE` — Crête
- `FRANC_BORD` — Franc-bord
- `INDETERMINE` — Indéfini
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

- `004f75ef-9b13-597d-9d7e-4753dff851d4` — Pose de palplanches
- `0a6c16c9-4db1-5b62-a786-aa6030ccef78` — Visite technique approfondie (VTA)
- `0d3f7178-78c8-5493-8a36-e6f7cc3226c1` — Enlèvement de déchets
- `0dc2e6ce-b59c-5c0c-963c-81938b86d3f8` — Reméandrage
- `0f501872-8b80-56b5-88d7-c882aa036af9` — Sondage géotechnique
- `1813f26d-9240-52b1-aac7-bc3fd52a1afa` — Entretien général
- `1845570f-bae1-5a8f-a1d6-bbad1a8bc439` — Confortement
- `19427623-b485-5944-a75d-b1f90ad4f69a` — Pose de géomembrane
- `197bc281-8908-55fd-be82-e8302d24a37b` — Remplacement de pièces
- `19f8de16-cdc8-5c99-8f92-a16545c9323b` — Réparation
- `2010dd3d-a35e-59b9-b66b-f381ccb26384` — Faucardage
- `272003ca-7006-5f4b-b5ac-f6d84281a3e2` — Curage
- `27da313c-421f-5a9d-9fdf-d9578940f7dd` — Abattage
- `2a6729e7-3708-59f0-a2bc-932e269d8b95` — Contrôle de fonctionnement
- `2d26484c-fdb6-54c2-965e-54630c5d23ab` — Confortement de berge
- `3835a3e8-269b-5012-a12b-03fb2d79c1a1` — Pose d'équipement
- `3a9c9b0c-d587-5a4d-b171-6dfab0f7e115` — Graissage
- `3ff0f619-bea7-59e6-a048-1703d221dab6` — Terrassement
- `45c5637e-5ecd-5674-9abd-8d06fa794e76` — Nettoyage
- `494e8240-5d20-542b-81bd-f374bb39017e` — Visite ponctuelle
- `4bddcb9b-2264-51e1-867d-1dfef7f2aa8b` — Dessouchage
- `59d7b7c7-c586-533f-86bf-87db151a7077` — Reprise de maçonnerie
- `5bbd2a2c-08fc-5335-bb2a-9d189e6f7df3` — Levé topographique
- `5f4f448e-f026-5cc7-aeb1-cc4d182c6e25` — Reprofilage
- `6157cd32-cf91-5234-afe0-60c9ce726343` — Visite de surveillance programmée (VSP)
- `632ef3d4-8490-57af-8c71-eda2876ec939` — Pose de caissons végétalisés
- `638860d2-078a-58be-8391-4bc9730954fc` — Manœuvre d'ouvrage
- `6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d` — Élagage
- `6dba5dfa-cc69-5a45-b2d6-a1fbca757cb0` — Montage / démontage de batardeaux
- `6f76e2fb-973c-52a2-9a6f-ee988dc2e8c6` — Levé bathymétrique
- `72550422-0db6-50da-b7ee-bbfd0f67f068` — Cartographie de terrain
- `748aec19-8e07-5755-9150-3ec7f6a958b0` — Remplacement de joints
- `888d8da5-535d-50c7-9e6f-f814974d9d4a` — Tressage végétal
- `8ad6e33c-d4fc-557c-9033-559add88f4c2` — Remblaiement
- `8cf87bf6-77b8-51d2-b99e-936ec884b887` — Surveillance en crue
- `90857881-90ea-5fa9-9029-7ce69c205d62` — Surveillance post-crue
- `95206086-7912-5f94-a482-e4f2571b541b` — Création de merlon
- `9590dbb2-f473-57cc-835e-d409996d3873` — Vidange
- `987f040d-2208-5ac8-85c0-77f1864e9e1c` — Recharge granulométrique
- `9f06d3ce-0520-59e6-a848-265a84adeee4` — Pose d'enrochements
- `a80b9525-e60d-509a-9714-d8964a5e6111` — Pose de géotextile
- `aae7d72e-377e-5cd8-a0fb-326d7bd03c5a` — Suivi de milieu
- `b2484f23-2b44-52e2-9176-fb10d9093761` — Création de mares
- `b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e` — Fauche
- `bb8988db-0812-5761-9442-f424951d7c67` — Hydrocurage
- `bfc724ed-3941-516f-ab00-989892e6c660` — Création de banquettes végétalisées
- `c6be3a45-9075-5863-9c29-db14ac7f32cf` — Investigation géophysique
- `c7341c96-2cd3-54f7-8350-6409dd58a702` — Étude de vulnérabilité
- `cf98e704-4949-54b9-aa02-b65b55e8b83d` — Retrait d'embâcles
- `d0b92ee6-1cc9-5371-9b7a-e6a7b0f82600` — Étude environnementale
- `d78bfb5e-6fff-5710-b44f-165bb2b884b0` — Traitement de terriers
- `d8737de6-7a5e-5892-afc4-b51f5e882e26` — Débroussaillage
- `dbd87969-e4ec-5a62-8635-f9e81e3f14db` — Traitement de végétation invasive
- `e2659d31-52c3-5f87-884e-56eedd7e1ee9` — Plantation
- `e42e7eee-96cc-5c10-a558-7f1dc71f7fce` — Indéfini
- `edb60310-cbc0-5c92-96c6-4b6ad2addf11` — Étude hydraulique et hydrologique
- `f08106be-e059-59e4-947f-fa3969f79bcf` — Taille de haie
- `f2ac51bb-f905-5db8-b30b-c94818c060a3` — Pose de fascines
- `f3400376-014b-5845-9df8-ff5eff96b388` — Pose de gabions
- `f45dfd13-e4b6-5e40-a4d6-01db5d7c6a72` — Étude de dangers
- `f726417a-3385-51b2-a78c-f8804ff83428` — Étude géotechnique
- `f8f5f7b2-f6e7-5740-88b7-813682f5c5d5` — Exercice de manœuvre
- `fc7ffb2e-e042-5f7c-a689-c40a2d514a0e` — Pose de canalisation

### `types_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefNature:10` — Ouvrage parafouille
- `RefNature:16` — Perré
- `RefNature:18` — Paroi étanche
- `RefNature:19` — Fondation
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
| `designation` | TEXT | non | — | TEXT |
| `famille_vegetation` | TEXT | oui | — | TEXT → familles_vegetation.id (RESTRICT) |
| `invasive` | INTEGER | oui | 0 | INTEGER |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | oui | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `date_fin` | TEXT | non | — | Date civile valide ISO AAAA-MM-JJ, années 0001 à 9999 |
| `geom_points` | BLOB | non | — | MultiPoint XY, EPSG:2154 |
| `geom_lignes` | BLOB | non | — | MultiLineString XY, EPSG:2154 |
| `geom_polygones` | BLOB | non | — | MultiPolygon XY, EPSG:2154 |
| `multi_explicite` | INTEGER | oui | 0 | INTEGER |
| `geometry` | BLOB | oui | — | Colonne calculée par la base |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `milieu_naturel_id` | TEXT | non | — | TEXT → milieux_naturels.id (RESTRICT) |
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

### `v_desordres_geometrie`

`id`, `qgis_fid`, `geometry`.

### `v_observations_geometrie`

`id`, `qgis_fid`, `geometry`.

### `v_prestations_geometrie`

`id`, `qgis_fid`, `geom`.

### `prestations_carte`

`rive_id`, `position_id`, `cote_id`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `milieu_naturel_id`, `partie_physique_id`, `cheminement_id`, `vegetation_id`, `id`, `designation`, `type_prestation_id`, `prestataire_id`, `statut_id`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `technicien_id`, `cree_le`, `cree_par`, `modifie_par`, `date_modification`, `controle_rattachement`, `origine_mesures`, `ah_section_id`, `structure_id`, `ouvrage_particulier_id`, `reseau_equipement_id`, `ouvrage_hydraulique_id`, `equipement_mesure_id`, `capture_le`, `mode`, `qgis_fid`, `geom`, `nombre_points`, `longueur_m`, `surface_m2`, `surface_ha`, `type_geometrie`, `type_geometrie_postgis`, `valid`.

### `prestations_fiches`

`id`, `designation`, `type_prestation`, `prestataire`, `statut`, `technicien`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `type_prestation_id`, `prestataire_id`, `statut_id`, `technicien_id`, `date_modification`, `cree_le`, `cree_par`, `type_geometrie`, `type_geometrie_postgis`, `longueur_m`, `surface_m2`, `surface_ha`, `modifie_par`, `cote_id`, `position_id`, `rive_id`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `milieu_naturel_id`, `partie_physique_id`, `structure_id`, `ouvrage_particulier_id`, `reseau_equipement_id`, `ouvrage_hydraulique_id`, `equipement_mesure_id`, `capture_le`, `cheminement_id`, `vegetation_id`, `nombre_points`, `mode`, `origine_mesures`, `ah_section_id`, `valid`.

### `v_ah_surfaces`

`ah_id`, `surface_m2`, `surface_ha`, `surface_km2`.

### `v_liens_patrimoine`

`parent_famille`, `parent_id`, `famille`, `objet_id`.

### `v_ascendance_desordres`

`desordre_id`, `famille`, `objet_id`.

### `v_prestations_objets`

`association_id`, `prestation_id`, `patrimoine_famille`, `patrimoine_id`, `famille`, `objet_id`, `origine_mesures`, `contribue_emprise`.

### `v_emprises_associations`

`prestation_id`, `origine_mesures`, `nombre_objets`, `geom`.

### `v_patrimoine_administratif`

`unite`, `unite_id`, `composante`, `composante_id`, `famille`, `objet_id`.

### `v_perimetres_numerotation`

`famille`, `objet_id`, `famille_principale`, `principal_id`.

### `v_numerotation_objets`

`famille`, `id`, `famille_principale`, `principal_id`, `prefixe`, `designation`.

### `v_objets_patrimoine`

`famille`, `objet_id`, `designation`.

### `v_references_photographiques`

`famille`, `objet_id`, `chemin`, `commentaire`.

### `prestations__ah`

`id`, `prestation_id`, `ah_id`.

### `prestations__milieux_naturels`

`id`, `prestation_id`, `milieu_naturel_id`.

### `v_mesures_prestations`

`id`, `nombre_points`, `longueur_m`, `surface_m2`, `type_geometrie`, `type_geometrie_postgis`.

### `v_bornes_troncons`

`designation`, `version`, `cree_le`, `cree_par`, `modifie_par`, `date_modification`, `id`, `digue_id`, `debut_m`, `fin_m`, `qgis_fid`.

### `v_designations_portables`

`famille`, `id`, `perimetre`, `designation`, `designation_nfc`, `cle`, `portable`.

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
| `cheminements_milieu_naturel_id_idx` | index | `cheminements` |
| `cheminements_type_cheminement_id_idx` | index | `cheminements` |
| `desordres_ah_ouvrage_id_idx` | index | `desordres` |
| `desordres_ah_section_id_idx` | index | `desordres` |
| `desordres_ah_stockage_id_idx` | index | `desordres` |
| `desordres_categorie_desordre_id_idx` | index | `desordres` |
| `desordres_cheminement_id_idx` | index | `desordres` |
| `desordres_cote_id_idx` | index | `desordres` |
| `desordres_digue_id_idx` | index | `desordres` |
| `desordres_equipement_mesure_id_idx` | index | `desordres` |
| `desordres_milieu_naturel_id_idx` | index | `desordres` |
| `desordres_ouvrage_hydraulique_id_idx` | index | `desordres` |
| `desordres_ouvrage_particulier_id_idx` | index | `desordres` |
| `desordres_partie_physique_id_idx` | index | `desordres` |
| `desordres_position_id_idx` | index | `desordres` |
| `desordres_reseau_equipement_id_idx` | index | `desordres` |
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
| `equipements_mesure_type_id_idx` | index | `equipements_mesure` |
| `observations_ah_ouvrage_id_idx` | index | `observations` |
| `observations_ah_section_id_idx` | index | `observations` |
| `observations_ah_stockage_id_idx` | index | `observations` |
| `observations_cheminement_id_idx` | index | `observations` |
| `observations_desordre_id_idx` | index | `observations` |
| `observations_digue_id_idx` | index | `observations` |
| `observations_equipement_mesure_id_idx` | index | `observations` |
| `observations_milieu_naturel_id_idx` | index | `observations` |
| `observations_ouvrage_hydraulique_id_idx` | index | `observations` |
| `observations_ouvrage_particulier_id_idx` | index | `observations` |
| `observations_partie_physique_id_idx` | index | `observations` |
| `observations_reseau_equipement_id_idx` | index | `observations` |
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
| `ouvrages_particuliers_milieu_naturel_id_idx` | index | `ouvrages_particuliers` |
| `ouvrages_particuliers_type_id_idx` | index | `ouvrages_particuliers` |
| `parties_physiques_ah_ouvrage_id_idx` | index | `parties_physiques` |
| `parties_physiques_ah_section_id_idx` | index | `parties_physiques` |
| `parties_physiques_cote_id_idx` | index | `parties_physiques` |
| `parties_physiques_digue_id_idx` | index | `parties_physiques` |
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
| `prestations_milieu_naturel_id_idx` | index | `prestations` |
| `prestations_objets_cheminement_id_idx` | index | `prestations_objets` |
| `prestations_objets_desordre_idx` | index | `prestations_objets` |
| `prestations_objets_equipement_mesure_id_idx` | index | `prestations_objets` |
| `prestations_objets_ouvrage_hydraulique_id_idx` | index | `prestations_objets` |
| `prestations_objets_ouvrage_particulier_id_idx` | index | `prestations_objets` |
| `prestations_objets_partie_physique_id_idx` | index | `prestations_objets` |
| `prestations_objets_prestation_idx` | index | `prestations_objets` |
| `prestations_objets_reseau_equipement_id_idx` | index | `prestations_objets` |
| `prestations_objets_structure_id_idx` | index | `prestations_objets` |
| `prestations_objets_vegetation_id_idx` | index | `prestations_objets` |
| `prestations_ouvrage_hydraulique_id_idx` | index | `prestations` |
| `prestations_ouvrage_particulier_id_idx` | index | `prestations` |
| `prestations_partie_physique_id_idx` | index | `prestations` |
| `prestations_prestataire_idx` | index | `prestations` |
| `prestations_reseau_equipement_id_idx` | index | `prestations` |
| `prestations_statut_idx` | index | `prestations` |
| `prestations_structure_id_idx` | index | `prestations` |
| `prestations_technicien_idx` | index | `prestations` |
| `prestations_type_idx` | index | `prestations` |
| `prestations_vegetation_id_idx` | index | `prestations` |
| `reseaux_equipements_ah_ouvrage_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_ah_section_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_ah_stockage_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_digue_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_implantation_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_milieu_naturel_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_nature_id_idx` | index | `reseaux_equipements` |
| `reseaux_equipements_service_id_idx` | index | `reseaux_equipements` |
| `structures_constitutives_ah_ouvrage_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_ah_section_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_ah_stockage_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_cote_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_digue_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_fonction_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_materiau_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_position_id_idx` | index | `structures_constitutives` |
| `structures_constitutives_type_structure_id_idx` | index | `structures_constitutives` |
| `vegetation_ah_ouvrage_id_idx` | index | `vegetation` |
| `vegetation_ah_section_id_idx` | index | `vegetation` |
| `vegetation_ah_stockage_id_idx` | index | `vegetation` |
| `vegetation_digue_id_idx` | index | `vegetation` |
| `vegetation_famille_vegetation_idx` | index | `vegetation` |
| `vegetation_milieu_naturel_id_idx` | index | `vegetation` |
| `_ecriture` | table | `_ecriture` |
| `_qgis_types` | table | `_qgis_types` |
| `_unicode_compositions` | table | `_unicode_compositions` |
| `_unicode_designations` | table | `_unicode_designations` |
| `_unicode_compositions_DELETE` | trigger | `_unicode_compositions` |
| `_unicode_compositions_INSERT` | trigger | `_unicode_compositions` |
| `_unicode_compositions_UPDATE` | trigger | `_unicode_compositions` |
| `_unicode_designations_DELETE` | trigger | `_unicode_designations` |
| `_unicode_designations_INSERT` | trigger | `_unicode_designations` |
| `_unicode_designations_UPDATE` | trigger | `_unicode_designations` |
| `attribution_ah` | trigger | `ah` |
| `attribution_ah_ouvrage` | trigger | `ah_ouvrage` |
| `attribution_ah_sections` | trigger | `ah_sections` |
| `attribution_ah_stockage` | trigger | `ah_stockage` |
| `attribution_bassin_hydrographique` | trigger | `bassin_hydrographique` |
| `attribution_cheminements` | trigger | `cheminements` |
| `attribution_communes` | trigger | `communes` |
| `attribution_contour_administratif` | trigger | `contour_administratif` |
| `attribution_cours_eau` | trigger | `cours_eau` |
| `attribution_desordres` | trigger | `desordres` |
| `attribution_digues` | trigger | `digues` |
| `attribution_equipements_mesure` | trigger | `equipements_mesure` |
| `attribution_milieux_naturels` | trigger | `milieux_naturels` |
| `attribution_observations` | trigger | `observations` |
| `attribution_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `attribution_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `attribution_parties_physiques` | trigger | `parties_physiques` |
| `attribution_photos` | trigger | `photos` |
| `attribution_prestataires` | trigger | `prestataires` |
| `attribution_prestations` | trigger | `prestations` |
| `attribution_reseaux_equipements` | trigger | `reseaux_equipements` |
| `attribution_statuts_prestations` | trigger | `statuts_prestations` |
| `attribution_structures_constitutives` | trigger | `structures_constitutives` |
| `attribution_systemes` | trigger | `systemes` |
| `attribution_techniciens` | trigger | `techniciens` |
| `attribution_troncons_virtuels` | trigger | `troncons_virtuels` |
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
| `auteur_bassin_hydrographique_INSERT` | trigger | `bassin_hydrographique` |
| `auteur_bassin_hydrographique_UPDATE` | trigger | `bassin_hydrographique` |
| `auteur_cheminements_INSERT` | trigger | `cheminements` |
| `auteur_cheminements_UPDATE` | trigger | `cheminements` |
| `auteur_communes_INSERT` | trigger | `communes` |
| `auteur_communes_UPDATE` | trigger | `communes` |
| `auteur_contour_administratif_INSERT` | trigger | `contour_administratif` |
| `auteur_contour_administratif_UPDATE` | trigger | `contour_administratif` |
| `auteur_cours_eau_INSERT` | trigger | `cours_eau` |
| `auteur_cours_eau_UPDATE` | trigger | `cours_eau` |
| `auteur_creation_immuable_ah` | trigger | `ah` |
| `auteur_creation_immuable_ah_ouvrage` | trigger | `ah_ouvrage` |
| `auteur_creation_immuable_ah_sections` | trigger | `ah_sections` |
| `auteur_creation_immuable_ah_stockage` | trigger | `ah_stockage` |
| `auteur_creation_immuable_bassin_hydrographique` | trigger | `bassin_hydrographique` |
| `auteur_creation_immuable_cheminements` | trigger | `cheminements` |
| `auteur_creation_immuable_communes` | trigger | `communes` |
| `auteur_creation_immuable_contour_administratif` | trigger | `contour_administratif` |
| `auteur_creation_immuable_cours_eau` | trigger | `cours_eau` |
| `auteur_creation_immuable_desordres` | trigger | `desordres` |
| `auteur_creation_immuable_digues` | trigger | `digues` |
| `auteur_creation_immuable_equipements_mesure` | trigger | `equipements_mesure` |
| `auteur_creation_immuable_milieux_naturels` | trigger | `milieux_naturels` |
| `auteur_creation_immuable_observations` | trigger | `observations` |
| `auteur_creation_immuable_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `auteur_creation_immuable_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `auteur_creation_immuable_parties_physiques` | trigger | `parties_physiques` |
| `auteur_creation_immuable_photos` | trigger | `photos` |
| `auteur_creation_immuable_prestataires` | trigger | `prestataires` |
| `auteur_creation_immuable_prestations` | trigger | `prestations` |
| `auteur_creation_immuable_reseaux_equipements` | trigger | `reseaux_equipements` |
| `auteur_creation_immuable_statuts_prestations` | trigger | `statuts_prestations` |
| `auteur_creation_immuable_structures_constitutives` | trigger | `structures_constitutives` |
| `auteur_creation_immuable_systemes` | trigger | `systemes` |
| `auteur_creation_immuable_techniciens` | trigger | `techniciens` |
| `auteur_creation_immuable_troncons_virtuels` | trigger | `troncons_virtuels` |
| `auteur_creation_immuable_types_prestations` | trigger | `types_prestations` |
| `auteur_creation_immuable_vegetation` | trigger | `vegetation` |
| `auteur_desordres_INSERT` | trigger | `desordres` |
| `auteur_desordres_UPDATE` | trigger | `desordres` |
| `auteur_digues_INSERT` | trigger | `digues` |
| `auteur_digues_UPDATE` | trigger | `digues` |
| `auteur_equipements_mesure_INSERT` | trigger | `equipements_mesure` |
| `auteur_equipements_mesure_UPDATE` | trigger | `equipements_mesure` |
| `auteur_milieux_naturels_INSERT` | trigger | `milieux_naturels` |
| `auteur_milieux_naturels_UPDATE` | trigger | `milieux_naturels` |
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
| `auteur_reseaux_equipements_INSERT` | trigger | `reseaux_equipements` |
| `auteur_reseaux_equipements_UPDATE` | trigger | `reseaux_equipements` |
| `auteur_statuts_prestations_INSERT` | trigger | `statuts_prestations` |
| `auteur_statuts_prestations_UPDATE` | trigger | `statuts_prestations` |
| `auteur_structures_constitutives_INSERT` | trigger | `structures_constitutives` |
| `auteur_structures_constitutives_UPDATE` | trigger | `structures_constitutives` |
| `auteur_systemes_INSERT` | trigger | `systemes` |
| `auteur_systemes_UPDATE` | trigger | `systemes` |
| `auteur_techniciens_INSERT` | trigger | `techniciens` |
| `auteur_techniciens_UPDATE` | trigger | `techniciens` |
| `auteur_troncons_virtuels_INSERT` | trigger | `troncons_virtuels` |
| `auteur_troncons_virtuels_UPDATE` | trigger | `troncons_virtuels` |
| `auteur_types_prestations_INSERT` | trigger | `types_prestations` |
| `auteur_types_prestations_UPDATE` | trigger | `types_prestations` |
| `auteur_vegetation_INSERT` | trigger | `vegetation` |
| `auteur_vegetation_UPDATE` | trigger | `vegetation` |
| `chronologie_desordre` | trigger | `desordres` |
| `chronologie_observation_INSERT` | trigger | `observations` |
| `chronologie_observation_UPDATE` | trigger | `observations` |
| `creation_ah` | trigger | `ah` |
| `creation_ah_ouvrage` | trigger | `ah_ouvrage` |
| `creation_ah_sections` | trigger | `ah_sections` |
| `creation_ah_stockage` | trigger | `ah_stockage` |
| `creation_bassin_hydrographique` | trigger | `bassin_hydrographique` |
| `creation_cheminements` | trigger | `cheminements` |
| `creation_communes` | trigger | `communes` |
| `creation_contour_administratif` | trigger | `contour_administratif` |
| `creation_cours_eau` | trigger | `cours_eau` |
| `creation_desordres` | trigger | `desordres` |
| `creation_digues` | trigger | `digues` |
| `creation_equipements_mesure` | trigger | `equipements_mesure` |
| `creation_milieux_naturels` | trigger | `milieux_naturels` |
| `creation_observations` | trigger | `observations` |
| `creation_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `creation_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `creation_parties_physiques` | trigger | `parties_physiques` |
| `creation_photos` | trigger | `photos` |
| `creation_prestataires` | trigger | `prestataires` |
| `creation_prestations` | trigger | `prestations` |
| `creation_reseaux_equipements` | trigger | `reseaux_equipements` |
| `creation_statuts_prestations` | trigger | `statuts_prestations` |
| `creation_structures_constitutives` | trigger | `structures_constitutives` |
| `creation_systemes` | trigger | `systemes` |
| `creation_techniciens` | trigger | `techniciens` |
| `creation_troncons_virtuels` | trigger | `troncons_virtuels` |
| `creation_types_prestations` | trigger | `types_prestations` |
| `creation_vegetation` | trigger | `vegetation` |
| `dernier_technicien_actif` | trigger | `techniciens` |
| `designation_ah_INSERT` | trigger | `ah` |
| `designation_ah_UPDATE` | trigger | `ah` |
| `designation_ah_ouvrage_INSERT` | trigger | `ah_ouvrage` |
| `designation_ah_ouvrage_UPDATE` | trigger | `ah_ouvrage` |
| `designation_ah_sections_INSERT` | trigger | `ah_sections` |
| `designation_ah_sections_UPDATE` | trigger | `ah_sections` |
| `designation_ah_stockage_INSERT` | trigger | `ah_stockage` |
| `designation_ah_stockage_UPDATE` | trigger | `ah_stockage` |
| `designation_digues_INSERT` | trigger | `digues` |
| `designation_digues_UPDATE` | trigger | `digues` |
| `designation_milieux_naturels_INSERT` | trigger | `milieux_naturels` |
| `designation_milieux_naturels_UPDATE` | trigger | `milieux_naturels` |
| `designation_systemes_INSERT` | trigger | `systemes` |
| `designation_systemes_UPDATE` | trigger | `systemes` |
| `emprises_a_controler_non_effacables` | trigger | `_ecriture` |
| `fermer_reclassement` | trigger | `_ecriture` |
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
| `garde_implantations_reseau_DELETE` | trigger | `implantations_reseau` |
| `garde_implantations_reseau_INSERT` | trigger | `implantations_reseau` |
| `garde_implantations_reseau_UPDATE` | trigger | `implantations_reseau` |
| `garde_materiaux_structure_DELETE` | trigger | `materiaux_structure` |
| `garde_materiaux_structure_INSERT` | trigger | `materiaux_structure` |
| `garde_materiaux_structure_UPDATE` | trigger | `materiaux_structure` |
| `garde_milieux_naturels_DELETE` | trigger | `milieux_naturels` |
| `garde_milieux_naturels_INSERT` | trigger | `milieux_naturels` |
| `garde_milieux_naturels_UPDATE` | trigger | `milieux_naturels` |
| `garde_natures_reseau_DELETE` | trigger | `natures_reseau` |
| `garde_natures_reseau_INSERT` | trigger | `natures_reseau` |
| `garde_natures_reseau_UPDATE` | trigger | `natures_reseau` |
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
| `garde_prestations_objets_DELETE` | trigger | `prestations_objets` |
| `garde_prestations_objets_INSERT` | trigger | `prestations_objets` |
| `garde_prestations_objets_UPDATE` | trigger | `prestations_objets` |
| `garde_reseaux_equipements_DELETE` | trigger | `reseaux_equipements` |
| `garde_reseaux_equipements_INSERT` | trigger | `reseaux_equipements` |
| `garde_reseaux_equipements_UPDATE` | trigger | `reseaux_equipements` |
| `garde_rives_DELETE` | trigger | `rives` |
| `garde_rives_INSERT` | trigger | `rives` |
| `garde_rives_UPDATE` | trigger | `rives` |
| `garde_services_reseau_DELETE` | trigger | `services_reseau` |
| `garde_services_reseau_INSERT` | trigger | `services_reseau` |
| `garde_services_reseau_UPDATE` | trigger | `services_reseau` |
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
| `ordre_troncons` | trigger | `troncons_virtuels` |
| `orientation` | trigger | `cours_eau` |
| `ouvrir_reclassement` | trigger | `_ecriture` |
| `patrimoine_principal_associe` | trigger | `prestations` |
| `repartir_troncon` | trigger | `troncons_virtuels` |
| `revalider_secteurs` | trigger | `digues` |
| `revision_ah_sections` | trigger | `ah_sections` |
| `revision_bassin_hydrographique` | trigger | `bassin_hydrographique` |
| `revision_cheminements` | trigger | `cheminements` |
| `revision_contour_administratif` | trigger | `contour_administratif` |
| `revision_desordres` | trigger | `desordres` |
| `revision_equipements_mesure` | trigger | `equipements_mesure` |
| `revision_observations` | trigger | `observations` |
| `revision_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `revision_parties_physiques` | trigger | `parties_physiques` |
| `revision_photos` | trigger | `photos` |
| `revision_reseaux_equipements` | trigger | `reseaux_equipements` |
| `revision_structures_constitutives` | trigger | `structures_constitutives` |
| `revision_systemes` | trigger | `systemes` |
| `revision_troncons_virtuels` | trigger | `troncons_virtuels` |
| `revision_vegetation` | trigger | `vegetation` |
| `verifier_emprises_associees` | trigger | `_ecriture` |
| `verifier_liens_DELETE` | trigger | `prestations_objets` |
| `verifier_liens_INSERT` | trigger | `prestations_objets` |
| `verifier_liens_UPDATE` | trigger | `prestations_objets` |
| `verifier_mode_INSERT` | trigger | `prestations` |
| `verifier_mode_UPDATE` | trigger | `prestations` |
| `verifier_secteurs` | trigger | `_ecriture` |
| `verifier_sources_ah_ouvrage` | trigger | `ah_ouvrage` |
| `verifier_sources_ah_sections` | trigger | `ah_sections` |
| `verifier_sources_ah_stockage` | trigger | `ah_stockage` |
| `verifier_sources_cheminements` | trigger | `cheminements` |
| `verifier_sources_desordres` | trigger | `desordres` |
| `verifier_sources_digues` | trigger | `digues` |
| `verifier_sources_equipements_mesure` | trigger | `equipements_mesure` |
| `verifier_sources_milieux_naturels` | trigger | `milieux_naturels` |
| `verifier_sources_ouvrages_hydrauliques` | trigger | `ouvrages_hydrauliques` |
| `verifier_sources_ouvrages_particuliers` | trigger | `ouvrages_particuliers` |
| `verifier_sources_parties_physiques` | trigger | `parties_physiques` |
| `verifier_sources_reseaux_equipements` | trigger | `reseaux_equipements` |
| `verifier_sources_structures_constitutives` | trigger | `structures_constitutives` |
| `verifier_sources_vegetation` | trigger | `vegetation` |
| `_axes` | view | `_axes` |
| `_designations_proposees` | view | `_designations_proposees` |
| `_emprises_rattachement` | view | `_emprises_rattachement` |
| `_identites_classement` | view | `_identites_classement` |
| `_mesures` | view | `_mesures` |
| `_objets_association_prestation` | view | `_objets_association_prestation` |
| `_sources_designations` | view | `_sources_designations` |
| `qgis_desordres_effectifs_lignes` | view | `qgis_desordres_effectifs_lignes` |
| `qgis_desordres_effectifs_points` | view | `qgis_desordres_effectifs_points` |
| `qgis_desordres_effectifs_polygones` | view | `qgis_desordres_effectifs_polygones` |
| `qgis_prestations__ah` | view | `qgis_prestations__ah` |
| `qgis_prestations__milieux_naturels` | view | `qgis_prestations__milieux_naturels` |
| `qgis_prestations_carte_lignes` | view | `qgis_prestations_carte_lignes` |
| `qgis_prestations_carte_points` | view | `qgis_prestations_carte_points` |
| `qgis_prestations_carte_polygones` | view | `qgis_prestations_carte_polygones` |
| `qgis_prestations_fiches` | view | `qgis_prestations_fiches` |
| `qgis_troncons_virtuels_carte` | view | `qgis_troncons_virtuels_carte` |
