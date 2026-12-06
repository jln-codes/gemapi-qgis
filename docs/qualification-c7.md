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

## Empreintes du produit testé

| Produit | Octets | SHA-256 |
|---|---:|---|
| Extension 0.9.0, 63 membres | 4 264 800 | `ded69f743ed57ca4b703f707ea5df2e592756ecb573bd0877a7d3e5b59f9263c` |
| Base Montagny 900 | 3 518 464 | `d282e3547e13cf1b8425c8cd17cae13a92391f47126de6b50a9770596c22ada9` |
| TAR canonique des sept fichiers, avant compression XZ | 5 672 960 | `1630bc33d6235108af9a14d186eeb2077d58ef7f7b983a92b58fe288e5747bb1` |

La référence XZ occupe 2 682 548 octets dans le ZIP. L’empreinte du QGZ est `acc461a9155338767693ce684e5403bc7d74411519e8684bea6e0037351e77aa`. Les 79 couches locales et le fond cartographique externe forment le projet à 80 couches et 179 relations. La comparaison de la base avec une deuxième construction contrôle le contenu des 49 tables et les définitions du catalogue. Elle confirme aussi les 23 colonnes spatiales, les 18 index, les 30 vues géographiques en lecture seule, les cinq JPEG et les vingt chemins volontairement absents.

## Recettes du ZIP installé

Les contrôles ont été exécutés sous QGIS Desktop 3.44.15-Solothurn, Qt 5.15.13, Python 3.12.3, GDAL 3.8.4, SQLite 3.45.1 et SpatiaLite 5.1.0. Les ZIP de `accueil-livraison`, `autonomie-livraison`, `catalogue-3950`, `qualification-2154`, `qualification-3946`, `qualification-3950` et `rapports-finaux` portent tous l’empreinte `ded69f74…`. Le pilote historique de repérage transmettait la clé du repère à une action de la couche des tracés. La recette corrigée lit l’UUID de la digue exposé par la vue 08B.

- Le profil `audits/GEMAPI-CONVERGENCE-C7/rapports-finaux/` a importé les modules et le dialogue de l’assistant depuis l’installation. Une réponse simulée est validée, et les listes de ses treize familles correspondent exactement aux UUID de Montagny.
- Le même profil a généré quatre PDF hors ligne. Les 24 fiches couvrent les cinq formats et affichent vingt fois « Photographie indisponible ». Le registre synthétique couvre trois pages, les 161 visites couvrent dix pages, le bilan des cinq digues couvre une page. Les fichiers figurent dans `rapports-finaux/PDF/`. Les 85 références disponibles se répartissent en 50 photos 4:3, 15 photos 3:4, dix photos carrées, cinq photos 9:16 et cinq photos 16:9.

- Le panneau ouvre une base vierge depuis les trois SCR témoins, refuse une collision et conserve le projet à l’annulation native. La détection a distingué la base INIT-06 extraite à l’identique du commit `d66cabe`, une base étrangère, un catalogue privé d’un déclencheur et plusieurs bases concurrentes. Sur une base vierge rendue accessible en lecture seule, QGIS signale des couches cartographiques vides indisponibles. Après conservation des couches au dialogue natif, le panneau propose le menu métier en consultation. La gestion des fiches s’ouvre et le bouton de création est désactivé.
- Deux instances Desktop ont partagé temporairement une copie. Changement de projet, déchargement/rechargement, « Enregistrer sous », lecteur externe, arrêt brutal du pair et sortie normale ont été contrôlés. Les marqueurs `ok` et `nettoyage-sortie-ok` ainsi que les captures des deux menus se trouvent dans `audits/GEMAPI-CONVERGENCE-C7/accueil-livraison/`.
- La construction, l’ouverture et le chargement des 80 couches et 179 relations ont réussi dans les dix SCR. Le pilote groupé a reçu SIGTERM après la qualification de CC49. La suite a repris CC50 depuis un dossier neuf avec le même ZIP et les contrôles des destinations, des collisions, des interruptions et de la base réellement ancienne. La base 800 garde son empreinte avant et après le refus d’écriture. L’archive `audits/GEMAPI-CONVERGENCE-C7/Projets-vierges-900.zip` contient les dix projets vérifiés, leurs bases et leurs dix dossiers photos vides. Son SHA-256 est `cd0c67232e19a56515ac1d8d81cbf60fb6a9ac9031dcd87d12b464b1da1ab128`.

### Parcours sur les projets déplacés

| SCR du fichier | SCR d’affichage de la capture | Surface relue indépendamment (m²) | Longueur de la section AH et du repère après revalidation |
|---|---|---:|---|
| EPSG:2154 | EPSG:4326 | 120 000,0000073 | 300 m, révision 2 |
| EPSG:3946 | EPSG:4326 | 120 000,0000094 | 300 m, révision 2 |
| EPSG:3950 | EPSG:4326 | 119 999,9999976 | 300 m, révision 2 |

Dans chaque projet, la recette a créé le premier cours d’eau, les deux limites et le patrimoine, puis capturé et modifié des objets ponctuels, linéaires et surfaciques. Elle a construit une digue, une section AH et une partie physique, contrôlé la signature de l’axe, recherché par rayon et enregistré une prestation linéaire de 500 m. Son redessin surfacique a été mesuré indépendamment. Le changement de SCR d’affichage a préservé les coordonnées stockées. Chaque dossier `audits/GEMAPI-CONVERGENCE-C7/qualification-<SRID>/Dossier déplacé/<SRID>/` contient le projet de recette, `Fiche.pdf` et `Registre.pdf`. L’explorateur et la génération d’un projet pour une base seule ont également abouti.

### Reconstruction de livraison

Le clone local de recette au commit `92077ab2a38f142e8bbc596e7f3f389570a0ae79` était propre avant et après la construction. Le contrôle de contenu public a réussi sur les sources, le produit et l’archive. Les douze fichiers de la distribution, dont les cinq originaux JPEG, concordent octet pour octet avec le candidat testé. Ils concordent aussi avec les douze membres de l’archive autonome `audits/GEMAPI-CONVERGENCE-C7/Montagny-0.9.0.zip` (7 369 275 octets, SHA-256 `788689a5234d9ae6e6a5bbe0c90ebcb7141d8fead3d38e7fbdfaed13c7b00429`). Le clone temporaire a été retiré. La publication locale de ces fichiers dans `dist/` a obtenu des baux exclusifs en lecture seule sur les douze fichiers initiaux et vérifié l’absence de journaux SQLite. Les douze empreintes ont été relues après l’échange atomique des dossiers. Les cinq JPEG gardent leur contenu et leur horodatage. Le journal `audits/GEMAPI-CONVERGENCE-C7/reconstruction-propre.txt` conserve le commit et les empreintes.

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
