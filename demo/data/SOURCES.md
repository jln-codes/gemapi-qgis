# Sources du jeu de données de démonstration

Les digues, aménagements, sites, interventions et inspections appartiennent à un scénario fictif. Les sept exports de `demo/sql/` alimentent la reconstruction en Lambert-93.

## Limites communales et contours

**© les contributeurs d'OpenStreetMap sous licence ODbL**. Les fichiers `communes.gpkg`, `territoire_administratif.gpkg` et `bassin_versant.gpkg` du répertoire `demo/gpkg/` contiennent la sélection de 64 communes de l’export français de 2022 et les deux contours dérivés du lot de Montagny. Ces données géographiques modifiées sont redistribuées sous ODbL 1.0. Le périmètre administratif et le bassin de surveillance sont des assemblages de scénario. Le lot a été lu via le lecteur GeoPackage de TERRITOIRE-01, validé, projeté et exporté sans simplification. [Source](https://www.data.gouv.fr/datasets/decoupage-administratif-communal-francais-issu-d-openstreetmap) · [Attribution](https://www.openstreetmap.org/copyright) · [Licence](https://opendatacommons.org/licenses/odbl/1-0/)

Les trois fichiers sont des copies binaires du lot validé. Les attributs communaux hérités de la première entité d’une dissolution ne décrivent pas le contour. L’import retient uniquement sa géométrie. Les sommes SHA-256 ci-dessous identifient exactement les entrées de la sélection locale de 2022.

| Source | SHA-256 |
| --- | --- |
| communes.gpkg | `0b85b417c89460132bcd5e3cce434f3f4e06f7a5c630c20da49fc4b1258c571e` |
| territoire_administratif.gpkg | `ac8e89915296e6a5180c6f3b3a1e4af1315e598f67c80b77e019bc0cabecb506` |
| bassin_versant.gpkg | `9490b12b788aa15167be6390400a3973fb9afc58f56f94801013f69caf5e1462` |

## Réseau hydrographique réel

Le GeoPackage de démonstration conserve les 105 objets et les attributs métier de la sélection locale de la couche nationale `CoursEau_FXX` (famille BD TOPAGE®, IGN et OFB). L’export brut fourni, `cours_eau_brut.gpkg`, a pour SHA-256 `f75d365c74786151354bad7ac1c888a734a975d3141f1b77249e9f50d149ba19`. Les tracés correspondent à cet extrait local. La fiche nationale attribue la gestion du référentiel à l’IGN et à l’OFB et indique la Licence Ouverte 2.0. Les traitements et le millésime exact de l’extrait local restent partiellement documentés. Les champs du nom et de sa provenance sont conservés, y compris les quatre toponymes absents. [Catalogue national BD TOPAGE®](https://www.data.gouv.fr/datasets/cours-deau-metropole-2026-bd-topage-r)

L’identité UUIDv5 utilise le namespace URL et la chaîne `https://id.eaufrance.fr/CoursEau/` suivie du CdOH sans transformation. Le fichier `cours_eau_identites.csv` recense les 105 correspondances et `supports_montagny.csv` relie les six anciens axes aux nouveaux. Les quatre supports supplémentaires sont l’Yzeron, le Merdanson occidental, la Chalandraise et le ruisseau de Vernières. Les supports qualifiés sont orientés du premier au dernier sommet dans le sens d’écoulement retenu pour la démonstration. Les 95 autres, dont les quatre multiparties anastomosées, restent visibles. Le libellé de secours associe « Sans toponyme » et le code national.

## Patrimoine fictif et photographies

Les trois lots JSON de ce dossier sont les sources éditables, dans l’ordre des dépendances. Les dessins sont des WKT en EPSG:2154. Chaque référence utilise des fractions du cours entier. Pour les cours d’eau AH, le générateur intersecte le cours avec le stockage identifié par leur AH commun et projette les deux extrémités de la partie linéaire. Plusieurs portions disjointes ou un simple contact ponctuel déclenchent un examen. Pour les Prés, les repères et les tronçons physiques libèrent les débouchés du Torrent Béal de Mons et du Béal du Rival. L’export SQL calcule le cliché et sa signature à partir du support installé. Chaque ancienne partie de digue possède une forme métier et un axe de repérage orienté de l’amont vers l’aval. Les tronçons suivent leur rive à environ neuf mètres de l’axe hydrographique. Le stockage du RC conserve sa surface historique dans cette version pour examen.

Pour régénérer les exports, lancer `python3 demo/data/generer_cours_eau.py` puis `python3 demo/data/generer_patrimoine.py` avec les bindings GDAL. La commande `python3 -m model.generer destination.sqlite --demo` construit un fichier neuf. Les sources nécessaires à ces trois commandes sont dans le dépôt. Le fichier extension_montagny.csv associe les codes du scénario aux 25 nouveaux UUID patrimoniaux. Les 26 prestations réaffectées disposent de nouveaux dessins. Huit quantités d’interventions ponctuelles sont ramenées à un ou deux passages localisés. La photothèque distribuée contient 36 JPEG originaux. Les 30 références aux observations et les vingt références volontairement introuvables dans les prestations sont documentées dans demo/README.md.

Les six prestataires fictifs possèdent des UUID propres au scénario, déterministes à partir de leur nom et de l’espace de nommage de la démonstration. Leurs rattachements sont inclus dans les lots SQL natifs.

Les 36 originaux JPEG fictifs de Montagny (6 067 448 octets) proviennent de la bibliothèque synthétique approuvée GEMAPI-DEMO-PHOTOS-01A. Les cinq historiques ont été optimisés à proportions conservées et 31 nouveaux originaux ont été générés avec ImageGen. Les illustrations ne représentent pas des constats réels. La graduation de l’échelle limnimétrique est illustrative et ne permet aucune lecture chiffrée. Les empreintes des originaux sont fixées dans `scripts/ressources-publiables.sha256`.


Le [complément commun Montagny 02](montagny-02.json) fige les UUIDv5, dates,
parents et corrections de désignation partagés avec GEMAPI-App. Les lignes
correspondantes sont intégrées aux sources JSON des lots 14 et 16, puis
transcrites par `generer_patrimoine.py`. Les sources et copies photographiques
existantes sont inchangées.


Pour la recette des fiches sans titre, les désignations suivantes sont
remplacées par `NULL` dans les données fictives. Les dates, identités,
géométries, liens et clés de médias restent identiques.

| Famille | UUID | Ancienne désignation |
|---|---|---|
| Prestation | `a8d7b24f-3507-59f6-ab46-cd18c23647b2` | Étude des habitats de la zone humide — rive gauche |
| Observation avec photo | `da1449a0-5d93-541e-bed9-65321f37ebfd` | Érosion constatée |
| Observation sans photo | `9b43b2ec-2129-5980-8dd3-5935cbeb5acd` | Retrait des eaux |
