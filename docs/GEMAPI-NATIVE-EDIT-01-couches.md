# Matrice des 67 couches du projet Montagny

Mesures sur des copies ouvertes dans QGIS 3.44.15. Chaque paire donne la valeur 0.9.2 puis 0.9.3. Les capacités C (ajout), A (attributs), G (géométrie), S (suppression) et T (transaction) sont celles annoncées par le fournisseur. Les opérations réellement enregistrées figurent dans le [rapport de qualification](GEMAPI-NATIVE-EDIT-01.md). Les couches vectorielles utilisent SpatiaLite. OSM utilise le fournisseur WMS/XYZ.

| Couche | Source initiale → cible | Nature cible | WKB cible | readOnly | Capacités | Formulaire cible | Actions | Relations |
|---|---|---|---|---|---|---|---:|---:|
| OSM Standard | OSM XYZ | fond | raster | — | — | — | 0 | 0 |
| ah_sections_carte | qgis_ah_sections_carte → ah_sections | table physique | LineString | 1 → 0 | — → CAGST | organisé | 4 | 14 |
| ah | ah | table physique | NoGeometry | 0 | CAST | organisé | 1 | 5 |
| ah_ouvrage | ah_ouvrage | table physique | LineString | 0 | CAGST | organisé | 2 | 14 |
| ah_stockage | ah_stockage | table physique | Polygon | 0 | CAGST | organisé | 2 | 13 |
| Communes | communes | table physique | MultiPolygon | 0 | CAGST | généré | 0 | 0 |
| Cours d'eau | cours_eau | table physique | MultiLineString | 0 | CAGST | organisé | 0 | 6 |
| Tracés propres des digues | qgis_digues_carte → digues | table physique | LineString | 1 → 0 | — → CAGST | organisé | 5 | 16 |
| prestataires | prestataires | table physique | NoGeometry | 0 | CAST | généré | 0 | 4 |
| prestations-lignes | qgis_prestations_carte_lignes | vue cartographique | MultiLineString | 1 | — | organisé | 1 | 17 |
| prestations-polygones | qgis_prestations_carte_polygones | vue cartographique | MultiPolygon | 1 | — | organisé | 1 | 17 |
| prestations__ah | qgis_prestations__ah | vue calculée | NoGeometry | 1 | — | généré | 0 | 2 |
| prestations__sites_terrestres | qgis_prestations__sites_terrestres | vue calculée | NoGeometry | 1 | — | généré | 0 | 2 |
| prestations-points | qgis_prestations_carte_points | vue cartographique | MultiPoint | 1 | — | organisé | 1 | 17 |
| prestations_fiches | qgis_prestations_fiches | vue calculée | NoGeometry | 1 | — | organisé | 0 | 19 |
| sites_terrestres | sites_terrestres | table physique | MultiPolygon | 0 | CAGST | organisé | 2 | 16 |
| statuts_prestations | statuts_prestations | référentiel | NoGeometry | 0 | CAST | généré | 0 | 4 |
| techniciens | techniciens | table physique | NoGeometry | 0 | CAST | généré | 0 | 4 |
| types_prestations | types_prestations | référentiel | NoGeometry | 0 | CAST | généré | 0 | 4 |
| Ouvrages particuliers (lignes) | qgis_ouvrages_particuliers_lignes → ouvrages_particuliers | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Cheminements (lignes) | qgis_cheminements_lignes → cheminements | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 12 |
| Végétation (lignes) | qgis_vegetation_lignes → vegetation | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Ouvrages particuliers (points) | qgis_ouvrages_particuliers_points → ouvrages_particuliers | table physique | MultiPoint | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Végétation (points) | qgis_vegetation_points → vegetation | table physique | MultiPoint | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Ouvrages particuliers (catalogue) | ouvrages_particuliers | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 12 |
| Végétation (catalogue) | vegetation | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 12 |
| Ouvrages particuliers (polygones) | qgis_ouvrages_particuliers_polygones → ouvrages_particuliers | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Végétation (polygones) | qgis_vegetation_polygones → vegetation | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 2 |
| Systèmes d’endiguement | systemes | table physique | NoGeometry | 0 | CAST | organisé | 0 | 1 |
| Contour administratif | contour_administratif | table physique | MultiPolygon | 0 | CAGST | généré | 0 | 0 |
| Bassin versant | bassin_hydrographique | table physique | MultiPolygon | 0 | CAGST | généré | 0 | 0 |
| Parties physiques (lignes) | qgis_parties_physiques_lignes → parties_physiques | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Parties physiques (polygones) | qgis_parties_physiques_polygones → parties_physiques | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Parties physiques (catalogue) | parties_physiques | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 15 |
| Structures constitutives (lignes) | qgis_structures_constitutives_lignes → structures_constitutives | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Structures constitutives (polygones) | qgis_structures_constitutives_polygones → structures_constitutives | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Structures constitutives (catalogue) | structures_constitutives | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 16 |
| Ouvrages hydrauliques (points) | qgis_ouvrages_hydrauliques_points → ouvrages_hydrauliques | table physique | MultiPoint | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Ouvrages hydrauliques (lignes) | qgis_ouvrages_hydrauliques_lignes → ouvrages_hydrauliques | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Ouvrages hydrauliques (polygones) | qgis_ouvrages_hydrauliques_polygones → ouvrages_hydrauliques | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Ouvrages hydrauliques (catalogue) | ouvrages_hydrauliques | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 11 |
| Équipements de mesure (points) | qgis_equipements_mesure_points → equipements_mesure | table physique | MultiPoint | 1 → 0 | — → CAGST | organisé | 2 | 14 |
| Désordres (points) | qgis_desordres_points → desordres | table physique | MultiPoint | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Désordres (lignes) | qgis_desordres_lignes → desordres | table physique | MultiLineString | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Désordres (polygones) | qgis_desordres_polygones → desordres | table physique | MultiPolygon | 1 → 0 | — → CAGST | organisé | 2 | 1 |
| Désordres (catalogue) | desordres | catalogue physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 18 |
| Tronçons virtuels | qgis_troncons_virtuels_carte | vue calculée | LineString | 1 | — | généré | 1 | 1 |
| Observations | observations | table physique | NoGeometry | 1 → 0 | CAST | organisé | 2 | 32 |
| Photos des observations | photos | table physique | NoGeometry | 1 → 0 | CAST | organisé | 1 | 1 |
| Categories desordre | categories_desordre | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Cotes | cotes | référentiel | NoGeometry | 1 | CAST | généré | 0 | 4 |
| Familles vegetation | familles_vegetation | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Fonctions structure | fonctions_structure | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Materiaux structure | materiaux_structure | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Positions | positions | référentiel | NoGeometry | 1 | CAST | généré | 0 | 4 |
| Rives | rives | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Sources information | sources_information | référentiel | NoGeometry | 1 | CAST | généré | 0 | 4 |
| Suites apporter | suites_apporter | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types cheminement | types_cheminement | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types desordre | types_desordre | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types equipement mesure | types_equipement_mesure | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types ouvrage hydraulique | types_ouvrage_hydraulique | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types ouvrage particulier | types_ouvrage_particulier | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types partie physique | types_partie_physique | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Types structure | types_structure | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Typologies troncon | typologies_troncon | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |
| Urgences | urgences | référentiel | NoGeometry | 1 | CAST | généré | 0 | 1 |

## Actions, filtres et relations par couche

Les identifiants ci-dessous sont ceux du QGZ cible. Le [dictionnaire par table](../model/dictionnaire.md) donne les clés, la nullabilité et les contraintes métier de chaque source physique. Les vues des prestations présentent les captures historiques. La ligne des tronçons virtuels est dérivée des bornes métriques.

### OSM Standard

Contraintes. Fond de plan raster distant.

Formulaire initial —. Actions Python initiales et finales : aucune.

Relations : aucune.

### ah_sections_carte

Contraintes. Tracé propre et aménagement obligatoires. Champs SQL obligatoires sans défaut : `ah_id`, `valide_par`.

Formulaire initial tablayout. Actions Python initiales et finales : Modifier la section…, Supprimer la section…, Signaler un désordre…, Consigner une visite….

Relations : `ah05_carte_ah`, `hydro_assoc_section_prestations_lignes`, `hydro_assoc_section_prestations_polygones`, `hydro_assoc_section_prestations_points`, `hydro_assoc_section_prestations_fiches`, `parties_physiques__ah_section_id`, `structures_constitutives__ah_section_id`, `ouvrages_particuliers__ah_section_id`, `ouvrages_hydrauliques__ah_section_id`, `equipements_mesure__ah_section_id`, `cheminements__ah_section_id`, `vegetation__ah_section_id`, `desordres__ah_section_id`, `observations__ah_section_id`.

### ah

Contraintes. Champs SQL obligatoires sans défaut : `nom`.

Formulaire initial tablayout. Actions Python initiales et finales : Créer une section manuelle….

Relations : `ah05_carte_ah`, `ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestation_ah_id_ah_fbc320e_id`, `fk_901_ah_cours_eau`.

### ah_ouvrage

Contraintes. Champs SQL obligatoires sans défaut : `ah_id`.

Formulaire initial tablayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestation_ah_ouvrage_id_ah_ouvrage_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `parties_physiques__ah_ouvrage_id`, `structures_constitutives__ah_ouvrage_id`, `ouvrages_particuliers__ah_ouvrage_id`, `ouvrages_hydrauliques__ah_ouvrage_id`, `equipements_mesure__ah_ouvrage_id`, `cheminements__ah_ouvrage_id`, `vegetation__ah_ouvrage_id`, `desordres__ah_ouvrage_id`, `observations__ah_ouvrage_id`.

### ah_stockage

Contraintes. Champs SQL obligatoires sans défaut : `ah_id`, `nom`.

Formulaire initial tablayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestation_ah_stockage_id_ah_stockag_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `structures_constitutives__ah_stockage_id`, `ouvrages_particuliers__ah_stockage_id`, `ouvrages_hydrauliques__ah_stockage_id`, `equipements_mesure__ah_stockage_id`, `cheminements__ah_stockage_id`, `vegetation__ah_stockage_id`, `desordres__ah_stockage_id`, `observations__ah_stockage_id`.

### Communes

Contraintes. Champs SQL obligatoires sans défaut : `insee`, `nom`.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : aucune.

### Cours d'eau

Contraintes. Les champs calculés de qualification dépendent de la géométrie et du sens. Champs SQL obligatoires sans défaut : `nom`, `source`.

Formulaire initial tablayout. Actions Python initiales et finales : aucune.

Relations : `prestation_cours_eau_id_cours_eau__id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `fk_901_ah_cours_eau`, `fk_901_qgis_digues_carte_cours_eau`.

### Tracés propres des digues

Contraintes. Ligne orientée de longueur positive. Le tracé doit rester cohérent avec les intervalles existants. Champs SQL obligatoires sans défaut : `systeme_endiguement_id`, `nom`.

Formulaire initial tablayout. Actions Python initiales et finales : Modifier la digue…, Supprimer la digue…, Signaler un désordre…, Consigner une visite…, Éditer le tracé et les tronçons virtuels….

Relations : `prestation_digue_id_digues_3a5_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `digues_systeme_endiguement`, `parties_physiques__digue_id`, `structures_constitutives__digue_id`, `ouvrages_particuliers__digue_id`, `ouvrages_hydrauliques__digue_id`, `equipements_mesure__digue_id`, `cheminements__digue_id`, `vegetation__digue_id`, `desordres__digue_id`, `observations__digue_id`, `troncons_virtuels__digue_id`, `fk_901_qgis_digues_carte_cours_eau`.

### prestataires

Contraintes. Champs SQL obligatoires sans défaut : `nom`.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `qgis_prestations_fiches__prestataire_id`.

### prestations-lignes

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial tablayout. Actions Python initiales et finales : Modifier cette prestation.

Relations : `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `hydro_assoc_section_prestations_lignes`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cheminement_id_cheminements_catalogue_gemapi`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_vegetation_id_vegetation_catalogue_gemapi`, `qgis_prestations_carte_lignes__equipement_mesure_id`, `qgis_prestations_carte_lignes__ouvrage_hydraulique_id`, `qgis_prestations_carte_lignes__structure_id`, `qgis_prestations_carte_lignes__partie_physique_id`.

### prestations-polygones

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial tablayout. Actions Python initiales et finales : Modifier cette prestation.

Relations : `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `hydro_assoc_section_prestations_polygones`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cheminement_id_cheminements_catalogue_gemapi`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_vegetation_id_vegetation_catalogue_gemapi`, `qgis_prestations_carte_polygones__equipement_mesure_id`, `qgis_prestations_carte_polygones__ouvrage_hydraulique_id`, `qgis_prestations_carte_polygones__structure_id`, `qgis_prestations_carte_polygones__partie_physique_id`.

### prestations__ah

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestation_ah_id_ah_fbc320e_id`, `prestation_prestation_id_prestation_id_1`.

### prestations__sites_terrestres

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestation_prestation_id_prestation_id`, `prestation_site_terrestre_id_sites_terr_id`.

### prestations-points

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial tablayout. Actions Python initiales et finales : Modifier cette prestation.

Relations : `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `hydro_assoc_section_prestations_points`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cheminement_id_cheminements_catalogue_gemapi`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_vegetation_id_vegetation_catalogue_gemapi`, `qgis_prestations_carte_points__equipement_mesure_id`, `qgis_prestations_carte_points__ouvrage_hydraulique_id`, `qgis_prestations_carte_points__structure_id`, `qgis_prestations_carte_points__partie_physique_id`.

### prestations_fiches

Contraintes. Projection des prestations enregistrées. Les emprises, mesures et rattachements sont gérés par la fiche métier.

Formulaire initial tablayout. Actions Python initiales et finales : aucune.

Relations : `prestation_ah_ouvrage_id_ah_ouvrage_id`, `prestation_ah_stockage_id_ah_stockag_id`, `prestation_cours_eau_id_cours_eau__id`, `prestation_digue_id_digues_3a5_id`, `prestation_prestation_id_prestation_id`, `prestation_prestation_id_prestation_id_1`, `prestation_site_terrestre_id_sites_terr_id_1`, `hydro_assoc_section_prestations_fiches`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_cheminement_id_cheminements_catalogue_gemapi`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_vegetation_id_vegetation_catalogue_gemapi`, `qgis_prestations_fiches__equipement_mesure_id`, `qgis_prestations_fiches__ouvrage_hydraulique_id`, `qgis_prestations_fiches__structure_id`, `qgis_prestations_fiches__technicien_id`, `qgis_prestations_fiches__statut_id`, `qgis_prestations_fiches__prestataire_id`, `qgis_prestations_fiches__type_prestation_id`, `qgis_prestations_fiches__partie_physique_id`.

### sites_terrestres

Contraintes. Champs SQL obligatoires sans défaut : `nom`.

Formulaire initial tablayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `prestation_site_terrestre_id_sites_terr_id`, `prestation_site_terrestre_id_sites_terr_id_1`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id`, `ouvrages_particuliers_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `cheminements_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `vegetation_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `ouvrages_particuliers_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `vegetation_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `ouvrages_particuliers_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `vegetation_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `ouvrages_particuliers_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `vegetation_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `desordres__site_terrestre_id`, `observations__site_terrestre_id`.

### statuts_prestations

Contraintes. Champs SQL obligatoires sans défaut : `code`, `libelle`.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id`, `qgis_prestations_fiches__statut_id`.

### techniciens

Contraintes. Champs SQL obligatoires sans défaut : `nom`.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id`, `qgis_prestations_fiches__technicien_id`.

### types_prestations

Contraintes. Champs SQL obligatoires sans défaut : `categorie_id`, `code`, `libelle`.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id`, `qgis_prestations_fiches__type_prestation_id`.

### Ouvrages particuliers (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée. Autonomie autorisée ou un seul support.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ouvrages_particuliers_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__ouvrage_particulier_id_geom_lignes`.

Filtre initial → cible : `ST_Dimension(geometry)=1` → `geom_lignes IS NOT NULL`.

### Cheminements (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `designation`, `type_cheminement_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `cheminements_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cheminement_id_cheminements_catalogue_gemapi`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cheminement_id_cheminements_catalogue_gemapi`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cheminement_id_cheminements_catalogue_gemapi`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_cheminement_id_cheminements_catalogue_gemapi`, `cheminements__digue_id`, `cheminements__ah_section_id`, `cheminements__ah_stockage_id`, `cheminements__ah_ouvrage_id`, `cheminements__type_cheminement_id`, `desordres__cheminement_id`, `observations__cheminement_id`.

Filtre initial → cible : `ST_Dimension(geometry)=1` → `geom_lignes IS NOT NULL`.

### Végétation (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `designation`, `famille_vegetation`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `vegetation_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__vegetation_id_geom_lignes`.

Filtre initial → cible : `ST_Dimension(geometry)=1` → `geom_lignes IS NOT NULL`.

### Ouvrages particuliers (points)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée. Autonomie autorisée ou un seul support.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ouvrages_particuliers_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__ouvrage_particulier_id_geom_points`.

Filtre initial → cible : `ST_Dimension(geometry)=0` → `geom_points IS NOT NULL`.

### Végétation (points)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `designation`, `famille_vegetation`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `vegetation_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__vegetation_id_geom_points`.

Filtre initial → cible : `ST_Dimension(geometry)=0` → `geom_points IS NOT NULL`.

### Ouvrages particuliers (catalogue)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée. Autonomie autorisée ou un seul support.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ouvrages_particuliers_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_ouvrage_particulier_id_ouvrages_particuliers_catalogue_gemapi`, `ouvrages_particuliers__ah_section_id`, `ouvrages_particuliers__ah_stockage_id`, `ouvrages_particuliers__ah_ouvrage_id`, `ouvrages_particuliers__digue_id`, `ouvrages_particuliers__type_id`, `desordres__ouvrage_particulier_id`, `observations__ouvrage_particulier_id`.

### Végétation (catalogue)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `designation`, `famille_vegetation`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `vegetation_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_vegetation_id_vegetation_catalogue_gemapi`, `prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_vegetation_id_vegetation_catalogue_gemapi`, `prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_vegetation_id_vegetation_catalogue_gemapi`, `prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_vegetation_id_vegetation_catalogue_gemapi`, `vegetation__digue_id`, `vegetation__ah_section_id`, `vegetation__ah_stockage_id`, `vegetation__ah_ouvrage_id`, `vegetation__famille_vegetation`, `desordres__vegetation_id`, `observations__vegetation_id`.

### Ouvrages particuliers (polygones)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée. Autonomie autorisée ou un seul support.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ouvrages_particuliers_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__ouvrage_particulier_id_geom_polygones`.

Filtre initial → cible : `ST_Dimension(geometry)=2` → `geom_polygones IS NOT NULL`.

### Végétation (polygones)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `designation`, `famille_vegetation`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `vegetation_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4`, `observations__vegetation_id_geom_polygones`.

Filtre initial → cible : `ST_Dimension(geometry)=2` → `geom_polygones IS NOT NULL`.

### Systèmes d’endiguement

Contraintes. Champs SQL obligatoires sans défaut : `libelle`.

Formulaire initial tablayout. Actions Python initiales et finales : aucune.

Relations : `digues_systeme_endiguement`.

### Contour administratif

Contraintes. Une seule ligne, id = 1.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : aucune.

### Bassin versant

Contraintes. Une seule ligne, id = 1.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : aucune.

### Parties physiques (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_partie_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__partie_physique_id_geom_lignes`.

Filtre initial → cible : aucun → `geom_lignes IS NOT NULL`.

### Parties physiques (polygones)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_partie_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__partie_physique_id_geom_polygones`.

Filtre initial → cible : aucun → `geom_polygones IS NOT NULL`.

### Parties physiques (catalogue)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_partie_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `parties_physiques__ah_section_id`, `parties_physiques__ah_ouvrage_id`, `parties_physiques__position_id`, `parties_physiques__cote_id`, `parties_physiques__source_id`, `parties_physiques__typologie_troncon_id`, `parties_physiques__type_rive_id`, `parties_physiques__digue_id`, `parties_physiques__type_partie_id`, `desordres__partie_physique_id`, `observations__partie_physique_id`, `qgis_prestations_fiches__partie_physique_id`, `qgis_prestations_carte_points__partie_physique_id`, `qgis_prestations_carte_lignes__partie_physique_id`, `qgis_prestations_carte_polygones__partie_physique_id`.

### Structures constitutives (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_structure_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__structure_id_geom_lignes`.

Filtre initial → cible : aucun → `geom_lignes IS NOT NULL`.

### Structures constitutives (polygones)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_structure_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__structure_id_geom_polygones`.

Filtre initial → cible : aucun → `geom_polygones IS NOT NULL`.

### Structures constitutives (catalogue)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier. Champs SQL obligatoires sans défaut : `type_structure_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `structures_constitutives__ah_section_id`, `structures_constitutives__ah_stockage_id`, `structures_constitutives__ah_ouvrage_id`, `structures_constitutives__digue_id`, `structures_constitutives__type_structure_id`, `structures_constitutives__source_id`, `structures_constitutives__cote_id`, `structures_constitutives__position_id`, `structures_constitutives__materiau_id`, `structures_constitutives__fonction_id`, `desordres__structure_id`, `observations__structure_id`, `qgis_prestations_fiches__structure_id`, `qgis_prestations_carte_points__structure_id`, `qgis_prestations_carte_lignes__structure_id`, `qgis_prestations_carte_polygones__structure_id`.

### Ouvrages hydrauliques (points)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__ouvrage_hydraulique_id_geom_points`.

Filtre initial → cible : aucun → `geom_points IS NOT NULL`.

### Ouvrages hydrauliques (lignes)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__ouvrage_hydraulique_id_geom_lignes`.

Filtre initial → cible : aucun → `geom_lignes IS NOT NULL`.

### Ouvrages hydrauliques (polygones)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `observations__ouvrage_hydraulique_id_geom_polygones`.

Filtre initial → cible : aucun → `geom_polygones IS NOT NULL`.

### Ouvrages hydrauliques (catalogue)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée.Support exclusif selon la matrice métier.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `ouvrages_hydrauliques__ah_section_id`, `ouvrages_hydrauliques__digue_id`, `ouvrages_hydrauliques__ah_stockage_id`, `ouvrages_hydrauliques__ah_ouvrage_id`, `ouvrages_hydrauliques__type_id`, `desordres__ouvrage_hydraulique_id`, `observations__ouvrage_hydraulique_id`, `qgis_prestations_fiches__ouvrage_hydraulique_id`, `qgis_prestations_carte_points__ouvrage_hydraulique_id`, `qgis_prestations_carte_lignes__ouvrage_hydraulique_id`, `qgis_prestations_carte_polygones__ouvrage_hydraulique_id`.

### Équipements de mesure (points)

Contraintes. Une géométrie valide et non vide dans exactement une dimension autorisée. Autonomie autorisée ou un seul support. Champs SQL obligatoires sans défaut : `type_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Signaler un désordre…, Consigner une visite….

Relations : `equipements_mesure__ah_section_id`, `equipements_mesure__ah_stockage_id`, `equipements_mesure__ah_ouvrage_id`, `equipements_mesure__digue_id`, `equipements_mesure__source_id`, `equipements_mesure__position_id`, `equipements_mesure__cote_id`, `equipements_mesure__type_id`, `desordres__equipement_mesure_id`, `observations__equipement_mesure_id`, `qgis_prestations_fiches__equipement_mesure_id`, `qgis_prestations_carte_points__equipement_mesure_id`, `qgis_prestations_carte_lignes__equipement_mesure_id`, `qgis_prestations_carte_polygones__equipement_mesure_id`.

Filtre initial → cible : aucun → `geom_points IS NOT NULL`.

### Désordres (points)

Contraintes. Une seule cible patrimoniale et une géométrie valide. Une géométrie valide et non vide dans exactement une dimension autorisée.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche…, Consigner une observation….

Relations : `observations__desordre_id_geom_points`.

Filtre initial → cible : aucun → `geom_points IS NOT NULL`.

### Désordres (lignes)

Contraintes. Une seule cible patrimoniale et une géométrie valide. Une géométrie valide et non vide dans exactement une dimension autorisée.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche…, Consigner une observation….

Relations : `observations__desordre_id_geom_lignes`.

Filtre initial → cible : aucun → `geom_lignes IS NOT NULL`.

### Désordres (polygones)

Contraintes. Une seule cible patrimoniale et une géométrie valide. Une géométrie valide et non vide dans exactement une dimension autorisée.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche…, Consigner une observation….

Relations : `observations__desordre_id_geom_polygones`.

Filtre initial → cible : aucun → `geom_polygones IS NOT NULL`.

### Désordres (catalogue)

Contraintes. Une seule cible patrimoniale et une géométrie valide. Une géométrie valide et non vide dans exactement une dimension autorisée.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche…, Consigner une observation….

Relations : `desordres__structure_id`, `desordres__vegetation_id`, `desordres__cheminement_id`, `desordres__source_id`, `desordres__position_id`, `desordres__cote_id`, `desordres__categorie_desordre_id`, `desordres__type_desordre_id`, `desordres__site_terrestre_id`, `desordres__ah_stockage_id`, `desordres__ah_section_id`, `desordres__ah_ouvrage_id`, `desordres__digue_id`, `desordres__partie_physique_id`, `desordres__ouvrage_particulier_id`, `desordres__ouvrage_hydraulique_id`, `desordres__equipement_mesure_id`, `observations__desordre_id`.

### Tronçons virtuels

Contraintes. Géométrie calculée sur le tracé de la digue ; édition des intervalles par la fiche.

Formulaire initial generatedlayout. Actions Python initiales et finales : Éditer le tracé et les tronçons virtuels….

Relations : `troncons_virtuels__digue_id`.

### Observations

Contraintes. Une seule cible parmi le désordre et les parents patrimoniaux. Champs SQL obligatoires sans défaut : `date_observation`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche…, Ajouter une photographie….

Relations : `observations__structure_id`, `observations__digue_id`, `observations__site_terrestre_id`, `observations__ah_section_id`, `observations__ah_stockage_id`, `observations__ah_ouvrage_id`, `observations__suite_apporter_id`, `observations__urgence_id`, `observations__ouvrage_particulier_id`, `observations__vegetation_id`, `observations__cheminement_id`, `observations__equipement_mesure_id`, `observations__ouvrage_hydraulique_id`, `observations__partie_physique_id`, `observations__desordre_id`, `photos__observation_id`, `observations__ouvrage_particulier_id_geom_lignes`, `observations__vegetation_id_geom_lignes`, `observations__ouvrage_particulier_id_geom_points`, `observations__vegetation_id_geom_points`, `observations__ouvrage_particulier_id_geom_polygones`, `observations__vegetation_id_geom_polygones`, `observations__partie_physique_id_geom_lignes`, `observations__partie_physique_id_geom_polygones`, `observations__structure_id_geom_lignes`, `observations__structure_id_geom_polygones`, `observations__ouvrage_hydraulique_id_geom_points`, `observations__ouvrage_hydraulique_id_geom_lignes`, `observations__ouvrage_hydraulique_id_geom_polygones`, `observations__desordre_id_geom_points`, `observations__desordre_id_geom_lignes`, `observations__desordre_id_geom_polygones`.

### Photos des observations

Contraintes. Référence relative, unicité du fichier selon le modèle, rattachement obligatoire à la visite. Champs SQL obligatoires sans défaut : `observation_id`.

Formulaire initial generatedlayout. Actions Python initiales et finales : Ouvrir la fiche….

Relations : `photos__observation_id`.

### Categories desordre

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `desordres__categorie_desordre_id`.

### Cotes

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__cote_id`, `structures_constitutives__cote_id`, `equipements_mesure__cote_id`, `desordres__cote_id`.

### Familles vegetation

Contraintes. Champs SQL obligatoires sans défaut : `code`, `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `vegetation__famille_vegetation`.

### Fonctions structure

Contraintes. Champs SQL obligatoires sans défaut : `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `structures_constitutives__fonction_id`.

### Materiaux structure

Contraintes. Champs SQL obligatoires sans défaut : `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `structures_constitutives__materiau_id`.

### Positions

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__position_id`, `structures_constitutives__position_id`, `equipements_mesure__position_id`, `desordres__position_id`.

### Rives

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__type_rive_id`.

### Sources information

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__source_id`, `structures_constitutives__source_id`, `equipements_mesure__source_id`, `desordres__source_id`.

### Suites apporter

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `observations__suite_apporter_id`.

### Types cheminement

Contraintes. Champs SQL obligatoires sans défaut : `code`, `abrege`, `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `cheminements__type_cheminement_id`.

### Types desordre

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `desordres__type_desordre_id`.

### Types equipement mesure

Contraintes. Champs SQL obligatoires sans défaut : `code`, `abrege`, `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `equipements_mesure__type_id`.

### Types ouvrage hydraulique

Contraintes. Champs SQL obligatoires sans défaut : `code`, `abrege`, `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `ouvrages_hydrauliques__type_id`.

### Types ouvrage particulier

Contraintes. Champs SQL obligatoires sans défaut : `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `ouvrages_particuliers__type_id`.

### Types partie physique

Contraintes. Champs SQL obligatoires sans défaut : `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__type_partie_id`.

### Types structure

Contraintes. Champs SQL obligatoires sans défaut : `libelle`. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `structures_constitutives__type_structure_id`.

### Typologies troncon

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `parties_physiques__typologie_troncon_id`.

### Urgences

Contraintes. Nomenclature protégée dans le projet.

Formulaire initial generatedlayout. Actions Python initiales et finales : aucune.

Relations : `observations__urgence_id`.
