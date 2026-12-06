# C7 — Installation autonome et cycle de vie des projets

## Environnement et portée

L’extension 0.9.0 utilise le modèle SQLite 900. Le constructeur lit le même schéma et le même gabarit pour le dépôt et le ZIP. Les tests de compatibilité vérifient le catalogue installé, son SCR et les objets SQL avant de proposer les commandes métier. L’identifiant d’application est conservé. Une base 800 détectée affiche le motif et la version 0.8.16 nécessaire pour continuer à l’exploiter.

## Ressources installées

| Chemin dans `gemapi_app/` | Contenu |
|---|---|
| `resources/schema.sql` | Schéma canonique, contrôles et nomenclatures pour les dix SCR |
| `resources/project.qgs.in`, `resources/styles.db` | Présentation QGIS, relations, actions et styles |
| `resources/montagny.tar.xz` | Un QGZ, une base 900 en Lambert-93 et cinq JPEG distincts |
| `database_builder.py`, `project_template.py`, `project_service.py` | Création hors ligne, publication exclusive et qualification |
| `demo_storage.py`, `demo_lifetime.py` | Contrôle d’intégrité, extraction indépendante, protection des fichiers utilisés et reprise du nettoyage |
| `help.md`, `constructeur.md` | Aide locale et commandes de création |

Le QGZ, la base et la photothèque forment un seul dossier déplaçable. La démonstration temporaire repart du TAR de référence à chaque ouverture. L’extraction vérifie les sept fichiers avant usage. La fermeture de QGIS ou le changement de projet déclenche le nettoyage après libération des fichiers. Les verrous sont conservés si un autre projet ou processus utilise encore la copie. [Cycle de vie et essai de reprise après arrêt anormal](recette-init06.md)

## Rejouer sous Linux

Les commandes ci-dessous acceptent un candidat construit hors de `dist/`. Choisir des dossiers de résultats neufs. La recette requiert QGIS Desktop, SpatiaLite, Bubblewrap, Xvfb et les outils Poppler.

```sh
/usr/bin/python3 -B plugin/tests/test_project_autonomy.py chemin/gemapi-app-0.9.0.zip audits/c7-autonomie
/usr/bin/python3 -B plugin/tests/test_adaptive_desktop.py chemin/gemapi-app-0.9.0.zip audits/c7-accueil
/usr/bin/python3 -B plugin/tests/test_adaptive_desktop.py chemin/gemapi-app-0.9.0.zip audits/c7-photos --fiches
/usr/bin/python3 -B plugin/tests/test_release_900.py chemin/gemapi-app-0.9.0.zip audits/c7-rapports
/usr/bin/python3 -B tests/model/verifier_distribution.py chemin/Montagny --reference chemin/montagny-reconstruit.sqlite
```

Chaque pilote Linux extrait le ZIP dans un profil vierge et monte uniquement les bibliothèques système et son dossier de recette. QGIS contrôle lui-même l’absence du dépôt et de route IPv4. La recette d’autonomie couvre les dix constructions, les relations chargées avec le fournisseur QGIS et les écritures métier sur les témoins EPSG:2154, 3946 et 3950 avec affichage EPSG:4326.

## Windows

La qualification Windows reste ouverte. Sur un poste Windows réel, installer le ZIP dans un profil QGIS 3.44 vierge et couper le réseau. Créer les trois projets témoins, fermer puis déplacer leurs dossiers. Ouvrir leur base SQLite et vérifier les relations, la création d’un premier contour et l’inscription dans l’explorateur. Tester les annulations natives depuis un projet modifié. Puis ouvrir successivement deux démos et garder un JPEG ouvert, puis une connexion SQLite ouverte, lors du remplacement de la seconde. Vérifier la libération différée dans une deuxième instance QGIS, après déchargement du plugin, après « Enregistrer sous » et après arrêt brutal à chaque étape pertinente. Contrôler les cinq formats d’images et la mention « Photographie indisponible » dans le PDF détaillé. Relever versions, chemins, empreintes et éventuelles copies encore occupées. [Procédure Windows pour les verrous et le nettoyage](recette-init06.md#procédure-sur-windows-réel)
