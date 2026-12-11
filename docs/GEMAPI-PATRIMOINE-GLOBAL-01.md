# GEMAPI-PATRIMOINE-GLOBAL-01

Gemapi-qgis 0.9.7 construit le modèle SQLite 904. L’inventaire et les liens directs permettent de parcourir le patrimoine du système ou de l’AH jusqu’aux photographies de surveillance. Le même contrat couvre les sites terrestres, les prestations sur cours d’eau et les objets autonomes. [Schéma canonique](../model/schema.sql) · [Dictionnaire installé](../model/dictionnaire.md) · [Diagramme Mermaid](../model/schema.mmd).

## Surfaces

Les trois colonnes virtuelles `ah_stockage.surface_m2`, `surface_ha` et `surface_km2` dérivent de l’aire plane du polygone dans le SCR métrique de stockage. La vue `v_ah_surfaces` agrège les m² une seule fois par AH puis convertit le total en hectares et en km². Deux stockages qui se recouvrent contribuent chacun pour leur aire entière. La somme vaut zéro pour un AH sans stockage. La synthèse AH conserve les hectares en évidence.

Les deux périmètres territoriaux disposent de `surface_km2`. Le formulaire natif présente la note, le nom et l’aire en lecture seule. La table attributaire présente aussi l’aire. Le fournisseur SpatiaLite de QGIS 3.44 omet les colonnes générées lors de la découverte des champs. Le constructeur fournit donc un champ d’expression numérique QGIS à partir de la géométrie de la couche. `area($geometry)` utilise les coordonnées métriques de stockage. La présentation des périmètres arrondit à deux décimales. SQLite conserve la précision complète. [Fonctions d’expression QGIS 3.44](https://docs.qgis.org/3.44/en/docs/user_manual/expressions/functions_list.html).

## Inventaire et liens

`v_objets_patrimoine(famille, objet_id, designation)` fournit une entrée par couple famille–UUID. La désignation vient d’un attribut métier, de la date, de la position sur une digue ou d’un libellé de famille. Elle peut être partagée par plusieurs objets. L’identité reste stable et indépendante de la représentation QGIS.

| Groupe | Familles |
| --- | --- |
| Unités et racines | `systemes`, `ah`, `sites_terrestres`, `cours_eau` |
| Composantes | `digues`, `troncons_virtuels`, `ah_sections`, `ah_ouvrage`, `ah_stockage` |
| Patrimoine secondaire | `parties_physiques`, `structures_constitutives`, `ouvrages_hydrauliques`, `ouvrages_particuliers`, `equipements_mesure`, `cheminements`, `vegetation` |
| Suivi | `prestations`, `desordres`, `observations`, `photos` |

`v_liens_patrimoine(parent_famille, parent_id, famille, objet_id)` reprend les clés étrangères de filiation. Les contraintes métier limitent chaque objet à un parent immédiat. Les digues dépendent de leur SE et portent les tronçons virtuels. Les trois composantes AH dépendent de leur AH. Le stockage admet les mêmes enfants qu’une section ou un ouvrage, hors parties physiques. Les sites terrestres portent les ouvrages particuliers, les cheminements, la végétation et leur suivi direct. Le cours d’eau porte ses prestations directes. Les observations peuvent dépendre d’un désordre et portent leurs propres fiches photographiques. [Matrice des rattachements](formulaires-02-relations.md).

Le parcours traite le cours d’eau principal d’une digue ou d’un AH comme une référence descriptive. Les contours, communes et référentiels servent à la configuration, à la description ou à la cartographie. La proximité spatiale ne joue aucun rôle dans la filiation.

Une racine est un objet de l’inventaire sans parent. Cela inclut les unités administratives vides et les ouvrages particuliers ou les équipements dont le rattachement est facultatif. Un objet sans enfant reste consultable par son identité. La profondeur compte les liens à partir du point de départ. Le parent est à profondeur 1 en remontant. En descendant, l’API garde également la première composante du chemin. Les consommateurs peuvent reconstruire un chemin depuis ces informations.

## Choix de parcours

Les deux vues d’inventaire et de liens constituent le contrat SQL. Chaque branche de la vue des liens lit une seule FK métier. Une CTE récursive permet la consultation ponctuelle depuis n’importe quel outil SQLite. La vue `v_patrimoine_administratif` réutilise la même filiation pour fournir la projection historique à six colonnes. Elle exclut les photographies et garde les résultats de `prestations__ah`, y compris les identifiants de ses lignes.

Dans l’extension, `enfants`, `parent`, `ancetres`, `descendants` et `racine` utilisent la connexion fournie. `descendants` avance par profondeur et interroge les seuls UUID du niveau précédent, par lots de 500 et par famille. Les tableaux de bord agrègent ces résultats en ignorant le dernier niveau photographique. Le parcours s’appuie sur les tables et leurs index à travers la vue commune. Les requêtes d’inventaire et les projections administratives globales doivent lire un ensemble plus large. Une vue dénormalisée de toutes les familles ou une fermeture transitive persistante alourdirait ces lectures ou les écritures. [API de parcours](../plugin/gemapi_qgis/patrimoine.py) · [CTE SQLite](https://sqlite.org/lang_with.html).

Le modèle est une forêt de filiations. Les variantes cartographiques ne participent pas aux requêtes. Les parcours Python signalent une répétition ou un cycle au lieu de produire des compteurs ambigus. Les agrégations portent sur les identités logiques. Avec une connexion indépendante, une synthèse voit la dernière version validée. Un consommateur qui garde une transaction de lecture obtient un instantané cohérent sur l’ensemble de son parcours. Après COMMIT, une nouvelle lecture retrouve les nouveaux parents. Après ROLLBACK, elle retrouve les liens précédents.

## Photographies et références

Une fiche de `photos` est un descendant de son observation, même sans `storage_key`. Les deux emplacements d’une prestation se consultent via `v_references_photographiques(famille, objet_id, emplacement, chemin, commentaire)`. L’emplacement vaut 1 ou 2. Les lignes `famille='photos'` portent le chemin de la fiche existante lorsque celui-ci est renseigné. La vue lit uniquement les chaînes et ne vérifie pas la disponibilité des fichiers.

Montagny comprend cinq fiches photographiques, 105 références de prestation et 25 chemins distincts en combinant les deux sources. Cinq chemins pointent vers les fichiers JPEG distribués. Les vingt autres chemins restent les témoins d’absence du scénario PDF. Pour un autre jeu, le comptage des chemins distincts indique combien de références distinctes examiner. Le nombre de fichiers effectivement présents dépend du contenu du dossier.

## Requêtes réutilisables

Le parcours descendant ci-dessous couvre trois besoins par ses paramètres. Laisser `:filtre` à NULL pour tous les descendants d’une digue et choisir `observations` pour les observations d’un AH ou `prestations` pour les prestations d’un site terrestre.

| Résultat | `:famille` | `:uuid` | `:filtre` |
| --- | --- | --- | --- |
| Tous les descendants d’une digue | `digues` | UUID de la digue | NULL |
| Toutes les observations d’un AH | `ah` | UUID de l’AH | `observations` |
| Toutes les prestations d’un site terrestre | `sites_terrestres` | UUID du site | `prestations` |

```sql
WITH RECURSIVE arbre(famille, objet_id, profondeur) AS (
    VALUES (:famille, :uuid, 0)
    UNION ALL
    SELECT l.famille, l.objet_id, a.profondeur + 1
    FROM arbre a JOIN v_liens_patrimoine l
      ON (l.parent_famille, l.parent_id) = (a.famille, a.objet_id)
)
SELECT a.famille, a.objet_id, o.designation, a.profondeur
FROM arbre a JOIN v_objets_patrimoine o USING (famille, objet_id)
WHERE a.profondeur > 0 AND (:filtre IS NULL OR a.famille = :filtre)
ORDER BY a.profondeur, a.famille, o.designation, a.objet_id;
```

Les ancêtres d’une photographie, jusqu’à sa racine.

```sql
WITH RECURSIVE lignee(famille, objet_id, profondeur) AS (
    VALUES ('photos', :uuid_photo, 0)
    UNION ALL
    SELECT l.parent_famille, l.parent_id, a.profondeur + 1
    FROM lignee a JOIN v_liens_patrimoine l
      ON (l.famille, l.objet_id) = (a.famille, a.objet_id)
)
SELECT a.famille, a.objet_id, o.designation, a.profondeur
FROM lignee a JOIN v_objets_patrimoine o USING (famille, objet_id)
WHERE a.profondeur > 0
ORDER BY a.profondeur;
```

Les compteurs par famille dans un SE selon le périmètre historique du tableau de bord.

```sql
SELECT famille, count(DISTINCT objet_id) AS objets
FROM v_patrimoine_administratif
WHERE unite = 'systemes' AND unite_id = :uuid_se
GROUP BY famille;
```

Les objets secondaires autonomes. Retirer le filtre de famille pour inventorier également les autres racines.

```sql
SELECT famille, objet_id, designation
FROM v_objets_patrimoine o
WHERE famille IN ('ouvrages_particuliers', 'equipements_mesure')
  AND NOT EXISTS (
      SELECT 1 FROM v_liens_patrimoine l
      WHERE (l.famille, l.objet_id) = (o.famille, o.objet_id)
  )
ORDER BY famille, designation, objet_id;
```

## Distribution et échanges

Le modèle 904 ajoute quatre colonnes virtuelles à celles du modèle 903, ainsi que l’inventaire, la vue des références photographiques et l’agrégat des surfaces AH. Les identités, champs métier, règles transactionnelles et géométries restent ceux du jeu de référence. L’extension signale une base personnelle d’un autre modèle à l’ouverture.

Le prototype QField reste associé au modèle 902. Un futur import vers 904 devra vérifier la version cible, retrouver le véritable parent par famille–UUID et laisser la base calculer les nouvelles surfaces. Les références photo des prestations gardent leur contrat historique. Le dictionnaire SQLite décrit les nouvelles mesures et les vues pour une comparaison ultérieure avec l’écosystème PostgreSQL.

## Qualification et performances

Le banc indépendant lit les UUID et les FK des tables physiques, reconstitue la forêt et compare chaque identité, lien, racine, profondeur et descendant dans Montagny. Il retrouve 548 objets, 429 liens, 119 racines et 377 feuilles. Les 328 lignes de la projection administrative et les 36 identifiants de `prestations__ah` concordent avec la version 903. La reconstruction conserve les données des 48 tables, les 100 prestations, les 100 désordres, les 161 observations et les cinq fiches photographiques. [Programme de qualification](../tests/model/qualifier_patrimoine_904.py).

La copie de charge ajoute 10 000 observations à quatre types de parents. Les observations sont réparties sur quatre digues, quatre stockages, quatre désordres et quatre ouvrages particuliers de Montagny. Le banc effectue huit passages et prend la médiane des sept derniers, sur SQLite 3.45.1 et SpatiaLite 5.1.0 sous Linux. Il mesure la récupération et l’agrégation des données, avant le rendu graphique. Les parcours détaillés supplémentaires sont mesurés dans le même lot sur cette machine partagée.

| Lecture | Montagny (ms) | Avec 10 000 observations (ms) |
| --- | ---: | ---: |
| Inventaire | 14,32 | 500,14 |
| Enfants directs d’une digue | 0,36 | 24,89 |
| Ancêtres d’une photographie | 1,04 | 5,43 |
| Descendants d’une digue par lots indexés | 5,45 | 119,68 |
| Descendants de la même digue par CTE | 9,21 | 369,93 |
| Photos dans les descendants d’un SE | 18,55 | 339,86 |
| Agrégats SE via la vue 903 | 16,82 | 1 161,64 |
| Agrégats SE utilisés par le tableau de bord 904 | 8,51 | 152,25 |
| Agrégats AH via la vue 903 | 14,80 | 2 221,15 |
| Agrégats AH utilisés par le tableau de bord 904 | 12,09 | 107,73 |

`EXPLAIN QUERY PLAN` montre que le filtre direct sur le couple parent se propage aux branches de la vue. Les index des FK sont utilisés dans ces branches. Un index a été ajouté sur `ah_ouvrage.ah_id` après observation d’un scan. Le parcours ascendant peut utiliser la clé primaire de la famille de départ. Sur le scénario de charge, les projections administratives globales 904 restent coûteuses avec un filtre ajouté à la sortie, avec 1 461 ms pour le SE et 2 463 ms pour l’AH. Le chemin interactif contourne ce coût en limitant chaque requête aux UUID de la frontière, avec les mêmes liens métier. [Mesures et plans bruts](recette-patrimoine-global-01/sql.json).

La qualification des surfaces exerce les dix SCR de stockage. Elle vérifie deux polygones superposés, le changement de parent, la modification du nom et de la géométrie, les suppressions, COMMIT et ROLLBACK avec deux connexions. Les deux périmètres ont également fait l’objet d’une modification native avec EPSG:4326 pour le projet et EPSG:2154 pour le stockage. Le calcul conserve l’aire de stockage. Le contrôle des PDF retrouve les cinq JPEG et les vingt messages « Photographie indisponible » attendus.

Depuis la racine du dépôt sous Linux, reproduire le contrôle SQL sur la distribution et sa référence 903. Seules les copies temporaires du banc reçoivent les données de charge.

```sh
mkdir -p audits/patrimoine-global
git show e313ddd:dist/montagny.sqlite > audits/patrimoine-global/montagny-903.sqlite
/usr/bin/python3 tests/model/qualifier_patrimoine_904.py \
  dist/montagny.sqlite audits/patrimoine-global/montagny-903.sqlite \
  audits/patrimoine-global/mesures.json --surfaces
```

Le banc graphique démarre QGIS Desktop 3.44.15 dans un profil vierge et charge le projet déplacé depuis le ZIP. Il confirme l’ouverture des fiches enfants dans des fenêtres distinctes, la navigation filtrée, les changements de famille de rattachement et le rafraîchissement après COMMIT et ROLLBACK. Aucune demande Python n’a été observée avec la politique « Demander ». L’ouverture complète des synthèses sur Montagny a pris 1,40 s pour le SE et 0,99 s pour l’AH. Sur le scénario de charge du banc graphique, qui ajoute 5 000 observations à une digue et 5 000 à un stockage, ces durées ont été de 3,58 s et 2,09 s. Ce sont des mesures unitaires, distinctes du banc SQL. La validation humaine Windows reste à effectuer. [Résultats Desktop](recette-patrimoine-global-01/desktop.json).

La distribution a été reconstruite sous Linux depuis un clone propre des sources `eb31517`. Le QGZ, la base, le ZIP installable et les cinq JPEG sont identiques octet pour octet à ceux du candidat qualifié. [Distribution Montagny](https://github.com/jln-codes/gemapi-qgis/tree/0cda2ee592ab506048eafaf7652e2fc7f17f9786/dist).

- [Synthèse AH et trois unités](recette-patrimoine-global-01/ah.png)
- [Contour administratif](recette-patrimoine-global-01/contour_administratif.png) et [bassin versant](recette-patrimoine-global-01/bassin_hydrographique.png)

```sh
xvfb-run -a /usr/bin/python3 plugin/tests/qualifier_formulaires_02.py \
  dist/gemapi-qgis-0.9.7.zip audits/patrimoine-global/desktop
```
