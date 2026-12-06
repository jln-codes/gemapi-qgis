# INIT-05 · Constructeur autonome de projets vierges

L’extension 0.8.15 fournit un service Python de construction utilisable dès le démarrage de QGIS. Pour créer un territoire, il suffit d’installer le ZIP de l’extension et de choisir un nom, un dossier parent et un SCR. Les boutons du panneau d’accueil relèvent du lot d’interface. [Guide livré dans le ZIP](../plugin/gemapi_app/constructeur.md)

## Acquis et adaptations

| Élément | Reprise d’INIT-04 | Adaptation d’INIT-05 |
|---|---|---|
| Base | Un SQL canonique, dix SRID explicites, installation SpatiaLite et contrôles d’intégrité | Le constructeur commun réside dans l’extension. La CLI du modèle lui transmet les données de démonstration uniquement quand l’option correspondante est demandée. |
| Projet | Gabarit, descripteurs du SCR, emprise du contenu ou domaine du SCR pour une base vide, chemins relatifs | L’assemblage du QGZ est partagé entre la CLI et le service installé. Le document QGS interne d’un projet personnel porte le nom choisi. |
| Ressources | `model/schema.sql`, `demo/projet/montagny.qgs.in`, `demo/projet/styles.db` | Le manifeste du ZIP associe chaque source à un membre sous `gemapi_app/resources/`. Le conditionnement compare chaque membre aux octets de sa source. La bibliothèque SQLite de styles contient les symboles et autres éléments de style QGIS. |
| Construction complète | Génération séparée d’une base et d’un QGZ | `create_project` construit et contrôle la paire et le dossier `photos/` dans une zone temporaire voisine, puis publie le dossier par renommage exclusif. |
| Base seule | Reconnaissance du modèle et lecture du SCR de stockage | `inspect_source` qualifie le fichier et retrouve les QGZ voisins par leurs URI. `create_associated_project` fabrique un QGZ à partir d’une base conforme. Le QGZ peut porter un autre nom dans le dossier de la base. |
| Explorateur | Enregistrement des connexions à l’ouverture native du projet | Le service renvoie le QGZ. L’ouverture par QGIS reprend l’inscription existante et le chemin réel de la base après déplacement. |

La qualification d’une base compare son identifiant d’application, sa version, ses objets SQL et ses métadonnées spatiales au modèle canonique pour son SRID. Le contrat de référence est dérivé en mémoire et mis en cache par projection. Avant publication, le service contrôle aussi l’intégrité SQLite, les clés étrangères, les identifiants de couche et de relation, les champs des relations, le SCR du QGZ et sa configuration transactionnelle. Pour une base vierge, il compare le contenu initial de chaque table aux référentiels et tables vides attendus. La création et l’inspection laissent le projet ouvert dans QGIS à la disposition de l’utilisateur.

## Recette d’autonomie

Le test démarre QGIS Desktop Linux sous Xvfb dans un espace Bubblewrap avec un réseau isolé, sans route IPv4. Les seuls montages applicatifs sont les composants système et le répertoire jetable de recette. Ce dernier contient le ZIP et le code de test. Le dépôt et le profil utilisateur habituel sont inaccessibles. Le test vérifie l’absence du chemin réel du dépôt et l’origine installée de la ressource SQL. [Scénario reproductible](../plugin/tests/test_project_autonomy.py)

| Contrôle | Résultat |
|---|---|
| Construction depuis le ZIP | Dix projets vierges, en EPSG:2154 et EPSG:3942 à 3950. Chacun ouvre ses 36 couches et 71 relations. Le SCR et l’emprise initiale correspondent à la projection. Chaque dossier contient le QGZ, la base homonyme et un dossier photos vide. |
| Parité avec les sources | La recette INIT-04 a reconstruit les dix couples depuis les sources, comparé la présentation, les pragmas, styles, actions, formulaires et relations au gabarit et contrôlé 22 référentiels, 22 colonnes XY, 17 index spatiaux et 14 vues spatiales en lecture seule. |
| Destinations | Refus des noms non portables, du SCR 4326, du parent absent, du fichier utilisé comme parent et du dossier occupé. Une collision simulée à l’instant de publication préserve le dossier créé par l’autre appelant. |
| Interruptions et validation | Un `KeyboardInterrupt` pendant la validation et une base contenant un objet injecté avant publication laissent la destination libre. Les répertoires intermédiaires de ces appels sont supprimés. Un arrêt forcé du processus juste avant publication laisse uniquement son dossier intermédiaire caché. Le fichier personnel témoin est conservé. |
| Sélection et association | Distinction entre QGZ existant, SQLite étrangère, modèle d’une autre version, modèle amputé d’un déclencheur et base conforme. Un QGZ voisin portant un autre nom est retrouvé. Deux QGZ associés sont tous deux signalés. Un fichier QGZ préexistant est préservé. Une destination située dans un autre dossier est refusée pour préserver les références photographiques relatives au projet. |

### Premières écritures après déplacement

Les projets de travail sont des copies indépendantes des projets vierges remis. Les trois parcours utilisent les commandes natives de QGIS, les formulaires de l’extension et une deuxième connexion SQLite pour relire les écritures.

| Stockage | Parcours exercé depuis la copie déplacée |
|---|---|
| EPSG:2154 · Lambert-93 | Premier cours d’eau, premier AH et stockage, système d’endiguement, contour et bassin, site, objets liés, digue, section AH, prestation et modification |
| EPSG:3946 · CC46 | Même parcours avec les coordonnées témoins de CC46 |
| EPSG:3950 · CC50 | Même parcours avec les coordonnées témoins de CC50 |

La première rivière qualifiée mesure 1 000 m. Son sens, le SRID de sa géométrie et sa longueur sont relus dans la base. Le stockage de 30 000 m² référence le premier AH. Après saisie d’un prestataire et d’un technicien, la première prestation est enregistrée, mesurée à 500 m, redessinée en polygone puis relue à 120 000 m². Les actions métier contrôlent également les repères, révisions et recherches de proximité. Chaque parcours génère deux PDF cartographiques à fond témoin local. La connexion à la base déplacée est enregistrée et réutilisée par l’explorateur.

Pour chaque territoire renseigné, une copie SQLite seule est prise par l’API de sauvegarde SQLite. Le QGZ associé s’ouvre dans le SCR de cette copie et cadre ses objets. Le SHA-256 de la base est identique avant et après l’assemblage du QGZ.

## Reproduire et ouvrir les livrables

Depuis la racine du dépôt, sur Linux avec QGIS Desktop, SpatiaLite, Bubblewrap et Xvfb installés, choisir un dossier de sortie neuf.

```sh
/usr/bin/python3 plugin/tests/test_project_autonomy.py dist/gemapi-app-0.8.15.zip audits/recette-autonome
```

[Archive des dix projets vierges](recette-init05/Projets-vierges-INIT-05.zip) · [Extension installable 0.8.15](../dist/gemapi-app-0.8.15.zip)

Extraire l’archive et ouvrir le QGZ du SCR souhaité en conservant la base et le dossier photos à côté. Une seconde extraction des dix projets a vérifié la résolution de chacune des 350 sources SpatiaLite et la validité des 710 relations depuis le nouvel emplacement. La distribution a également été reconstruite depuis un export des seules sources, avec comparaison de tous les fichiers. La démonstration vérifiée séparément reproduit à l’octet près le QGZ de référence, la base et les 220 JPEG d’INIT-04. Le service installé reconnaît également cette base et retrouve son QGZ distribué par son URI. Les tests de synchronisation du projet, de chemins photographiques et d’inscription à l’explorateur sont passés. La recette INIT-02 et la recette Desktop INIT-03 sur copies de Montagny couvrent les limites natives et les objets liés.

**Environnement qualifié.** Linux, QGIS Desktop 3.44.15, SQLite 3.45.1, SpatiaLite 5.1.0, GDAL 3.8.4. La qualification Windows attend un poste réel. Un arrêt brutal du processus peut laisser un dossier intermédiaire caché. Les erreurs et interruptions Python sont couvertes par le nettoyage de l’appel. Le constructeur exige un système de fichiers offrant les primitives de publication exclusive décrites dans le guide.
