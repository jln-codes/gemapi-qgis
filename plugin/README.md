# GEMAPI-App 0.8.11 pour QGIS

Cette extension utilise le modèle v0.8.0 et le projet fictif de référence. Le menu, les formulaires, le contexte d’auteur local, les parcours d'édition, les rapports et l’assistant sont décrits dans [l’aide distribuée dans le ZIP](gemapi_app/help.md). L’IA et la voix utilisent leurs paramètres privés de poste.

## Installation et dépendances

Télécharger les deux archives indiquées dans le [guide d’accueil](../README.md). Installer le ZIP de l’extension **sans le décompresser** avec **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**, puis activer **GEMAPI-App** dans le profil destiné au projet. QGIS fournit PyQGIS, Qt et GDAL. Le fournisseur SpatiaLite et le module SQLite chargeable `mod_spatialite` doivent être disponibles. Sur Ubuntu 24.04, ce dernier est fourni par `libsqlite3-mod-spatialite`. Le profil peut être vérifié dans **Préférences → Profils utilisateurs**. Le journal QGIS, rubrique **GEMAPI-App**, indique la version et le fichier Python chargé.

**Sans extension**, le QGZ et **Explorateur → Dossier du projet → montagny.sqlite** donnent accès aux données. Une connexion persistante peut être créée par **SpatiaLite → Nouvelle connexion…** dans le même panneau. [Guide natif](../demo/LIRE-MOI.txt)

Dans le panneau **Explorateur → SpatiaLite**, l’extension 0.8.11 enregistre la base locale lors de son activation et à l’ouverture d’un projet. Le menu **Extensions → GEMAPI-App → Afficher la base dans l’explorateur** ouvre le panneau et développe SpatiaLite. Elle examine les couches SpatiaLite valides et vérifie l’identifiant et la version GEMAPI de chaque fichier. Une connexion existante au même fichier est réutilisée. Si un nom est occupé, un suffixe identifie la nouvelle connexion. Les connexions sont propres au profil utilisateur. Après déplacement du projet, la nouvelle adresse s’ajoute au profil et l’ancienne reste disponible pour son propriétaire.

Le QGZ conserve les chemins relatifs des couches et utilise son répertoire comme dossier du projet. Dans **Explorateur → Dossier du projet**, on accède aussi aux photos et aux projets voisins. Pour ajouter une table, développer la connexion SpatiaLite et double-cliquer sur son nom. Cette intégration utilise les fournisseurs natifs de QGIS et fonctionne indépendamment des macros.

Le poste qualifié est Linux natif avec QGIS 3.44.15. Windows attend sa propre recette Desktop. L’application fonctionne avec les fichiers extraits. La base et les photographies sont gérées localement.

Pour reconstruire les livrables depuis les sources, exécuter `python3 plugin/tools/build_plugin.py --distribution dist` avec le Python disposant de SpatiaLite. La commande affiche les deux SHA-256. Pour contrôler un téléchargement sous Linux, utiliser `sha256sum dist/*.zip` et comparer les valeurs aux [empreintes de la livraison](../demo/recette/hydro-05/rapport.md).

### Assistant IA facultatif

Dans le panneau **Assistant IA**, choisir **Fichier de clé Mistral…** et sélectionner un fichier texte privé lisible par l’utilisateur, conservé en dehors de Montagny. Le profil enregistre le chemin. La variable d’environnement `GEMAPI_APP_MISTRAL_KEY_PATH` peut aussi désigner ce fichier. La saisie dans les formulaires locaux fonctionne indépendamment du service IA. L’envoi dans l’assistant contacte Mistral et lui transmet le texte de la demande et le contexte documenté dans l’aide. [Aide embarquée](gemapi_app/help.md)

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

Ouvrir `Montagny/prestations_demo.qgz` après extraction. Dans le clone, ce projet se trouve sous `demo/`. Le projet comprend 35 couches SpatiaLite, un fond OSM et 71 relations. Le groupe Digues affiche les digues du système d’endiguement sélectionné. [Données et reconstruction de Montagny](../demo/README.md)

Le plugin ouvre la base des couches de prestations du projet. Les permissions du fichier déterminent l’accès en écriture. Le nom du compte du poste sert d’auteur local par défaut. **Extensions → GEMAPI-App → Auteur local…** permet de le modifier dans le profil QGIS.

Les tables éditables utilisent les transactions automatiques groupées de QGIS. On peut enregistrer et annuler depuis les outils natifs, avec le plugin actif pour fournir le contexte d’auteur sur la transaction. Terminer l’édition native avant une commande du plugin qui écrit sur le même fichier. Les prestations cartographiques et les couches par dimension des enfants de site sont des vues de consultation. Les actions de carte ouvrent la fiche métier correspondante.

### Formulaires natifs successifs sous Linux

QGIS 3.44.15 utilise par défaut quatre connexions simultanées par pool. Pendant la recette Montagny, la fenêtre QGIS a pu se bloquer à l’ouverture du formulaire natif suivant. Pour utiliser le réglage de la recette d’endurance, créer un **profil QGIS dédié** dans **Préférences → Profils utilisateurs**, y installer le ZIP, puis saisir ces lignes dans la **console Python de QGIS** avant d’ouvrir Montagny.

```python
from qgis.core import QgsApplication, QgsSettings
QgsSettings().setValue("core/connection-pool-maximum-concurrent-connections", 16)
print(QgsApplication.instance().maxConcurrentConnectionsPerPool())
```

Le contrôle doit afficher `16`. Redémarrer QGIS dans ce profil pour que les nouveaux pools utilisent cette valeur, puis ouvrir le QGZ extrait. Ce paramètre concerne les fournisseurs du profil. Pour restaurer le défaut sur ce profil dédié, exécuter `QgsSettings().remove("core/connection-pool-maximum-concurrent-connections")` puis redémarrer.

Avec ce réglage, les 36 formulaires successifs ont pu être ouverts et fermés. Lors d’un essai, QGIS a ensuite quitté sur erreur. La relecture a confirmé l’intégrité de la base et la conservation des modifications enregistrées. Terminer l’édition et enregistrer les changements voulus avant de quitter. Résultats et limites de la recette (rapport historique externalisé)

### Sauvegarde, déplacement et édition

Terminer ou abandonner les éditions en cours, fermer le projet et les applications utilisant la base, puis copier **tout le dossier Montagny**, avec sa base, son projet et ses photos. Ouvrir le QGZ à son nouvel emplacement et contrôler une fiche avec photo. Conserver les nouvelles photos sous `photos/` pour que leurs chemins restent relatifs. Pour restaurer une sauvegarde, l’extraire dans un dossier distinct. Le réglage d’auteur et le chemin privé de la clé IA appartiennent au profil QGIS du poste.

Les vues cartographiques typées restent en lecture seule. Utiliser les fiches et tables métier pour écrire. Lors d’un refus de validation groupée, le plugin signale l’erreur dans la barre des messages. Vérifier ce qui reste dans la session avant de corriger ou de ressaisir, puis enregistrer ou abandonner. Le booléen de commit d’une couche peut être vrai malgré le refus du groupe. Les vérifications de persistance et les limites observées sont consignées dans le rapport DIST-01 (rapport historique externalisé).

Pour produire une seconde copie du projet dans le dossier contenant sa base et ses photos, utiliser une destination neuve.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --generer demo/mon_projet.qgz
```

La commande suivante compare les réglages sur deux copies compatibles. L’option `--appliquer` reporte les modifications après sauvegarde de la destination.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --simuler --source demo/prestations_demo.qgz demo/mon_projet.qgz
```

## Sections hydrographiques AH

Les actions de couche donnent accès aux sections et aux repères de digue. Les commandes contrôlent les révisions et valident ensemble le parent, le référencement et l’auteur de la modification. Les enfants de sites sont directement rattachés par les widgets relationnels. Les conditions de qualification du support et de calcul de la géométrie figurent dans [la documentation démo](../demo/README.md).

Les rapports utilisent le logo fictif « Bassin pilote – Service des eaux », livré dans `gemapi_app/assets/logo_institutionnel.webp`.

## Licence du plugin

Le ZIP contient la notice GPL-2.0-or-later et le texte intégral de la GPL version 2. Les bibliothèques de l’installation QGIS ont leurs propres licences. [Notice du plugin](gemapi_app/LICENSE) · [Texte de la GPL](gemapi_app/COPYING) · [Notices et provenance](../NOTICE)

### Relations et widgets

Pour contrôler une relation, rapprocher les identifiants des couches et les couples de champs du QGZ des colonnes de départ et d’arrivée retournées par `PRAGMA foreign_key_list(la_table)`. Une même FK peut relier plusieurs représentations cartographiques. Les vues de fiches et de consolidation disposent de relations QGIS de navigation.

Les identifiants internes sont aussi utilisés par les éléments `attributeEditorRelation`, les options `RelationReference` et les widgets. Les étiquettes visibles peuvent évoluer indépendamment. Les enfants de sites du projet de référence sont mobilier, cheminements et végétation. Les styles et les formulaires sont embarqués dans le projet. Cette méthode de vérification reprend la documentation opérationnelle `docs/qgis_relations.md` du donneur.
