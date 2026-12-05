# Jeu de données de démonstration GEMAPI

Le scénario se situe autour de Montagny, près de Lyon. Le jeu utilise le modèle GEMAPI v0.8.0, son complément territorial et le Lambert-93 (EPSG:2154). Les communes et les deux contours proviennent du lot territorial validé. Les cours d’eau, les systèmes, les digues, les sites, les interventions et les constats sont fictifs. Les contours administratif et hydrographique sont deux configurations indépendantes du scénario.

## Ouvrir et reconstruire Montagny

Extraire l’[archive autonome de Montagny](../dist/montagny-spatialite-v0.8.0.zip), puis ouvrir `prestations_demo.qgz` dans QGIS 3.44 avec `montagny.sqlite` et `photos/` à côté. Copier les trois éléments ensemble pour déplacer la démonstration. Le fond OSM se charge lorsque son service cartographique est accessible. Les couches métier et les photos sont locales.

Depuis la racine du clone, reconstruire le jeu dans un fichier neuf avec le Python de QGIS.

```sh
python -m model.spatialite.generer audits/montagny.sqlite --demo
```

Le générateur installe dans une transaction le modèle, les référentiels, les 64 communes, les deux contours, six axes, le patrimoine et son suivi. Les JPEG sont déjà dans le clone. Le plugin attribue les modifications à un auteur déclaré sur le poste. [Installation et édition locale](../plugin/README.md)

Le générateur de chaque lot géographique utilise les GeoPackages de `demo/gpkg/`. Pour contrôler les exports distribués avec Python et les bindings GDAL installés, exécuter les deux commandes ci-dessous. L’option omise, chaque outil réécrit uniquement les exports qu’il produit.

```sh
/usr/bin/python3 demo/data/generer_territoires.py --verifier
/usr/bin/python3 demo/data/generer_cours_eau.py --verifier
```

Les trois exports territoriaux sont distincts. La commune conserve son code INSEE et son nom. Son UUID stable dérive de l’INSEE. Les deux contours ont chacun une ligne dans leur table propre. Les exports patrimoniaux de `demo/sql/` portent les formes relocalisées, les attributs et les clés étrangères. Le générateur SpatiaLite calcule les mesures et les repères à l’installation.

**© les contributeurs d'OpenStreetMap sous licence ODbL**. Les GeoPackages territoriaux et leurs exports sont distribués sous ODbL 1.0. [Sources, traitements et licences](data/SOURCES.md)

## Parcours

Les deux systèmes regroupent trois digues et sept tronçons sur la Serpentine et le Courant des Saules. Trois aménagements ont un stockage, une section et au total quatre ouvrages. Trois sites terrestres apportent des emprises distinctes. Les prestations conservent les 100 identifiants et les quantités déclarées du jeu précédent. Les 100 désordres, dont 25 actifs, alimentent les rapports. Les 161 observations disposent chacune d’une ou deux illustrations.

Dans la v0.8.0, les 100 désordres ont chacun un parent. « Affaissement de crête réparé » (`81ad283b-11cd-5436-9668-bfcda8a84de5`) conserve le tronçon de crête Tron-02 (`1024598f-8f4c-5e57-8a28-22c942f6cc5a`). Sa désignation décrit la crête et il n’a pas de géométrie propre. L’escalier de visite se situe sur ce tronçon et l’échelle de suivi sur un autre. Ces deux anciens liens du jeu fictif ont été retirés. Les UUID, géométries, observations et photos sont conservés.

La vérification locale reconstruit le modèle, compare les résultats, teste la concurrence et ouvre les couches et les photos dans une copie déplacée.

```sh
python tests/model/test_spatialite.py -v
QT_QPA_PLATFORM=offscreen python -m pytest -q plugin/tests/test_mod_geom_project.py
```
