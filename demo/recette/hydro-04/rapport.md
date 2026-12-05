# Montagny · DEMO-HYDRO-04

Le jeu livré comporte cinq digues, cinq aménagements hydrauliques, cinq sites terrestres et 100 prestations. Les neuf ensembles antérieurs conservent leurs implantations. Le point de départ de la branche locale `feat/demo-hydro-montagny` est `6f619befc50a8cac88633f4a73c25377e34f8ac4`. Le modèle SQLite reste en version 0.8.0.

[Projet métier](../../prestations_demo.qgz) · [Projet de revue cartographique](../../implantations.qgz) · [Archive autonome](../../../dist/montagny-spatialite-v0.8.0.zip) · [Extension QGIS 0.8.10](../../../dist/gemapi-app-0.8.10.zip)

![Les quinze ensembles dans le contour administratif ; les six ajouts sont nommés.](implantations.png)

## Implantations réalisées

Les distances sont mesurées en Lambert-93. Pour une digue, la longueur est celle du repère sur le cours entier. Le recul est le minimum depuis la géométrie physique des tronçons, ou depuis le polygone pour les autres familles.

| Implantation fictive | Linéaire ou surface | Recul administratif | Dépendances |
|---|---:|---:|---|
| Yzeron, rive droite, La Mulatière–Oullins | 880,00 m | 4 492,20 m | SE de l’Yzeron, repère, crête et talus avec axes de bornage, accès de visite |
| Merdanson occidental, rive gauche, Saint-Laurent-d’Agny | 640,00 m | 1 664,11 m | SE du Merdanson occidental, repère, tronçon de berge avec axe de bornage, échelle de suivi |
| Chalandraise, Messimy | 2,4005 ha et 321,47 m de section | 108,28 m | Prairie d’expansion, stockage, remblai sur le bord aval |
| Vernières, Irigny | 0,8008 ha et 178,44 m de section | 6 794,59 m | Stockage de fond de vallon, section, seuil de régulation aval |
| Parc arboré, Lyon | 6,0303 ha | 1 479,67 m | Allée de visite et panneau d’accueil |
| Prairie extensive, Chasse-sur-Rhône | 6,2496 ha | 152,22 m | Cheminement de fauche et zone herbacée |

Les deux nouvelles digues se trouvent dans deux vallées distinctes des systèmes des Prés et des Saules. Chacune dispose donc de son système local fictif. La distance minimale des tronçons physiques aux autres cours d’eau atteint 141,02 m sur l’Yzeron et 540,38 m sur le Merdanson. Les 105 tracés du réseau initial sont conservés. Dix cours possèdent désormais une direction qualifiée.

Les sources éditables contiennent 25 nouveaux UUID patrimoniaux. Les cinq digues possèdent dix tronçons au total. Chacun a sa forme physique et son axe de repérage. Les cinq AH regroupent cinq stockages, cinq sections et six ouvrages. [Correspondance des nouveaux UUID](../../data/extension_montagny.csv) · [Identités CdOH–UUID des cours](../../data/cours_eau_identites.csv)

## Prestations et suivi

| Rattachement direct | Avant | Livraison |
|---|---:|---:|
| Cours d’eau | 60 | 38 |
| Digues | 1 | 3 |
| Tronçons | 1 | 6 |
| Stockages AH | 13 | 16 |
| Ouvrages AH | 6 | 9 |
| Sections AH | 1 | 3 |
| Sites terrestres | 6 | 9 |
| Végétation | 10 | 12 |
| Cheminements | 1 | 3 |
| Mobilier | 1 | 1 |
| **UUID distincts** | **100** | **100** |

74 lignes sont identiques au témoin. 22 interventions rejoignent le patrimoine créé et quatre changent de cours d’eau. Les rattachements directs comptent chaque UUID une fois, y compris lorsqu’un rapport reconnaît également un AH par intersection spatiale. Sur les Vernières, le suivi du chenal illustre ce dernier cas.

Les 26 interventions réaffectées disposent d’un dessin et d’un descriptif propres au nouvel emplacement. Les lignes en mètres et les surfaces en mètres carrés correspondent à leur quantité déclarée à 0,1 unité près. Sur huit prestations, l’ancien nombre d’interventions est remplacé par un passage sur un point ou deux interventions aux deux points de curage. Les trois polygones désormais rattachés directement à un site utilisent le type multipolygone requis par le modèle. Les douze prestations à géométrie héritée conservent cette caractéristique. Les 100 désordres, 161 observations, 215 lignes photos et 85 références photo des prestations sont conservés. [Comparaison des 100 rattachements et quantités](rattachements.csv)

## Territoire et explorateur QGIS

Les GeoPackages et les deux tables SQLite étaient déjà complets au départ. Le modèle du projet métier omettait les deux couches, tandis que le générateur du projet de revue n’ajoutait que le contour administratif rempli. Les deux QGZ référencent désormais directement les tables de la même base. Dans le groupe **Territoire**, cocher **Contour administratif** pour afficher le trait rouge ou **Bassin versant** pour afficher le trait noir. Les deux limites sont placées au-dessus du patrimoine, sans remplissage, décochées à l’ouverture. Le contour administratif occupe le premier rang. Les exports territoriaux et les géométries restent identiques aux sources.

Le QGZ résout la base et le dossier du projet depuis son propre emplacement. L’extension enregistre la connexion via le fournisseur SpatiaLite du profil QGIS à son activation et au chargement du projet. Elle réutilise toute connexion personnelle pointant déjà vers ce fichier. Lorsqu’un nom est occupé, elle attribue un suffixe à la nouvelle entrée. Après déplacement, le profil conserve l’ancienne adresse pour les projets qui y font encore référence. [Fonctionnement de l’explorateur](../../../plugin/README.md)

## Recette et reproductibilité

- Comparaison à la base de référence, vérification des UUID, des attributs historiques et des 100 parents attendus. Intégrité SQLite et clés étrangères contrôlées.
- Couverture administrative de chaque géométrie patrimoniale et dérivée. Aucune intersection entre les tronçons physiques ou axes de bornage et les autres cours. Les cinq sections correspondent à l’intégralité de l’intersection cours–stockage, avec une tolérance de 1 µm aux extrémités.
- Comparaison des couches territoriales avec les géométries sources en WKB et des 105 cours avec l’extrait livré. Une reconstruction indépendante depuis les seules sources indexées produit une base identique octet pour octet à celle du dépôt et du ZIP. Son SHA-256 est `bc79ea34b9cf9287781131767c9c884f3c3c4915e326102726ba758abf7cfdf9`. Les 220 fichiers JPEG distincts référencés accompagnent les projets.
- QGIS Desktop 3.44.15, Ubuntu 24.04, SpatiaLite 5.1.0. Profil vierge, extraction déplacée, formulaires, 71 relations, enregistrement et abandon d’une modification native. Revalidation des cinq repères et cinq sections, contrôle des dix axes et refus d’un support anastomosé.
- Explorateur natif sur la copie déplacée, accès au dossier du projet, 77 entrées affichées sous la connexion, tables attributaires présentes, ajout de la couche des 64 communes. Une seconde recette utilise des projets et bases d’autres noms, des collisions de noms, un déplacement et une connexion personnelle préexistante.
- Rapport PDF synthétique des 100 prestations et fiche détaillée avec rattachement indirect. La recette Linux des formulaires utilise un profil jetable réglé à 16 connexions. La qualification de Windows sur poste réel reste ouverte.

La démonstration représente du patrimoine fictif. Les emprises du scénario dispersé reprennent les secteurs qualifiés dans le lot précédent. Le fond OSM dépend de son service distant. Les données métier, les photographies et les deux contours se lisent localement.

[Commandes de reconstruction et de contrôle](../../README.md) · [Sources et licences](../../data/SOURCES.md)

| Archive | SHA-256 |
|---|---|
| gemapi-app-0.8.10.zip (extension QGIS) | `3bc0aeed3fd0d2e64c958d0533c27de29255c4f8591dd78570d35ffb93bc10c2` |
| montagny-spatialite-v0.8.0.zip | `5b5e7948fc05e4a26623353a2a2437fa2f2312cd35bb21e39840b5cb761c5dbe` |
