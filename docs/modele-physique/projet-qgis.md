# Projet distribué en 0.8.16

Lecture XML du QGZ. Les filtres de type peuvent également résider dans la vue SQL.

| Couche | Fournisseur et table | readOnly XML | Actions définies | Identifiant |
|---|---|---:|---|---|
| OSM Standard | wms  | — | — | OSM_Standard_26b7e24e_b975_4c5f_8f3d_cac8f4186859 |
| ah_sections_carte | spatialite qgis_ah_sections_carte | 1 | Modifier / revalider les fractions…, Supprimer ce référencement… | Sections_hydrographiques_AH_5d1f66a1_96fd_42b3_aabd_0533b5ad0f97 |
| ah | spatialite ah | 0 | Rechercher des sections proposées…, Créer une section manuelle… | ah_fbc320ed_6dbc_4574_8022_e098f433846c |
| ah_ouvrage | spatialite ah_ouvrage | 0 | — | ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8 |
| ah_sections | spatialite ah_sections | 1 | — | ah_sections_ba022623_1cd7_4cfe_be61_c89041ae90c0 |
| ah_stockage | spatialite ah_stockage | 0 | — | ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4 |
| Communes | spatialite communes | 0 | — | communes_4baeaec5_8a87_4f6f_a64e_fa4a05208c2a |
| Cours d'eau | spatialite cours_eau | 0 | — | cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8 |
| digues | spatialite digues | 0 | — | digues_3a55b673_64e1_5a03_9d28_c2ced584c857 |
| digues_carte | spatialite qgis_digues_carte | 1 | Modifier le repère…, Revalider le repère…, Supprimer la digue… | digues_carte_139241e4_8ec7_4e65_ab4a_90dc6bca849a |
| prestataires | spatialite prestataires | 0 | — | prestataires_fbc320ed_6dbc_4574_8022_e098f433846c |
| prestations-lignes | spatialite qgis_prestations_carte_lignes | 1 | Modifier cette prestation | prestations_0a5ca420_93da_4cf1_ad62_496724ae508c |
| prestations-polygones | spatialite qgis_prestations_carte_polygones | 1 | Modifier cette prestation | prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb |
| prestations__ah | spatialite qgis_prestations__ah | 1 | — | prestations__ah_1de507e0_743a_4f6d_88f6_94717e5d4261 |
| prestations__sites_terrestres | spatialite qgis_prestations__sites_terrestres | 1 | — | prestations__sites_terrestres_75c2b2e5_aa29_4191_8be5_2fa467b0092a |
| prestations-points | spatialite qgis_prestations_carte_points | 1 | Modifier cette prestation | prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d |
| prestations_fiches | spatialite qgis_prestations_fiches | 1 | — | prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e |
| sites_terrestres | spatialite sites_terrestres | 0 | — | sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 |
| statuts_prestations | spatialite statuts_prestations | 0 | — | statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136 |
| techniciens | spatialite techniciens | 0 | — | techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3 |
| types_prestations | spatialite types_prestations | 0 | — | types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab |
| Mobilier (lignes) | spatialite qgis_mobilier_lignes | 1 | — | mobilier_lignes_gemapi |
| Cheminements (lignes) | spatialite qgis_cheminements_lignes | 1 | — | cheminements_lignes_gemapi |
| Végétation (lignes) | spatialite qgis_vegetation_lignes | 1 | — | vegetation_lignes_gemapi |
| Mobilier (points) | spatialite qgis_mobilier_points | 1 | — | mobilier_points_gemapi |
| Cheminements (points) | spatialite qgis_cheminements_points | 1 | — | cheminements_points_gemapi |
| Végétation (points) | spatialite qgis_vegetation_points | 1 | — | vegetation_points_gemapi |
| Mobilier (catalogue) | spatialite mobilier | 1 | — | mobilier_catalogue_gemapi |
| Cheminements (catalogue) | spatialite cheminements | 1 | — | cheminements_catalogue_gemapi |
| Végétation (catalogue) | spatialite vegetation | 1 | — | vegetation_catalogue_gemapi |
| Mobilier (polygones) | spatialite qgis_mobilier_polygones | 1 | — | mobilier_polygones_gemapi |
| Cheminements (polygones) | spatialite qgis_cheminements_polygones | 1 | — | cheminements_polygones_gemapi |
| Végétation (polygones) | spatialite qgis_vegetation_polygones | 1 | — | vegetation_polygones_gemapi |
| Systèmes d’endiguement | spatialite systemes | 0 | — | systemes_60b84020_75ee_4121_a71a_3230ccb911dd |
| Contour administratif | spatialite contour_administratif | 0 | — | montagny_contour_administratif |
| Bassin versant | spatialite bassin_hydrographique | 0 | — | montagny_bassin_hydrographique |

## Relations effectivement déclarées

| Identifiant | Couche fille et champ | Couche parente et champ |
|---|---|---|
| ah05_carte_ah | ah_sections_carte.ah_id | ah.id |
| ah05_carte_cours_eau | ah_sections_carte.cours_eau_id | Cours d'eau.id |
| ah05_sections_ah | ah_sections.ah_id | ah.id |
| ah05_sections_cours_eau | ah_sections.cours_eau_id | Cours d'eau.id |
| ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id | ah_ouvrage.ah_id | ah.id |
| ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_ah_id_ah_fbc320ed_6dbc_4574_8022_e098f433846c_id | ah_stockage.ah_id | ah.id |
| prestation_ah_id_ah_fbc320e_id | prestations__ah.ah_id | ah.id |
| prestation_ah_ouvrage_id_ah_ouvrage_id | prestations_fiches.ah_ouvrage_id | ah_ouvrage.id |
| prestation_ah_stockage_id_ah_stockag_id | prestations_fiches.ah_stockage_id | ah_stockage.id |
| prestation_cours_eau_id_cours_eau__id | prestations_fiches.cours_eau_id | Cours d'eau.id |
| prestation_digue_id_digues_3a5_id | prestations_fiches.digue_id | digues.id |
| prestation_prestation_id_prestation_id | prestations__sites_terrestres.prestation_id | prestations_fiches.id |
| prestation_prestation_id_prestation_id_1 | prestations__ah.prestation_id | prestations_fiches.id |
| prestation_site_terrestre_id_sites_terr_id | prestations__sites_terrestres.site_terrestre_id | sites_terrestres.id |
| prestation_site_terrestre_id_sites_terr_id_1 | prestations_fiches.site_terrestre_id | sites_terrestres.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-lignes.ah_ouvrage_id | ah_ouvrage.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-lignes.ah_stockage_id | ah_stockage.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-lignes.cours_eau_id | Cours d'eau.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id | prestations-lignes.digue_id | digues.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id | prestations-lignes.prestataire_id | prestataires.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-lignes.site_terrestre_id | sites_terrestres.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id | prestations-lignes.statut_id | statuts_prestations.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id | prestations-lignes.technicien_id | techniciens.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id | prestations-lignes.type_prestation_id | types_prestations.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-polygones.ah_ouvrage_id | ah_ouvrage.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-polygones.ah_stockage_id | ah_stockage.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-polygones.cours_eau_id | Cours d'eau.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id | prestations-polygones.digue_id | digues.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id | prestations-polygones.prestataire_id | prestataires.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-polygones.site_terrestre_id | sites_terrestres.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id | prestations-polygones.statut_id | statuts_prestations.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id | prestations-polygones.technicien_id | techniciens.id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id | prestations-polygones.type_prestation_id | types_prestations.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_ouvrage_id_ah_ouvrage_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-points.ah_ouvrage_id | ah_ouvrage.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_ah_stockage_id_ah_stockage_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-points.ah_stockage_id | ah_stockage.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cours_eau_id_cours_eau_eb9f5bfa_55de_48b9_b5ae_736c094f75b8_id | prestations-points.cours_eau_id | Cours d'eau.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_digue_id_digues_3a55b673_64e1_5a03_9d28_c2ced584c857_id | prestations-points.digue_id | digues.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_prestataire_id_prestataires_fbc320ed_6dbc_4574_8022_e098f433846c_id | prestations-points.prestataire_id | prestataires.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4_id | prestations-points.site_terrestre_id | sites_terrestres.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_statut_id_statuts_prestations_4ef17b7e_15c9_5e95_8612_a163e06f2136_id | prestations-points.statut_id | statuts_prestations.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_technicien_id_techniciens_5cdf8aeb_a1e0_44fe_9823_09d90cd750b3_id | prestations-points.technicien_id | techniciens.id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_type_prestation_id_types_prestations_519b7e09_cf57_4f92_ba85_02ae7d33daab_id | prestations-points.type_prestation_id | types_prestations.id |
| hydro_assoc_section_prestations_lignes | prestations-lignes.ah_section_id | ah_sections_carte.id |
| hydro_assoc_section_prestations_polygones | prestations-polygones.ah_section_id | ah_sections_carte.id |
| hydro_assoc_section_prestations_points | prestations-points.ah_section_id | ah_sections_carte.id |
| hydro_assoc_section_prestations_fiches | prestations_fiches.ah_section_id | ah_sections_carte.id |
| mobilier_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Mobilier (lignes).site_terrestre_id | sites_terrestres.id |
| cheminements_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Cheminements (lignes).site_terrestre_id | sites_terrestres.id |
| vegetation_lignes_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Végétation (lignes).site_terrestre_id | sites_terrestres.id |
| mobilier_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Mobilier (points).site_terrestre_id | sites_terrestres.id |
| cheminements_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Cheminements (points).site_terrestre_id | sites_terrestres.id |
| vegetation_points_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Végétation (points).site_terrestre_id | sites_terrestres.id |
| mobilier_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Mobilier (catalogue).site_terrestre_id | sites_terrestres.id |
| cheminements_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Cheminements (catalogue).site_terrestre_id | sites_terrestres.id |
| vegetation_catalogue_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Végétation (catalogue).site_terrestre_id | sites_terrestres.id |
| mobilier_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Mobilier (polygones).site_terrestre_id | sites_terrestres.id |
| cheminements_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Cheminements (polygones).site_terrestre_id | sites_terrestres.id |
| vegetation_polygones_gemapi_site_terrestre_id_sites_terrestres_f32a7869_9963_4cb6_af2b_834024cdeeb4 | Végétation (polygones).site_terrestre_id | sites_terrestres.id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_mobilier_id_mobilier_catalogue_gemapi | prestations-lignes.mobilier_id | Mobilier (catalogue).id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_cheminement_id_cheminements_catalogue_gemapi | prestations-lignes.cheminement_id | Cheminements (catalogue).id |
| prestations_0a5ca420_93da_4cf1_ad62_496724ae508c_vegetation_id_vegetation_catalogue_gemapi | prestations-lignes.vegetation_id | Végétation (catalogue).id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_mobilier_id_mobilier_catalogue_gemapi | prestations-polygones.mobilier_id | Mobilier (catalogue).id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_cheminement_id_cheminements_catalogue_gemapi | prestations-polygones.cheminement_id | Cheminements (catalogue).id |
| prestations_3cc20d08_032f_4b14_8a37_debbd2d5f8fb_vegetation_id_vegetation_catalogue_gemapi | prestations-polygones.vegetation_id | Végétation (catalogue).id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_mobilier_id_mobilier_catalogue_gemapi | prestations-points.mobilier_id | Mobilier (catalogue).id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_cheminement_id_cheminements_catalogue_gemapi | prestations-points.cheminement_id | Cheminements (catalogue).id |
| prestations_d970dfb8_78f4_4e65_bcd8_864dc47be50d_vegetation_id_vegetation_catalogue_gemapi | prestations-points.vegetation_id | Végétation (catalogue).id |
| prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_mobilier_id_mobilier_catalogue_gemapi | prestations_fiches.mobilier_id | Mobilier (catalogue).id |
| prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_cheminement_id_cheminements_catalogue_gemapi | prestations_fiches.cheminement_id | Cheminements (catalogue).id |
| prestations_fiches_c5c0b900_3c63_5e2a_89fb_bb737b7b1d4e_vegetation_id_vegetation_catalogue_gemapi | prestations_fiches.vegetation_id | Végétation (catalogue).id |
| digues_systeme_endiguement | digues.systeme_endiguement_id | Systèmes d’endiguement.id |
