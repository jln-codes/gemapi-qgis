# Trajet des colonnes du canonique vers 08B

Une ligne par colonne source, contrôles QGIS compris. H indique une information source à qualifier lors d’une reprise réelle, hors du schéma courant. Les identités d’objet, le rôle et les valeurs d’origine utiles se vérifient dans le dossier d’import. Le modèle actif ne comporte aucun registre d’exceptions. Pour la démo fictive, voir les règles de reconstruction du [rapport](../SCHEMA-PHYSIQUE-08.md).

| Source | Destination principale | Transformation ou autre issue |
|---|---|---|
| `_ecriture.id` | `_ecriture.id` | Conservée. |
| `_ecriture.auteur` | `_ecriture.auteur` | Conservée. |
| `_ecriture.instant` | `_ecriture.instant` | Conservée. |
| `_ecriture.fermeture` | `_ecriture.fermeture` | Conservée. |
| `_qgis_types.points` | `_qgis_types.points` | Conservée. |
| `_qgis_types.lignes` | `_qgis_types.lignes` | Conservée. |
| `_qgis_types.polygones` | `_qgis_types.polygones` | Conservée. |
| `ah.id` | `ah.id` | Conservée. |
| `ah.nom` | `ah.nom` | Conservée. |
| `ah.cree_le` | `ah.cree_le` | Conservée. |
| `ah.modifie_par` | `ah.modifie_par` | Conservée. |
| `ah.date_modification` | `ah.date_modification` | Conservée. |
| `ah_ouvrage.id` | `ah_ouvrage.id` | Conservée. |
| `ah_ouvrage.ah_id` | `ah_ouvrage.ah_id` | Conservée. |
| `ah_ouvrage.nom` | `ah_ouvrage.nom` | Conservée. |
| `ah_ouvrage.geom` | `ah_ouvrage.geom` | Conservée. |
| `ah_ouvrage.cree_le` | `ah_ouvrage.cree_le` | Conservée. |
| `ah_ouvrage.modifie_par` | `ah_ouvrage.modifie_par` | Conservée. |
| `ah_ouvrage.date_modification` | `ah_ouvrage.date_modification` | Conservée. |
| `ah_sections.id` | `ah_sections.id` | Conservée. |
| `ah_sections.ah_id` | `ah_sections.ah_id` | Conservée. |
| `ah_sections.cours_eau_id` | `ah_sections.cours_eau_id` | Conservée. |
| `ah_sections.debut_fraction` | `ah_sections.debut_fraction` | Conservée. |
| `ah_sections.fin_fraction` | `ah_sections.fin_fraction` | Conservée. |
| `ah_sections.geom_reference` | `ah_sections.geom_reference` | Conservée. |
| `ah_sections.geom_cours_eau_signature` | `ah_sections.geom_cours_eau_signature` | Conservée. |
| `ah_sections.revision_validation` | `ah_sections.revision_validation` | Conservée. |
| `ah_sections.valide_par` | `ah_sections.valide_par` | Conservée. |
| `ah_sections.date_validation` | `ah_sections.date_validation` | Conservée. |
| `ah_sections.commentaire` | `ah_sections.commentaire` | Conservée. |
| `ah_sections.cree_le` | `ah_sections.cree_le` | Conservée. |
| `ah_sections.modifie_par` | `ah_sections.modifie_par` | Conservée. |
| `ah_sections.date_modification` | `ah_sections.date_modification` | Conservée. |
| `ah_stockage.id` | `ah_stockage.id` | Conservée. |
| `ah_stockage.ah_id` | `ah_stockage.ah_id` | Conservée. Déclaration ou contrainte adaptée dans le dictionnaire. |
| `ah_stockage.nom` | `ah_stockage.nom` | Conservée. |
| `ah_stockage.categorie` | `ah_stockage.categorie` | Conservée. |
| `ah_stockage.surface_ha` | `ah_stockage.surface_ha` | Conservée. |
| `ah_stockage.geom` | `ah_stockage.geom` | Conservée. |
| `ah_stockage.cree_le` | `ah_stockage.cree_le` | Conservée. |
| `ah_stockage.modifie_par` | `ah_stockage.modifie_par` | Conservée. |
| `ah_stockage.date_modification` | `ah_stockage.date_modification` | Conservée. |
| `bassin_hydrographique.id` | `bassin_hydrographique.id` | Conservée. |
| `bassin_hydrographique.geom` | `bassin_hydrographique.geom` | Conservée. |
| `categories_desordre.id` | `categories_desordre.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `categories_desordre.libelle` | `categories_desordre.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `categories_desordre.abrege` | `categories_desordre.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `categories_desordre.designation` | `categories_desordre.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `cheminements.id` | `cheminements.id` | Conservée. |
| `cheminements.designation` | `cheminements.designation` | Conservée. |
| `cheminements.type_cheminement_id` | `cheminements.type_cheminement_id` | Conservée. |
| `cheminements.commentaire` | `cheminements.commentaire` | Conservée. |
| `cheminements.date_debut` | `cheminements.date_debut` | Conservée. |
| `cheminements.date_fin` | `cheminements.date_fin` | Conservée. |
| `cheminements.geometry` | `cheminements.geometry` | Conservée. |
| `cheminements.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `cheminements.ah_ouvrage_id` | `cheminements.ah_ouvrage_id` | Conservée. |
| `cheminements.site_terrestre_id` | `cheminements.site_terrestre_id` | Conservée. |
| `cheminements.ah_stockage_id` | `cheminements.ah_stockage_id` | Conservée. |
| `cheminements.ah_section_id` | `cheminements.ah_section_id` | Conservée. |
| `cheminements.valid` | `cheminements.valid` | Conservée. |
| `cheminements.version` | `cheminements.version` | Conservée. |
| `cheminements.cree_le` | `cheminements.cree_le` | Conservée. |
| `cheminements.modifie_par` | `cheminements.modifie_par` | Conservée. |
| `cheminements.date_modification` | `cheminements.date_modification` | Conservée. |
| `communes.id` | `communes.id` | Conservée. |
| `communes.insee` | `communes.insee` | Conservée. |
| `communes.nom` | `communes.nom` | Conservée. |
| `communes.geom` | `communes.geom` | Conservée. |
| `communes.cree_le` | `communes.cree_le` | Conservée. |
| `communes.modifie_par` | `communes.modifie_par` | Conservée. |
| `communes.date_modification` | `communes.date_modification` | Conservée. |
| `contour_administratif.id` | `contour_administratif.id` | Conservée. |
| `contour_administratif.geom` | `contour_administratif.geom` | Conservée. |
| `cotes.id` | `cotes.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `cotes.designation` | `cotes.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `cotes.abrege` | `cotes.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `cotes.libelle` | `cotes.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `cours_eau.id` | `cours_eau.id` | Conservée. |
| `cours_eau.nom` | `cours_eau.nom` | Conservée. |
| `cours_eau.type_ecoulement` | `cours_eau.type_ecoulement` | Conservée. |
| `cours_eau.direction` | `cours_eau.direction` | Conservée. |
| `cours_eau.section` | `cours_eau.section` | Conservée. |
| `cours_eau.valide` | `cours_eau.valide` | Conservée. |
| `cours_eau.source` | `cours_eau.source` | Conservée. |
| `cours_eau.geom` | `cours_eau.geom` | Conservée. |
| `cours_eau.cree_le` | `cours_eau.cree_le` | Conservée. |
| `cours_eau.modifie_par` | `cours_eau.modifie_par` | Conservée. |
| `cours_eau.date_modification` | `cours_eau.date_modification` | Conservée. |
| `desordres.equipement_mesure_id` | `desordres.equipement_mesure_id` | Conservée. |
| `desordres.ouvrage_hydraulique_id` | `desordres.ouvrage_hydraulique_id` | Conservée. |
| `desordres.ouvrage_particulier_id` | `desordres.ouvrage_particulier_id` | Suivre la famille finale de l’objet et son UUID. ESC → cheminement, PAS → ouvrage hydraulique. |
| `desordres.troncon_id` | `desordres.partie_physique_id` | Suivi sur la partie précise ou sur la structure attestée. Préserver cible et rôle. |
| `desordres.digue_id` | `desordres.digue_id` | Conservée. |
| `desordres.ah_ouvrage_id` | `desordres.ah_ouvrage_id` | Conservée. |
| `desordres.ah_section_id` | `desordres.ah_section_id` | Conservée. |
| `desordres.ah_stockage_id` | `desordres.ah_stockage_id` | Conservée. |
| `desordres.site_terrestre_id` | `desordres.site_terrestre_id` | Conservée. |
| `desordres.id` | `desordres.id` | Conservée. |
| `desordres.type_desordre_id` | `desordres.type_desordre_id` | Conservée. |
| `desordres.categorie_desordre_id` | `desordres.categorie_desordre_id` | Conservée. |
| `desordres.designation` | `desordres.designation` | Conservée. |
| `desordres.commentaire` | `desordres.commentaire` | Conservée. |
| `desordres.lieu_dit` | `desordres.lieu_dit` | Conservée. |
| `desordres.cote_id` | `desordres.cote_id` | Conservée. |
| `desordres.position_id` | `desordres.position_id` | Conservée. |
| `desordres.source_id` | `desordres.source_id` | Conservée. |
| `desordres.date_debut` | `desordres.date_debut` | Conservée. |
| `desordres.date_fin` | `desordres.date_fin` | Conservée. |
| `desordres.geometry` | `desordres.geometry` | Conservée. |
| `desordres.valid` | `desordres.valid` | Conservée. |
| `desordres.version` | `desordres.version` | Conservée. |
| `desordres.cree_le` | `desordres.cree_le` | Conservée. |
| `desordres.mobilier_id` | `desordres.ouvrage_particulier_id` | Suivre la famille finale de l’objet et son UUID. ESC → cheminement, PAS → ouvrage hydraulique. |
| `desordres.cheminement_id` | `desordres.cheminement_id` | Conservée. |
| `desordres.vegetation_id` | `desordres.vegetation_id` | Conservée. |
| `desordres.modifie_par` | `desordres.modifie_par` | Conservée. |
| `desordres.date_modification` | `desordres.date_modification` | Conservée. |
| `digues.id` | `digues.id` | Conservée. |
| `digues.systeme_endiguement_id` | `digues.systeme_endiguement_id` | Conservée. |
| `digues.nom` | `digues.nom` | Conservée. |
| `digues.identifiant_externe` | `digues.identifiant_externe` | Conservée. |
| `digues.commentaire` | `digues.commentaire` | Conservée. |
| `digues.cree_le` | `digues.cree_le` | Conservée. |
| `digues.modifie_par` | `digues.modifie_par` | Conservée. |
| `digues.date_modification` | `digues.date_modification` | Conservée. |
| `digues_reperes.id` | `digues_reperes.id` | Conservée. |
| `digues_reperes.digue_id` | `digues_reperes.digue_id` | Conservée. |
| `digues_reperes.riviere_id` | `digues_reperes.riviere_id` | Conservée. |
| `digues_reperes.rive` | `digues_reperes.rive` | Conservée. |
| `digues_reperes.debut_fraction` | `digues_reperes.debut_fraction` | Conservée. |
| `digues_reperes.fin_fraction` | `digues_reperes.fin_fraction` | Conservée. |
| `digues_reperes.geom_reference` | `digues_reperes.geom_reference` | Conservée. |
| `digues_reperes.geom_riviere_signature` | `digues_reperes.geom_riviere_signature` | Conservée. |
| `digues_reperes.revision_validation` | `digues_reperes.revision_validation` | Conservée. |
| `digues_reperes.cree_le` | `digues_reperes.cree_le` | Conservée. |
| `digues_reperes.modifie_par` | `digues_reperes.modifie_par` | Conservée. |
| `digues_reperes.date_modification` | `digues_reperes.date_modification` | Conservée. |
| `equipements_mesure.id` | `equipements_mesure.id` | Conservée. |
| `equipements_mesure.type_id` | `equipements_mesure.type_id` | Conservée. |
| `equipements_mesure.designation` | `equipements_mesure.designation` | Conservée. |
| `equipements_mesure.commentaire` | `equipements_mesure.commentaire` | Conservée. |
| `equipements_mesure.date_debut` | `equipements_mesure.date_debut` | Conservée. |
| `equipements_mesure.date_fin` | `equipements_mesure.date_fin` | Conservée. |
| `equipements_mesure.cote_id` | `equipements_mesure.cote_id` | Conservée. |
| `equipements_mesure.position_id` | `equipements_mesure.position_id` | Conservée. |
| `equipements_mesure.source_id` | `equipements_mesure.source_id` | Conservée. |
| `equipements_mesure.dimension_horizontale` | `equipements_mesure.dimension_horizontale` | Conservée. |
| `equipements_mesure.dimension_verticale` | `equipements_mesure.dimension_verticale` | Conservée. |
| `equipements_mesure.geometry` | `equipements_mesure.geometry` | Conservée. |
| `equipements_mesure.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `equipements_mesure.valid` | `equipements_mesure.valid` | Conservée. |
| `equipements_mesure.version` | `equipements_mesure.version` | Conservée. |
| `equipements_mesure.cree_le` | `equipements_mesure.cree_le` | Conservée. |
| `equipements_mesure.modifie_par` | `equipements_mesure.modifie_par` | Conservée. |
| `equipements_mesure.date_modification` | `equipements_mesure.date_modification` | Conservée. |
| `familles_vegetation.id` | `familles_vegetation.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `familles_vegetation.code` | `familles_vegetation.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `familles_vegetation.libelle` | `familles_vegetation.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `familles_vegetation.designation` | `familles_vegetation.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `fonctions_structure.id` | `fonctions_structure.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `fonctions_structure.code` | `fonctions_structure.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `fonctions_structure.libelle` | `fonctions_structure.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `fonctions_structure.designation` | `fonctions_structure.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `materiaux_structure.id` | `materiaux_structure.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `materiaux_structure.code` | `materiaux_structure.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `materiaux_structure.libelle` | `materiaux_structure.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `materiaux_structure.designation` | `materiaux_structure.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `mobilier.id` | `ouvrages_particuliers.id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.designation` | `ouvrages_particuliers.designation` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.type_id` | `ouvrages_particuliers.type_id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.commentaire` | `ouvrages_particuliers.commentaire` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.date_debut` | `ouvrages_particuliers.date_debut` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.date_fin` | `ouvrages_particuliers.date_fin` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.geometry` | `ouvrages_particuliers.geometry` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `mobilier.ah_ouvrage_id` | `ouvrages_particuliers.ah_ouvrage_id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.site_terrestre_id` | `ouvrages_particuliers.site_terrestre_id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.ah_stockage_id` | `ouvrages_particuliers.ah_stockage_id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.ah_section_id` | `ouvrages_particuliers.ah_section_id` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.valid` | `ouvrages_particuliers.valid` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.version` | `ouvrages_particuliers.version` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.cree_le` | `ouvrages_particuliers.cree_le` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.modifie_par` | `ouvrages_particuliers.modifie_par` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `mobilier.date_modification` | `ouvrages_particuliers.date_modification` | Déplacée ou renommée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `natures_structure.id` | `types_structure.id` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `natures_structure.code` | `types_structure.code` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `natures_structure.libelle` | `types_structure.libelle` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `natures_structure.designation` | `types_structure.designation` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `observations.id` | `observations.id` | Conservée. |
| `observations.desordre_id` | `observations.desordre_id` | Conservée. |
| `observations.troncon_id` | `observations.partie_physique_id` | Suivi sur la partie précise ou sur la structure attestée. Préserver cible et rôle. |
| `observations.ouvrage_hydraulique_id` | `observations.ouvrage_hydraulique_id` | Conservée. |
| `observations.equipement_mesure_id` | `observations.equipement_mesure_id` | Conservée. |
| `observations.cheminement_id` | `observations.cheminement_id` | Conservée. |
| `observations.mobilier_id` | `observations.ouvrage_particulier_id` | Suivre la famille finale de l’objet et son UUID. ESC → cheminement, PAS → ouvrage hydraulique. |
| `observations.vegetation_id` | `observations.vegetation_id` | Conservée. |
| `observations.ouvrage_particulier_id` | `observations.ouvrage_particulier_id` | Suivre la famille finale de l’objet et son UUID. ESC → cheminement, PAS → ouvrage hydraulique. |
| `observations.urgence_id` | `observations.urgence_id` | Conservée. |
| `observations.designation` | `observations.designation` | Conservée. |
| `observations.date_observation` | `observations.date_observation` | Conservée. |
| `observations.evolution` | `observations.evolution` | Conservée. |
| `observations.suite` | `observations.suite` | Conservée. |
| `observations.suite_apporter_id` | `observations.suite_apporter_id` | Conservée. |
| `observations.nombre_desordres` | `observations.nombre_desordres` | Conservée. |
| `observations.valid` | `observations.valid` | Conservée. |
| `observations.version` | `observations.version` | Conservée. |
| `observations.cree_le` | `observations.cree_le` | Conservée. |
| `observations.modifie_par` | `observations.modifie_par` | Conservée. |
| `observations.date_modification` | `observations.date_modification` | Conservée. |
| `observations.ah_ouvrage_id` | `observations.ah_ouvrage_id` | Conservée. |
| `observations.ah_stockage_id` | `observations.ah_stockage_id` | Conservée. |
| `observations.ah_section_id` | `observations.ah_section_id` | Conservée. |
| `observations.site_terrestre_id` | `observations.site_terrestre_id` | Conservée. |
| `observations.observateur` | `observations.observateur` | Conservée. |
| `ouvrages_hydrauliques.id` | `ouvrages_hydrauliques.id` | Conservée. |
| `ouvrages_hydrauliques.type_id` | `ouvrages_hydrauliques.type_id` | Conservée. |
| `ouvrages_hydrauliques.designation` | `ouvrages_hydrauliques.designation` | Conservée. |
| `ouvrages_hydrauliques.commentaire` | `ouvrages_hydrauliques.commentaire` | Conservée. |
| `ouvrages_hydrauliques.date_debut` | `ouvrages_hydrauliques.date_debut` | Conservée. |
| `ouvrages_hydrauliques.date_fin` | `ouvrages_hydrauliques.date_fin` | Conservée. |
| `ouvrages_hydrauliques.geometry` | `ouvrages_hydrauliques.geometry` | Conservée. |
| `ouvrages_hydrauliques.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `ouvrages_hydrauliques.ah_ouvrage_id` | `ouvrages_hydrauliques.ah_ouvrage_id` | Conservée. |
| `ouvrages_hydrauliques.ah_stockage_id` | `ouvrages_hydrauliques.ah_stockage_id` | Conservée. |
| `ouvrages_hydrauliques.valid` | `ouvrages_hydrauliques.valid` | Conservée. |
| `ouvrages_hydrauliques.longueur` | `ouvrages_hydrauliques.longueur` | Conservée. |
| `ouvrages_hydrauliques.largeur_max` | `ouvrages_hydrauliques.largeur_max` | Conservée. |
| `ouvrages_hydrauliques.hauteur` | `ouvrages_hydrauliques.hauteur` | Conservée. |
| `ouvrages_hydrauliques.annee_construction` | `ouvrages_hydrauliques.annee_construction` | Conservée. |
| `ouvrages_hydrauliques.cree_le` | `ouvrages_hydrauliques.cree_le` | Conservée. |
| `ouvrages_hydrauliques.modifie_par` | `ouvrages_hydrauliques.modifie_par` | Conservée. |
| `ouvrages_hydrauliques.date_modification` | `ouvrages_hydrauliques.date_modification` | Conservée. |
| `ouvrages_hydrauliques__objets_lies.id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.ouvrage_hydraulique_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.cheminement_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.autre_ouvrage_hydraulique_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.ouvrage_particulier_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.equipement_mesure_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.berge_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.berge_id_type` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_hydrauliques__objets_lies.digue_id` | H | Association source supprimée. Examiner l’identité, les deux extrémités et le rôle lors de l’import, sans lien cible. |
| `ouvrages_particuliers.id` | `ouvrages_particuliers.id` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.designation` | `ouvrages_particuliers.designation` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.commentaire` | `ouvrages_particuliers.commentaire` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.date_debut` | `ouvrages_particuliers.date_debut` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.date_fin` | `ouvrages_particuliers.date_fin` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.geometry` | `ouvrages_particuliers.geometry` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `ouvrages_particuliers.valid` | `ouvrages_particuliers.valid` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.version` | `ouvrages_particuliers.version` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.type_id` | `ouvrages_particuliers.type_id` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.cree_le` | `ouvrages_particuliers.cree_le` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.modifie_par` | `ouvrages_particuliers.modifie_par` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `ouvrages_particuliers.date_modification` | `ouvrages_particuliers.date_modification` | Conservée. Pour ESC/PAS, vérifier le champ homologue et ses contraintes. |
| `photos.id` | `photos.id` | Conservée. |
| `photos.observation_id` | `photos.observation_id` | Conservée. |
| `photos.date_photo` | `photos.date_photo` | Conservée. |
| `photos.designation` | `photos.designation` | Conservée. |
| `photos.commentaire` | `photos.commentaire` | Conservée. |
| `photos.valid` | `photos.valid` | Conservée. |
| `photos.version` | `photos.version` | Conservée. |
| `photos.storage_key` | `photos.storage_key` | Conservée. |
| `photos.cree_le` | `photos.cree_le` | Conservée. |
| `photos.modifie_par` | `photos.modifie_par` | Conservée. |
| `photos.date_modification` | `photos.date_modification` | Conservée. |
| `photos.photographe` | `photos.photographe` | Conservée. |
| `positions.id` | `positions.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `positions.designation` | `positions.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `positions.abrege` | `positions.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `positions.libelle` | `positions.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `prestataires.id` | `prestataires.id` | Conservée. |
| `prestataires.nom` | `prestataires.nom` | Conservée. |
| `prestataires.actif` | `prestataires.actif` | Conservée. |
| `prestataires.cree_le` | `prestataires.cree_le` | Conservée. |
| `prestataires.modifie_par` | `prestataires.modifie_par` | Conservée. |
| `prestataires.date_modification` | `prestataires.date_modification` | Conservée. |
| `prestations.cours_eau_id` | `prestations.cours_eau_id` | Conservée. |
| `prestations.digue_id` | `prestations.digue_id` | Conservée. |
| `prestations.ah_stockage_id` | `prestations.ah_stockage_id` | Conservée. |
| `prestations.ah_ouvrage_id` | `prestations.ah_ouvrage_id` | Conservée. |
| `prestations.site_terrestre_id` | `prestations.site_terrestre_id` | Conservée. |
| `prestations.troncon_id` | `prestations.partie_physique_id` | Suivi sur la partie précise ou sur la structure attestée. Préserver cible et rôle. |
| `prestations.mobilier_id` | `prestations.ouvrage_particulier_id` | Suivre la famille finale de l’objet et son UUID. ESC → cheminement, PAS → ouvrage hydraulique. |
| `prestations.cheminement_id` | `prestations.cheminement_id` | Conservée. |
| `prestations.vegetation_id` | `prestations.vegetation_id` | Conservée. |
| `prestations.id` | `prestations.id` | Conservée. |
| `prestations.intitule` | `prestations.intitule` | Conservée. |
| `prestations.type_prestation_id` | `prestations.type_prestation_id` | Conservée. |
| `prestations.prestataire_id` | `prestations.prestataire_id` | Conservée. |
| `prestations.statut_id` | `prestations.statut_id` | Conservée. |
| `prestations.date_debut` | `prestations.date_debut` | Conservée. |
| `prestations.date_fin` | `prestations.date_fin` | Conservée. |
| `prestations.quantite` | `prestations.quantite` | Conservée. |
| `prestations.unite` | `prestations.unite` | Conservée. |
| `prestations.description` | `prestations.description` | Conservée. |
| `prestations.position` | `prestations.position` | Conservée. |
| `prestations.rive` | `prestations.rive` | Conservée. |
| `prestations.photo_1` | `prestations.photo_1` | Conservée. |
| `prestations.photo_1_commentaire` | `prestations.photo_1_commentaire` | Conservée. |
| `prestations.photo_2` | `prestations.photo_2` | Conservée. |
| `prestations.photo_2_commentaire` | `prestations.photo_2_commentaire` | Conservée. |
| `prestations.geom` | `prestations.geom` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. Déclaration ou contrainte adaptée dans le dictionnaire. |
| `prestations.technicien_id` | `prestations.technicien_id` | Conservée. |
| `prestations.cree_le` | `prestations.cree_le` | Conservée. |
| `prestations.modifie_par` | `prestations.modifie_par` | Conservée. |
| `prestations.date_modification` | `prestations.date_modification` | Conservée. |
| `prestations.controle_rattachement` | `prestations.controle_rattachement` | Conservée. Déclaration ou contrainte adaptée dans le dictionnaire. |
| `prestations.nombre_points` | `prestations.nombre_points` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.longueur_m` | `prestations.longueur_m` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.surface_m2` | `prestations.surface_m2` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.surface_ha` | `prestations.surface_ha` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.type_geometrie` | `prestations.type_geometrie` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.type_geometrie_postgis` | `prestations.type_geometrie_postgis` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. |
| `prestations.possede_geometrie` | H | Présence désormais garantie par geom NOT NULL. Examiner tout ancien indicateur incohérent à l’import. |
| `prestations.origine_mesures` | `prestations.origine_mesures` | Conservée. Valeurs à l’enregistrement ou reprises à l’extraction. Une seule forme figée et sa provenance. Dater la récupération à l’import. Déclaration ou contrainte adaptée dans le dictionnaire. |
| `prestations.ah_section_id` | `prestations.ah_section_id` | Conservée. |
| `prestations_categorie.id` | `prestations_categorie.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `prestations_categorie.libelle` | `prestations_categorie.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `prestations_categorie.ordre` | `prestations_categorie.ordre` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `rives.id` | `rives.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `rives.designation` | `rives.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `rives.abrege` | `rives.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `rives.libelle` | `rives.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `sites_terrestres.id` | `sites_terrestres.id` | Conservée. |
| `sites_terrestres.nom` | `sites_terrestres.nom` | Conservée. |
| `sites_terrestres.geom` | `sites_terrestres.geom` | Conservée. |
| `sites_terrestres.cree_le` | `sites_terrestres.cree_le` | Conservée. |
| `sites_terrestres.modifie_par` | `sites_terrestres.modifie_par` | Conservée. |
| `sites_terrestres.date_modification` | `sites_terrestres.date_modification` | Conservée. |
| `sources_information.id` | `sources_information.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `sources_information.designation` | `sources_information.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `sources_information.abrege` | `sources_information.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `sources_information.libelle` | `sources_information.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `statuts_prestations.id` | `statuts_prestations.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `statuts_prestations.code` | `statuts_prestations.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `statuts_prestations.libelle` | `statuts_prestations.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `statuts_prestations.modifie_par` | `statuts_prestations.modifie_par` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `statuts_prestations.date_modification` | `statuts_prestations.date_modification` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `suites_apporter.id` | `suites_apporter.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `suites_apporter.designation` | `suites_apporter.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `suites_apporter.abrege` | `suites_apporter.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `suites_apporter.libelle` | `suites_apporter.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `systemes.id` | `systemes.id` | Conservée. |
| `systemes.libelle` | `systemes.libelle` | Conservée. |
| `systemes.commentaire` | `systemes.commentaire` | Conservée. |
| `systemes.designation` | `systemes.designation` | Conservée. |
| `systemes.population_protegee` | `systemes.population_protegee` | Conservée. |
| `systemes.classement` | `systemes.classement` | Conservée. |
| `systemes.niveau_protection` | `systemes.niveau_protection` | Conservée. |
| `systemes.valid` | `systemes.valid` | Conservée. |
| `systemes.version` | `systemes.version` | Conservée. |
| `systemes.cree_le` | `systemes.cree_le` | Conservée. |
| `systemes.modifie_par` | `systemes.modifie_par` | Conservée. |
| `systemes.date_modification` | `systemes.date_modification` | Conservée. |
| `techniciens.id` | `techniciens.id` | Conservée. |
| `techniciens.nom` | `techniciens.nom` | Conservée. |
| `techniciens.prenom` | `techniciens.prenom` | Conservée. |
| `techniciens.login` | `techniciens.login` | Conservée. |
| `techniciens.actif` | `techniciens.actif` | Conservée. |
| `techniciens.cree_le` | `techniciens.cree_le` | Conservée. |
| `techniciens.modifie_par` | `techniciens.modifie_par` | Conservée. |
| `techniciens.date_modification` | `techniciens.date_modification` | Conservée. |
| `troncons.id` | `parties_physiques.id` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.id. |
| `troncons.type_troncon_id` | `parties_physiques.type_partie_id` | Déplacée ou renommée. Si structure autonome, qualifier les attributs propres à l’ancien tronçon. |
| `troncons.digue_id` | `parties_physiques.digue_id` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.digue_id. |
| `troncons.date_debut` | `parties_physiques.date_debut` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.date_debut. |
| `troncons.date_fin` | `parties_physiques.date_fin` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.date_fin. |
| `troncons.commentaire` | `parties_physiques.commentaire` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.commentaire. |
| `troncons.designation` | `parties_physiques.designation` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.designation. |
| `troncons.type_rive_id` | `parties_physiques.type_rive_id` | Déplacée ou renommée. Si structure autonome, qualifier les attributs propres à l’ancien tronçon. |
| `troncons.typologie_troncon_id` | `parties_physiques.typologie_troncon_id` | Déplacée ou renommée. Si structure autonome, qualifier les attributs propres à l’ancien tronçon. |
| `troncons.geometry` | `parties_physiques.geometry` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.geometry. |
| `troncons.geometry_reperage` | `parties_physiques.geometry_reperage` | Déplacée ou renommée. Si structure autonome, qualifier les attributs propres à l’ancien tronçon. |
| `troncons.valid` | `parties_physiques.valid` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.valid. |
| `troncons.version` | `parties_physiques.version` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.version. |
| `troncons.source_id` | `parties_physiques.source_id` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.source_id. |
| `troncons.cote_id` | `parties_physiques.cote_id` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.cote_id. |
| `troncons.position_id` | `parties_physiques.position_id` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.position_id. |
| `troncons.fonction_id` | H | Descriptif ancien. Si structure autonome attestée, structures_constitutives.fonction_id après correspondance du code. Sinon H. |
| `troncons.fonction_haut_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.fonction_bas_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.nature_id` | H | Descriptif ancien. Si structure autonome attestée, structures_constitutives.type_structure_id après correspondance du code. Sinon H. |
| `troncons.nature_haut_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.nature_bas_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.materiau_id` | H | Descriptif ancien. Si structure autonome attestée, structures_constitutives.materiau_id après correspondance du code. Sinon H. |
| `troncons.materiau_haut_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.materiau_bas_id` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.num_couche` | H | Qualification source par UUID et rôle exact, y compris NULL, haut/bas et couche. |
| `troncons.cree_le` | `parties_physiques.cree_le` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.cree_le. |
| `troncons.modifie_par` | `parties_physiques.modifie_par` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.modifie_par. |
| `troncons.date_modification` | `parties_physiques.date_modification` | Déplacée ou renommée. Si structure autonome attestée, structures_constitutives.date_modification. |
| `types_cheminement.id` | `types_cheminement.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_cheminement.code` | `types_cheminement.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_cheminement.abrege` | `types_cheminement.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_cheminement.libelle` | `types_cheminement.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_desordre.id` | `types_desordre.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_desordre.categorie_id` | `types_desordre.categorie_id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_desordre.libelle` | `types_desordre.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_desordre.abrege` | `types_desordre.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_desordre.designation` | `types_desordre.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_equipement_mesure.id` | `types_equipement_mesure.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_equipement_mesure.code` | `types_equipement_mesure.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_equipement_mesure.abrege` | `types_equipement_mesure.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_equipement_mesure.libelle` | `types_equipement_mesure.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_mobilier.id` | `types_ouvrage_particulier.id` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_mobilier.code` | H | Colonne source retirée. Qualifier sa valeur lors de la reprise. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_mobilier.abrege` | `types_ouvrage_particulier.code` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_mobilier.libelle` | `types_ouvrage_particulier.libelle` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_hydraulique.id` | `types_ouvrage_hydraulique.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_hydraulique.code` | `types_ouvrage_hydraulique.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_hydraulique.abrege` | `types_ouvrage_hydraulique.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_hydraulique.libelle` | `types_ouvrage_hydraulique.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_particulier.id` | `types_ouvrage_particulier.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_particulier.code` | `types_ouvrage_particulier.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_particulier.libelle` | `types_ouvrage_particulier.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_ouvrage_particulier.designation` | `types_ouvrage_particulier.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.id` | `types_prestations.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.categorie_id` | `types_prestations.categorie_id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.code` | `types_prestations.code` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.libelle` | `types_prestations.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.actif` | `types_prestations.actif` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.modifie_par` | `types_prestations.modifie_par` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_prestations.date_modification` | `types_prestations.date_modification` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_troncon.id` | `types_partie_physique.id` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_troncon.code` | `types_partie_physique.code` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_troncon.libelle` | `types_partie_physique.libelle` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `types_troncon.designation` | `types_partie_physique.designation` | Déplacée ou renommée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `typologies_troncon.id` | `typologies_troncon.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `typologies_troncon.designation` | `typologies_troncon.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `typologies_troncon.abrege` | `typologies_troncon.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `typologies_troncon.libelle` | `typologies_troncon.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `urgences.id` | `urgences.id` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `urgences.libelle` | `urgences.libelle` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `urgences.abrege` | `urgences.abrege` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `urgences.designation` | `urgences.designation` | Conservée. Valeurs et clés d’origine consultables dans referentiels.md. Une fusion ne rend pas les colonnes sources interchangeables. |
| `vegetation.id` | `vegetation.id` | Conservée. |
| `vegetation.designation` | `vegetation.designation` | Conservée. |
| `vegetation.famille_vegetation` | `vegetation.famille_vegetation` | Conservée. |
| `vegetation.commentaire` | `vegetation.commentaire` | Conservée. |
| `vegetation.date_debut` | `vegetation.date_debut` | Conservée. |
| `vegetation.date_fin` | `vegetation.date_fin` | Conservée. |
| `vegetation.geometry` | `vegetation.geometry` | Conservée. |
| `vegetation.troncon_id` | H | Ancien lien de composant. Qualifier le support patrimonial direct en reprise réelle. Démo adaptable à la reconstruction. |
| `vegetation.ah_ouvrage_id` | `vegetation.ah_ouvrage_id` | Conservée. |
| `vegetation.site_terrestre_id` | `vegetation.site_terrestre_id` | Conservée. |
| `vegetation.ah_stockage_id` | `vegetation.ah_stockage_id` | Conservée. |
| `vegetation.ah_section_id` | `vegetation.ah_section_id` | Conservée. |
| `vegetation.valid` | `vegetation.valid` | Conservée. |
| `vegetation.version` | `vegetation.version` | Conservée. |
| `vegetation.cree_le` | `vegetation.cree_le` | Conservée. |
| `vegetation.modifie_par` | `vegetation.modifie_par` | Conservée. |
| `vegetation.date_modification` | `vegetation.date_modification` | Conservée. |
