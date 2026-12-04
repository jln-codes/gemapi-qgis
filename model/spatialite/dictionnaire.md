# Dictionnaire SpatiaLite GEMAPI v0.8.0

Catalogue des 48 tables installées. L’identifiant d’application vaut 1195724097 et la version physique 800. Les 445 champs métier sont complétés par la clé technique virtuelle de validation différée des prestations. Les identités UUID sont du texte canonique en minuscules. Les référentiels métier à clés textuelles conservent leurs codes.

Les types physiques, valeurs par défaut, clés et domaines ci-dessous sont lus sur l’installation neuve. Les CHECK composés et les expressions générées figurent dans le [DDL](schema.sql). Les règles de capture, d’audit, de version et de recalcul sont dans [regles.py](regles.py). Les deux champs numériques à précision décimale sont conservés sous forme de texte décimal pour éviter un arrondi binaire.

## Tables et champs

### `ah`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ah_ouvrage`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ah_id` | TEXT | oui | — | TEXT → ah.id (RESTRICT) |
| `nom` | TEXT | non | — | TEXT |
| `geom` | BLOB | oui | — | LineString XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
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
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:2154 |
| `geom_cours_eau_signature` | TEXT | oui | — | TEXT |
| `revision_validation` | INTEGER | oui | 1 | 1 à l’insertion, +1 par revalidation explicite |
| `valide_par` | TEXT | oui | — | Auteur fourni par la connexion locale |
| `date_validation` | TEXT | oui | — | Horodatage avec décalage UTC |
| `commentaire` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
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
| `geom` | BLOB | oui | — | Polygon XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`ah_id`).

### `bassin_hydrographique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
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
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `type_cheminement_id` | TEXT | oui | — | TEXT → types_cheminement.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | oui | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `communes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `insee` | TEXT | oui | — | TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`insee`).

### `contour_administratif`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | INTEGER | oui | — | Clé primaire, INTEGER |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |

### `cotes`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefCote:1` — Rivière
- `RefCote:2` — Terre
- `RefCote:3` — Etang/Canal
- `RefCote:4` — Mer
- `RefCote:5` — Deux côtés de la digue
- `RefCote:6` — Crête
- `RefCote:7` — Amont
- `RefCote:8` — Aval
- `RefCote:99` — Indéfini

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
| `geom` | BLOB | oui | — | MultiLineString XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `desordres`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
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
| `cote_id` | TEXT | non | — | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | non | — | TEXT → positions.id (RESTRICT) |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `valid` | INTEGER | non | — | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `mobilier_id` | TEXT | non | — | TEXT → mobilier.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `digues`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT → digues_reperes.digue_id (NO ACTION) |
| `systeme_endiguement_id` | TEXT | oui | — | TEXT → systemes.id (RESTRICT) |
| `nom` | TEXT | oui | — | TEXT |
| `identifiant_externe` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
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
| `geom_reference` | BLOB | oui | — | LineString XY, EPSG:2154 |
| `geom_riviere_signature` | TEXT | oui | — | TEXT |
| `revision_validation` | INTEGER | oui | 1 | 1 à l’insertion, +1 par revalidation explicite |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`digue_id`).

### `equipements_mesure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_id` | TEXT | oui | — | TEXT → types_equipement_mesure.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `cote_id` | TEXT | non | — | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | non | — | TEXT → positions.id (RESTRICT) |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `dimension_horizontale` | REAL | non | — | REAL |
| `dimension_verticale` | REAL | non | — | REAL |
| `geometry` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `valid` | INTEGER | non | — | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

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

- `RefMateriau:1` — Terre végétale
- `RefMateriau:10` — Remblais
- `RefMateriau:11` — Roche déversée
- `RefMateriau:12` — Roche appareillée
- `RefMateriau:13` — Roche bétonnée
- `RefMateriau:14` — Lit naturel du fossé
- `RefMateriau:15` — Tout Venant Brut
- `RefMateriau:16` — Concassé 0.80 mm
- `RefMateriau:17` — Déchets de carrière en 0/400mm
- `RefMateriau:18` — Moellons
- `RefMateriau:19` — Plaques de béton jointives
- `RefMateriau:2` — Graviers (concassé 0.33 mm)
- `RefMateriau:21` — Pavés
- `RefMateriau:22` — Sables
- `RefMateriau:23` — Limons
- `RefMateriau:24` — Limons et sables
- `RefMateriau:25` — Silts
- `RefMateriau:26` — Géomembrane
- `RefMateriau:27` — Géotextile
- `RefMateriau:28` — Dé bétonné
- `RefMateriau:29` — Galets 0/100 mm
- `RefMateriau:3` — Pierres Maçonnées
- `RefMateriau:30` — Panneaux JK
- `RefMateriau:31` — Fraisat recyclé
- `RefMateriau:32` — Grillage
- `RefMateriau:33` — Tuyau drain
- `RefMateriau:34` — Schiste 0/100 mm
- `RefMateriau:35` — Bentonite-ciment
- `RefMateriau:36` — Végétalisé, enherbé
- `RefMateriau:37` — Végétalisé, arbustif
- `RefMateriau:38` — Végétalisé, boisé
- `RefMateriau:39` — Argile
- `RefMateriau:4` — Pierres Sèches
- `RefMateriau:40` — Matériau drainant
- `RefMateriau:5` — Béton
- `RefMateriau:6` — Bois
- `RefMateriau:7` — Revêtement végétalisé
- `RefMateriau:8` — Acier
- `RefMateriau:9` — Enrobé
- `RefMateriau:99` — Indéfini

### `mobilier`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `type_id` | TEXT | oui | — | TEXT → types_mobilier.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | oui | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `natures_structure`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefNature:1` — Absence de revêtement
- `RefNature:10` — Ouvrage parafouille
- `RefNature:11` — Fossé (ou contre-fossé) côté terre en pied de digue
- `RefNature:12` — Fondation meuble
- `RefNature:13` — Fondation rocheuse
- `RefNature:14` — Zone urbanisée
- `RefNature:15` — Corps de digue
- `RefNature:16` — Perré
- `RefNature:17` — Remblai
- `RefNature:18` — Paroi étanche
- `RefNature:19` — Zone de dissipation (déversoir)
- `RefNature:2` — Revêtement
- `RefNature:20` — Seuil (déversoir)
- `RefNature:21` — Dispositif fusible (déversoir)
- `RefNature:3` — Palplanche
- `RefNature:4` — Pieux
- `RefNature:5` — Ouvrage de revanche
- `RefNature:6` — Mur de soutènement
- `RefNature:7` — Déversoir
- `RefNature:8` — Gabion
- `RefNature:9` — Enrochement
- `RefNature:99` — Indéfini

### `observations`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `desordre_id` | TEXT | non | — | TEXT → desordres.id (RESTRICT) |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `mobilier_id` | TEXT | non | — | TEXT → mobilier.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `urgence_id` | TEXT | non | — | TEXT → urgences.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `date_observation` | TEXT | oui | — | Date ISO AAAA-MM-JJ |
| `evolution` | TEXT | non | — | TEXT |
| `suite` | TEXT | non | — | TEXT |
| `suite_apporter_id` | TEXT | non | — | TEXT → suites_apporter.id (RESTRICT) |
| `nombre_desordres` | INTEGER | non | — | INTEGER |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `observateur` | TEXT | non | — | TEXT |

### `ouvrages_hydrauliques`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_id` | TEXT | non | — | TEXT → types_ouvrage_hydraulique.id (RESTRICT) |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `valid` | INTEGER | non | — | INTEGER |
| `longueur` | REAL | non | — | REAL |
| `largeur_max` | REAL | non | — | REAL |
| `hauteur` | REAL | non | — | REAL |
| `annee_construction` | INTEGER | non | — | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `ouvrages_hydrauliques__objets_lies`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `ouvrage_hydraulique_id` | TEXT | oui | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `autre_ouvrage_hydraulique_id` | TEXT | non | — | TEXT → ouvrages_hydrauliques.id (RESTRICT) |
| `ouvrage_particulier_id` | TEXT | non | — | TEXT → ouvrages_particuliers.id (RESTRICT) |
| `equipement_mesure_id` | TEXT | non | — | TEXT → equipements_mesure.id (RESTRICT) |
| `berge_id` | TEXT | non | — | TEXT → troncons.id (NO ACTION) |
| `berge_id_type` | TEXT | non | — | Colonne calculée par la base → troncons.type_troncon_id (NO ACTION) |
| `digue_id` | TEXT | non | — | TEXT → digues.id (RESTRICT) |

### `ouvrages_particuliers`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `type_id` | TEXT | non | — | TEXT → types_ouvrage_particulier.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `photos`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `observation_id` | TEXT | oui | — | TEXT → observations.id (RESTRICT) |
| `date_photo` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `designation` | TEXT | non | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `storage_key` | TEXT | non | — | Clé ou chemin photographique relatif, texte |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `photographe` | TEXT | non | — | TEXT |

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
- `RefPosition:12` — Talus/Risberme/Pied de digue
- `RefPosition:13` — Coursier
- `RefPosition:14` — Pied de Coursier
- `RefPosition:15` — Fossé
- `RefPosition:3` — Pied de digue
- `RefPosition:4` — Talus risberme
- `RefPosition:5` — Sommet risberme
- `RefPosition:6` — Talus digue
- `RefPosition:7` — Plusieurs parties de la digue
- `RefPosition:8` — Crête
- `RefPosition:9` — Hors de la digue
- `RefPosition:99` — Indéfini

### `prestataires`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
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
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `mobilier_id` | TEXT | non | — | TEXT → mobilier.id (RESTRICT) |
| `cheminement_id` | TEXT | non | — | TEXT → cheminements.id (RESTRICT) |
| `vegetation_id` | TEXT | non | — | TEXT → vegetation.id (RESTRICT) |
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
| `geom` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `technicien_id` | TEXT | oui | — | TEXT → techniciens.id (RESTRICT) |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |
| `controle_rattachement` | TEXT | non | — | Colonne calculée par la base → prestations.id (NO ACTION) |
| `nombre_points` | INTEGER | non | — | INTEGER |
| `longueur_m` | REAL | non | — | REAL |
| `surface_m2` | REAL | non | — | REAL |
| `surface_ha` | REAL | non | — | Colonne calculée par la base |
| `type_geometrie` | TEXT | non | — | TEXT |
| `type_geometrie_postgis` | TEXT | non | — | TEXT |
| `possede_geometrie` | INTEGER | oui | false | INTEGER |
| `origine_mesures` | TEXT | oui | 'Aucune géométrie' | TEXT |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |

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
| `nom` | TEXT | oui | — | TEXT |
| `geom` | BLOB | oui | — | MultiPolygon XY, EPSG:2154 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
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
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`code`) et (`libelle`).

Valeurs distribuées

- `421801d8-30be-4a5a-8e18-cb2b9ac0ea37` — Terminé
- `58554fd0-fcc2-45b6-aa19-cc4a897af3fb` — Planifié
- `9ee713ca-13a1-4358-b5d8-fa79627fc256` — En cours
- `fdd48590-aace-4693-946e-80c1f4d8693f` — Annulé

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
| `libelle` | TEXT | oui | — | TEXT |
| `commentaire` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |
| `population_protegee` | INTEGER | non | — | INTEGER |
| `classement` | TEXT | non | — | TEXT |
| `niveau_protection` | TEXT | non | — | TEXT |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

### `techniciens`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `nom` | TEXT | oui | — | TEXT |
| `prenom` | TEXT | non | — | TEXT |
| `login` | TEXT | non | — | TEXT |
| `actif` | INTEGER | oui | true | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`login`).

### `troncons`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `type_troncon_id` | TEXT | oui | — | TEXT → types_troncon.id (RESTRICT) |
| `digue_id` | TEXT | oui | — | TEXT → digues.id (RESTRICT) |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `commentaire` | TEXT | non | — | TEXT |
| `designation` | TEXT | non | — | TEXT |
| `type_rive_id` | TEXT | non | — | TEXT → rives.id (RESTRICT) |
| `typologie_troncon_id` | TEXT | non | — | TEXT → typologies_troncon.id (RESTRICT) |
| `geometry` | BLOB | non | — | Geometry XY, EPSG:2154 |
| `geometry_reperage` | BLOB | non | — | LineString XY, EPSG:2154 |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `source_id` | TEXT | non | — | TEXT → sources_information.id (RESTRICT) |
| `cote_id` | TEXT | non | — | TEXT → cotes.id (RESTRICT) |
| `position_id` | TEXT | non | — | TEXT → positions.id (RESTRICT) |
| `fonction_id` | TEXT | non | — | TEXT → fonctions_structure.id (RESTRICT) |
| `fonction_haut_id` | TEXT | non | — | TEXT → fonctions_structure.id (RESTRICT) |
| `fonction_bas_id` | TEXT | non | — | TEXT → fonctions_structure.id (RESTRICT) |
| `nature_id` | TEXT | non | — | TEXT → natures_structure.id (RESTRICT) |
| `nature_haut_id` | TEXT | non | — | TEXT → natures_structure.id (RESTRICT) |
| `nature_bas_id` | TEXT | non | — | TEXT → natures_structure.id (RESTRICT) |
| `materiau_id` | TEXT | non | — | TEXT → materiaux_structure.id (RESTRICT) |
| `materiau_haut_id` | TEXT | non | — | TEXT → materiaux_structure.id (RESTRICT) |
| `materiau_bas_id` | TEXT | non | — | TEXT → materiaux_structure.id (RESTRICT) |
| `num_couche` | INTEGER | non | — | INTEGER |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

Unicité supplémentaire sur (`id, type_troncon_id`).

### `types_cheminement`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `AUT` — Autre cheminement
- `CAC` — Chemin d'accès technique
- `CAL` — Cale
- `CHE` — Voie sur digue
- `ESC` — Escalier d'accès
- `IND` — Cheminement indéfini
- `PAS` — Passage à gué
- `PNT` — Pont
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

### `types_mobilier`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `AUT` — Autre mobilier
- `BAR` — Barrière / chaîne
- `BOR` — Borne de voirie
- `CLO` — Clôture
- `IND` — Mobilier indéfini
- `MOU` — Monument
- `MRE` — Mobilier récréatif
- `OBS` — Ouvrage d’obstruction du passage
- `PAN` — Panneau
- `PON` — Ponton
- `POR` — Portail
- `SOB` — Socle

### `types_ouvrage_hydraulique`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | oui | — | TEXT |
| `abrege` | TEXT | oui | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |

Unicité supplémentaire sur (`abrege`) et (`code`).

Valeurs distribuées

- `AUT` — Autre ouvrage hydraulique
- `BBN` — Barbacane
- `CLA` — Clapet
- `DEV` — Déversoir
- `DVS` — Déversoir de sécurité
- `EXR` — Exutoire
- `FOD` — Fosse de décantation
- `IND` — Ouvrage hydraulique indéfini
- `OUVRAGE_HYDRAULIQUE` — Ouvrage hydraulique
- `PAF` — Porte à flot
- `PAS` — Passe à poissons
- `PDL` — Plage de dépôt
- `POS` — Poste de refoulement
- `PRISE_D_EAU` — Prise d'eau
- `SIH` — Siphon
- `SLT` — Seuil de lit
- `STP` — Station de pompage
- `TTB` — Tête de buse
- `TVI` — Tour de vidange
- `VAN` — Vanne
- `VBT` — Ouverture batardable

### `types_ouvrage_particulier`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `code` | TEXT | non | — | TEXT |
| `libelle` | TEXT | oui | — | TEXT |
| `designation` | TEXT | non | — | TEXT |

Unicité supplémentaire sur (`code`).

Valeurs distribuées

- `RefOuvrageParticulier:10` — Ouvrage indéfini
- `RefOuvrageParticulier:11` — Monument (calvaire, monument aux morts, statue, ...)
- `RefOuvrageParticulier:12` — Borne PK
- `RefOuvrageParticulier:14` — Socle en béton
- `RefOuvrageParticulier:15` — Borne réseau d'eau
- `RefOuvrageParticulier:17` — Passe à poissons
- `RefOuvrageParticulier:19` — Ouvrage d'alimentation de CIC
- `RefOuvrageParticulier:2` — Bâtiment encastré ou très proche de la digue
- `RefOuvrageParticulier:20` — Mobilier à usage récréatif
- `RefOuvrageParticulier:21` — Panneau d'alerte
- `RefOuvrageParticulier:3` — Escalier
- `RefOuvrageParticulier:4` — Cave encastrée dans la digue
- `RefOuvrageParticulier:6` — Clôture privée (mur barbelé, grillage) encastrée dans la digue
- `RefOuvrageParticulier:7` — Ponton pour embarcation
- `RefOuvrageParticulier:8` — Panneau d'information divers (EDF...)
- `RefOuvrageParticulier:99` — Indéfini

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

### `types_troncon`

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
- `RISBERME` — Risberme
- `TALUS` — Talus
- `TALUS_RISBERME` — Talus de risberme

### `typologies_troncon`

| Champ | Type SQLite | Obligatoire | Défaut | Domaine ou clé |
| --- | --- | --- | --- | --- |
| `id` | TEXT | oui | — | Clé primaire, TEXT |
| `designation` | TEXT | non | — | TEXT |
| `abrege` | TEXT | non | — | TEXT |
| `libelle` | TEXT | non | — | TEXT |

Valeurs distribuées

- `RefTypologieTroncon:1` — Terre
- `RefTypologieTroncon:2` — Terre – enrochement
- `RefTypologieTroncon:3` — Palplanche
- `RefTypologieTroncon:4` — Génie-Civil
- `RefTypologieTroncon:99` — Autre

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
| `id` | TEXT | oui | lower(CreateUUID()) | Clé primaire, TEXT |
| `designation` | TEXT | oui | — | TEXT |
| `famille_vegetation` | TEXT | oui | — | TEXT → familles_vegetation.id (RESTRICT) |
| `commentaire` | TEXT | non | — | TEXT |
| `date_debut` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `date_fin` | TEXT | non | — | Date ISO AAAA-MM-JJ |
| `geometry` | BLOB | oui | — | Geometry XY, EPSG:2154 |
| `troncon_id` | TEXT | non | — | TEXT → troncons.id (RESTRICT) |
| `ah_ouvrage_id` | TEXT | non | — | TEXT → ah_ouvrage.id (RESTRICT) |
| `site_terrestre_id` | TEXT | non | — | TEXT → sites_terrestres.id (RESTRICT) |
| `ah_stockage_id` | TEXT | non | — | TEXT → ah_stockage.id (RESTRICT) |
| `ah_section_id` | TEXT | non | — | TEXT → ah_sections.id (RESTRICT) |
| `valid` | INTEGER | oui | false | INTEGER |
| `version` | INTEGER | oui | 1 | Révision entière de 1 à 9 007 199 254 740 991 |
| `cree_le` | TEXT | oui | strftime('%Y-%m-%dT%H:%M:%f000+00:00','now') | Horodatage avec décalage UTC |
| `modifie_par` | TEXT | non | — | Auteur fourni par la connexion locale |
| `date_modification` | TEXT | non | — | Horodatage avec décalage UTC |

## Six vues métier

### `prestations_carte`

`id`, `intitule`, `type_prestation_id`, `prestataire_id`, `statut_id`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `photo_1`, `photo_1_commentaire`, `photo_2`, `photo_2_commentaire`, `geom`, `date_modification`, `modifie_par`, `technicien_id`, `position`, `rive`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `troncon_id`, `mobilier_id`, `cheminement_id`, `vegetation_id`, `nombre_points`, `longueur_m`, `surface_m2`, `surface_ha`, `type_geometrie`, `type_geometrie_postgis`, `possede_geometrie`, `origine_mesures`, `ah_section_id`.

### `prestations_fiches`

`id`, `intitule`, `type_prestation`, `prestataire`, `statut`, `technicien`, `date_debut`, `date_fin`, `quantite`, `unite`, `description`, `photo_1`, `photo_1_commentaire`, `photo_2`, `photo_2_commentaire`, `type_prestation_id`, `prestataire_id`, `statut_id`, `technicien_id`, `date_modification`, `type_geometrie`, `type_geometrie_postgis`, `possede_geometrie`, `longueur_m`, `surface_m2`, `surface_ha`, `modifie_par`, `position`, `rive`, `cours_eau_id`, `digue_id`, `ah_stockage_id`, `ah_ouvrage_id`, `site_terrestre_id`, `troncon_id`, `mobilier_id`, `cheminement_id`, `vegetation_id`, `nombre_points`, `origine_mesures`, `ah_section_id`.

### `digues_carte`

`id`, `digue_id`, `digue_nom`, `riviere_id`, `riviere_nom`, `rive`, `debut_fraction`, `fin_fraction`, `geom`, `etat_referentiel`.

### `ah_sections_carte`

`id`, `ah_id`, `cours_eau_id`, `debut_fraction`, `fin_fraction`, `geom_reference`, `geom_cours_eau_signature`, `revision_validation`, `valide_par`, `date_validation`, `commentaire`, `modifie_par`, `date_modification`, `geom`, `signature_conforme`, `cours_eau_qualifie`, `etat_reference`.

### `prestations__ah`

`id`, `prestation_id`, `ah_id`.

### `prestations__sites_terrestres`

`id`, `prestation_id`, `site_terrestre_id`.

## Projections QGIS

Les 17 vues `qgis_*` ajoutent un FID entier issu du ROWID de la table source. La table vide `_qgis_types` fournit les types géométriques aux vues par dimension. Les UUID restent les clés métier et les champs des relations.
