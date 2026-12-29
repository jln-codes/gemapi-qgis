# gemapi-qgis 0.9.70 pour QGIS Desktop

**0.9.70** — Corrections après recette du lot terrain, édition des digues comme les ouvrages AH, commandes QField réservées à la carte d’une mission et quatrième fond OpenStreetMap dans les nouveaux projets Desktop. Modèle 925 et format 16 conservés.

**0.9.66** — Pérennité des QGZ personnalisés, actualisation ciblée et récupération. Modèle 925 et format 16 conservés.

**0.9.65** — Rasters locaux facultatifs dans les missions, sélection des tuiles VRT et portabilité hors ligne. Modèle 925 et format 16 conservés.

**0.9.64** — Emprises MultiPolygon facultatives des systèmes et aménagements hydrauliques. Modèle SQLite 925, format terrain 16 conservé.

**0.9.63** — Harmonisation des avertissements d’édition native, disponibilité contextuelle du logo des rapports et présentation hiérarchique de la filiation des désordres. Modèle 923 et format 16 conservés.

**0.9.62** — Correction du plantage à l’ouverture des fiches cartographiques de désordres, avec rattachement, historique et galerie accessibles. Modèle SQLite 923 et format terrain 16 conservés.
Chaque édition fournit un ZIP installable unique pour le modèle 925. GEMAPI-QGIS et SEAH-Suivi peuvent être installés et activés dans le même profil. Les commandes de création et d’ouverture restent accessibles depuis la barre de chaque édition. Les fonctions métier et les échanges terrain s’activent selon la base du projet ouvert.

Pour passer à la version unifiée, désinstaller manuellement l’ancienne extension QField indépendante de l’édition, puis mettre à jour son extension Desktop. Vérifier dans **Extensions → gemapi-qgis** ou **Extensions → seah-suivi-qgis** la présence de **Préparer un projet terrain…** et **Réintégrer une collecte…**. Conserver les dossiers terrain et les bordereaux des missions en cours sur leur modèle de départ. Voir la [notice terrain](gemapi_qgis/terrain/README.md).

Les QGZ SEAH-Suivi issus de Desktop 0.9.40 s’ouvrent avec l’extension de leur édition. Cinq actions Python y restent associées à des noms de modules GEMAPI. Les trois actions « Modifier cette prestation » ciblent `gemapi_qgis.plugin` et les deux actions « Éditer le tracé et les tronçons… » ciblent `gemapi_qgis.secteurs`. Ces actions enregistrées n’ouvrent pas la fiche SEAH-Suivi. Les QGZ produits à partir de Desktop 0.9.41 pointent vers les modules de leur édition.

**Activer gemapi-qgis avant d’ouvrir les fiches du projet.** Sous QGIS 3.44.15, ouvrir un formulaire sans ses éditeurs GEMAPI peut fermer QGIS.

Pour une prestation, choisir la catégorie puis le type. La catégorie **Indéfini** propose un seul type. Pour un désordre, **Indéfini** reste disponible dans chaque catégorie. Vérifier le type après tout changement de catégorie. Sur une fiche de végétation, cocher **Végétation invasive** pour signaler le caractère invasif. Si un suivi est nécessaire, créer le désordre séparément.

[Construire un projet depuis l’extension installée](gemapi_qgis/constructeur.md)

Cette extension utilise le modèle 925 et le projet fictif de référence. Le menu, les formulaires, le choix du technicien actif, les parcours d'édition, les rapports et l’assistant sont décrits dans [l’aide distribuée dans le ZIP](gemapi_qgis/help.md). L’IA et la voix utilisent leurs paramètres privés de poste.

## Installation et dépendances


Télécharger le ZIP installable de l’édition choisie depuis le [guide d’accueil](../README.md). Installer le ZIP de l’extension **sans le décompresser** avec **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**, puis activer **gemapi-qgis** dans le profil destiné au projet. QGIS fournit PyQGIS, Qt et GDAL. Le fournisseur SpatiaLite et le module SQLite chargeable `mod_spatialite` doivent être disponibles. Sur Ubuntu 24.04, ce dernier est fourni par `libsqlite3-mod-spatialite`. Le profil peut être vérifié dans **Préférences → Profils utilisateurs**. Le journal QGIS, rubrique **gemapi-qgis**, indique la version et le fichier Python chargé.

Une fois Montagny extrait pour le travail autonome, le QGZ et **Explorateur → Dossier du projet → montagny.sqlite** donnent accès aux données. Une connexion persistante peut être créée par **SpatiaLite → Nouvelle connexion…**.

Dans le panneau **Explorateur → SpatiaLite**, l’extension 0.9.70 enregistre la base locale lors de son activation et à l’ouverture d’un projet. Le menu **Extensions → gemapi-qgis → Afficher la base dans l’explorateur** ouvre le panneau et développe SpatiaLite. Elle qualifie la structure de la base effectivement référencée. Une base temporaire de démonstration reste accessible par ses couches dans le projet courant. Une connexion existante au même fichier est réutilisée. Si un nom est occupé, un suffixe identifie la nouvelle connexion. Les connexions sont propres au profil utilisateur. Après déplacement du projet, la nouvelle adresse s’ajoute au profil et l’ancienne reste disponible pour son propriétaire.

Le QGZ conserve les chemins relatifs des couches et utilise son répertoire comme dossier du projet. Dans **Explorateur → Dossier du projet**, on accède aussi aux photos et aux projets voisins. Pour ajouter une table, développer la connexion SpatiaLite et double-cliquer sur son nom. Cette intégration utilise les fournisseurs natifs de QGIS et fonctionne indépendamment des macros.

Les contrôles natifs utilisent QGIS 3.44.15 sous Linux. Le correctif des URI SQLite pour lecteurs réseau mappés et chemins UNC a été qualifié sous Windows 11 / QGIS 3.44.13 dans les deux éditions ([qualification ciblée](../docs/GEMAPI-WINDOWS-01B.md)). Les réserves SQLite 3.53.4 et chemins très longs restent ouvertes. L’application fonctionne avec les fichiers extraits. La base et les photographies sont gérées localement.

La procédure de construction embarque le projet, la base et les photographies dans le ZIP installable. Le lot courant est produit sous `dist/gemapi/`. [Construction et extraction](../demo/README.md).

### Assistant IA facultatif

Dans le panneau **Assistant IA**, choisir **Fichier de clé Mistral…** et sélectionner un fichier texte privé lisible par l’utilisateur, conservé en dehors de Montagny. Le profil enregistre le chemin. La variable d’environnement `GEMAPI_QGIS_MISTRAL_KEY_PATH` peut aussi désigner ce fichier. La saisie dans les formulaires locaux fonctionne indépendamment du service IA. L’envoi dans l’assistant contacte Mistral et lui transmet le texte de la demande et le contexte documenté dans l’aide. [Aide embarquée](gemapi_qgis/help.md)

Le moteur PDF utilise la plateforme Qt native sous Windows et `offscreen` sous
Linux. Il choisit une police réellement visible par son processus et écrit dans
le journal QGIS la liste des polices, la substitution effective et les caractères
non couverts si l'export échoue.

Dans le formulaire, les cours d'eau de même nom sont proposés ensemble lorsque
leurs tronçons se suivent par une extrémité sans jonction ambiguë. Les homonymes
séparés restent distincts. Un groupe sélectionne ses
UUID individuels ; un groupe partiellement associé à une prestation est signalé
« partiel » et reste partiel tant que l'utilisateur ne le sélectionne pas
explicitement. Les filtres et les rapports continuent à lire les associations
par UUID.

## Cartes patrimoniales A3

Le gestionnaire natif de mises en page QGIS propose les cartes territoriales SE, AH et SE + AH, celles de chaque système d’endiguement disposant de digues géolocalisées et de chaque aménagement hydraulique disposant de composants structurants géolocalisés, ainsi que celles des milieux naturels géolocalisés dans l’édition complète. Les anciennes cartes automatiques individuelles des digues et composants AH sont retirées à l’ouverture du projet. Enregistrez le QGZ pour conserver les mises en page et vos réglages. Le cadrage évolue après enregistrement des créations, suppressions, transferts et modifications des structurants. Les désordres et composants utilisent les couches vivantes du projet. Les prestations sont exclues.

Pour retrouver les modèles automatiques, utilisez **Extensions → gemapi-qgis → Actualiser le projet actuel… → Restaurer la configuration standard…**. L’aperçu indique les styles et cartes automatiques à restaurer selon la base actuelle. Pour conserver une personnalisation indépendante, dupliquez la carte sous un autre nom dans le gestionnaire QGIS.

## Projet de démonstration

Choisir **Ouvrir la démo** depuis le panneau gemapi-qgis. Chaque ouverture prépare une copie de travail dans le cache utilisateur. Le groupe Digues affiche les digues du système d’endiguement sélectionné. [Données et reconstruction de Montagny](../demo/README.md).

Le plugin ouvre la base des couches de prestations du projet. Les permissions du fichier déterminent l’accès en écriture. **Extensions → gemapi-qgis → Technicien actif…** sélectionne l’auteur métier dans le référentiel de la base ouverte. La lecture reste possible sans sélection. [Traçabilité et amorçage](gemapi_qgis/constructeur.md)

Les tables éditables utilisent les transactions automatiques groupées de QGIS. On peut enregistrer et annuler depuis les outils natifs, avec le plugin actif pour fournir le contexte d’auteur sur la transaction. Terminer l’édition native avant une commande du plugin qui écrit sur le même fichier. Les prestations cartographiques et les couches par dimension des enfants de site sont des vues de consultation. Les actions de carte ouvrent la fiche métier correspondante.

### Formulaires natifs successifs sous Linux

QGIS 3.44.15 utilise par défaut quatre connexions simultanées par pool. Pendant la recette Montagny, la fenêtre QGIS a pu se bloquer à l’ouverture du formulaire natif suivant. Pour utiliser le réglage de la recette d’endurance, créer un **profil QGIS dédié** dans **Préférences → Profils utilisateurs**, y installer le ZIP, puis saisir ces lignes dans la **console Python de QGIS** avant d’ouvrir Montagny.

```python
from qgis.core import QgsApplication, QgsSettings
QgsSettings().setValue("core/connection-pool-maximum-concurrent-connections", 16)
print(QgsApplication.instance().maxConcurrentConnectionsPerPool())
```

Le contrôle doit afficher `16`. Redémarrer QGIS dans ce profil pour que les nouveaux pools utilisent cette valeur, puis ouvrir le QGZ extrait. Ce paramètre concerne les fournisseurs du profil. Pour restaurer le défaut sur ce profil dédié, exécuter `QgsSettings().remove("core/connection-pool-maximum-concurrent-connections")` puis redémarrer.

Avec ce réglage, les 36 formulaires successifs ont pu être ouverts et fermés. Lors d’un essai, QGIS a ensuite quitté sur erreur. La relecture a confirmé l’intégrité de la base et la conservation des modifications enregistrées. Terminer l’édition et enregistrer les changements voulus avant de quitter.

### Sauvegarde, déplacement et édition

Terminer ou abandonner les éditions en cours, fermer le projet et les applications utilisant la base, puis copier **tout le dossier Montagny**, avec sa base, son projet et ses photos. Ouvrir le QGZ à son nouvel emplacement et contrôler une fiche avec photo. Conserver les nouvelles photos sous `medias/` et les anciennes références sous `photos/`. Pour restaurer une sauvegarde, l’extraire dans un dossier distinct. Le réglage d’auteur et le chemin privé de la clé IA appartiennent au profil QGIS du poste.

Le patrimoine utilise l’édition native. Les désordres et observations se saisissent dans **Suivi du patrimoine**. Les deux modules métier partagent le même éditeur de photographies. Les vues des prestations et des tronçons restent en lecture seule. Leurs actions métier conservent les emprises historiques et les intervalles métriques. Lors d’un refus de validation groupée, le plugin signale l’erreur dans la barre des messages. Vérifier ce qui reste dans la session avant de corriger ou de ressaisir, puis enregistrer ou abandonner. Le booléen de commit d’une couche peut être vrai malgré le refus du groupe.

Pour tester isolément la génération du QGZ, préparer une distribution de recette et utiliser un nom neuf à côté de la base.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --extraire dist/gemapi/gemapi-qgis-0.9.70.zip --sortie audits/montagny-neuf
/usr/bin/python3 plugin/tools/projet_qgis.py --generer audits/montagny-neuf/mon_projet.qgz
```

La commande suivante compare les réglages sur deux copies compatibles. L’option `--appliquer` reporte les modifications après sauvegarde de la destination.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --simuler --source audits/montagny-neuf/prestations_demo.qgz audits/montagny-neuf/mon_projet.qgz
```

## Digues et tronçons

Les digues et cours d’eau AH possèdent leur tracé obligatoire. Les actions créent et modifient ces lignes avec contrôle de révision. Le cours d’eau principal facultatif des digues et AH est descriptif. Les tronçons utilisent les abscisses sur la ligne orientée de la digue. Les parties physiques conservent leur seule géométrie physique. Les opérations spécialisées refusent une session d’édition native incompatible sur la même base et demandent de la terminer explicitement.

Dans le menu natif **Extensions**, ouvrir **gemapi-qgis** ou **seah-suivi-qgis**, puis **Choisir le logo des rapports…**. La commande est disponible dans un projet contenant une base compatible avec cette édition. Sélectionner une image PNG, JPEG ou WebP. Le fichier est copié dans le profil QGIS actif et reste disponible après une mise à jour de l’extension. Un format horizontal de **1 200 × 600 px** est conseillé. Les rapports conservent les proportions de l’image, y compris pour un logo vertical. Le visuel **Votre logo** s’affiche en l’absence de personnalisation.

## Licence du plugin

Le ZIP contient la notice GPL-2.0-or-later et le texte intégral de la GPL version 2. Les bibliothèques de l’installation QGIS ont leurs propres licences. [Notice du plugin](gemapi_qgis/LICENSE) · [Texte de la GPL](gemapi_qgis/COPYING) · [Notices et provenance](../NOTICE)

### Relations et widgets

Pour contrôler une relation, rapprocher les identifiants des couches et les couples de champs du QGZ des colonnes de départ et d’arrivée retournées par `PRAGMA foreign_key_list(la_table)`. Une même FK peut relier plusieurs représentations cartographiques. Les vues de fiches et de consolidation disposent de relations QGIS de navigation.

Les identifiants internes sont aussi utilisés par les éléments `attributeEditorRelation`, les options `RelationReference` et les widgets. Les étiquettes visibles peuvent évoluer indépendamment. Le site peut porter des ouvrages particuliers, des cheminements et de la végétation. Les styles et les formulaires sont embarqués dans le projet.

Dans le formulaire natif de création d’un patrimoine autorisant une observation directe, cocher **Ajouter une observation après l’enregistrement des modifications QGIS**. Enregistrer la fiche puis terminer explicitement la session d’édition native. L’extension ouvre la visite pré-rattachée au patrimoine enregistré. Les fichiers photographiques peuvent être ajoutés dans l’onglet Photographies de cette visite. Annuler la visite conserve le patrimoine. Lors du signalement d’un désordre, la rubrique **Filiation patrimoniale** affiche les ascendants puis le patrimoine choisi en gras, avec un niveau par ligne.

### Conserver un projet personnalisé

Le projet QGZ peut accueillir directement vos couches, groupes, styles, analyses, jointures, signets et compositions. La mise à jour de l’extension au même modèle conserve le projet. Pour corriger sa configuration métier, utiliser **Extensions → gemapi-qgis → Actualiser le projet actuel…** après enregistrement et fermeture des éditions. L’aperçu et la sauvegarde précèdent l’actualisation. En cas d’échec, l’extension rétablit le QGZ sauvegardé. Pour récupérer une sauvegarde manuellement, copier le fichier `.qgz.bak` sous un nouveau nom `.qgz` dans le même dossier. Si le QGZ est perdu, **Créer un projet depuis une base existante…** utilise la base SQLite existante et produit un nouveau projet standard. Les références relatives aux photographies sont conservées en travaillant dans le dossier métier.

Les projets dérivés utilisant les groupes intégrés de QGIS restent possibles. Actualiser leur configuration de relations si nécessaire et conserver le maître accessible. Voir les [procédures et limites](../docs/construction.md#pérennité-dun-qgz-utilisateur-au-modèle-courant).

Les fiches des patrimoines admissibles proposent dans **Photographies** les observations directes, les désordres et les prestations selon leurs rattachements propres, y compris les associations informatives des prestations. Les désordres donnent accès aux photographies de toutes leurs observations et à leur propriétaire. Les galeries restent paginées et les listes métier restent accessibles. Les longueurs et bornes sont présentées au mètre ; les données et le découpage conservent leur précision. La commande **Actualiser le projet actuel…** applique cette convention aux QGZ existants en préservant les expressions personnalisées.
