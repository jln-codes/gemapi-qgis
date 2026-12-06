# Clés étrangères et cardinalités

Une ligne par FK, composantes ordonnées. Les bornes décrivent le rôle individuel. Un CHECK de cible exclusive s’applique à l’ensemble des rôles de la fiche. Le repère a une digue obligatoire et unique. Les actions SQL viennent du catalogue en mémoire. NO ACTION différé se contrôle au commit. Les deux autoréférences techniques sont explicitées ci-dessous.

| Enfant · colonnes | Parent · colonnes | Parents par enfant | Enfants par parent | Suppression | Échéance |
|---|---|---|---|---|---|
| `_ecriture.fermeture` | `_ecriture.id` | 0 au commit | 0 au commit | NO ACTION | commit |
| `ah_ouvrage.ah_id` | `ah.id` | 1 | 0..n | RESTRICT | immédiate |
| `ah_sections.ah_id` | `ah.id` | 1 | 0..n | RESTRICT | immédiate |
| `ah_sections.cours_eau_id` | `cours_eau.id` | 1 | 0..n | RESTRICT | immédiate |
| `ah_stockage.ah_id` | `ah.id` | 1 | 0..n | RESTRICT | immédiate |
| `cheminements.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `cheminements.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `cheminements.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `cheminements.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `cheminements.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `cheminements.type_cheminement_id` | `types_cheminement.id` | 1 | 0..n | RESTRICT | immédiate |
| `desordres.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.categorie_desordre_id` | `categories_desordre.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.cheminement_id` | `cheminements.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.cote_id` | `cotes.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.equipement_mesure_id` | `equipements_mesure.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.ouvrage_hydraulique_id` | `ouvrages_hydrauliques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.ouvrage_particulier_id` | `ouvrages_particuliers.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.partie_physique_id` | `parties_physiques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.position_id` | `positions.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.source_id` | `sources_information.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.structure_id` | `structures_constitutives.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.type_desordre_id` | `types_desordre.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `desordres.vegetation_id` | `vegetation.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `digues.systeme_endiguement_id` | `systemes.id` | 1 | 0..n | RESTRICT | immédiate |
| `digues_reperes.digue_id` | `digues.id` | 1 | 0..1 | RESTRICT | immédiate |
| `digues_reperes.riviere_id` | `cours_eau.id` | 1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.cote_id` | `cotes.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.position_id` | `positions.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.source_id` | `sources_information.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `equipements_mesure.type_id` | `types_equipement_mesure.id` | 1 | 0..n | RESTRICT | immédiate |
| `observations.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.cheminement_id` | `cheminements.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.desordre_id` | `desordres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.equipement_mesure_id` | `equipements_mesure.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.ouvrage_hydraulique_id` | `ouvrages_hydrauliques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.ouvrage_particulier_id` | `ouvrages_particuliers.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.partie_physique_id` | `parties_physiques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.structure_id` | `structures_constitutives.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.suite_apporter_id` | `suites_apporter.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.urgence_id` | `urgences.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `observations.vegetation_id` | `vegetation.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_hydrauliques.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_hydrauliques.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_hydrauliques.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_hydrauliques.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_hydrauliques.type_id` | `types_ouvrage_hydraulique.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `ouvrages_particuliers.type_id` | `types_ouvrage_particulier.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.cote_id` | `cotes.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.position_id` | `positions.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.source_id` | `sources_information.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.type_partie_id` | `types_partie_physique.id` | 1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.type_rive_id` | `rives.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `parties_physiques.typologie_troncon_id` | `typologies_troncon.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `photos.observation_id` | `observations.id` | 1 | 0..n | RESTRICT | immédiate |
| `prestations.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.cheminement_id` | `cheminements.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.controle_rattachement` | `prestations.id` | 1 (technique) | 1 (technique) | NO ACTION | commit |
| `prestations.cours_eau_id` | `cours_eau.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.equipement_mesure_id` | `equipements_mesure.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.ouvrage_hydraulique_id` | `ouvrages_hydrauliques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.ouvrage_particulier_id` | `ouvrages_particuliers.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.partie_physique_id` | `parties_physiques.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.prestataire_id` | `prestataires.id` | 1 | 0..n | RESTRICT | immédiate |
| `prestations.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.statut_id` | `statuts_prestations.id` | 1 | 0..n | RESTRICT | immédiate |
| `prestations.structure_id` | `structures_constitutives.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `prestations.technicien_id` | `techniciens.id` | 1 | 0..n | RESTRICT | immédiate |
| `prestations.type_prestation_id` | `types_prestations.id` | 1 | 0..n | RESTRICT | immédiate |
| `prestations.vegetation_id` | `vegetation.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.cote_id` | `cotes.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.fonction_id` | `fonctions_structure.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.materiau_id` | `materiaux_structure.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.position_id` | `positions.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.source_id` | `sources_information.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `structures_constitutives.type_structure_id` | `types_structure.id` | 1 | 0..n | RESTRICT | immédiate |
| `troncons_virtuels.digue_id` | `digues.id` | 1 | 0..n | RESTRICT | immédiate |
| `types_desordre.categorie_id` | `categories_desordre.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `types_prestations.categorie_id` | `prestations_categorie.id` | 1 | 0..n | RESTRICT | immédiate |
| `vegetation.ah_ouvrage_id` | `ah_ouvrage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `vegetation.ah_section_id` | `ah_sections.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `vegetation.ah_stockage_id` | `ah_stockage.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `vegetation.digue_id` | `digues.id` | 0..1 | 0..n | RESTRICT | immédiate |
| `vegetation.famille_vegetation` | `familles_vegetation.id` | 1 | 0..n | RESTRICT | immédiate |
| `vegetation.site_terrestre_id` | `sites_terrestres.id` | 0..1 | 0..n | RESTRICT | immédiate |

La valeur de fermeture de `_ecriture` rend toute ligne ouverte impossible au commit. La FK de `prestations.controle_rattachement` doit retrouver la prestation elle-même. Une valeur vide bloque le commit.

**112 FK**.

| Parents par enfant | Enfants par parent | Nombre de FK |
|---|---|---:|
| 0 au commit | 0 au commit | 1 |
| 0..1 | 0..n | 91 |
| 1 | 0..1 | 1 |
| 1 | 0..n | 18 |
| 1 (technique) | 1 (technique) | 1 |
