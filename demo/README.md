# Jeu de données de démonstration GEMAPI

La [construction coordonnée](../docs/construction.md) produit les deux lots. Dans la variante SEAH-Suivi, cinq dessins de surface du jeu fictif servent à représenter cinq stockages de zones d’expansion de crue supplémentaires, avec leurs propres UUID déterministes. Les 100 prestations, 101 désordres, 166 observations et 143 références photo sont conservés. Le scénario de démo est généré exclusivement depuis les fichiers fictifs du dépôt.

Le scénario se situe autour de Montagny, près de Lyon. Le jeu utilise le modèle GEMAPI 925, son complément territorial et le Lambert-93 (EPSG:2154). Les communes et les deux contours proviennent du lot territorial validé. Les 105 cours d’eau proviennent du réseau réel. Les systèmes, les digues, les sites, les interventions et les constats sont fictifs. Les contours administratif et hydrographique sont deux configurations indépendantes du scénario.

## Ouvrir et reconstruire Montagny

Pour essayer le modèle 925, installer le ZIP candidat Desktop 0.9.70 du [lot de recette](../docs/construction.md) dans QGIS 3.44, puis choisir **Ouvrir la démo** dans le panneau gemapi-qgis. Le QGZ, la base et les 36 JPEG sont contenus dans le ZIP. Chaque ouverture extrait une nouvelle copie de travail dans le cache utilisateur. Le fond OSM utilise un service distant.

Depuis la racine du clone, avec le Python de QGIS, GDAL et le module chargeable SpatiaLite 5, lancer la construction. Fermer les projets utilisant le dossier de sortie avant sa reconstruction et conserver les éditions personnelles dans une copie.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/essai-gemapi
```

La commande installe les neuf lots SQL dans une base neuve, assemble le projet et embarque les 36 JPEG dans le ZIP. Les missions complète et sélective sont générées séparément sous `audits/` lors de la qualification ; seul le ZIP installable de l’édition est livré avec les documents d’accompagnement. Pour une copie autonome à qualifier ou à déplacer, extraire le contenu du ZIP dans un dossier neuf. Le constructeur peut également reproduire la démonstration depuis les sources.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --extraire dist/gemapi/gemapi-qgis-0.9.70.zip --sortie audits/Montagny
/usr/bin/python3 plugin/tools/build_plugin.py --demo audits/Montagny-reconstruit
```

Le dossier autonome contient `prestations_demo.qgz`, `montagny.sqlite` et `photos/`. Déplacer l’ensemble, y compris le dossier `medias/` des nouvelles acquisitions. Les tests qui utilisent la démonstration peuvent prendre une copie de travail via `GEMAPI_RECETTE_DIST`. Par défaut, ils extraient le ZIP de la distribution dans un dossier de travail temporaire.

Le modèle éditable `projet/montagny.qgs.in` décrit les couches et relations, les formulaires, la présentation et les actions. Le générateur remplace `@BASE_RELATIVE@` dans les références du projet et de ses widgets. La ressource native `projet/styles.db` contient la bibliothèque de styles QGIS. Ces deux sources suffisent pour assembler le QGZ.

Pour transmettre la démonstration sous la forme d’un téléchargement unique, créer l’archive à la demande depuis le dossier construit. Elle contient également le ZIP installable de l’extension.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --archiver dist/gemapi --sortie audits/montagny.zip
```

Le générateur installe dans une transaction le modèle, les référentiels, les 64 communes, les deux contours, 105 cours d’eau dont dix supports qualifiés, le patrimoine et son suivi. Les 36 JPEG sources sont dans `photos/`. Le plugin attribue les modifications à un auteur déclaré sur le poste. [Installation et édition locale](../plugin/README.md)

Le générateur de chaque lot géographique utilise les GeoPackages de `demo/gpkg/`. Pour contrôler les exports distribués avec Python et les bindings GDAL installés, exécuter les trois commandes ci-dessous. L’option omise, chaque outil réécrit uniquement les exports qu’il produit.

```sh
/usr/bin/python3 demo/data/generer_territoires.py --verifier
/usr/bin/python3 demo/data/generer_cours_eau.py --verifier
/usr/bin/python3 demo/data/generer_patrimoine.py --verifier
```

Les trois exports territoriaux sont distincts. La commune conserve son code INSEE et son nom. Son UUID stable dérive de l’INSEE. Les deux contours ont chacun une ligne dans leur table propre. Les exports patrimoniaux de `demo/sql/` portent les formes relocalisées, les attributs et les clés étrangères. Le constructeur restaure les captures et mesures historiques du jeu validé ; les nouveaux objets utilisent les contrôles du modèle 920.

Les champs facultatifs `contour_administratif.nom` et `bassin_hydrographique.nom` restent à `NULL` dans Montagny. Le projet conserve les libellés génériques de la légende ; aucun renommage automatique n’est implémenté.

**© les contributeurs d'OpenStreetMap sous licence ODbL**. Les GeoPackages territoriaux et leurs exports sont distribués sous ODbL 1.0. [Sources, traitements et licences](data/SOURCES.md)

Le [banc Montagny](../tests/model/test_demo_import.py) compare les identités, rattachements, tracés et supports qualifiés du jeu fictif.


Dans le projet, le groupe **Territoire** propose le contour administratif rouge au-dessus du bassin versant noir. Cocher la limite voulue pour l’afficher. Les traits de 0,9 mm laissent voir les objets à l’intérieur.

## Parcours

Quatre systèmes regroupent cinq digues et dix parties physiques. Les cinq aménagements hydrauliques comportent cinq stockages, cinq sections et six ouvrages. Cinq milieux naturels illustrent des milieux différents. Les six panneaux sont des ouvrages particuliers. L’escalier est un cheminement de la digue des Prés, avec sa visite d’origine. Les 100 prestations conservent chacune leur emprise historique. Les 101 désordres et les 166 observations gardent leurs identités et leurs rattachements précis.

## Témoins communs de consultation

Le [jeu commun](data/montagny-02.json) ajoute cinq visites à l’érosion de
la berge de la digue des Prés et un ravinement en attente de première
observation. Les huit corrections de désignation concernent les parties
physiques de type connu. `Tron-04` reste inchangé avec son type indéterminé.
Les UUID, géométries, liens et photos préexistants sont conservés.

Le banc de recette contrôle la [matrice des témoins](data/temoins_montagny.json)
après génération. Les témoins sont communs avec la démonstration PostgreSQL.
Les cinq stockages supplémentaires de SEAH-Suivi restent propres à cette
édition. Pour vérifier les données et copies photo d’une reconstruction,
lancer depuis la racine du dépôt :

```sh
GEMAPI_RECETTE_DIST="$PWD/audits/Montagny-reconstruit" PYTHONPATH=.:tests/model \
  /usr/bin/python3 tests/model/test_demo_import.py
```

Trois fiches ont une désignation SQL nulle. Il s’agit de l’étude de la rive
gauche du bassin du Pré des Saules et de deux observations de l’érosion,
celle du 10 janvier avec une photographie et celle du 12 mars sans
photographie. Chacune côtoie des fiches nommées dans le même suivi. Les
[témoins](data/temoins_montagny.json) fixent leurs dates de référence.
Le ravinement du 4 mai reste nommé dans les deux démonstrations. PostgreSQL
911 attribue un nom au nouveau désordre lorsque la désignation est vide et
refuse ensuite son effacement.

## Photographies et cas de recette PDF

Les cinq JPEG historiques optimisés correspondent aux formats 16:9, 4:3, 1:1, 3:4 et 9:16. À l’ouverture et lors d’une extraction autonome, le [manifeste](data/photos_montagny.json) produit 123 copies indépendantes nommées par UUID, dont 93 pour les prestations et 30 pour les observations. Le ZIP ne contient que les 36 JPEG sources. Sur 166 observations, 144 sont sans photo, 16 en possèdent une, quatre en possèdent deux et deux en possèdent trois.

**Vingt prestations comportent volontairement un fichier introuvable.** Dix ont uniquement une photo 1 introuvable. Dix ont une photo 1 disponible et une photo 2 introuvable. Le rapport détaillé affiche « Photographie indisponible » et le nom du fichier à l’emplacement concerné. Dans le second cas, le mode deux dernières conserve aussi la photo disponible. Les numéros des chemins sont historiques et ne déterminent plus le tri. Une case vide représente une absence de saisie.

Ces vingt chemins suivent exactement la convention `photos/absente-test-pdf-<UUID de la prestation>-<numéro de case>.jpg`. Leur absence physique fait partie de la recette. Conserver ces références lors d’une reconstruction. Toute autre référence absente constitue une anomalie. La sélection suivante permet de retrouver les vingt fiches dans une base de démonstration.

```sql
SELECT p.id, p.designation, f.storage_key
FROM prestations p JOIN photos f ON f.prestation_id=p.id
WHERE f.storage_key = 'photos/absente-test-pdf-' || p.id || '-1.jpg' OR f.storage_key = 'photos/absente-test-pdf-' || p.id || '-2.jpg'
ORDER BY p.id;
```

## Scénarios candidats 920

La digue des Saules porte un candélabre, un câble et un regard fictifs pour vérifier les trois dimensions des réseaux et équipements. Sur la digue des Prés, les bornes 0, 550 et 1 200 m définissent une partition continue.

Les opérations fictives portant sur les habitats utilisent Étude environnementale et celles sur les berges restaurées Confortement de berge. Le piétinement animal relève de Faune. Ces choix propres au scénario ne valent pas correspondance générale.

`sql/18_cartographie.sql` requalifie trois prestations fictives en Cartographie de terrain : Yzeron (point, lignes et surface, quatre composants de trois familles), Merdanson (point et ligne) et secteur amont (ligne et surface). Un repère fictif est ajouté à l’Yzeron au début du cheminement. Les 100 UUID de prestations, leurs parents principaux et les 143 références photographiques sont conservés. Les vingt fichiers de recette PDF restent absents. Les onze liens de démonstration contribuent explicitement à leur emprise.

### Emprises des systèmes et aménagements hydrauliques

Montagny comprend trois systèmes avec des emprises fictives définies séparément des digues, dont une emprise multipartie, et un système sans emprise. Quatre AH ont une emprise issue de l’union initiale des zones de stockage correspondantes, normalisée en MultiPolygon. Un AH reste sans emprise. Les cinq AH supplémentaires de SEAH-Suivi suivent la même convention de peuplement. Les UUID et WKB EPSG:2154 sont fixés dans `data/14_patrimoine.json` et les sources SQL. Cette convention de démonstration est commune à SQLite et PostgreSQL. Chaque emprise demeure indépendante de ses enfants et peut être modifiée ou effacée librement selon le contrat canonique.
