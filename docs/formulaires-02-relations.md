# Relations patrimoniales dans les fiches Desktop

Depuis la version 0.9.11, les actions de rattachement et de transfert suivent la [recette RECETTE-01](GEMAPI-RECETTE-01.md#créer-rattacher-transférer). Les parcours ci-dessous documentent la version 0.9.6.

Depuis [FORMULAIRES-03](GEMAPI-FORMULAIRES-03.md), les fiches proposent également un contexte ascendant navigable, l’historique des observations d’un désordre et une galerie photographique paginée. Ces compléments de consultation ne remplacent pas les listes directes et leurs commandes décrites ci-dessous.

## Parcours depuis une fiche

Dans l’onglet **Relations**, choisir la famille puis double-cliquer sur la ligne ou utiliser **Ouvrir la fiche**. Une fenêtre distincte s’ouvre. Fermer cette fenêtre ramène au parent avec la même famille sélectionnée. L’affichage présente la désignation et, lorsqu’il existe, le commentaire, le type ou la date. La table de photographies d’une observation présente une vignette et la date de prise de vue.

**Créer depuis cette fiche** ouvre la saisie de la famille sélectionnée avec le parent prérempli. Elle utilise l’outil métier existant pour les digues, les sections, les tronçons, les sept familles secondaires, les prestations et le suivi. Pour les ouvrages et stockages AH, le dessin sur la carte précède le formulaire natif de la composante. Ce dernier parcours nécessite l’enregistrement de la session native. Les outils métier qui disposent de leur propre transaction demandent de terminer toute édition QGIS déjà ouverte sur la même base. La décision d’enregistrer appartient à l’utilisateur.

Pour l’une des sept familles secondaires, **Rattacher un objet existant** ouvre le choix de l’enfant, puis sa fiche métier avec le rattachement proposé. L’utilisateur peut vérifier le parent et annuler ou enregistrer. L’enregistrement remplace un éventuel parent antérieur dans le respect de la règle d’exclusivité. Les actions de suppression et de dissociation sont absentes du panneau de liste. Les deux modes autonomes existants restent accessibles dans les fiches propres des ouvrages particuliers et des équipements de mesure.

## Matrice du catalogue

Les relations portent sur les clés étrangères métier. Les variantes cartographiques d’un enfant et son catalogue partagent son UUID. Le panneau choisit une couche complète disponible dans la même base, ou rassemble les variantes en les dédupliquant par UUID. Un changement de famille interroge uniquement la famille choisie.

| Parent | Enfants proposés dans Relations |
|---|---|
| Système d’endiguement | Digues. Tronçons virtuels de ces digues en consultation, avec création depuis la digue concernée. |
| Aménagement hydraulique | Sections, ouvrages et stockages AH. |
| Digue | Tronçons virtuels, parties physiques, structures constitutives, ouvrages hydrauliques, ouvrages particuliers, équipements de mesure, cheminements, végétation, prestations, désordres et observations. |
| Section ou ouvrage AH | Parties physiques, structures constitutives, ouvrages hydrauliques, ouvrages particuliers, équipements de mesure, cheminements, végétation, prestations, désordres et observations. |
| Stockage AH | Structures constitutives, ouvrages hydrauliques, ouvrages particuliers, équipements de mesure, cheminements, végétation, prestations, désordres et observations. |
| Site terrestre | Ouvrages particuliers, cheminements, végétation, prestations, désordres et observations. |
| Chacune des sept familles secondaires | Prestations, désordres et observations directement rattachés. |
| Désordre | Observations directement rattachées. |
| Observation | Photographies. |

Le sélecteur de la fiche Désordre offre les cinq supports primaires (digue, section, ouvrage et stockage AH, site terrestre) et les sept familles secondaires. Celui de l’observation accepte aussi le désordre. Chaque changement de famille efface simultanément les anciennes FK dans le tampon d’édition du formulaire. Le sélecteur vérifie l’existence du parent et délègue à QGIS la validation ou l’annulation de la fiche. Les FK et les contraintes SQL assurent le contrôle final.

## Comparaison des parcours

| Parcours | Gestes et conséquences |
|---|---|
| A. Rattachement depuis l’enfant | Ouvrir la couche de la famille enfant, créer ou modifier la fiche, choisir famille et parent, valider. Le sélecteur unique est conservé dans la fiche. Depuis une digue, ce parcours demande de connaître la couche cible avant de commencer. |
| B. Éditeur de relations QGIS | La qualification 0.9.5 montre la création d’un enfant avec sa FK préremplie. Un essai complémentaire dans QGIS Desktop 3.44.15, sur deux couches en mémoire et une relation Digue → Partie physique, retrouve un QgsAttributeForm enfant déjà construit dans le mode tableau. Le passage au mode formulaire l’affiche dans le parent. Les deux modes présentent par défaut les commandes de suppression et de dissociation. Ces boutons peuvent être configurés individuellement. |
| C. Liste synthétique avec actions | Depuis le parent, ouvrir Relations, choisir la famille, puis Créer. Pour consulter un enfant, le double-clic ouvre sa propre fiche. Une seule table affiche la famille demandée. La consultation des tronçons indirects depuis le SE retrouve d’abord les digues du système. Le choix de famille reste disponible quand la liste est vide. |

Le parcours C équipe les fiches de la matrice. L’utilisateur conserve le parcours A pour déplacer un suivi dans sa fiche, ainsi que l’accès aux relations QGIS enregistrées dans le projet pour les autres usages. La recette humaine doit évaluer le repérage de la commande de rattachement et la lisibilité des désignations lorsque plusieurs objets ont un nom proche.

Les mesures et captures de QGIS Desktop figurent dans [la qualification graphique](recette-formulaires-02/qualification-graphique.md). La [qualification de la version 0.9.5](GEMAPI-FORMULAIRES-01B.md) documente la création et les modifications par les anciens éditeurs relationnels.
