# Jeu de données de démonstration GEMAPI

Le scénario se situe autour de Montagny, près de Lyon. Le jeu utilise le modèle GEMAPI v0.8.0, son complément territorial et le Lambert-93 (EPSG:2154). Les communes et les deux contours proviennent du lot territorial validé. Les 105 cours d’eau proviennent du réseau réel. Les systèmes, les digues, les sites, les interventions et les constats sont fictifs. Les contours administratif et hydrographique sont deux configurations indépendantes du scénario.

## Ouvrir et reconstruire Montagny

Extraire l’[archive autonome de Montagny](../dist/montagny-spatialite-v0.8.0.zip), puis ouvrir `prestations_demo.qgz` dans QGIS 3.44 avec `montagny.sqlite` et `photos/` à côté. Le projet complémentaire `implantations.qgz` présente le contour, le réseau, les axes de repérage, les surfaces et le suivi par famille. Ses couches de consultation lisent la même base. Copier tout le dossier pour déplacer la démonstration. Le fond OSM se charge lorsque son service cartographique est accessible. Les couches métier et les photos sont locales.

Le [guide livré dans le ZIP](LIRE-MOI.txt) explique les deux accès natifs à la base, même dans un profil sans extension. [Captures dans QGIS Desktop](recette/hydro-05/rapport.md)

Depuis la racine du clone, reconstruire le jeu dans un fichier neuf avec le Python de QGIS.

```sh
python -m model.generer audits/montagny.sqlite --demo
```

Le générateur installe dans une transaction le modèle, les référentiels, les 64 communes, les deux contours, 105 cours d’eau dont dix supports qualifiés, le patrimoine et son suivi. Les JPEG sont déjà dans le clone. Le plugin attribue les modifications à un auteur déclaré sur le poste. [Installation et édition locale](../plugin/README.md)

Le générateur de chaque lot géographique utilise les GeoPackages de `demo/gpkg/`. Pour contrôler les exports distribués avec Python et les bindings GDAL installés, exécuter les trois commandes ci-dessous. L’option omise, chaque outil réécrit uniquement les exports qu’il produit.

```sh
/usr/bin/python3 demo/data/generer_territoires.py --verifier
/usr/bin/python3 demo/data/generer_cours_eau.py --verifier
/usr/bin/python3 demo/data/generer_patrimoine.py --verifier
```

Les trois exports territoriaux sont distincts. La commune conserve son code INSEE et son nom. Son UUID stable dérive de l’INSEE. Les deux contours ont chacun une ligne dans leur table propre. Les exports patrimoniaux de `demo/sql/` portent les formes relocalisées, les attributs et les clés étrangères. Le générateur SpatiaLite calcule les mesures et les repères à l’installation.

**© les contributeurs d'OpenStreetMap sous licence ODbL**. Les GeoPackages territoriaux et leurs exports sont distribués sous ODbL 1.0. [Sources, traitements et licences](data/SOURCES.md)

Le [rapport des corrections DEMO-HYDRO-03](recette/hydro-03/corrections.html) présente les sections AH et les débouchés des affluents avant et après correction. L’[étude d’extension](recette/hydro-03/extension.html) décrit le scénario dispersé retenu pour DEMO-HYDRO-04. Le [rapport DEMO-HYDRO-02](recette/rapport.html) décrit l’implantation antérieure à ces retouches. Le projet de revue peut être reconstruit avec `python3 demo/data/generer_vue_implantations.py` dans un environnement PyQGIS.

Pour comparer une retouche à l’état antérieur, extraire le témoin suivi par Git dans un fichier de recette neuf puis lancer le contrôle d’identités et de rattachements. Le répertoire `audits/` reçoit les sorties locales.

```sh
git show 6f619bef:demo/montagny.sqlite > audits/temoin-hydro03.sqlite
PYTHONPATH=. python3 tests/model/verifier_hydro04.py audits/temoin-hydro03.sqlite demo/montagny.sqlite
PYTHONPATH=. python3 tests/model/test_demo_import.py
python3 scripts/check_public_content.py
python3 plugin/tools/build_plugin.py --distribution audits/distribution
PYTHONPATH=. python3 tests/model/verifier_distribution.py audits/distribution
python3 plugin/tests/test_ah_sections_desktop.py --distribution audits/distribution --transactions-seules
```

Dans les deux projets, le groupe **Territoire** propose le contour administratif rouge au-dessus du bassin versant noir. Cocher la limite voulue pour l’afficher. Les traits de 0,9 mm laissent voir les objets à l’intérieur.

## Parcours

Quatre systèmes regroupent cinq digues et dix tronçons. Cinq aménagements ont chacun un stockage et une section, avec six ouvrages au total. Cinq sites terrestres offrent des exemples de bois, zone humide, friche, parc et prairie. Parmi les 100 prestations, 38 sont rattachées directement aux cours d’eau et 62 au patrimoine. [Carte et bilan de DEMO-HYDRO-04](recette/hydro-04/rapport.md)
Les 100 désordres, dont 25 actifs, alimentent les rapports. Les 161 observations disposent chacune d’une ou deux illustrations.

Dans la v0.8.0, les 100 désordres ont chacun un parent. « Affaissement de crête réparé » (`81ad283b-11cd-5436-9668-bfcda8a84de5`) conserve le tronçon de crête Tron-02 (`1024598f-8f4c-5e57-8a28-22c942f6cc5a`). Sa désignation décrit la crête et il n’a pas de géométrie propre. L’escalier de visite se situe sur ce tronçon et l’échelle de suivi sur un autre. Ces deux anciens liens du jeu fictif ont été retirés. Le dessin de Montagny conserve les identités, les observations et les photographies.

La vérification locale reconstruit le modèle, compare les résultats, teste la concurrence et ouvre les couches et les photos dans une copie déplacée.

```sh
python tests/model/test_spatialite.py -v
QT_QPA_PLATFORM=offscreen python -m pytest -q plugin/tests/test_mod_geom_project.py
```
