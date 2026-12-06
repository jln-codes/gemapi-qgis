# INIT-04 · Choisir le SCR de stockage d’un projet GEMAPI

L’extension 0.8.14 ouvre les bases complètes en Lambert-93 et dans les neuf zones CC42 à CC50. Le choix s’effectue lors de la construction. Le modèle garde son identifiant d’application et sa version SQLite 800. Une base 2154 distribuée peut continuer à servir avec son QGZ existant. [Commandes de construction](../model/README.md#construire-un-projet-dans-le-scr-de-son-territoire)

## Inventaire de départ

Référence de comparaison : `696f9d2`, extension 0.8.13. La recherche de littéraux s’est accompagnée du suivi des appels manipulant WKT, WKB, emprises, outils de carte, couches mémoire, workers PDF et requêtes de référence linéaire.

| Emplacement initial | Dépendance constatée | Décision |
|---|---|---|
| `model/schema.sql` | 1 installation EPSG, 19 colonnes métier et 3 colonnes techniques, 1 contrainte de géométrie des prestations, 1 commentaire. | Baliser les 24 valeurs exécutables. Le fichier reste exécutable directement pour 2154. `model.generer` produit le SQL de la projection choisie, pour l’installation et pour l’export autonome. |
| `gemapi/crs.py` | Catalogue métrique des dix codes, déjà présent dans les sources, absent du ZIP. | Une seule définition dans `gemapi_app.crs`, accessible depuis le constructeur et l’extension installée. L’ancien chemin Python réexporte le catalogue. |
| `session_data.installed_srid` | Refus de toute valeur autre que 2154, y compris pour un projet CC50 correctement décrit. | À l’ouverture, contrôler le SRID unique de `geometry_columns`, son autorité et le code correspondant dans `spatial_ref_sys`, puis le catalogue autorisé. Une base vide a déjà ces métadonnées. |
| `patrimony_spatial.candidate_query` | SRID fixe à la construction du WKT et du rectangle de recherche de l’index. | Lire le SRID installé et le propager à l’enveloppe. Les distances et tolérances restent en mètres de la projection. |
| `report_maps`, `report_synthetic_portrait`, usages de `MAP_CRS` dans `report_pdf` | SCR des couches mémoire et des cartes figé. Le WKT transmis au processus PDF ne portait pas son SCR. | Transmettre explicitement le SRID dans chaque ligne du rapport, l’appliquer aux géométries propres et héritées et aux cartes détaillées et groupées. Contrôler l’unicité du SCR d’un groupe. La lecture des anciens enregistrements de rapport sans ce champ conserve le défaut historique 2154. |
| `plugin/tools/projet_qgis.py` et `demo/projet/montagny.qgs.in` | Le générateur changeait uniquement le chemin de base. Descripteurs, emprises, caches et mise en page reprenaient Montagny. | Le paramètre `--base` active la génération territoriale. QGIS fournit le descripteur EPSG. Le générateur calcule l’emprise des données, ou celle du domaine du SCR pour une base vide. Il actualise les sources relatives jusque dans les widgets de relations, retire les emprises locales périmées et conserve le fond externe dans son SCR. |
| Capture, aperçus de digue et de section AH, zoom après prestation | Les captures et le recentrage des prestations transformaient déjà avec PyQGIS. Le zoom sur des propositions AH utilisait directement une emprise métrique dans le canevas. | Réutiliser la transformation du canevas vers la base pour la numérisation, et la transformation inverse pour l’affichage. Calculer la marge de l’aperçu de digue et des propositions AH dans les unités de stockage. |
| `_axes`, repères de digue, sections AH, axes des tronçons, mesures SQL | Sous-lignes, longueurs, surfaces, index spatiaux et instantanés travaillaient déjà sur les géométries de la base. | Conserver ces calculs. La signature est le MD5 de la représentation EWKB hexadécimale en minuscules de l’axe stocké. La fraction est une proportion de sa longueur. Chaque révision conserve son contexte d’auteur et les règles de validation du modèle. |
| Sources et sorties de Montagny | Quatre GeoPackage, trois générateurs territoriaux et patrimoniaux, les sept SQL de `demo/sql`, documents d’attribution et mesures de la démonstration. Les transcriptions JSON et le CSV d’identités contiennent également des occurrences dans des données. | Garder les coordonnées sources et le profil de présentation 2154. Les deux scripts historiques de `scripts/audit` produisent des contrôles spécifiques de Montagny. Le dictionnaire et les diagrammes décrivent l’installation témoin. |
| Fixtures des tests | Sous `plugin/tests` : `test_demo_ah_reports`, `test_edit_integration`, `test_init02`, `test_linked_desktop`, `test_location_labels`, `test_patrimony_spatial` et son intégration, `test_prestation_focus_qgis`, `test_synthetic_portrait_report`. Sous `tests/model` : import et topologie de démo, SpatiaLite, distribution et hydro03. | Garder les témoins 2154 qui décrivent ces données. Adapter les assertions de catalogue, de requête de proximité et de SCR des rapports. Ajouter des témoins indépendants en CC46 et CC50. |

## Enseignements du constructeur CC50

L’examen en lecture seule du constructeur professionnel a porté sur les scripts et leur documentation. Ce constructeur vérifie une empreinte et le nombre d’occurrences de 2154 dans son SQL de départ, substitue le code et adapte les descripteurs du projet. Il contrôle les entrées, transforme les contours dont le SCR source diffère, relie les objets par identité et recalcule les repères sur les axes cibles.

INIT-04 reprend le choix d’un seul stockage, la distinction entre coordonnées d’entrée et coordonnées stockées, et la qualification conjointe de la base et du QGZ. Les 24 paramètres SQL explicites et le catalogue EPSG de QGIS évitent de dépendre d’une empreinte de schéma tiers ou d’un deuxième QGZ pour obtenir son descripteur. Les scripts d’import de Montagny restent attachés à leur jeu source. Le contrat générique d’import territorial et patrimonial relève du lot suivant.

## Construction et intégrité

Chaque ligne correspond à une construction neuve. La vérification compare les référentiels et le catalogue des tables, vues, index et déclencheurs entre projections. Elle vérifie les colonnes XY et leurs types, les index R-tree, les vues typées, l’intégrité SQLite, les clés étrangères, le refus d’un mauvais SRID et l’ouverture du QGZ. Les identifiants, styles, actions, formulaires, pragmas, arborescence et relations sont comparés au gabarit. Les chemins relatifs sont contrôlés, y compris pour un nom de base contenant un espace. [Script de qualification](../tests/model/qualifier_scr.py)

| EPSG | Stockage | Référentiels | Colonnes XY | Index spatiaux | Vues spatiales en lecture seule | Couches valides | Relations valides |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2154 | Lambert-93 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3942 | CC42 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3943 | CC43 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3944 | CC44 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3945 | CC45 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3946 | CC46 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3947 | CC47 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3948 | CC48 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3949 | CC49 | 22 | 22 | 17 | 14 | 36 | 71 |
| 3950 | CC50 | 22 | 22 | 17 | 14 | 36 | 71 |

L’export SQL CC50 a également été exécuté dans une base SpatiaLite en mémoire. Les demandes de stockage en EPSG:4326 et de construction de Montagny en CC50 échouent avant publication d’un fichier.

## Recette fonctionnelle dans QGIS Desktop

Les essais démarrent le véritable QGIS Desktop Linux avec un profil neuf et le ZIP installé. Ils déclenchent les actions, formulaires et outils de capture via PyQGIS. Un jeu de quatre coordonnées géographiques précalculées est injecté dans l’outil de carte, dans la zone de validité de chaque projection. Une connexion SQLite indépendante relit les objets après validation. [Scénario Desktop reproductible](../plugin/tests/test_storage_crs_desktop.py)

| Stockage initial | Origine du rectangle témoin (m) | Affichage pendant les captures | Parcours |
|---|---:|---|---|
| EPSG:2154 | 700 000 ; 6 600 000 | EPSG:4326, autour de 3° E, 46,5° N | Limites, patrimoine, prestations, proximité, repères et deux PDF |
| EPSG:3946 | 1 700 000 ; 5 200 000 | EPSG:4326, autour de 3° E, 46° N | Même parcours |
| EPSG:3950 | 1 700 000 ; 9 200 000 | EPSG:4326, autour de 3° E, 50° N | Même parcours |

- Le premier contour administratif, le bassin versant et un site sont enregistrés via le fournisseur natif. Le rectangle de 300 × 400 m donne **120 000 m²**. Les trois familles d’objets liés passent par leur fiche. Le mobilier est redessiné et relu au sommet opposé. Le cheminement mesure **500 m**, la végétation **120 000 m²**. Les UUID servent à rouvrir les objets et les versions passent de 1 à 2.
- Le stockage AH découpe une portion de 300 m sur un cours d’eau de 1 000 m, entre les fractions 0,2 et 0,5. Les formulaires de digue et de section enregistrent les bornes 0,1 et 0,4 aux abscisses attendues. La projection d’un point sur l’axe du tronçon donne 0,5. Après déplacement du cours d’eau de 10 m, sa signature change, l’ancien cliché reste en place et la revalidation inscrit le nouveau tracé en révision 2.
- Le cours d’eau situé à 400 m du point témoin est absent à 399,99 m et présent à 400,01 m. La saisie puis la modification de la prestation donne d’abord **500 m**, puis **120 000 m²** et **12 ha**. La tolérance est de 1 mm sur les coordonnées et longueurs, et de 0,01 m² sur les surfaces. Les comparaisons portent sur des mesures planes dans la projection.
- Les cartes détaillées et synthétiques placent le polygone stocké et une diagonale témoin fournie en EPSG:4326 dans le même cadre. Le rendu des six PDF avec Poppler donne un rapport largeur/hauteur du polygone de 0,750 sur la fiche et de 0,753 sur le registre, pour une valeur attendue de 0,75. Le contrôle utilise un fond local déterministe. Dans ces PDF de recette, le libellé de fond du modèle reste celui du Plan Épuré. Le test d’export avec le service IGN exerce séparément la génération par le processus de rapport.
- Le changement de SCR d’affichage laisse identiques le WKB d’un axe initial, puis le WKB, la surface et la révision horodatée de la prestation enregistrée. Chaque base termine avec son SRID initial, une intégrité valide, aucune violation de clé étrangère et aucun contexte d’écriture ouvert.

## Non-régression et reproduction

La reconstruction du profil de référence reproduit octet pour octet le QGZ, la base distribuée à INIT-03 et ses 220 JPEG. Les UUID, relations, géométries et mesures sont donc conservés. Le SHA-256 de la base reconstruite est `ff1d1e14a1f84fedc9802f2aa12cfe5052b2fed92840b388f4af2612229ab160`. La recette INIT-03 du ZIP réexerce les cinq parents, les multiparties, le redessin, les conflits, les suppressions sous contrainte et les sélecteurs sur des copies jetables.

Depuis la racine des sources, avec le Python de QGIS sous Linux, choisir des dossiers de sortie libres. Les exemples ci-dessous utilisent un serveur d’affichage virtuel pour Desktop.

```sh
QT_QPA_PLATFORM=offscreen PYTHONPATH=. /usr/bin/python3 tests/model/qualifier_scr.py audits/recette-scr/vierges
xvfb-run -a /usr/bin/python3 plugin/tests/test_storage_crs_desktop.py dist/gemapi-app-0.8.14.zip audits/recette-scr/metier
```

L’[archive des projets de recette](recette-init04/Projets-recette-INIT-04.zip) regroupe dix projets vierges et trois projets renseignés. Les treize projets ont été extraits à un autre emplacement, rouverts et contrôlés sur leurs sources et leurs relations. Un essai complémentaire a ouvert les 35 couches locales avec la base située dans le dossier parent du QGZ et un nom contenant une apostrophe.

Le dossier de chaque essai métier contient `Territoire.qgz`, `Patrimoine.sqlite`, `photos/`, `Fiche.pdf` et `Registre.pdf`. Extraire l’ensemble du dossier avant d’ouvrir son QGZ. QGIS démarre dans le SCR de stockage.

Environnement qualifié : QGIS Desktop 3.44.15 sous Linux, SQLite 3.45.1, SpatiaLite 5.1.0, GDAL 3.8.4. La recette interactive approfondie couvre les trois SCR indiqués. Les sept autres zones ont passé la qualification de construction et d’ouverture. La qualification Windows attend un poste réel. Le choix d’un autre stockage s’effectue sur une nouvelle base. Le constructeur graphique, la démonstration temporaire et le panneau d’accueil adaptatif restent des lots ultérieurs.
