# GEMAPI-STABILISATION-01 — Qualification Windows, publication et consolidation Git

**Suite du chantier :** les arbitrages et la résolution du parcours graphique automatisé sont consignés dans [GEMAPI-STABILISATION-02](GEMAPI-STABILISATION-02.md). Les réserves et blocages ci-dessous décrivent l’état historique du premier chantier, avant cette finalisation.

Le 8 décembre 2026, les qualifications automatisées des écritures natives, des projets, des prestations, des rapports et des démonstrations temporaires ont été rejouées sur Windows. **La publication stable reste suspendue** : le parcours graphique enregistre ses résultats mais QGIS termine sur une violation d’accès à la fermeture ; la recette interactive Desktop du gestionnaire n’est pas confirmée. L’audio matériel reste non qualifié. Ce rapport ne vaut pas validation utilisateur.

## Environnement réel

| Composant | Version réellement chargée |
| --- | --- |
| QGIS Desktop / PyQGIS | 3.44.13-Solothurn |
| Python QGIS | 3.12.13, MSC v.1944, AMD64 |
| SQLite | 3.53.4 |
| SpatiaLite | 5.1.0 |
| Rendu de contrôle PDF | Ghostscript 10.06.0, installé sur le poste |

Installation : C:/Program Files/QGIS 3.44.13. Poste Windows réel, version 10.0.26300.9974 relevée avec ver, fuseau Europe/Paris. Les versions ont été relevées avec le Python fourni avec QGIS et SELECT spatialite_version(). Les tests n’ont pas utilisé une émulation Linux.

Les premiers lancements ont échoué dans le bac à sable, puis dans le shell configuré par défaut avec une erreur Windows 1260. **cmd.exe fonctionne** ; le blocage initial ne concernait donc pas tous les exécutables. Toutes les commandes ont ensuite été exécutées explicitement avec cmd.exe. La consigne de ne jamais utiliser PowerShell est inscrite dans AGENTS.md. L’environnement OSGeo4W nettoie PATH et PYTHONPATH : un lanceur local sous audits/ les complète avec Git et les sources de tests. Les chemins courts Windows évitent les problèmes de guillemets du transport de commandes. Les essais ne requièrent pas de service IA payant.

## Audit Git préalable

Les chemins réels et les worktrees ont été vérifiés avec git worktree list, puis git fetch --all --prune, git branch -avv et git status dans chacun. Le worktree QField était propre. Le principal ne contenait que le rapport préliminaire non suivi créé par cette session ; aucune modification utilisateur préexistante n’a été relevée par git status. Les sorties ignorées existantes sous audits/ ont été conservées.

| Worktree | Branche | Sommet initial |
| --- | --- | --- |
| C:/Users/julien.lorion/gemapi-qgis | feat/gemapi-schema-08b | 10bdead61a45368597e220e3f857ffdbb1ef14cb |
| C:/Users/julien.lorion/gemapi-qgis-qfield | experiment/qfield-prestations | 1bb68e12f5dc992e64f2aa6b3f4c4b28ac253da0 |

Les deux rapports docs/GEMAPI-NATIVE-EDIT-01.md et docs/GEMAPI-QFIELD-01.md ont été lus dans leurs worktrees respectifs. Le second n’existe pas encore dans la lignée Desktop.

Les trois contrôles git merge-base --is-ancestor ont réussi : origin/main et origin/development sont ancêtres de 10bdead ; 10bdead est ancêtre de la branche QField. Les deux commits QField sont 4ace317 et 1bb68e1. Une avance rapide Desktop vers development puis main était possible avant les commits Windows. Après un commit de qualification Desktop, une fusion normale sera nécessaire pour réunir cette lignée et QField dans development.

git ls-remote --heads origin confirme les cinq références initiales annoncées : main et development à e83b086bb47a1ca29fe9203ba9f87a819c2a0864, legacy à 103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2 et les deux branches temporaires aux sommets indiqués ci-dessus. L’état après publication du rapport doit être lu dans l’historique de ce fichier et dans le bilan de session.

## Résultats automatisés Windows

| Épreuve existante | Résultat et portée |
| --- | --- |
| qualifier_native_edit.py | Réussite, code 0 : 22 sources dans chacune des bases vierges 2154 et 3950 et une copie de Montagny, soit 66 parcours. Douze familles, UUID, FID, auteur, parent/enfant dans la même transaction, modification attributaire et géométrique, géométries simples/multiples, rollback, suppression sous contraintes, relecture externe, intégrité, contexte et réouverture. |
| qualifier_projets_901.py | Réussite, code 0 : dix SCR, 67 couches et 184 relations valides, opérations approfondies dans trois SCR, premiers objets, déplacement dans un dossier avec espaces. |
| Suite actuelle Prestations/modèle | 33 tests réussis, code 0 : test_edit_integration, test_record, test_linked_contract, test_photo_paths, test_pdf_runtime, test_session_data, test_capture_lifecycle, test_simplification_reports_901 et test_simplification_901. |
| qualifier_distribution_901.py | Réussite, code 0 : véritable ZIP extrait, profil vierge, référence contrôlée, deux démos indépendantes, base CC50, collecte après fermeture, refus des anciens modèles sans écriture. |
| test_demo_update.py | Réussite, code 0, avec les véritables ZIP 0.9.2 et 0.9.3 : passage 901 → 902, trois rechargements, baux, intégrité, fournisseur encore ouvert, interruption et fermeture normale. Un ResourceWarning sur un collecteur encore vivant apparaît ; les assertions de disparition des copies et le processus parent se terminent correctement. |
| qualifier_rapports_901.py | Réussite, code 0 : 24 fiches pour 24 prestations, synthèse de trois pages, 161 observations sur huit pages et cinq secteurs sur une page. |

Les tests Prestations exercent la création, la modification et la suppression par l’API métier du plugin, les treize familles de rattachement, les révisions, les refus transactionnels et la conservation des captures et mesures historiques. Ils ne constituent pas une recette interactive de l’interface Prestations. Aucun écart du modèle 902 n’a été détecté dans ces contrôles actuels.

Les PDF contrôlent 85 références valides couvrant les cinq JPEG et exactement vingt références volontairement introuvables. Le texte extrait contient vingt mentions « Photographie indisponible ». Les vingt fichiers absents n’ont pas été créés. Les 24 pages ont été rendues avec Ghostscript puis examinées sur une planche ; les pages 1 et 5 ainsi que le bilan des secteurs ont aussi été examinés séparément. Cartes hors ligne, photographies et texte du cas manquant sont visibles et lisibles. Il ne s’agit pas d’une qualification des fonds IGN ou des services réseau.

### Échecs initiaux et corrections limitées aux tests

Le premier lancement de la suite n’avait pas les chemins d’import des modules de tests après réinitialisation de l’environnement OSGeo4W. Un lanceur local fournit ces chemins ; aucun code fonctionnel n’a été modifié.

Le test natif terminait ses 66 parcours mais échouait à supprimer ses copies temporaires, car le pool de connexions SpatiaLite gardait les fichiers ouverts sous Windows (WinError 32). Le script appelle maintenant app.exitQgis() avant la sortie du dossier temporaire. Le rejeu complet passe, nettoyage compris.

Le lanceur graphique accepte maintenant --qgis pour désigner l’exécutable Windows et conserve PYTHONPATH sous Windows pour le sous-processus de préparation. Le parcours Linux par défaut est conservé. Aucune rétrocompatibilité métier n’est ajoutée.

Une première suite de 38 tests comprenait aussi test_mod_geom_project : deux échecs et trois erreurs concernaient ce module historique, dont les attentes portent sur les vues et noms du modèle 900, une sonde de vue inscriptible abandonnée et le nettoyage de fichiers encore ouverts. Il n’est pas déclaré réussi et n’a pas été adapté aux anciens modèles. Les contrôles actuels de projet et les 66 parcours natifs couvrent les couches physiques 902. Les 33 autres tests ont été rejoués séparément et passent.

## Parcours graphique dans QGIS Desktop réel

Le véritable qgis-ltr-bin.exe a été lancé avec le ZIP installé dans un profil neuf. QtTest a piloté le crayon, le canevas et les formulaires natifs. Il a créé un ouvrage en CC50 depuis un affichage EPSG:4326, puis une observation et une photo par les relations. Les jointures et coordonnées ont été relues par une connexion indépendante. Les coordonnées enregistrées sont X=1678495,9786128202 et Y=9200034,294956941 en EPSG:3950, identiques au témoin PROJ calculé séparément.

[Formulaire ouvrage](recette-native/formulaire-windows-ouvrage.png) · [Observation](recette-native/formulaire-windows-visite.png) · [Photo](recette-native/formulaire-windows-photo.png)

Le marqueur resultat.txt indique OK, mais le processus QGIS termine avec **3221225477 (0xC0000005, violation d’accès)**. Le lanceur conserve cette erreur comme échec ; aucun code de sortie n’est masqué. Une seconde tentative avec fermeture normale de la fenêtre a produit le même arrêt après les écritures. Cette tentative n’a pas été conservée comme correctif. **Le parcours graphique complet, fermeture comprise, reste non qualifié.** L’origine exacte de l’arrêt n’est pas établie ; aucune correction fonctionnelle arbitraire n’a été appliquée.

Un témoin complémentaire de fermeture avec profil vide, sans plugin, a dépassé son délai de 120 secondes ; le sous-processus de ce témoin a été arrêté par subprocess.run. Ce résultat n’isole pas la cause et n’est pas assimilé à un succès. Aucun processus QGIS utilisateur n’a été arrêté.

La recette automatisée a bien piloté des widgets réels, mais aucune manipulation manuelle du gestionnaire n’est revendiquée. La confirmation des six étapes de recette interactive de GEMAPI-NATIVE-EDIT-01.md reste attendue, avec ouverture/fermeture normale, prestation créée et modifiée par les commandes du plugin, photos, déplacement et PDF.

## Audio Windows, séparément

Les quatre scénarios simulés de test_voice_stability.py passent, code 0, en 21,242 secondes. Les nouvelles traces locales confirment les scénarios owners, replacement, queued et cycles sans travailleurs restants.

Le scénario --native échoue, code 1, pendant l’attente de l’état « Microphone actif » : délai du drain dépassé. La présence et les permissions du périphérique ainsi que le comportement de la session Windows restent à diagnostiquer. Cette observation ne démontre ni stabilité audio matérielle ni stabilité de l’ensemble microphone/lecture. **Audio Windows non qualifié.** Aucun appel réseau payant effectué et aucune collecte métier utilisée.

## Livrables et reproductibilité

Le schéma SQL porte user_version=902. Son SHA-256 est 3d13a2ef34af482b774bc7b630b47236562c4dc113ceb4d1c129d0c7c2450897 dans les deux worktrees. Les douze fichiers Desktop comparés entre worktrees sont identiques, dont les cinq photographies.

| Produit Desktop inchangé | Octets | SHA-256 |
| --- | ---: | --- |
| ZIP 0.9.3 | 4297936 | 4beae5c8577b7bf92f5d8cbc42b9331425c07fc83e1a34bdbfad87a48bfeb4b8 |
| QGZ autonome | 167312 | 04a20c95a4152168996b4446b5d2818b5a37c5c51017745d21f99592ff6863f7 |
| Montagny 902 | 3579904 | f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802 |

Un clone propre du sommet 10bdead a été créé sous audits/stabilisation-clone. Le constructeur complet lancé depuis ce clone échoue à vérifier l’empreinte canonique de l’archive Montagny. Le diagnostic a ensuite appelé le constructeur de démonstration existant vers un dossier distinct et comparé la base reconstruite avec dist : même taille, sqlite_master identique et toutes les tables identiques sauf spatialite_history. L’en-tête SQLite diffère également à la version du moteur (3.45.1 dans la référence Linux contre 3.53.4 ici). Le QGZ et les cinq JPEG sont identiques octet pour octet. Aucune donnée métier, géométrie ou mesure historique ne diffère dans cette comparaison.

La reproductibilité binaire complète documentée sous Linux reste une preuve pour cet environnement de construction. Elle n’est pas obtenue avec les dépendances Windows relevées ici. Le contrôle d’empreinte n’a pas été affaibli, aucune version technique n’a été falsifiée et aucun produit distribué n’a été remplacé. La construction du ZIP canonique sous ces dépendances Windows reste une réserve distincte de l’installation et de l’usage du ZIP déjà qualifié.

Version du plugin conservée : **0.9.3**. Modèle conservé : **902**. Seuls les outils de qualification et la documentation changent. Aucun chantier fonctionnel engagé.

## Publication et conservation des historiques

La promotion Desktop vers development puis main n’a pas été exécutée. Le prototype QField n’a pas été intégré. Aucune branche et aucun worktree n’ont été supprimés. Aucun force-push ni réécriture d’historique. Legacy reste à 103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2. Les produits Desktop et les ressources QField existants restent intacts.

Le ZIP Android conserve le SHA-256 54efa81e5a29dc57ceebfaa437378147bfc14611bad1b0c9dfa3ba8874a1616f. Le premier essai utilisateur Android très positif, avec des formulaires jugés simples, est rapporté par l’utilisateur. Il ne vaut pas validation du Desktop Windows ni synchronisation multiagent industrialisée. Aucun nouvel essai du prototype n’a été exécuté dans ce chantier, son intégration étant conditionnée à la publication Desktop.

Les textes de positionnement et les quatre chantiers demandés sont préparés localement sous audits/GEMAPI-STABILISATION-01-preparation.md. Leur application aux documents généraux est différée à development après publication Desktop, conformément au périmètre demandé. Les ressources expérimentales ne sont pas ajoutées à main.

## État final et réserves avant promotion

Le commit de qualification **5dc6fa702bea67452a9b47477cb402400abff848** a été commité puis poussé sur origin/feat/gemapi-schema-08b. Un commit documentaire suivant complète ce bilan sur cette même branche. Aucun autre sommet distant n’a été déplacé. Après le push de qualification, git status --short --branch confirme les deux arbres propres et alignés avec leurs branches de suivi ; les sorties locales ignorées restent sous audits/.

Le répertoire principal reste sur feat/gemapi-schema-08b, avec suivi origin/feat/gemapi-schema-08b, pour conserver cette qualification dans la lignée Desktop. Le worktree QField reste sur experiment/qfield-prestations à 1bb68e1. Main et development restent à e83b086 ; legacy reste à 103bd5a, confirmés par git ls-remote --heads origin après push. Les trois branches durables cibles ne sont donc pas encore l’organisation finale. La publication du présent rapport sur la branche de travail ne constitue pas une publication stable.

Les fichiers de travail et journaux sont conservés sous audits/. La base symbology-style.db créée à la racine par les essais a été déplacée sous audits/ sans écrasement. Les captures génériques des trois formulaires sont conservées dans docs/recette-native/. Le contrôle de contenu public réussit, ainsi que ses sept tests et git diff --check. Le commit de préparation porte uniquement ce rapport, ces captures, les deux adaptations de scripts de qualification et la consigne cmd.exe dans AGENTS.md. Il est destiné à origin/feat/gemapi-schema-08b ; aucun commit stable n’est publié dans main ou development. Son identifiant se retrouve dans l’historique de ce fichier et dans le bilan de session. L’index est examiné avant commit ; l’état Git est revérifié après push.

Contrôles indispensables avant toute promotion :

1. Identifier et résoudre la fermeture QGIS en violation d’accès, puis rejouer le parcours graphique avec un code de sortie nul ; confirmer la fermeture normale sur le poste interactif.
2. Obtenir la confirmation de la recette interactive Desktop du gestionnaire, distincte du premier essai Android. L’audio doit conserver sa réserve explicite tant que son scénario matériel échoue.
3. Documenter l’environnement de construction canonique Linux et la réserve de reconstruction Windows, ou qualifier une correction ciblée avant d’affirmer une reconstruction binaire Windows complète.
4. Après fetch, revérifier les ascendances, les résultats et le contenu public ; promouvoir par --ff-only vers development puis main et pousser sans force-push.
5. Intégrer QField seulement dans development, par avance rapide si possible ou fusion normale préservant les deux lignées. Appliquer le positionnement et la feuille de route préparés, rejouer les tests du prototype et Desktop, vérifier le schéma 902 et l’identité des produits Desktop, puis publier development.
6. Vérifier l’accessibilité de tous les commits temporaires depuis les branches locales et distantes conservées avant suppression. Examiner aussi les fichiers ignorés/non suivis du worktree QField et conserver les résultats utiles. Retirer le worktree sans --force, puis les branches locales avec -d et les références distantes, sans contourner un refus.
7. Laisser le répertoire principal sur development avec suivi origin/development et arbre propre. Revérifier legacy et l’absence de QField expérimental dans main.

Au retour sur Linux, examiner séparément les anciens worktrees et leurs éventuels fichiers de recette avant nettoyage. Les opérations Windows ne suppriment aucun répertoire Linux.
