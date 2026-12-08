# gemapi-qgis 0.9.5 pour QGIS — recette Windows

Le modèle reste 902. La construction canonique Linux de 0.9.5 reste à qualifier ; main conserve Desktop stable 0.9.3. Les formulaires natifs proposent un sélecteur Famille → Patrimoine pour les sept familles secondaires. Les UUID et révisions sont en lecture seule. [Rapport et captures](../docs/GEMAPI-FORMULAIRES-01B.md) · [Utilisation et prérequis](gemapi_qgis/help.md#formulaires-patrimoniaux-095).

[Construire un projet depuis l’extension installée](gemapi_qgis/constructeur.md)

Cette extension utilise le modèle 902 et le projet fictif de référence. Le menu, les formulaires, le contexte d’auteur local, les parcours d'édition, les rapports et l’assistant sont décrits dans [l’aide distribuée dans le ZIP](gemapi_qgis/help.md). L’IA et la voix utilisent leurs paramètres privés de poste.

## Installation et dépendances

Depuis l’ancienne extension SQLite 0.9.1 : désinstaller manuellement celle-ci, fermer complètement QGIS, redémarrer QGIS, puis installer `gemapi-qgis-0.9.5.zip`. Le nouveau répertoire est `gemapi_qgis/`. Les paramètres sont indépendants : renseigner de nouveau l’auteur et, si nécessaire, le chemin du fichier de clé dans le nouveau panneau. Aucune migration ni suppression automatique de `gemapi_app` n’est effectuée ; cet identifiant est réservé à l’extension PostgreSQL.

Copier le dossier de distribution indiqué dans le [guide d’accueil](../README.md). Installer le ZIP de l’extension **sans le décompresser** avec **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**, puis activer **gemapi-qgis** dans le profil destiné au projet. QGIS fournit PyQGIS, Qt et GDAL. Le fournisseur SpatiaLite et le module SQLite chargeable `mod_spatialite` doivent être disponibles. Sur Ubuntu 24.04, ce dernier est fourni par `libsqlite3-mod-spatialite`. Le profil peut être vérifié dans **Préférences → Profils utilisateurs**. Le journal QGIS, rubrique **gemapi-qgis**, indique la version et le fichier Python chargé.

**Sans extension**, le QGZ et **Explorateur → Dossier du projet → montagny.sqlite** donnent accès aux données. Une connexion persistante peut être créée par **SpatiaLite → Nouvelle connexion…** dans le même panneau. [Guide natif](../dist/LISEZ-MOI.txt)

Dans le panneau **Explorateur → SpatiaLite**, l’extension 0.9.5 enregistre la base locale lors de son activation et à l’ouverture d’un projet. Le menu **Extensions → gemapi-qgis → Afficher la base dans l’explorateur** ouvre le panneau et développe SpatiaLite. Elle qualifie la structure de la base effectivement référencée. Une base temporaire de démonstration reste accessible par ses couches dans le projet courant. Une connexion existante au même fichier est réutilisée. Si un nom est occupé, un suffixe identifie la nouvelle connexion. Les connexions sont propres au profil utilisateur. Après déplacement du projet, la nouvelle adresse s’ajoute au profil et l’ancienne reste disponible pour son propriétaire.

Le QGZ conserve les chemins relatifs des couches et utilise son répertoire comme dossier du projet. Dans **Explorateur → Dossier du projet**, on accède aussi aux photos et aux projets voisins. Pour ajouter une table, développer la connexion SpatiaLite et double-cliquer sur son nom. Cette intégration utilise les fournisseurs natifs de QGIS et fonctionne indépendamment des macros.

Les contrôles natifs utilisent QGIS 3.44.15 sous Linux. La recette interactive Windows reste à effectuer. L’application fonctionne avec les fichiers extraits. La base et les photographies sont gérées localement.

La [procédure de construction](../demo/README.md) produit le projet, la base, les photographies, les notices et le ZIP installable dans `dist/`.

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

## Projet de démonstration

Ouvrir [prestations_demo.qgz](../dist/prestations_demo.qgz) dans le dossier complet. Le projet comprend 66 couches SpatiaLite, un fond OSM et 184 relations. Le groupe Digues affiche les digues du système d’endiguement sélectionné. [Données et reconstruction de Montagny](../demo/README.md)

Le plugin ouvre la base des couches de prestations du projet. Les permissions du fichier déterminent l’accès en écriture. Le nom du compte du poste sert d’auteur local par défaut. **Extensions → gemapi-qgis → Auteur local…** permet de le modifier dans le profil QGIS.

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

Terminer ou abandonner les éditions en cours, fermer le projet et les applications utilisant la base, puis copier **tout le dossier Montagny**, avec sa base, son projet et ses photos. Ouvrir le QGZ à son nouvel emplacement et contrôler une fiche avec photo. Conserver les nouvelles photos sous `photos/` pour que leurs chemins restent relatifs. Pour restaurer une sauvegarde, l’extraire dans un dossier distinct. Le réglage d’auteur et le chemin privé de la clé IA appartiennent au profil QGIS du poste.

Les couches cartographiques du patrimoine et des désordres acceptent la numérisation native. Les observations et leurs photos se saisissent dans les formulaires relationnels. Les vues des prestations et des tronçons virtuels restent en lecture seule. Leurs actions métier conservent les emprises historiques et les intervalles métriques. Lors d’un refus de validation groupée, le plugin signale l’erreur dans la barre des messages. Vérifier ce qui reste dans la session avant de corriger ou de ressaisir, puis enregistrer ou abandonner. Le booléen de commit d’une couche peut être vrai malgré le refus du groupe.

Pour tester isolément la génération du QGZ, préparer une distribution de recette et utiliser un nom neuf à côté de la base.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/montagny-neuf
/usr/bin/python3 plugin/tools/projet_qgis.py --generer audits/montagny-neuf/mon_projet.qgz
```

La commande suivante compare les réglages sur deux copies compatibles. L’option `--appliquer` reporte les modifications après sauvegarde de la destination.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --simuler --source dist/prestations_demo.qgz audits/montagny-neuf/mon_projet.qgz
```

## Tracés propres et tronçons virtuels

Les digues et sections AH possèdent leur tracé obligatoire. Les actions créent et modifient ces lignes avec contrôle de révision. Le cours d’eau principal facultatif des digues et AH est descriptif. Les tronçons virtuels utilisent les abscisses sur la ligne orientée de la digue. Les parties physiques conservent leur seule géométrie physique. [Contrat 901 et qualification](../docs/GEMAPI-SIMPLIFICATION-01.md)

Les rapports utilisent le logo fictif « Bassin pilote – Service des eaux », livré dans `gemapi_qgis/assets/logo_institutionnel.webp`.

## Licence du plugin

Le ZIP contient la notice GPL-2.0-or-later et le texte intégral de la GPL version 2. Les bibliothèques de l’installation QGIS ont leurs propres licences. [Notice du plugin](gemapi_qgis/LICENSE) · [Texte de la GPL](gemapi_qgis/COPYING) · [Notices et provenance](../NOTICE)

### Relations et widgets

Pour contrôler une relation, rapprocher les identifiants des couches et les couples de champs du QGZ des colonnes de départ et d’arrivée retournées par `PRAGMA foreign_key_list(la_table)`. Une même FK peut relier plusieurs représentations cartographiques. Les vues de fiches et de consolidation disposent de relations QGIS de navigation.

Les identifiants internes sont aussi utilisés par les éléments `attributeEditorRelation`, les options `RelationReference` et les widgets. Les étiquettes visibles peuvent évoluer indépendamment. Le site peut porter des ouvrages particuliers, des cheminements et de la végétation. Les styles et les formulaires sont embarqués dans le projet. [Relations et widgets du projet](../docs/qgis_relations.md)
