# GEMAPI-STABILISATION-02 — Finalisation de la publication

Le 8 décembre 2026, la version Desktop **0.9.3**, modèle **902**, est retenue pour publication avec ses produits Linux existants. Cette finalisation reprend les résultats de [STABILISATION-01](GEMAPI-STABILISATION-01.md), sans rejouer les qualifications réussies. Le code fonctionnel du plugin, le SQL et les fichiers distribués restent inchangés.

## Arbitrages et limites de qualification

Linux est l’environnement canonique de construction des distributions. L’identité binaire Linux/Windows n’est pas exigée. Les différences de versions SQLite et de métadonnées SpatiaLite relevées lors de la reconstruction Windows ne justifient ni remplacement du ZIP ni affaiblissement du contrôle d’empreinte.

L’audio matériel Windows reste non qualifié : le scénario natif du premier chantier échoue en attendant le microphone. Cette réserve est acceptée pour la publication ; les quatre scénarios audio simulés réussis ne valent pas recette matérielle.

Les tests Windows précédemment réussis sont conservés comme preuves : 66 parcours natifs, dix projets, 33 tests actuels Prestations/modèle, extraction du ZIP, mise à jour 0.9.2 → 0.9.3, cycles de démonstration et rapports PDF. La recette interactive humaine Desktop complète n’est pas revendiquée. Le présent chantier autorise explicitement la publication avec ces limites ; le premier essai utilisateur Android reste une preuve distincte.

## Investigation ciblée de la fermeture 0xC0000005

Environnement inchangé : Windows 10.0.26300.9974, QGIS 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4, SpatiaLite 5.1.0. Commandes exécutées exclusivement avec cmd.exe.

Le banc initial vide directement le projet alors que ses formulaires et son outil de capture référencent encore des couches, puis appelle QApplication.quit. Les écritures et les jointures sont validées avant l’arrêt anormal. Le diagnostic a été limité à des profils jetables et au banc graphique existant ; aucune refonte du plugin n’a été entreprise.

Les témoins de fermeture normale avec et sans gemapi-qgis atteignent une boîte QGIS « Tâches actives » et dépassent leur délai de 60 secondes. Les traces montrent cette boîte également sans le plugin : le blocage n’est pas propre à son cycle de vie. Ces témoins sont des diagnostics automatisés, pas des manipulations utilisateur. Les premières sondes dont le code ne s’exécutait pas correctement n’ont pas été retenues comme preuves.

La correction est limitée à plugin/tests/qualifier_native_desktop.py : le banc libère les formulaires qu’il crée, quitte l’outil de capture, arrête le rendu, annule et attend les tâches de son instance, puis met en file la fermeture native de la fenêtre QGIS. Le projet est libéré par le cycle normal de QGIS. Le code de sortie reste contrôlé ; aucune sortie forcée ne masque un plantage.

Le rejeu ciblé final dans audits/stabilisation02-desktop-tasks se termine avec **code 0**, sans echec.txt. Il a créé l’ouvrage en CC50 depuis un affichage EPSG:4326, puis l’observation et la photo par les relations natives, contrôlé les coordonnées par PROJ et les enregistrements par une connexion indépendante, puis fermé QGIS. Les journaux du banc et des témoins sont conservés sous audits/.

Le défaut observé est ainsi rattaché à la séquence de fermeture de l’automatisation. Son mécanisme C++ exact n’a pas été établi et aucune qualification exhaustive de QGIS n’est revendiquée. Aucun plantage reproductible en utilisation interactive normale ni risque d’altération des données n’a été identifié dans cette investigation. Le résultat ne tient pas lieu de recette manuelle du gestionnaire.

## Audit et promotion Desktop

Au départ, les deux worktrees sont propres : le principal sur feat/gemapi-schema-08b à c0531f7, le second sur experiment/qfield-prestations à 1bb68e1. Fetch, worktree list, branch -avv et les deux status sont rejoués. Main et development sont à e83b086 ; legacy est à 103bd5a. Les contrôles d’ascendance confirment les avances rapides possibles pour Desktop et le départ de QField depuis 10bdead.

Le commit Desktop cb86296 qui contient ce rapport et la seule correction du banc a été promu par --ff-only vers development puis main. Aucun développement QField expérimental n’entre dans cette promotion. L’extension conserve le ZIP 0.9.3, Montagny et le QGZ canoniques Linux. La suite du rapport sur development consigne les opérations suivantes, sans intégrer QField dans main.

## Produits de référence

| Produit | SHA-256 conservé |
| --- | --- |
| ZIP Desktop 0.9.3 | 4beae5c8577b7bf92f5d8cbc42b9331425c07fc83e1a34bdbfad87a48bfeb4b8 |
| QGZ Desktop | 04a20c95a4152168996b4446b5d2818b5a37c5c51017745d21f99592ff6863f7 |
| Montagny 902 | f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802 |
| Schéma SQL 902 | 3d13a2ef34af482b774bc7b630b47236562c4dc113ceb4d1c129d0c7c2450897 |

Aucune reconstruction de ces produits n’est effectuée sous Windows dans ce chantier. Les cinq JPEG originaux et les vingt références volontairement introuvables restent conformes à leur scénario de recette.

## Opérations effectivement exécutées sur development

Le commit Desktop **cb862969d15a89e6fa7fd6a12c883b42783255cf** a été promu par avance rapide de feat/gemapi-schema-08b vers development puis main. Les deux branches ont été poussées sans force-push. Main conserve ce sommet Desktop et ne contient pas experiments/qfield.

La fusion normale de experiment/qfield-prestations (1bb68e12f5dc992e64f2aa6b3f4c4b28ac253da0) dans development est sans conflit. Les deux lignées et tous les fichiers expérimentaux sont conservés : constructeur, formulaires, catalogue, raccourci QML, scripts, tests, captures, documentation et ZIP Android. Le ZIP reste au SHA-256 54efa81e5a29dc57ceebfaa437378147bfc14611bad1b0c9dfa3ba8874a1616f.

Après fusion, les quatre tests existants de réintégration QField réussissent : treize familles et trois dimensions, 113 prestations après import, UUID et coordonnées binaires conservés, médias et commentaires, refus atomique des collisions et chemins extérieurs, conservation d’une capture héritée malgré déplacement du parent. Les premiers lancements avaient réussi leurs assertions mais échoué au nettoyage Windows : create_store utilisait le contexte transactionnel SQLite sans fermeture explicite. Une correction limitée à contextlib.closing libère maintenant ses deux connexions ; les quatre tests passent, nettoyage compris. Cette correction de ressource concerne exclusivement l’outil expérimental sur development, sans modification du plugin distribué.

Le vérificateur de formulaires existant a également été appelé sur une extraction déplacée du ZIP Android dans un profil PyQGIS Windows isolé : 28 couches et 15 relations valides, 168 objets, treize familles sur trois couches, listes filtrées, contraintes, valeurs initiales et widgets photo relatifs. Le QML, les cinq JPEG et Montagny sont identiques aux références après la lecture. Le lanceur local fournit l’environnement Windows ; le CLI historique du vérificateur conserve ses chemins Linux. Aucun nouveau lancement de QField Android n’est revendiqué.

Le contrôle exact du QML a détecté une conversion CRLF par Git sous Windows. La règle experiments/qfield/** text=auto eol=lf conserve désormais les octets canoniques des sources textuelles. Le QML est rétabli depuis le contenu vérifié du ZIP ; aucun code QML ni contenu de l’archive Android n’est changé.

La [doctrine architecturale](architecture-ecosysteme.md) et la [feuille de route](feuille-de-route.md) sont appliquées aux documents généraux sur development seulement. Les quatre chantiers sont documentés, sans début de développement fonctionnel. Le prochain est GEMAPI-FORMULAIRES-01.

Les contrôles de conservation du schéma, du plugin et des douze produits Desktop sont effectués par comparaison avec main et avec le manifeste SHA-256 du premier chantier : tous sont identiques. L’intégration n’exige pas de rejouer les qualifications Desktop réussies : ses sources et produits restent identiques.

## Conservation des historiques et nettoyage exécuté

Le commit de fusion publié est **629eb3c2ac650478c0f62365ff8fbffdafb721e6**. Ses deux parents conservent la lignée Desktop cb86296 et la lignée QField 1bb68e1. Les contrôles git merge-base --is-ancestor réussissent vers origin/main pour le sommet Desktop et vers origin/development pour le sommet QField ; main est aussi ancêtre de development. Ces contrôles portent sur tous les ancêtres des sommets, y compris les commits Windows c0531f7 et les deux commits QField. Aucun historique n’est réécrit.

Avant retrait du worktree QField, son chemin résolu a été vérifié exactement comme C:/Users/julien.lorion/gemapi-qgis-qfield, sans lien symbolique ni jonction. L’inventaire contient 349 fichiers suivis, aucun fichier supplémentaire et aucun état Git local ou ignoré à préserver. git clean -ndx ne propose rien. L’inventaire est conservé dans audits/stabilisation02-avant-nettoyage.json du répertoire principal ; aucun résultat utile n’est perdu.

Opérations réalisées après ces contrôles :

1. Retrait du worktree QField avec git worktree remove, sans --force.
2. Suppression distante de feat/gemapi-schema-08b et experiment/qfield-prestations, puis suppression locale avec git branch -d, sans -D.
3. Création du seul pointeur local legacy avec suivi origin/legacy au commit historique inchangé ; aucun checkout, commit ou push de legacy.
4. Fetch avec prune, contrôle de worktree list, branch -avv, status et ls-remote --heads.

## État final

| Branche durable | Contenu et référence |
| --- | --- |
| main / origin/main | Desktop 0.9.3, modèle 902, cb862969d15a89e6fa7fd6a12c883b42783255cf ; aucune ressource QField expérimentale |
| development / origin/development | Desktop + prototype QField, fusion 629eb3c2ac650478c0f62365ff8fbffdafb721e6, puis commit documentaire qui clôt le présent bilan |
| legacy / origin/legacy | 103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2, strictement inchangée |

Ces trois branches sont les seules branches locales et distantes restantes. Le seul worktree Windows est C:/Users/julien.lorion/gemapi-qgis, positionné sur development et suivant origin/development. L’arbre a été vérifié propre après la fusion et le nettoyage ; le commit documentaire final et son push sont suivis d’une dernière vérification. Les sorties ignorées de recette restent sous audits/. Les contrôles publics ont précédé chaque commit et les index ont été examinés avant publication.

Lors du prochain retour sous Linux, examiner séparément les anciens worktrees, leurs fichiers non suivis et leurs éventuels résultats de recette ; sauvegarder ce qui est utile, puis retirer proprement les worktrees devenus inutiles et actualiser les références. Les opérations Windows ne suppriment aucun répertoire Linux. Ne pas forcer une suppression pour contourner un état local non résolu.

Réserves maintenues : audio matériel Windows non qualifié, recette interactive Desktop complète non revendiquée, contrôles matériels Android détaillés encore à consigner. Le parcours graphique automatique Windows a réussi après correction limitée au banc ; la cause C++ précise de l’ancien arrêt n’est pas prétendue connue. Ces réserves restent visibles et les arbitrages du chantier autorisent la publication sans annoncer une qualification exhaustive.

La consolidation est terminée. Aucun chantier fonctionnel supplémentaire n’est engagé ; **GEMAPI-FORMULAIRES-01 est le prochain chantier**.
