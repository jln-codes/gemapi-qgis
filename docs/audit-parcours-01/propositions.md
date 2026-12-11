# Propositions soumises à arbitrage

Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). Aucune de ces modifications n’est engagée.

## R01 — Synthèses multiniveaux et filiation

**Catégorie : Conserver**

**Problème.** Risque de confondre richesse analytique et obligation de navigation.

**Composants.** patrimoine, admin_dashboard, feature_details

**Modification envisagée.** Préserver les calculs, distinguer indicateurs agrégés et listes directes.

**Acquis préservés.** Identités, filiation, surfaces, statistiques et rapports.

**Fonctions supprimées éventuellement.** Aucune.

**Bénéfices.** Garder la valeur de pilotage.

**Risques.** Un changement de libellé pourrait suggérer de faux liens directs.

**Dépendances.** Contrats 905 et futurs périmètres QField.

**Complexité.** Faible pour la clarification ; aucun recalcul demandé.

**QField.** Partager les règles de périmètre, pas les tableaux Qt.

**Validation utilisateur.** Confirmer la séparation synthèse / relations.

## R02 — Donner une vocation stable à Synthèse et Relations

**Catégorie : Simplifier**

**Problème.** Même composante ouvrable dans les deux onglets, avec modalité différente ; exception SE–tronçons indirecte.

**Composants.** Summary.open_component, Relations.open_child/related

**Modification envisagée.** Synthèse pour le diagnostic ; Relations pour liens directs et gestion. Renommer/identifier la consultation indirecte des tronçons.

**Acquis préservés.** Toutes les statistiques et les raccourcis utiles.

**Fonctions supprimées éventuellement.** Éventuellement un lien redondant, seulement après choix utilisateur.

**Bénéfices.** Moins d’ambiguïté sur le contenu et le retour.

**Risques.** Retirer un raccourci peut augmenter les gestes.

**Dépendances.** Choix de la destination des liens.

**Complexité.** Faible à moyenne.

**QField.** Principe de distinction réutilisable ; interface différente.

**Validation utilisateur.** Conserver les liens de synthèse, les limiter, ou ouvrir une liste filtrée ?

## R03 — Clarifier les verbes et les raccourcis opérationnels

**Catégorie : Simplifier**

**Problème.** Visite/observation et Ouvrir/Modifier ne désignent pas toujours le même geste.

**Composants.** feature_details, surveillance, form_relations, plugin.open_prestation

**Modification envisagée.** Libellés Ajouter une observation au désordre / Consigner une visite du patrimoine ; séparer consultation et modification d’une prestation.

**Acquis préservés.** Préremplissage depuis la carte ou le parent et modules spécialisés.

**Fonctions supprimées éventuellement.** Un doublon visuel éventuel entre bouton et action, pas le service partagé.

**Bénéfices.** Prévisibilité pour un novice.

**Risques.** Habitudes à accompagner ; accès clavier/menu à préserver.

**Dépendances.** Inventaire des appels et recette des droits.

**Complexité.** Faible à moyenne.

**QField.** Vocabulaire partagé pertinent.

**Validation utilisateur.** Quel raccourci garder visible sur les fiches ?

## R04 — Rejoindre une liste native filtrée plutôt qu’empiler

**Catégorie : Approfondir avant décision**

**Problème.** Chaque lien ajoute une fiche ; un ancêtre déjà ouvert est dupliqué.

**Composants.** form_relations, feature_details.open_object, QgisInterface.showAttributeTable, QgsDualView

**Modification envisagée.** Étudier une fenêtre de famille réutilisable, avec filtre et activation d’entité ; conserver une ouverture séparée volontaire.

**Acquis préservés.** Édition native, contextes, contraintes et synthèses.

**Fonctions supprimées éventuellement.** Aucune suppression immédiate de liens.

**Bénéfices.** Moins de fenêtres, navigation sérielle plus simple.

**Risques.** Écraser filtre, sélection ou brouillon ; vues et FID différents pour un UUID ; fenêtre modale existante.

**Dépendances.** Politique explicite de retour et de validation, couches visibles/catalogues, tests multi-projets.

**Complexité.** Moyenne à élevée ; API disponible mais orchestration non qualifiée.

**QField.** Ne pas porter cette gestion de fenêtres sur mobile.

**Validation utilisateur.** Réutiliser une fenêtre par famille ? Conserver des comparaisons côte à côte ?

## R05 — Réduire les éditeurs alternatifs du patrimoine stable

**Catégorie : Approfondir avant décision**

**Problème.** LinkedDialog et LinearDialog recouvrent une partie des formulaires natifs.

**Composants.** linked_dialog, linear_dialog, form_relations, plugin menus

**Modification envisagée.** Comparer champ par champ et geste par geste ; privilégier le natif pour les attributs puis retirer seulement les parcours devenus équivalents.

**Acquis préservés.** Capture multi-géométrie, préremplissage, contrôles de révision et intégrité.

**Fonctions supprimées éventuellement.** À terme certains menus/éditeurs patrimoniaux, jamais avant couverture native démontrée.

**Bénéfices.** Moins de maintenance et de différences de widgets.

**Risques.** Perdre les garanties de concurrence, la création depuis parent ou un cas de géométrie.

**Dépendances.** Essais d’écriture indépendants sur chaque famille et couche.

**Complexité.** Moyenne à élevée.

**QField.** Définitions de champs partageables ; aucun dialogue Python transposable.

**Validation utilisateur.** Quelles opérations patrimoniales nécessitent réellement l’éditeur spécialisé ?

## R06 — Transfert et éditeur tracé–tronçons atomiques

**Catégorie : Conserver**

**Problème.** Une simplification visuelle pourrait supprimer des garanties transactionnelles spécifiques.

**Composants.** reparent_dialog, linked_objects.change_parent, secteurs.save_sectors

**Modification envisagée.** Conserver les services ; seulement harmoniser leur accès après décision.

**Acquis préservés.** FK atomiques, révision, identité, descendants et cohérence des intervalles.

**Fonctions supprimées éventuellement.** Aucune fonctionnalité métier.

**Bénéfices.** Éviter un retour à des écritures incohérentes.

**Risques.** Trop cacher les commandes les rendrait introuvables.

**Dépendances.** Contraintes du modèle 905.

**Complexité.** Faible pour l’accès ; service inchangé.

**QField.** Même contrat à garantir au retour terrain, pas le même écran.

**Validation utilisateur.** Valider ces exceptions au principe du tout natif.

## R07 — Lecture seule des données opérationnelles Desktop

**Catégorie : Approfondir avant décision**

**Problème.** Prestations consultatives, surveillance éditable de deux manières.

**Composants.** form_layout, native_edit, SurveillanceHome, photos, relations

**Modification envisagée.** Comparer maintien mixte, consultation seule par défaut avec mode expert, ou exclusivité des modules. Aucun changement dans cet audit.

**Acquis préservés.** Consultation native, historique, galeries et intégrité.

**Fonctions supprimées éventuellement.** Si choisie : création/édition/suppression natives sur toutes les variantes concernées.

**Bénéfices.** Validation métier plus homogène et points d’entrée clarifiés.

**Risques.** Perte de suppression des désordres/observations et de correction des photos, non couvertes dans l’accueil Surveillance actuel ; blocage des relations natives.

**Dépendances.** Couverture CRUD complète, traitement de médias, droits et secours en absence du plugin.

**Complexité.** Élevée si exclusivité complète ; pas un simple drapeau readOnly.

**QField.** Politique de projet Desktop distincte : mobile doit conserver ses formulaires de collecte qualifiés.

**Validation utilisateur.** Doit-on réserver l’édition régulière aux modules ? Quel mode expert et quelles suppressions ?

## R08 — Branches historiques inaccessibles, après vérification des appelants

**Catégorie : Supprimer**

**Problème.** suivi.Fiche conserve les anciennes saisies désordre/observation redirigées par ouvrir.

**Composants.** suivi.Fiche, suivi.destination/FIELDS, tests historiques

**Modification envisagée.** Proposer la suppression ciblée des seules branches sans appel courant, dans un chantier validé.

**Acquis préservés.** Contrats FIELDS/REFS/destination et métadonnées photographiques à préserver ou remplacer explicitement.

**Fonctions supprimées éventuellement.** Code ancien démontré sans usage ; pas de suppression pendant l’audit.

**Bénéfices.** Réduire la confusion technique.

**Risques.** Anciens projets/actions externes ou tests appelant directement Fiche.

**Dépendances.** Recherche des usages et décision de compatibilité des projets existants.

**Complexité.** Moyenne.

**QField.** Aucun code Python mobile à retirer.

**Validation utilisateur.** Accepter de retirer ces anciens points d’API après inventaire ?

## R09 — Mesurer les requêtes et fenêtres sur des volumes adaptés

**Catégorie : Approfondir avant décision**

**Problème.** Relations rematérialise sa liste ; changements d’onglet et éditionStopped déclenchent plusieurs lecteurs.

**Composants.** Relations.refresh, Details.refresh, Summary.refresh, parent_rows

**Modification envisagée.** Mesurer hors audit avant tout cache, pagination ou mutualisation supplémentaire.

**Acquis préservés.** Données validées, absence de chargement photographique global.

**Fonctions supprimées éventuellement.** Aucune.

**Bénéfices.** Traiter un coût prouvé plutôt qu’une hypothèse.

**Risques.** Caches périmés et confusion des tampons transactionnels.

**Dépendances.** Linux 3.44.15 et scénarios fictifs dimensionnés, protocole comparable.

**Complexité.** Moyenne.

**QField.** Mesures propres à chaque appareil ; ne pas extrapoler les chiffres Desktop.

**Validation utilisateur.** Volumes et temps d’attente acceptables à définir.
