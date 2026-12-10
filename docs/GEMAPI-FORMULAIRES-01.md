# GEMAPI-FORMULAIRES-01 — Formulaires patrimoniaux natifs

Rapport historique de la recette 0.9.4. Les demandes Python répétées constatées ensuite par l’utilisateur sont corrigées dans [FORMULAIRES-01B, version 0.9.5](GEMAPI-FORMULAIRES-01B.md), qui remplace les prérequis d’autorisation Python décrits ici.

Le 8 décembre 2026, development livre **gemapi-qgis 0.9.4 en recette Windows**, avec le **modèle 902 inchangé**. Les sept familles secondaires disposent d’un sélecteur commun **Famille du patrimoine → Patrimoine de rattachement** dans le véritable formulaire de QGIS. Les sept patrimoines structurants ont également une présentation réorganisée. Main conserve Desktop stable 0.9.3 ; legacy et le prototype QField ne sont pas modifiés.

## Utiliser la livraison

Installer [le ZIP de recette Windows courant](https://github.com/jln-codes/gemapi-qgis/blob/1690d6242bab0019fdd1b159c574063d2024b3c5/dist/gemapi-qgis-0.9.5.zip), puis ouvrir la nouvelle démonstration depuis l’extension ou copier le dossier dist complet et ouvrir [le QGZ](https://github.com/jln-codes/gemapi-qgis/blob/1690d6242bab0019fdd1b159c574063d2024b3c5/dist/prestations_demo.qgz). La base Montagny et les cinq JPEG sont conservés à l’identique. Un projet vierge créé par l’extension reçoit les mêmes formulaires.

Activer le crayon natif, créer ou ouvrir une fiche, choisir sa famille puis son parent, valider la fiche et enregistrer la session QGIS. Le changement de famille vide les anciennes FK et ne choisit aucun nouvel objet. Annuler une fiche ne modifie pas l’objet initial. Les identifiants et révisions restent dans Traçabilité, en lecture seule. Les relations sont conservées dans un onglet dédié ; les digues, sections AH et prestations gardent leurs outils spécialisés.

Les fonctions Python du formulaire doivent être autorisées dans QGIS pour le projet de confiance et l’extension doit être active. L’extension ne modifie pas cette politique du profil. Sans composant, une notice explicite remplace les listes ; les FK restent masquées et les contraintes de la base restent applicables. Après désactivation ou rechargement, fermer puis rouvrir les anciennes fiches. L’installation ne réécrit pas les QGZ personnels existants : utiliser un projet nouvellement généré pour la même base en conservant l’ancien. Aucune migration du modèle n’est nécessaire.

## Réalisation et choix techniques

`form_layout.py` enrichit le gabarit au moment de la génération du QGZ. Il applique la même présentation aux variantes géométriques et aux couches auxiliaires des familles concernées : identification en premier, rattachement, caractéristiques, commentaires et validation, puis relations et traçabilité. Les libellés sont français ; les astérisques proviennent des obligations du catalogue et du contrat métier. Dates, listes de nomenclatures, commentaires multilignes et entiers disposent de widgets adaptés. Les valeurs réelles ou textuelles particulières du modèle ne sont pas artificiellement bornées pour convenir à un widget.

`patrimony_forms.py` fournit le seul composant PyQt configurable. Il est initialisé dans `QgsAttributeForm`, utilise les FK existantes et passe par les widgets et la sauvegarde native de QGIS. Il n’exécute aucune écriture SQL et n’ouvre pas de fenêtre métier de remplacement. `QgsAttributeFormInterface` vérifie le choix avant l’écriture et le statut des contraintes natives désactive la validation lorsque le rattachement est incomplet. Les FK sont portées par des widgets natifs `Hidden`, regroupés dans un conteneur invisible ; leurs notifications mettent à jour les contraintes et l’état modifié du formulaire.

Les listes lisent les couches de la même base, avec leur transaction QGIS, et non une connexion indépendante qui ignorerait les parents non encore enregistrés. Les ouvrages, stockages et sections AH indiquent leur aménagement parent. Les homonymes reçoivent une référence complémentaire ; un UUID n’est pas utilisé comme désignation principale. Un parent devenu indisponible est signalé et ne peut pas être validé sans correction.

Les mécanismes effectivement expérimentés sont le formulaire natif à onglets, son initialisation Python, le composant PyQt, l’interface de validation et les widgets natifs masqués. Les API des widgets personnalisés multifields ont été examinées, sans imposer une nouvelle fabrique persistante à tous les projets. QML n’a pas été exclu : le prototype mobile a servi de référence ergonomique, mais aucun nouveau composant Qt Quick ni code QML/JavaScript n’a été développé ici. Les QML de styles QGIS, les éléments Qt Quick de formulaire et les extensions propres à QField restent des mécanismes distincts.

Deux observations expérimentales ont guidé la mise au point. Le widget texte émet une représentation textuelle de NULL, inadaptée au contrat des FK ; le widget Hidden conserve la valeur QVariant et reçoit une notification explicite. Par ailleurs, un retour vrai de `QgsAttributeForm.save()` peut correspondre à une écriture refusée par une interface : le banc vérifie donc le nombre d’objets et la base indépendante. Ces comportements sont visibles dans le [code QGIS 3.44.13 du formulaire](https://github.com/qgis/QGIS/blob/final-3_44_13/src/gui/qgsattributeform.cpp) et du [widget masqué](https://github.com/qgis/QGIS/blob/final-3_44_13/src/gui/editorwidgets/qgshiddenwidgetwrapper.cpp).

## Matrice métier vérifiée

La matrice est réutilisée depuis `linked_objects.SUPPORTS` et `AUTONOMOUS`, avec les champs de `record.TARGETS`. Un test la confronte aux véritables clés étrangères et aux règles du catalogue Montagny installé.

| Famille | Parents proposés | Autonome |
| --- | --- | --- |
| Parties physiques | Digue, ouvrage AH, section AH | Non |
| Structures constitutives | Digue, ouvrage AH, section AH, stockage AH | Non |
| Ouvrages hydrauliques | Digue, ouvrage AH, section AH, stockage AH | Non |
| Ouvrages particuliers | Digue, ouvrage AH, section AH, stockage AH, site terrestre | Oui |
| Équipements de mesure | Digue, ouvrage AH, section AH, stockage AH | Oui |
| Cheminements | Digue, ouvrage AH, section AH, stockage AH, site terrestre | Non |
| Végétation | Digue, ouvrage AH, section AH, stockage AH, site terrestre | Non |

L’ordre des listes peut différer de ce tableau sans changer les parents autorisés. Aucune FK n’a été remplacée par un couple type/id ; aucun champ métier ou changement physique n’a été ajouté. La table prestations, ses contraintes, déclencheurs, captures et mesures historiques sont inchangés.

## Qualification Windows

Environnement : Windows 10.0.26300.9974, QGIS Desktop 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4 et SpatiaLite 5.1.0. Les commandes de ce chantier utilisent exclusivement cmd.exe. Les essais utilisent des copies fictives sous audits et des profils neufs avec le plugin extrait du ZIP ; aucun profil utilisateur ni base personnelle n’est modifié.

Le banc `qualifier_patrimony_forms.py` ouvre les véritables formulaires de QGIS Desktop. Pour chaque famille, il vérifie création, écriture puis relecture indépendante, réouverture, changement de parent dans une famille lorsque plusieurs objets sont disponibles, changement de famille, absence de choix automatique et de FK résiduelle, annulation, refus d’un parent absent ou inexistant, conservation binaire de la géométrie et création d’une observation par la relation enfant. Les deux modes autonomes sont enregistrés puis relus. Les [résultats par famille](recette-formulaires/resultats.json) sont conservés avec les captures.

Un parent AH créé dans le groupe transactionnel est absent de la connexion indépendante avant COMMIT, mais présent dans le sélecteur. Son enfant peut être créé et les deux sont retrouvés après enregistrement. Le parcours complémentaire contrôle les sept formulaires structurants, la modification depuis la table attributaire en mode formulaire avec persistance, le mode Identification du formulaire, la réouverture du projet, la désactivation avec une fiche ouverte, la notice sans extension et le rechargement de celle-ci. Le mode Identification est exercé par l’API native ; aucun clic manuel humain sur l’outil d’identification n’est revendiqué.

Le banc graphique existant `qualifier_native_desktop.py` est réutilisé pour le crayon natif sur une base vierge CC50 affichée en EPSG:4326, suivi d’une observation et d’une photographie créées par les relations. Son adaptation se limite au choix explicite Objet autonome et à la gestion des autorisations de son profil de recette. Sa fermeture conserve le cycle corrigé dans STABILISATION-02 : libération de ses formulaires, retour à l’outil de déplacement, arrêt du rendu, annulation et attente des tâches, puis fermeture normale de la fenêtre QGIS.

| Contrôle | Résultat |
| --- | --- |
| Contrats de présentation, matrice SQL, périmètre et répétabilité du QGZ | 4 tests réussis |
| Prestations, captures, PDF, chemins photo, sessions, contrats d’objets liés et modèle | 33 tests existants réussis |
| Écritures natives, géométries simples/multiples, contraintes, concurrence et suppressions | 66 parcours existants réussis |
| Bases vierges et projets | 10 SCR, 67 couches et 184 relations valides ; déplacement avec espaces réussi |
| Rapports PDF | 24 fiches, synthèse 3 pages, 161 observations sur 8 pages, 5 bilans sur 1 page |
| Photographies | 85 références disponibles sur 5 JPEG ; 20 mentions Photographie indisponible |
| Mise à jour du ZIP 0.9.3 vers 0.9.4 | Réussie, avec 3 rechargements, intégrité, baux, collecte et reprise après interruption |

Les premiers essais du banc sont conservés sous audits avec leurs erreurs ; ils ne comptent pas comme qualifications réussies. Les sondes hors Desktop se sont arrêtées lors de la construction du formulaire ; elles ont été remplacées par le véritable Desktop. Certains premiers lancements Desktop ont atteint leur délai sur les demandes Python imbriquées. Le banc final vérifie qu’il utilise son propre profil sous audits, n’autorise le code que pour cette session isolée et remet le mode Demander avant fermeture. Cela ne modifie pas la politique de l’utilisateur.

Un défaut du composant a été trouvé à la réouverture : un rappel de validation pouvait référencer une couche déjà détruite. Le correctif arrête le rappel à la destruction et contrôle la durée de vie de la couche. Le rejeu des parcours complémentaires se termine avec code 0, sans fichier d’erreur asynchrone. Les essais réussis du crayon et du parcours complémentaire ferment normalement QGIS ; aucun arrêt forcé n’est compté comme réussite. Le test existant de mise à jour émet un ResourceWarning sur un collecteur intermédiaire, mais valide ses assertions et sort avec code 0.

Une capture complémentaire de la table a ensuite dépassé les 60 secondes d’attente des tâches à la fermeture ; elle n’est pas comptée comme un parcours réussi. Dans ce banc synchrone, `processEvents()` ne suffit pas à traiter les suppressions DeferredDelete des formulaires qu’il possède. Le banc les traite explicitement après fermeture, puis annule aussi les tâches apparues pendant ce nettoyage. Le rejeu ciblé final `audits/forms-table-final` sort avec code 0, sans erreur asynchrone. La matrice complète de livraison `audits/forms-livraison` et le crayon sur le ZIP livré `audits/forms-crayon-livraison` sortent également avec code 0. Le composant distribué n’est pas remanié pour ce dernier ajustement du banc.

Ces résultats sont des tests automatisés et des parcours graphiques automatisés. Ils ne constituent pas une recette manuelle réalisée à la place du gestionnaire. L’essai utilisateur Android positif concerne le prototype QField antérieur ; aucune nouvelle validation utilisateur mobile n’est revendiquée.

## Captures des formulaires réels

| Famille | Création avec rattachement | Modification |
| --- | --- | --- |
| Partie physique | [Création](recette-formulaires/parties_physiques-creation-apres.png) | [Fiche existante](recette-formulaires/parties_physiques-modification.png) |
| Structure constitutive | [Création](recette-formulaires/structures_constitutives-creation-apres.png) | [Fiche existante](recette-formulaires/structures_constitutives-modification.png) |
| Ouvrage hydraulique | [Création](recette-formulaires/ouvrages_hydrauliques-creation-apres.png) | [Fiche existante](recette-formulaires/ouvrages_hydrauliques-modification.png) |
| Ouvrage particulier | [Création](recette-formulaires/ouvrages_particuliers-creation-apres.png) | [Fiche existante](recette-formulaires/ouvrages_particuliers-modification.png) |
| Équipement de mesure | [Création](recette-formulaires/equipements_mesure-creation-apres.png) | [Fiche existante](recette-formulaires/equipements_mesure-modification.png) |
| Cheminement | [Création](recette-formulaires/cheminements-creation-apres.png) | [Fiche existante](recette-formulaires/cheminements-modification.png) |
| Végétation | [Création](recette-formulaires/vegetation-creation-apres.png) | [Fiche existante](recette-formulaires/vegetation-modification.png) |

États avant et après choix de famille : partie physique [avant](recette-formulaires/parties_physiques-creation-avant.png), [famille seule](recette-formulaires/parties_physiques-famille-seule.png) ; ouvrage particulier [avant](recette-formulaires/ouvrages_particuliers-creation-avant.png), [famille seule](recette-formulaires/ouvrages_particuliers-famille-seule.png). Aucun objet n’est choisi automatiquement dans le second état.

[Digue structurante](recette-formulaires/digues-structurant.png) · [Table attributaire](recette-formulaires/table-attributaire.png) · [Après réouverture](recette-formulaires/identification-apres-reouverture.png) · [Extension désactivée](recette-formulaires/extension-desactivee-notice.png).

## Réutilisation future pour QField

Les contrats réutilisables sont les familles et parents autorisés, les règles d’autonomie, les nomenclatures du catalogue, les libellés avec contexte AH et distinction des homonymes, l’ordre des groupes, les obligations et valeurs initiales. L’interface mobile peut conserver QML/JavaScript tandis que Desktop utilise PyQt et les transactions natives. Le code de présentation n’est pas artificiellement partagé entre technologies.

Le prototype QField validé, son ZIP Android, ses formulaires, catalogue, raccourci Depuis cet objet, scripts, tests et captures restent identiques au sommet initial 5d703ee. Aucun développement de collecte mobile patrimoniale, de réintégration dans le plugin ou de Surveillance n’est engagé.

## Construction et intégrité des produits

La base canonique Montagny est réutilisée, sans reconstruction Windows. Son SHA-256 reste `f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802` ; celui du schéma SQL reste `3d13a2ef34af482b774bc7b630b47236562c4dc113ceb4d1c129d0c7c2450897`. Les empreintes du QGZ, du ZIP et du TAR embarqué sont actualisées dans [le manifeste de recette](recette-formulaires/empreintes.json) et `demo_storage.py`. Les contrôles de taille et SHA-256 du TAR ne sont pas affaiblis ; le test de mise à jour refuse toujours une archive corrompue.

Le constructeur accepte maintenant `--reference-demo` pour empaqueter une démonstration déjà préparée : il applique le même contrôle strict d’empreinte embarquée. Avec le Python de QGIS, la recette peut être reproduite par `python plugin/tools/build_plugin.py --reference-demo dist --sortie audits/gemapi-qgis-0.9.4-recette-windows.zip`. Le QGZ est régénérable à partir du gabarit et de `form_layout.py` ; sa génération répétée est identique dans l’environnement qualifié. Les notices identifient la distribution Windows comme recette.

Linux demeure l’environnement canonique. Dernière étape à effectuer sur un clone propre Linux : reconstruire dans un nouveau dossier avec `python3 plugin/tools/build_plugin.py --distribution audits/distribution-linux-094`, vérifier les empreintes avec les contrôles existants, puis qualifier le ZIP extrait en profil QGIS vierge et les parcours graphiques. Une différence de base reconstruite doit être investiguée ; elle ne justifie pas de relâcher les vérifications. Aucune construction canonique Linux 0.9.4 n’est revendiquée ici.

## État Git et limites

Le chantier part de development/origin/development à `5d703eecac6a49017df43ed2b5c2f77575fbb8fc`, après fetch et vérification de l’état propre. Il travaille dans le seul worktree principal, sans création d’un worktree permanent. La livraison est commitée et poussée uniquement sur development. Main reste `cb862969d15a89e6fa7fd6a12c883b42783255cf`, legacy reste `103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2` ; aucun force-push ni changement de leurs produits. Le contrôle de contenu public et l’examen de l’index précèdent le commit ; les résultats temporaires restent sous audits.

Réserves : construction et recette Linux 0.9.4 à effectuer ; recette interactive humaine Desktop à réaliser ; audio matériel Windows toujours non qualifié et hors périmètre. La modification collective des rattachements n’est pas proposée. Les formulaires existants de désordres, observations et photographies sont conservés, sans refonte fonctionnelle. GEMAPI-SURVEILLANCE-01 reste un chantier distinct non commencé.
