# Installer le modèle patrimonial v0.8.0

PostgreSQL 16+, PostGIS 3.3+, Python 3 et le client `psql`. Configurer séparément `PGHOST`, `PGPORT`, `PGUSER`, TLS et, si nécessaire, un fichier de mots de passe privé. Le DBA installe PostGIS une fois, dans le schéma de son choix. Il réserve les droits CREATE des schémas métier et PostGIS à leurs propriétaires de confiance. Sur une ancienne installation où PUBLIC a CREATE sur public, le DBA examine les impacts avant de changer les ACL.

Le DBA peut attribuer un schéma vide au compte d’installation. Ce propriétaire installe les objets sans CREATE sur la base. Le nom spécial `$user` et les espaces de noms système sont réservés. Une destination absente demande CREATE sur la base. L’installation refuse les objets déjà présents, conserve les objets tiers et annule entièrement les changements en cas d’erreur.

```sh
python3 model/install.py install --database territoire --schema "Patrimoine SIG"
python3 model/install.py permissions --database territoire --schema "Patrimoine SIG" \
    --groups sig_lecture sig_prestations sig_patrimoine
```

L’installation neuve utilise EPSG:2154 (RGF93 v1 / Lambert-93). Passer par exemple `--srid 3946` à la commande `install` pour CC46. Le catalogue admet aussi les huit autres coniques conformes de CC42 à CC50. Le choix vaut pour toutes les géométries, contraintes et fonctions du schéma. Les types géométriques enregistrés dans le catalogue PostgreSQL font autorité, y compris avant la première saisie. Modifier la projection d’un schéma peuplé sort du parcours d’installation. Le chargeur du jeu de données de démonstration actuel installe explicitement EPSG:2154. La démonstration antérieure des Hauts-de-France utilise EPSG:3950.

La seconde commande est indépendante. Le DBA fournit trois groupes NOLOGIN distincts, accorde Consultation à Prestations puis Prestations à Patrimoine, et accorde au lecteur USAGE sur le schéma effectif de PostGIS. Il examine leurs appartenances et privilèges existants à l’échelle du cluster. Employer des groupes propres à chaque contexte si les accès doivent rester distincts. Le fichier de référence [roles.sql](roles.sql) conserve le préambule DBA du donneur avec ses opérations de cluster. Utiliser la commande ci-dessus pour appliquer seulement les droits sur les objets métier. Voir la [matrice](roles.md).

Les références actives sont le [SQL](schema.sql), le [Mermaid](schema.mmd) et le [dictionnaire PDF](schema_v0.8.0.pdf). Tout désordre porte exactement un parent parmi les douze FK de `ck_desordre_cible_directe`. Chaque digue possède un système obligatoire. La clé étrangère indexée interdit la suppression d’un système utilisé. Les tronçons gardent leur digue. Les six vues conservent leurs colonnes. La nouvelle signature de `digue_enregistrer` exige l’UUID du système en dernier argument. Le SQL, le Mermaid et le PDF versionnés décrivent la livraison de référence en CC50. Le dictionnaire régénéré lit les types effectivement installés. Le SQL exécutable par un opérateur passe par `install.py`. La commande adapte le préambule et le chemin de recherche, puis les identifiants des instructions, des fonctions et des deux formats SQL dynamiques. Une empreinte contrôle la révision source. Les valeurs des référentiels restent littérales. Les fonctions à privilèges élevés enregistrent un chemin explicite avec pg_catalog en tête et pg_temp en dernier. Toute nouvelle version requiert une revue de la transformation.

Le dictionnaire PDF peut être régénéré depuis une installation jetable du SQL courant. Dans un environnement de documentation avec psycopg2 et ReportLab, exécuter `python3 model/documentation.py --database demo_locale --schema gemapi --output audits/dictionnaire-installation.pdf`. Le générateur lit le catalogue et les annotations Mermaid. Il ne lit aucune donnée métier. La reconstruction et les contrôles du catalogue se lancent avec `/usr/bin/python3 tests/model/test_demo_local.py`.

## Configuration géographique

L’installation neuve ajoute deux tables indépendantes et vides dans le schéma du modèle. Chaque table accepte au plus une ligne, d’identifiant 1. La contrainte de type MultiPolygon 2D porte le SRID des communes. Les contraintes PostgreSQL exigent des polygones valides et non vides. Le modèle patrimonial v0.8.0, ses clés étrangères et ses identités restent la référence du dossier terrain. Le dictionnaire généré depuis le catalogue inclut le complément ci-dessous.

```mermaid
erDiagram
    contour_administratif {
        smallint id PK
        MultiPolygon geom
    }
    bassin_hydrographique {
        smallint id PK
        MultiPolygon geom
    }
```

Sur une installation v0.8.0 existante, le propriétaire peut installer explicitement le complément et ses droits en une transaction. La commande reprend les trois groupes existants et exige que les deux tables soient absentes. Un échec annule la transaction. Aucun contour initial n’est déduit des communes.

```sh
python3 model/install.py territoires --database territoire --schema "Patrimoine SIG" \
    --groups milieux_consultation milieux_prestations milieux_patrimoine
```

Le générateur QGIS détecte le SRID installé et conserve les 33 couches PostgreSQL du projet.
