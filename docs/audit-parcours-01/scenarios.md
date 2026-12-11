# Douze scénarios de référence

Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). Comparaison des parcours ; aucun changement proposé n’est implémenté.

## S01 — Consulter les digues d’un SE

**Parcours disponibles.** Synthèse SE → lien digue → fermer → autre lien ; Relations SE → digue → fermer ; couche Digues filtrée → liste des entités.

**Comparaison.** La table filtrée permet la série dans une seule fenêtre. La synthèse reste utile pour choisir une digue à partir de ses indicateurs.

**Proposition.** Natif pour la série ; lien conservé comme raccourci ponctuel.

## S02 — Digue puis parties physiques

**Parcours disponibles.** Digue → Relations → Parties physiques → Ouvrir ; couche Parties physiques → filtre digue.

**Comparaison.** Le premier conserve le contexte mais ajoute une fenêtre par objet ; le second facilite le balayage d’une famille.

**Proposition.** Conserver le raccourci direct et étudier une ouverture de liste filtrée.

## S03 — Créer un ouvrage particulier sur digue

**Parcours disponibles.** Couche ouvrages particuliers → crayon/dessin → famille/digue ; Digue → Relations → créer ; menu Créer un objet lié.

**Comparaison.** Le raccourci parent préremplit ; le natif évite l’éditeur alternatif mais nécessite la bonne variante géométrique.

**Proposition.** Choix utilisateur entre natif et raccourci direct ; aucun départ par SE nécessaire.

## S04 — Modifier un équipement

**Parcours disponibles.** Table Équipements → fiche native ; action Ouvrir la fiche de l’objet lié → LinkedDialog.

**Comparaison.** Deux jeux de widgets et validations ; le formulaire natif possède déjà calendrier et nomenclatures.

**Proposition.** Privilégier la fiche native pour l’inventaire courant ; inventorier les écarts avant retrait de LinkedDialog.

## S05 — Transférer une partie physique

**Parcours disponibles.** Fiche native → Transférer ; LinkedDialog → même transfert.

**Comparaison.** Même service atomique, parent existant verrouillé en saisie native.

**Proposition.** Conserver le service et un accès intelligible ; pas de remplacement par plusieurs modifications de FK.

## S06 — Prestation sur cours d’eau

**Parcours disponibles.** Accueil → Créer une prestation → cours d’eau et objet ; gestion → nouvelle ; assistant → brouillon contrôlé.

**Comparaison.** Cours d’eau racine ; les références hydrographiques d’une digue/AH ne changent pas la filiation.

**Proposition.** Module Prestations, sans hiérarchie préalable.

## S07 — Prestation sur objet secondaire

**Parcours disponibles.** Accueil → créer → famille/objet ; objet déjà consulté → Relations → créer une prestation.

**Comparaison.** Le raccourci évite une sélection répétée ; le parent secondaire reste le véritable rattachement.

**Proposition.** Conserver les deux si les libellés disent clairement créer ou modifier.

## S08 — Signaler un désordre sur digue

**Parcours disponibles.** Surveillance → signaler → digue ; sélection carte ; bouton de fiche ; action Surveillance ; Relations.

**Comparaison.** Les raccourcis convergent vers le même éditeur ; visite/observation divergent dans les libellés.

**Proposition.** Module principal et un raccourci contextuel : harmoniser avant de supprimer.

## S09 — Nouvelle observation du même désordre

**Parcours disponibles.** Surveillance → chercher désordre → Ajouter une observation ; fiche désordre → bouton ; Relations → créer observation ; action carte.

**Comparaison.** Même UUID désordre, nouvelle observation. La correction est une opération distincte.

**Proposition.** Préserver le raccourci d’activité fréquente et rendre Ajouter/Modifier explicites.

## S10 — Historique et photos

**Parcours disponibles.** Désordre → Historique → observation → galerie → image ou fiche photo ; Relations propose aussi les observations.

**Comparaison.** L’historique apporte la chronologie ; la galerie charge à la demande. Les ouvertures ajoutent des fenêtres.

**Proposition.** Conserver le contenu spécialisé, étudier la navigation et le retour.

## S11 — Revenir au patrimoine initial

**Parcours disponibles.** Fermer les enfants ; choisir la fenêtre initiale ; cliquer sur un ancêtre du contexte.

**Comparaison.** Le lien d’ancêtre crée une nouvelle fenêtre, il ne revient pas à l’instance précédente.

**Proposition.** Évaluer activation de l’instance existante ou accès explicite à la liste familiale ; conflits d’édition à traiter.

## S12 — Changer de famille

**Parcours disponibles.** Panneau natif des couches → table/identification ; liens ascendants/descendants.

**Comparaison.** Le panneau des couches évite le parcours obligatoire d’une hiérarchie. Les catalogues regroupent les variantes géométriques.

**Proposition.** Conserver et mieux documenter les moyens natifs ; pas de catalogue global supplémentaire.
