# Construire un projet GEMAPI depuis QGIS

Installer le ZIP de l’extension dans un profil QGIS Desktop 3.44 avec le fournisseur SpatiaLite et son module Python chargeable `mod_spatialite`. L’environnement Python livré avec QGIS exécute le constructeur. Le menu métier reste disponible pendant le travail habituel.

## Créer un dossier de projet

Dans **Extensions → Console Python**, appeler le service avec un nom, un dossier parent **existant** et un SCR de stockage. Remplacer le chemin ci-dessous par son dossier de travail. Sous Windows, un chemin comme `r"D:\Projets GEMAPI"` convient.

```python
from gemapi_qgis.project_service import create_project

projet = create_project("Rivière du Nord", "/mes projets", "EPSG:3950")
print(projet)
```

Le résultat est le chemin du QGZ. Le nouveau dossier `Rivière du Nord` contient `Rivière du Nord.qgz`, `Rivière du Nord.sqlite` et un dossier `photos/` vide. Choisir **Projet → Ouvrir…** pour ouvrir le QGZ. QGIS gère alors les modifications en cours dans le projet précédent. À l’ouverture, l’extension inscrit la base auprès de l’explorateur SpatiaLite du profil. Les chemins relatifs permettent de déplacer ensemble les trois éléments après fermeture du projet et de ses accès à la base.

La version 0.9.17 construit le modèle 907 avec des références photographiques communes. Pour une base 906, utiliser la conversion explicite du dépôt puis créer un projet associé depuis la nouvelle base. Les sections AH ont une désignation et une longueur calculée distincte. Les bases 905 restent à utiliser avec 0.9.13 ; aucune migration automatique n’est réalisée. Les bases d’une autre version sont signalées à l’ouverture. Le constructeur admet EPSG:2154 (défaut) et EPSG:3942 à EPSG:3950 inclus. Les coordonnées et les calculs d’aires utilisent ce SCR. Le QGZ adopte le même SCR au départ et cadre le domaine de la projection. Le SCR d’affichage peut ensuite être changé dans QGIS. La base contient le modèle complet et ses référentiels. Le territoire et le patrimoine sont à saisir.

## Examiner un fichier existant

```python
from gemapi_qgis.project_service import inspect_source, create_associated_project

selection = inspect_source("/mes projets/Patrimoine.sqlite")
print(selection.kind, selection.srid, selection.projects, selection.reason)
```

| Valeur de `kind` | Résultat et utilisation |
|---|---|
| `qgz` | Document QGIS lisible. `databases` liste les chemins des sources SpatiaLite du projet. Chaque fichier peut être qualifié séparément, y compris si le projet contient plusieurs bases. |
| `database` | Base GEMAPI de l’édition complète avec SCR reconnu et catalogue conforme. `projects` contient les QGZ voisins qui référencent réellement ce fichier. Choisir l’un des projets proposés s’il y en a plusieurs. |
| `foreign` | Fichier SQLite dont l’identifiant d’application appartient à une autre application ou vaut zéro. |
| `incompatible` | Identifiant GEMAPI reconnu, mais version, SCR ou éléments du modèle incompatibles. `reason` indique le motif. |

La recherche examine les QGZ du dossier de la base. Pour un QGZ conservé ailleurs, sélectionner directement ce QGZ. Les erreurs de lecture, un chemin absent ou une archive illisible sont signalés à l’appelant.

Pour une base conforme dont la liste `projects` est vide, appeler `create_associated_project(selection.path)`. Le résultat est un QGZ voisin du même nom. Un second argument permet de choisir un autre nom de QGZ dans le même dossier. Les formulaires et les rapports résolvent les chemins photographiques depuis le dossier du QGZ. Le projet utilise le SCR du catalogue et cadre les géométries présentes. La qualification et l’assemblage accèdent à la base en lecture seule. La photothèque existante reste à côté de la base.

## Publication et erreurs

Le service prépare un projet vierge dans un dossier intermédiaire privé sur le même système de fichiers que sa destination. Il vérifie le catalogue, les référentiels, l’absence de patrimoine, l’intégrité SQLite et les relations du QGZ avant publication. Un nom déjà occupé lève `FileExistsError`, même si la destination apparaît pendant la construction. Les noms doivent être utilisables sous Windows et Linux. Les espaces, apostrophes et accents sont admis.

Une erreur ou une interruption Python libère les connexions et le répertoire de travail de l’appel. Un arrêt brutal du processus ou de la machine peut laisser un répertoire caché `.gemapi-qgis-…` dans le dossier parent. Examiner ce répertoire après fermeture des processus concernés. La publication exclusive requiert un système de fichiers qui prend en charge le renommage sans remplacement des dossiers (Linux ou Windows) et, sous Linux, les liens physiques lors de la publication des fichiers.

## Ressources du ZIP

| Ressource installée sous `gemapi_qgis/` | Fonction |
|---|---|
| `resources/schema.sql` | Schéma canonique, géométries, contraintes, déclencheurs, vues et référentiels initiaux |
| `resources/project.qgs.in`, `resources/styles.db` | Gabarit de présentation et bibliothèque de styles de l’édition complète |
| `database_builder.py`, `project_template.py` | Installation du schéma paramétré et assemblage du QGZ portable |
| `project_resources.py`, `project_service.py` | Résolution des ressources locales, qualification et publication |
| `crs.py`, `spatialite.py`, `browser_connection.py` | Catalogue EPSG, connexion GEMAPI et inscription à l’ouverture par l’extension |

Le ZIP contient les trois ressources provenant de `model/schema.sql` et de `demo/projet/`. Le modèle et les générateurs sont les mêmes que ceux des outils en ligne de commande. La construction fonctionne hors ligne. Le fond OSM du projet et les services distants de l’extension conservent leurs besoins réseau propres.
