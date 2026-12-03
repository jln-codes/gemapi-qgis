# GEMAPI-QGIS-SQLITE-01 — Choix d’un moteur spatial local

**Recommandation soumise à validation : SpatiaLite pour le futur portage.** Sur QGIS 3.44.15 sous Linux, il conserve dans la table `troncons` la géométrie propre et celle de repérage, calcule les fractions et sous-lignes en SQL, et fournit une transaction QGIS groupant deux couches. GeoPackage convient également à l’édition des sept familles et présente un avantage pour la vue éditable testée. Il demanderait une restructuration du tronçon et la qualification d’une autre voie pour les transactions multitable.

**Condition commune : maîtriser les connexions d’écriture.** Les deux fournisseurs de couches ont refusé une digue orpheline. L’API SQL employée par le plugin a accepté la même insertion dans les deux fichiers avec les seules FK déclaratives. De plus, trois appels successifs à `executeSql` n’ont pas constitué une transaction. Une connexion conservée pendant toute l’opération, avec vérification de `PRAGMA foreign_keys=1` avant la première écriture, a effectivement préservé les deux tables lors d’une erreur.

| Livrable | Utilisation |
| --- | --- |
| [Matrice détaillée des objets et dépendances](../experiments/sqlite01/inventaire.tsv) | TSV UTF-8. Filtrer par famille, nom, classe ou fichier. Chaque colonne, contrainte, index, vue, routine et déclencheur du catalogue a une entrée. |
| [Projet SpatiaLite](../experiments/sqlite01/prototypes/spatialite/patrimoine.qgz) et [base SQLite](../experiments/sqlite01/prototypes/spatialite/patrimoine.sqlite) | Copier les deux fichiers du dossier ensemble, puis ouvrir le QGZ. |
| [Projet GeoPackage](../experiments/sqlite01/prototypes/ogr/patrimoine.qgz) et [base GPKG](../experiments/sqlite01/prototypes/ogr/patrimoine.gpkg) | Même essai avec le fournisseur OGR de QGIS. |
| [Générateur des prototypes](../experiments/sqlite01/prototype.py), [recette comparative](../experiments/sqlite01/qualifier.py) et [générateur d’inventaire](../experiments/sqlite01/inventaire.py) | Les essais écrivent dans des copies, relisent les valeurs persistées et laissent les lots distribués disponibles pour la recette manuelle. |

## Périmètre et méthode

La référence est le commit `032b28838f76b02e302a0cda7366cedbd1521be4` de `gemapi-qgis-sync-01`. L’étude réside sur `gemapi-qgis-sqlite-01`. Le modèle canonique, le plugin PostgreSQL 0.8.8, le projet de démonstration et CABBALR restent ceux de la référence. Les deux répertoires expérimentaux utilisent uniquement des identités et des valeurs fictives. La colonne photographique est une clé relative en texte. Les prototypes n’embarquent aucune image.

L’inventaire interroge le catalogue PostgreSQL 16 après installation du DDL v0.8.0 et de son complément territorial dans une instance privée. Cela inclut les objets créés par SQL dynamique, les colonnes ajoutées par `ALTER TABLE` et les index implicites. Les géométries sont celles de l’installation de référence en Lambert-93. Le générateur inspecte aussi le XML interne du QGZ, les 29 modules Python du plugin et son outil de génération de projet. La matrice contient 2 044 entrées, dont 305 sites ou expressions SQL et appels fournisseur dans le plugin et son générateur. Les expressions Python construites à l’exécution sont inventoriées à leur site de construction ou d’appel. Elles ne constituent pas une trace de toutes les requêtes qu’un utilisateur peut produire.

L’annexe a été régénérée sur deux clusters privés indépendants et comparée octet par octet. Les prototypes se lancent sans PostgreSQL, sans service libpq et sans connexion réseau. Chacun définit sept tables, sept relations entre UUID, deux couches géométriques et une vue de test. Le sous-ensemble des désordres admet un parent parmi digue et tronçon. Les géométries de test sont une ligne de 100 mètres et un point. Une table patrimoniale et une prestation réelles du modèle présentent davantage de règles et de types que ces témoins.

## A. Matrice de transposition

La classe d’une table porte sur sa présence dans le modèle. Ses colonnes, index, règles et traitements ont chacun leur propre classement. Les classes expriment une stratégie proposée pour SpatiaLite. La comparaison ci-dessous précise les écarts GeoPackage. Une classe 2 ou 3 au catalogue ne vaut pas qualification d’une implémentation complète.

| Classe | Éléments du socle | Transposition proposée |
| --- | --- | --- |
| **1 — Directe** | Les 46 tables patrimoniales et les 2 tables territoriales, champs texte, valeurs nulles, contrôles simples, relations par identité, clés composées, jointures et agrégations simples | Conserver noms et domaine métier, ordre des champs des clés, actions référentielles et valeurs source. Conserver les relations de formulaire sur l’UUID métier. |
| **2 — Adaptation SQL** | UUID, booléens, dates avec ou sans heure, numériques, colonnes calculées, géométries, index spatiaux, vues et règles locales de ligne | UUID sous forme canonique avec contrôle en base, dates ISO et horodatages UTC cohérents, booléens bornés, choix de précision explicite pour les quantités. Remplacer les GiST par les index spatiaux maintenus par le moteur. Réécrire expressions et déclencheurs. |
| **3 — Python ou PyQGIS** | Commandes enregistrer/supprimer une digue, état final d’une transaction, verrous de ligne et `xmin`, attribution d’auteur, découverte de connexion et reconstruction des URI QGIS | Piloter l’unité de travail et le contrôle de version sur une connexion unique. Laisser à la base les contraintes immédiates. Reconfigurer les couches et les widgets qui ont mémorisé une URI PostgreSQL. |
| **4 — Spécifique au serveur** | Rôles SQL, comptes libpq, droits `GRANT` et `REVOKE`, fonctions à privilèges élevés, `search_path`, sélection du schéma PostgreSQL, verrou consultatif d’installation | Retirer ces mécanismes serveur du parcours local. Les permissions du fichier contrôlent son accès. La désignation d’un technicien et l’attribution d’une modification restent des questions métier distinctes. |

### Catalogue et intégrité

| Inventaire sur l’installation neuve | Périmètre de la transposition |
| --- | --- |
| **48 tables, 445 colonnes**, dont 182 `NOT NULL` | 46 tables et 441 colonnes patrimoniales. `contour_administratif` et `bassin_hydrographique` ajoutent chacun un identifiant borné à 1 et un multipolygone valide non vide. La matrice fournit type, nullabilité, défaut ou expression générée pour chaque colonne. |
| **48 PK, 107 FK, 25 contraintes UNIQUE, 63 CHECK** | 106 FK portent `ON DELETE RESTRICT`. La FK composite différée `fk_ouvrage_lie_berge` relie l’UUID et le type du tronçon. La contrainte UNIQUE différée du repère de digue exige de réordonner les remplacements en SQLite. Vérifier les dates ordonnées, les bornes, la validité des géométries et les sommes de prédicats pour l’exclusivité. |
| **161 index**, dont 17 GiST et 54 index partiels | Inclut les index des PK et des contraintes uniques. Reprendre les prédicats des index partiels. Requalifier les requêtes de voisinage et leur usage du R-tree avec leur filtre spatial exact. |
| **19 colonnes géométriques dans 18 tables** | `troncons` possède deux colonnes géométriques. Les tables à type générique demandent de conserver dimension, SRID et types admis. Parmi les 4 colonnes générées figurent `prestations.surface_ha` et `ouvrages_hydrauliques__objets_lies.berge_id_type`. Revalider les expressions déterministes et le traitement de NULL. |
| **6 vues** | `prestations_carte`, `prestations_fiches`, `digues_carte`, `ah_sections_carte`, `prestations__ah`, `prestations__sites_terrestres`. Le catalogue PostgreSQL donne UPDATE=NO et INSERT=NO pour les six. Conserver les projections, les géométries propres ou héritées, l’ordre des agrégats et les identifiants dérivés. La vue éditable du prototype est un témoin technique indépendant. |
| **17 routines et 48 déclencheurs métier**, dont 3 déclencheurs de contrainte différés | La matrice relie chaque déclencheur à sa table, son événement et sa routine. Les 3 entrées de contrainte de type trigger renvoient à ces mêmes déclencheurs. Les triggers internes des FK sont représentés par les 107 contraintes correspondantes. |

Les 102 colonnes UUID comprennent les identités et leurs références. Le prototype sépare l’UUID métier du `fid` entier utilisé par QGIS. L’expression de formulaire génère un UUID en minuscules sans accolades. Le contrôle SQL refuse les identifiants mal formés, les valeurs NULL et les doublons d’identité. Pour `numeric`, le choix entre entier à échelle fixe et représentation décimale explicite reste à arrêter pour `prestations.quantite` et `ah_stockage.surface_ha`. L’affinité SQLite à elle seule ne garantit pas la précision PostgreSQL.

### Fonctions, déclencheurs et transactions

| Traitements patrimoniaux | Travail nécessaire |
| --- | --- |
| Qualification de l’axe, admissibilité de la référence, préparation de repères et de sections, calcul des candidats AH | Réécrire les prédicats de ligne ouverte, simple et orientée, les intersections, fusions, collections, fractions et sous-lignes. Les fonctions de table et `LATERAL ST_Dump` nécessitent une autre formulation. Tester les géométries vides, multiples, inversées ou dégénérées. |
| `mesures07_resoudre`, `mesures07_preparer`, `mesures07_parent`, admissibilité d’une prestation rattachée à une section | Conserver en SQL la priorité de la géométrie propre, les valeurs héritées et les recalculs sur modification du parent. Réécrire la comparaison JSON des champs et les déclencheurs qui affectent `NEW` en PL/pgSQL. |
| `stamp_modification`, avancement de version, signatures des axes | Incrémenter la version en base et fournir l’auteur côté poste. Remplacer `xmin` par une version explicitement comparée dans l’UPDATE. Pour MD5 du texte hexadécimal EWKB, fixer représentation, ordre des octets et SRID, ou recalculer ensemble signatures et références après import. Un BLOB géométrique de fournisseur n’est pas une signature interchangeable. |
| `digue_enregistrer`, `digue_supprimer`, contrôles de fin de transaction sur digues et prestations | Remplacer verrous de ligne et CTE d’écriture par une transaction explicite, vérifier l’état final et le nombre de lignes affectées avant commit. Préserver la possibilité de saisir les deux côtés d’un repère et la règle finale d’un rattachement de prestation parmi dix familles. Si une règle doit être garantie pour tout éditeur direct, rechercher d’abord une représentation par FK ou CHECK avant de dépendre d’un contrôle Python. |
| Fonctions SQL et PostGIS externes | L’annexe donne les fichiers et lignes d’utilisation, notamment pour `ST_DWithin`, `ST_LineLocatePoint`, `ST_LineSubstring`, `ST_Intersection`, `ST_AsEWKB`, `ST_Transform`, `num_nonnulls`, `array_agg`, JSON, formatage et introspection. La recette chiffre uniquement le sous-ensemble de référencement linéaire décrit plus bas. |

### Plugin, projet et formulaires

- `session_data.py` et `perf.py` découvrent le fournisseur, le service, le schéma, le SRID et l’identité de session. `permissions.py` interroge les privilèges PostgreSQL. Le cache local devra distinguer le fichier réellement ouvert et ses changements. Une application locale ne peut garantir des rôles serveur à quiconque possède le fichier en écriture.
- `record.py`, `creation.py`, `management.py`, `digues.py` et `ah_sections.py` lisent ou modifient les données avec CTE, PL/pgSQL, conversions de types, signatures, contrôles de révision et verrous partagés ou exclusifs. `patrimony_spatial.py` interroge les candidats spatiaux. Les chemins de lecture de l’assistant, du centrage, des libellés, des filtres et des rapports dépendent aussi du catalogue ou de SQL construit dynamiquement.
- Le QGZ de référence contient **33 couches PostgreSQL, un fond OSM et 71 relations**. Douze URI embarquent un filtre de sous-ensemble, notamment par dimension géométrique. Remplacer service, schéma, table, colonne géométrique et clé de fournisseur. Préserver les filtres et l’identité des couches cibles lorsque possible. Le fond OSM est un service cartographique externe indépendant du stockage local.
- L’inventaire relève **275 configurations de champ**, dont 44 widgets RelationReference, 9 ValueRelation et 8 ExternalResource. Parmi elles, 50 configurations contiennent une référence au fournisseur ou au service PostgreSQL. Le XML fournit aussi 14 éléments de relation dans les formulaires, 30 expressions d’affichage et 10 actions. Les actions de digues et sections appellent le plugin. Les chemins et widgets photo restent relatifs au projet de référence. Les 7 widgets de relation des projets expérimentaux sont réellement instanciés lors de la recette.

Les URI à remplacer figurent aussi dans les 33 entrées PostgreSQL de l’arbre de couches, dans 133 références locales aux relations et dans la destination GPS de projet qui pointe vers `cours_eau.geom`. Modifier uniquement la balise principale de chaque couche laisserait des sources PostgreSQL dans le projet. Ces emplacements figurent individuellement dans l’annexe.

## B. Résultats comparatifs dans QGIS 3.44

Recette réussie sous Linux avec QGIS/PyQGIS 3.44.15, GDAL/OGR 3.8.4, SQLite 3.45.1 et SpatiaLite 5.1.0. Pour chaque moteur, une première copie conserve uniquement les FK déclaratives. Une seconde conserve en plus les 28 déclencheurs de garde du lot expérimental. Les essais utilisent le tampon d’édition `QgsVectorLayer` et la fabrique réelle du plugin `gemapi_app.perf.connect`, en lui fournissant les métadonnées `spatialite` ou `ogr`. La sélection automatique de `session_data.py` dans le plugin livré reste PostgreSQL. Une troisième voie garde ouverte une connexion `qgis.utils.spatialite_connect` pendant l’opération. Le résultat fait l’objet d’une relecture indépendante, y compris lorsque QGIS annonce un commit réussi.

| Essai | SQLite/SpatiaLite | GeoPackage/OGR |
| --- | --- | --- |
| Projet déplacé, chemin avec espaces et accents | 7 couches valides, sources résolues dans le nouveau dossier | Même résultat |
| Lecture et édition | 7 tables éditées et relues, dont 2 spatiales. Modification d’un point puis annulation d’une seconde modification | Même résultat |
| Relations et formulaires | 7 relations chargées, 7 widgets RelationReference instanciés, enfants liés ou absents vérifiés | Même résultat |
| UUID | Génération d’une identité par le formulaire, conservation de l’UUID source, refus des doublons et des valeurs mal formées | Même résultat |
| CHECK, UNIQUE, NOT NULL | Nom de digue vide et libellé obligatoire NULL refusés. Clé photo en double refusée. Désordre sans parent ou avec deux parents refusé. Essais de couche et SQL avec insertions valides témoins | Même résultat |
| FK déclarée, sans garde | La couche QGIS refuse l’orphelin. La fabrique SQL du plugin retourne `foreign_keys=0` et l’enregistre. La connexion dédiée avec FK activées le refuse | Même résultat |
| Garde de FK pour INSERT, UPDATE et DELETE ordinaires | L’orphelin est refusé via la couche et la fabrique SQL. Changer la FK en parent absent, supprimer le parent utilisé ou modifier son UUID échoue. Contrôle final `foreign_key_check` vide | Même résultat |
| Cas limite `INSERT OR REPLACE` | Avec FK et récursivité des déclencheurs désactivées, le remplacement d’un parent par le même fid et un autre UUID laisse un orphelin malgré les gardes | Même résultat |
| Déclencheur de version et vue munie d’un `INSTEAD OF UPDATE` | La mise à jour SQL de la vue modifie le système et incrémente sa version. La couche de vue est lisible. QGIS annonce le commit d’édition, mais la valeur du parent reste inchangée | La vue est lisible. Les modifications SQL et par couche atteignent la ligne source |
| Référencement linéaire en EPSG:2154 | Longueur **100 m**, position du point **0,25**, longueur de la sous-ligne de 0,2 à 0,7 **50 m**, sur la connexion fournisseur et la connexion dédiée | Mêmes valeurs avec la pile GDAL installée. La conversion explicite du format géométrique donne aussi ces valeurs |
| Deux géométries enregistrées dans la même table | Ajout de `troncons.geometry` à côté de `geometry_reperage`, écriture de la ligne puis relecture de ses 100 m via une seconde couche QGIS ciblant cette colonne | L’enregistrement de la seconde colonne dans `gpkg_geometry_columns` échoue. Le modèle standard prévoit une seule géométrie par table d’entités |
| Transaction multitable QGIS | `QgsTransaction` groupe systèmes et digues. Une seconde instruction invalide annule la première modification. Les deux écritures valides sont ensuite commises | Les deux tentatives de création de `QgsTransaction`, par couches puis par chemin, ne fournissent aucun objet dans cette configuration. Une transaction explicite du pilote GDAL réussit le rollback et le commit multitable |
| `BEGIN`, écriture, `ROLLBACK` par appels `executeSql` séparés | L’écriture est visible depuis une autre connexion avant le rollback et subsiste ensuite | Même résultat |
| Connexion dédiée pendant l’opération | Échec de la seconde instruction et restauration de la version initiale. Un second essai valide enregistre à la fois le système et la digue | Même résultat |

Le réglage des FK appartient à chaque connexion SQLite. Le scénario de remplacement montre pourquoi les gardes immédiates expérimentales ne suffisent pas à certifier toutes les formes d’écriture. Le futur plugin devra contrôler les FK sur chaque connexion qu’il ouvre, conserver celle-ci jusqu’au commit ou au rollback et utiliser des mises à jour explicites pour les identités référencées. Il faudra qualifier aussi les éditeurs tiers que la distribution entend prendre en charge. [SQLite, clés étrangères](https://www.sqlite.org/foreignkeys.html)

La différence sur le tronçon est structurelle. En GeoPackage, une seconde table d’entités reliée au même objet serait une option conforme. Elle entraînerait des jointures, un deuxième cycle d’édition et des contrôles de synchronisation absents du modèle actuel. En SpatiaLite, une couche QGIS peut sélectionner chacune des deux géométries du même objet. Les noms des fonctions de localisation et de sous-ligne diffèrent de ceux de PostGIS. [OGC GeoPackage, exigence 30](https://www.geopackage.org/spec140/index.html#features_user_tables) · [SpatiaLite, fonctions SQL](https://www.gaia-gis.it/gaia-sins/spatialite-sql-latest.html)

Le résultat sur les vues concerne la vue non spatiale `systemes_fiche` et son déclencheur d’UPDATE. Pour les six vues de lecture du socle, le parcours le plus proche de la référence consiste à lire la vue et à écrire dans les tables métier avec contrôle de révision. La disponibilité des fonctions spatiales dans un GeoPackage dépend aussi de la construction GDAL/SpatiaLite et de la conversion entre les deux encodages. [GDAL, pilote GeoPackage](https://gdal.org/en/stable/drivers/vector/gpkg.html)

## C. Décision et limites

| Critère | Effet sur le choix |
| --- | --- |
| Conservation du modèle et des règles en base | **Avantage SpatiaLite** pour le tronçon à deux géométries et les calculs spatiaux. Les deux fichiers acceptent les règles relationnelles et les déclencheurs SQLite. Les contraintes métier différées de PostgreSQL demandent encore une conception dédiée. |
| Intégrité et concurrence | **Même exigence pour les deux** concernant l’activation effective des FK. SpatiaLite fournit ici un second moyen de transaction avec `QgsTransaction`. Des essais initiaux mêlant des refus d’édition de couche et un autre écrivain SQL ont produit un verrou de base sous SpatiaLite. Sérialiser les écritures, contrôler les conflits de version et vérifier la reprise après contention feront partie de la recette métier. |
| QGIS natif | Lecture, édition, UUID et relations fonctionnent dans les deux projets. **Avantage GeoPackage** sur l’édition de la vue témoin. Une nouvelle recette devra vérifier les 33 couches métier, notamment les tables à géométrie mixte et les filtres par dimension. |
| Fichier unique et distribution | Chaque lot livré contient une base autonome et son QGZ associé. SpatiaLite utilise une base de 324 Kio et GeoPackage de 176 Kio pour ce témoin. Ce relevé ne prédit pas la taille du modèle complet. Déplacer le dossier après fermeture des écritures permet de garder les chemins relatifs et de laisser SQLite achever son journal. |
| Dépendances et maintenance | QGIS utilise son fournisseur natif SpatiaLite ou son fournisseur OGR. Pour les calculs par connexion Python, les essais utilisent le module chargeable SpatiaLite disponible sur ce poste, y compris en mode GeoPackage. La présence de cette bibliothèque dans la distribution QGIS Windows choisie reste à vérifier. |
| Plateformes | **Linux qualifié pour ces prototypes. Windows reste à qualifier** dans QGIS 3.44 avec le même script, un profil vierge, des chemins accentués, une vérification des verrous après fermeture et le chargement effectif des fonctions spatiales. |

Un premier parcours OGR a aussi signalé une erreur d’ouverture au comptage d’une autre couche après une édition. La recette publiée lit les sept couches avant les écritures et relit les changements en base. Les parcours alternant lecteurs et éditeurs dans une session utilisateur longue restent à éprouver pour les deux moteurs. Les widgets ont été exercés dans QGIS en mode Qt hors écran.

Le périmètre démontré couvre les sept familles et les opérations ci-dessus. Il reste à qualifier les douze cibles réelles d’un désordre, les dix rattachements de prestation, les repères différés de digue, les signatures, les conflits d’édition simultanée et les volumes de démonstration. La décision demandée porte sur le moteur spatial. Le modèle PostgreSQL qualifié reste le socle jusqu’à cette validation.

## Reproduire

Depuis la racine du dépôt, utiliser le Python livré avec QGIS et ses liaisons GDAL. Sous Linux, la commande suivante ouvre les deux lots distribués sur des copies temporaires, sans démarrer de serveur. Les refus de contraintes provoqués volontairement peuvent apparaître sur la sortie d’erreur. Le code de sortie et les quatre lignes de résultats distinguent les contrôles aboutis.

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 experiments/sqlite01/qualifier.py
```

Pour reconstruire dans un **nouveau dossier** et contrôler les lots reconstruits, exécuter les deux commandes suivantes. Le générateur refuse d’écraser une base. Les UUID des objets fictifs sont déterministes. Les identifiants internes de couches et les métadonnées écrites par QGIS peuvent varier entre générations.

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 experiments/sqlite01/prototype.py --output audits/sqlite01/reconstruction
QT_QPA_PLATFORM=offscreen /usr/bin/python3 experiments/sqlite01/qualifier.py --prototypes audits/sqlite01/reconstruction
```

Sous Windows, utiliser le Python de l’environnement QGIS/OSGeo4W et les mêmes scripts et arguments. Pour comparer une plateforme ou un fournisseur seul, ajouter `--provider spatialite` ou `--provider ogr`. L’ouverture manuelle d’un QGZ nécessite seulement les deux fichiers de son dossier et QGIS avec le fournisseur correspondant.

La régénération de la matrice est la seule opération qui requiert PostgreSQL/PostGIS, ses outils locaux et psycopg2. Elle installe le modèle de référence sur un cluster jetable accessible par un socket Unix privé. La recette des bases locales fonctionne indépendamment de cette étape.

```sh
mkdir -p audits/sqlite01
/usr/bin/python3 experiments/sqlite01/inventaire.py audits/sqlite01/inventaire.tsv
cmp experiments/sqlite01/inventaire.tsv audits/sqlite01/inventaire.tsv
```
