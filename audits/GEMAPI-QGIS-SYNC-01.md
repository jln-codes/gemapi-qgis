# GEMAPI-QGIS-SYNC-01 — Socle QGIS PostgreSQL avant portage

## Périmètre et provenance

La branche de travail `gemapi-qgis-sync-01` part de `origin/development` dans `jln-codes/gemapi-qgis`, au commit `f4b1bf9`. La comparaison porte sur cet arbre, y compris les métadonnées du plugin qui y indiquent 0.8.5. Le donneur est l’arbre Git de `jln-codes/gemapi-app` au commit [6293f837d7f6ec8952f8b98125d7a04684026830](https://github.com/jln-codes/gemapi-app/commit/6293f837d7f6ec8952f8b98125d7a04684026830). Les versions portent sur deux produits distincts, le modèle métier v0.8.0 et le plugin 0.8.8.

## Différences initiales et composants repris

| Composant | Base de départ | Livraison locale |
| --- | --- | --- |
| Catalogue patrimonial | Schéma `milieux` annoncé V0.13, 16 tables déclarées, 6 vues | Schéma `gemapi`, 46 tables patrimoniales, 441 colonnes, 107 FK internes, 6 vues. L’installation ajoute les deux tables de configuration territoriale. |
| Patrimoine et suivi | Digues, repères, AH, sections et zones de site | Système obligatoire pour chaque digue, tronçons, ouvrages, équipements, mobilier, cheminements, végétation, désordres à parent unique, observations et photos. Les prestations ont des FK directes vers les cibles du modèle. |
| Installation et dictionnaire | SQL et Mermaid, matrice des rôles `milieux`, aucun dictionnaire PDF dans `model/` | DDL et Mermaid identiques aux sources v0.8.0 sous les noms canoniques du dépôt. Dictionnaire donneur de 70 pages en CC50, générateur sur catalogue, installateur transactionnel avec SRID paramétrable et contrôle SHA-256 du DDL. Les deux contours complémentaires sont documentés dans `model/README.md`. |
| Plugin et projet | Plugin 0.8.5, projet EPSG:3950, 25 couches PostgreSQL, fond OSM, 66 relations | Sources 0.8.8 et QGZ du donneur, EPSG:2154, 33 couches PostgreSQL, fond OSM et 71 relations. Le projet distribué utilise le service libpq `gemapi_demo`. Les styles, formulaires, widgets, filtres et actions sont embarqués. |
| Démo | 8 GeoPackages, 10 scripts SQL de chargement, ancien scénario des Hauts-de-France | Montagny, 4 GeoPackages et 7 lots SQL. Les sources territoriales sont les limites OSM attribuées. Le patrimoine et le suivi sont fictifs. L’exporteur lit les fichiers locaux via GDAL. |
| Photographies | 5 illustrations sources, chemins résolus depuis le projet, inventaire CSV d’anciens chemins réseau | 5 originaux et 215 illustrations de constats. Le QGZ reste voisin du répertoire `photos/`. Le résolveur `photo_paths.py` est identique dans les deux dépôts. Les clés des photos du suivi sont celles de la référence. |
| Licences | Le ZIP de départ ne contenait pas les textes de licence du donneur | `LICENSE` et `NOTICE` du socle, GPL-2.0-or-later et `COPYING` dans le plugin et son ZIP. Sources et attribution ODbL 1.0 pour les limites communales et leurs dérivés. |

Sur les 16 noms de tables de départ, 15 se retrouvent dans le schéma patrimonial. La table `sites_zones` disparaît. Les 31 tables supplémentaires comprennent 19 référentiels (désordres, structures, ouvrages, tronçons, mobilier, cheminements et végétation) et les 12 tables métier suivantes :

- `systemes`, `troncons`, `mobilier`, `cheminements`, `vegetation` ;
- `ouvrages_particuliers`, `equipements_mesure`, `ouvrages_hydrauliques`, `ouvrages_hydrauliques__objets_lies` ;
- `desordres`, `observations`, `photos`.

Chaque désordre a exactement un parent parmi douze FK. Une prestation peut viser dix familles, dont les trois familles d’enfants de site. Le DDL patrimonial passe de 16 à 17 fonctions déclarées et de 16 à 82 instructions `CREATE INDEX` hors index implicites. Les six noms de vues restent présents ; les projections et jointures suivent les nouvelles cibles.

Les trois groupes SQL de référence conservent leurs noms `milieux_consultation`, `milieux_prestations` et `milieux_patrimoine`. Le préfixe de ces rôles est indépendant du nom du schéma.

## Inventaire de l’existant propre au dépôt

- Les 37 fichiers versionnés de `cabbalr/` couvrent données réelles, exports, scripts et projet. Ils restent au modèle historique. Leurs procédures de transition ou de synchronisation nécessitent la révision historique commune. La présente recette utilise uniquement la démo.
- Les corpus locaux de l’assistant, les audits antérieurs, les sources d’icônes, l’outil de comparaison PDF, les outils Git et les workflows de branche appartiennent à gemapi-qgis. Les guides historiques CABBALR restent identifiables. L’exemple de rattachement d’un technicien a été adapté à `gemapi.techniciens`.
- Les dix lots SQL de `demo/data/`, les générateurs d’AH, digues, sites et prestations et les six GeoPackages absents de la référence décrivaient l’ancien jeu. Le QGZ, les deux GeoPackages communs et le chargeur ont été remplacés. L’image de sections de l’ancienne démo et le CSV référençant le lecteur réseau ne servent pas à Montagny. Les clichés existants sont conservés.
- L’ancienne matrice de droits est remplacée par `model/roles.sql` et `model/roles.md`. Le prototype de rapport portrait lisait les anciens INSERT par expressions régulières. Le rapport portrait actif est livré dans le plugin. Les tests qui reconstruisaient `milieux`, `sites_zones` ou l’ancien jeu de données cèdent la place aux recettes du modèle courant. Les contrôles propres au dépôt et encore applicables sont conservés, notamment capture, accrochage, voix et chemins photo. L’inventaire par fichier est reproductible avec `git diff --name-status f4b1bf9 HEAD`.
- Les sources reprises proviennent exclusivement du commit identifié. L’arbre actif contient l’application QGIS, les outils du modèle et la démo. La webapp, la PWA, Docker, le déploiement serveur et le portage SQLite restent hors périmètre. La recette utilise des bases locales jetables.

## Dépendances à transposer lors du portage

| Surface | Dépendance PostgreSQL/PostGIS à traiter |
| --- | --- |
| Stockage et intégrité, `model/schema.sql`, `territoires.sql` | Types UUID, géométries typées avec SRID, index GiST, colonnes calculées, contraintes différées, fonctions et triggers PL/pgSQL. Les références linéaires, les signatures et les recalculs spatiaux s’exécutent en base. |
| Opérations spatiales | `ST_DWithin`, intersections, localisation et sous-chaînes de lignes, mesures, transformations, WKB/EWKB et `Find_SRID`. Les candidats AH, les disponibilités de tracé et les mesures de rattachement doivent donner les mêmes résultats. |
| Lecture, écriture et concurrence | `record.py`, `management.py`, `digues.py` et `ah_sections.py` utilisent requêtes SQL, CTE d’écriture, `RETURNING`, fonctions métier, transactions et contrôles de révision. Préserver atomicité, refus concurrents et restrictions de suppression. |
| Identité et droits | `model/roles.sql`, `permissions.py` et les fonctions métier utilisent rôles hérités, ACL, `has_table_privilege`, `session_user`, propriétaires et chemins de recherche. Le login d’édition et le technicien responsable portent des significations distinctes. |
| Connexions, projet et catalogues | Le QGZ, `projet_qgis.py` et `session_data.py` utilisent le fournisseur PyQGIS `postgres`, les URI libpq, le schéma `gemapi`, les vues et l’introspection `pg_catalog` des types et SRID. Revalider couches filtrées, FK, widgets, actions et invalidation du cache. |
| Rapports, assistant et amorçage | `report_data.py`, `patrimony_spatial.py` et les catalogues de l’assistant interrogent les vues, agrégats et fonctions SQL. Le chargeur invoque `psql`, installe schéma et données dans une transaction et refuse une base occupée. Le générateur du dictionnaire utilise psycopg2 et les catalogues PostgreSQL. |

## Recette sur installation neuve

La recette Linux utilise QGIS Desktop/PyQGIS 3.44.15 et PostgreSQL 16.15 avec PostGIS 3.4.2. La reconstruction finale du modèle, la vérification des quatre exports géographiques et des 215 illustrations générées et la construction du ZIP ont été reprises depuis une extraction vierge des fichiers indexés. Les bases sont créées par `initdb` dans des répertoires privés, accessibles aux tests par socket Unix. Les essais SQL et Qt sont exécutés dans des processus distincts. Les connexions QGIS de test pointent exclusivement vers ces bases jetables.

| Contrôle | Résultat observé |
| --- | --- |
| Reconstruction du modèle | Trois reconstructions, dont une avec schéma métier renommé et PostGIS dans `extensions`. Les empreintes de toutes les tables, les six vues, les colonnes et les contraintes concordent. Un second chargement sur une base occupée est refusé. Empreinte des 100 prestations : `c38b3d358079bebb2286956e0b04dce406ce1743b969bf294257eb1a81be415d`. |
| Dictionnaire | Régénération sur l’installation complète réussie avec ReportLab : 72 pages, 48 tables, 445 colonnes, 107 FK et 298 valeurs de référence. Les deux contours figurent dans le PDF généré. Le PDF v0.8.0 distribué reste celui du catalogue patrimonial de référence. |
| Jeu fictif et photographies | Comparaison des géométries avec GDAL, des effectifs et des clés photo avec les fichiers. 64 communes, deux contours, six axes, deux systèmes, trois digues, sept tronçons, 100 prestations, 100 désordres, 161 observations et 215 photos de constats. |
| QGZ et droits | Deux ouvertures du projet livré via `gemapi_demo`, avec PostGIS dans `public` puis dans `extensions`. Les 34 couches et les 71 relations sont valides. Lecture de 100 fiches, modification, cinq créations, centrage, exports PDF et vérification des cibles hors site avec le rôle Prestations. Génération déterministe et synchronisation des réglages sur copies également vérifiées. |
| Recettes reprises de QGIS-02A.2 | Widgets de rattachement, interactions de centrage (12 tests), requêtes de rapports (12 tests), associations hydrographiques (8 tests), édition de digues (11 groupes de validations). Les tests utilisent les assertions du donneur, avec une préparation native du cluster local. |
| QGIS Desktop | ZIP installé dans un profil vierge, 14 parcours validés sur écran virtuel, dont l’acceptation d’une section, la revalidation, l’annulation modale, six réouvertures et le déchargement du plugin. |
| Autres parcours PostgreSQL et PyQGIS | 22 tests SQL de sections AH, 14 validations PyQGIS des actions AH, scénarios d’édition, rollback, droits, sélection spatiale, assistant avec réponses simulées et rapport de 100 prestations validés. |
| Paquet installable | 40 fichiers, tous comparés aux sources. ZIP reconstruit deux fois à l’identique, détecté et activé depuis un profil QGIS temporaire. SHA-256 du ZIP : `e1d9bcfafff3c97450ab8005b4c81bc64e193b572b15fae6371a3e7ecb47c0aa`. |
| Rapports PDF | Export détaillé et synthétique avec fond local, progression du dialogue, processus PDF séparé, polices, pagination et préservation de la destination sur erreur. L’essai de charge a produit 61 pages pour 30 prestations. Les 30 cartes, les 30 rubriques photographiques et le pied de page final sont présents. Les deux tests qui demandent le fond IGN public ont aussi réussi avec l’accès aux tuiles. Poppler a signalé des avertissements de dessin de chemins pendant la lecture de l’export du processus séparé. Les contrôles de contenu, de polices et de pagination sont passés. |

### Reproduire les contrôles principaux sous Linux

Utiliser le Python de QGIS avec PyQt, GDAL, psycopg2, Pillow et les outils clients et serveur PostgreSQL. La recette Desktop utilise Xvfb et la lecture des PDF utilise Poppler. ReportLab sert uniquement à régénérer le dictionnaire. Depuis la racine du clone :

```sh
set -e
repo=$(pwd)
python3 plugin/tools/build_plugin.py
mkdir -p audits/qgis-tests
cd audits/qgis-tests
export QT_QPA_PLATFORM=offscreen
/usr/bin/python3 "$repo/tests/model/test_demo_local.py"
for lot in territoires cours_eau constats; do
    /usr/bin/python3 "$repo/demo/data/generer_${lot}.py" --verifier
done
for recette in package project_generation qgis_native_ux prestation_focus_qgis report_data \
               postgres_integration hydro_assoc_integration digues_edit ah_sections_desktop \
               demo_site_children_qgis; do
    /usr/bin/python3 "$repo/plugin/tests/test_${recette}.py"
done
/usr/bin/python3 "$repo/plugin/tests/test_demo_site_children_qgis.py" --postgis-extensions
```

Le SQL canonique, le Mermaid, le dictionnaire PDF distribué, les 40 fichiers du plugin, le QGZ, les 7 exports, les 4 GeoPackages et les 220 JPEG ont été comparés aux objets Git de la référence. SHA-256 du QGZ : `16be904f0b584ac92e87b9d9abb960777c64f473cb7fec9a23daf2968094bcdf`. SHA-256 du DDL : `6342e2f6fc57cba262332153b7f1fdaa28b8b1525f7300dcc7cd37129f1911e1`.

L’amorçage de la démo emploie le chargeur sur l’hôte PostgreSQL avec un socket Unix. Le poste QGIS utilise ensuite le service libpq `gemapi_demo` et peut se connecter en TCP. La validation Windows reste à effectuer sur un poste QGIS Desktop 3.44+, en particulier l’installation du ZIP, le service libpq, les chemins photo et l’export PDF avec les polices du poste. La compatibilité du projet CABBALR historique avec le modèle v0.8.0 relève d’une recette distincte.
