# Modèle GEMAPI complet 926

Le [contrat métier canonique](../docs/CONTRAT-METIER-CANONIQUE.md) consolide les règles du modèle 926.

Les neuf familles à géométrie simple ou multiple disposent d’une colonne MultiPoint, MultiLineString ou MultiPolygon par dimension autorisée. Une seule contient une forme. La table observations reprend ces trois colonnes avec zéro ou une forme. Une observation liée à un désordre exige que les trois soient NULL. La colonne virtuelle `geometry` expose la géométrie métier, y compris les multiples à une seule partie explicitement enregistrés.

[Construire un projet depuis l’extension installée](../plugin/gemapi_qgis/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Signature du catalogue](catalogue.sha256)

Le SQL installe le catalogue 926 dans une base neuve avec SpatiaLite 5. Il comprend 53 tables, dont 49 tables métier et référentiels applicatifs et quatre tables techniques, ainsi que les vues et déclencheurs associés. Les nomenclatures sont installées avant les règles de traçabilité. Les neuf fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. Les auteurs historiques de Montagny sont inconnus du référentiel et conservés comme NULL dans les clés étrangères. Leur provenance source figure dans le relevé de conversion.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite --sortie audits/diagrammes
```

Omettre `--demo` pour une installation vide avec référentiels. Conserver le PDF généré sous `audits/` avec les preuves. Seuls les diagrammes textuels Mermaid et SVG sont suivis. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel tandis que les FID de QGIS sont locaux aux couches.

Le catalogue installé possède une signature SHA-256 dans `catalogue.sha256`. Elle porte sur les lignes `type`, `name`, `tbl_name`, `sql` de `sqlite_schema`, triées par `type,name`, hors objets internes `sqlite_%` et les valeurs sont séparées par une tabulation et les lignes par `\n` en UTF-8. `tests/model/verifier_distribution.py` la contrôle sur une reconstruction neuve. Les tables `contour_administratif` et `bassin_hydrographique` ont chacune un `nom TEXT` facultatif, sans valeur par défaut.

Le modèle 925 a corrigé l’attribution des cours d’eau pendant les mises à jour géométriques imbriquées. Le [passage 924 → 925](../docs/construction.md#reprise-ciblée-sqlite-924--925) conserve les données et le contrat de terrain. Le catalogue source 924 reste identifié dans [le manifeste historique](catalogues_924.csv).

## Profils SQL 926

Le profil par défaut `gemapi` conserve le modèle complet. Pour installer ou exporter le profil spécialisé, utiliser un chemin neuf. Voir les [ressources officielles du modèle 926](#ressources-officielles-du-modèle-926).

```sh
mkdir -p audits/seah-01a/exemple
python3 -m model.generer audits/seah-01a/exemple/base.sqlite --profil seah-suivi --srid 2154
python3 -m model.generer audits/seah-01a/exemple/schema.sql --profil seah-suivi --srid 2154 --sql
python3 -m model.dictionnaire audits/seah-01a/exemple/base.sqlite audits/seah-01a/exemple/dictionnaire.md
python3 -m model.diagrammes audits/seah-01a/exemple/base.sqlite --sortie audits/seah-01a/exemple
```

L’option `--demo` de ce générateur construit la démonstration GEMAPI. La chaîne de distribution prépare aussi une démonstration SEAH-Suivi dans son arbre de construction. Le [différentiel](profils.py) s'applique avant installation. Toute évolution du SQL exige de comparer les catalogues neufs et de contrôler les [empreintes par profil et SCR](catalogues_925.csv) avant de revoir leurs valeurs de référence. Ne pas régénérer les témoins automatiquement au cours des tests.

## Intégrité des écritures 926

La [note d’intégrité SQLite](../docs/GEMAPI-SQLITE-INTEGRITE-01.md) distingue les contrôles du catalogue SQL et ceux des connexions applicatives. La construction est qualifiée sous conditions avec SQLite 3.45.1, SpatiaLite 5.1.0 et les connexions protégées par `connect` et `transaction`. Ne jamais affecter `defer_foreign_keys`, même à OFF. L’écriture SQL native avec SQLite 3.53.4 reste non qualifiée sous Windows et sous Linux.

Chaque ligne de prestations_objets exige contribue_emprise (0 ou 1). Les deux catégories peuvent contribuer ensemble. Conserver les UUID et les rôles. La géométrie propre reste indépendante des liens. Le mode ASSOCIATIONS résout les contributeurs actuels. La modification d’un lien informatif ne change aucune géométrie.

## Construire un projet dans le SCR de son territoire

Avec le Python de QGIS, choisir EPSG:2154 (valeur par défaut) ou l’une des neuf zones CC42 à CC50 (EPSG:3942 à EPSG:3950). Depuis la racine des sources, l’exemple suivant crée un territoire vide en CC50. Utiliser des noms de sortie libres.

```sh
mkdir -p "audits/Territoire CC50/photos"
/usr/bin/python3 -m model.generer "audits/Territoire CC50/Patrimoine.sqlite" --srid EPSG:3950
/usr/bin/python3 plugin/tools/projet_qgis.py --generer --base "audits/Territoire CC50/Patrimoine.sqlite" "audits/Territoire CC50/Territoire.qgz"
```

Ouvrir le QGZ puis installer l’extension pour les opérations métier. Le QGZ utilise un chemin relatif à son dossier. Déplacer ensemble la base, le QGZ et `photos/` après fermeture des accès au projet. Le SCR d’affichage peut être choisi ensuite dans QGIS. Pour obtenir le SQL d’installation autonome du même modèle, utiliser `python3 -m model.generer installation-cc50.sql --sql --srid 3950`. L’exécution de ce SQL requiert une base neuve avec SpatiaLite chargé. La création de Montagny utilise `--demo` avec le stockage EPSG:2154. [Construction et qualification](../docs/construction.md)

Pour utiliser depuis les sources le même service de création en une opération que l’extension installée, initialiser PyQGIS avec le Python de QGIS. Cet exemple s’exécute depuis la racine du dépôt et utilise un nom de sortie libre.

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 - <<'PYTHON'
from qgis.core import QgsApplication
from plugin.gemapi_qgis.project_service import create_project

app = QgsApplication([], False)
app.initQgis()
try:
    print(create_project("Vallée CC46", "audits", 3946))
finally:
    app.exitQgis()
PYTHON
```

## Ressources officielles du modèle 926

Le constructeur externe crée une base neuve. Les cinq ressources sont liées à la même révision Git. Les noms de fichiers et leurs octets sont contractuels. Le profil SEAH-Suivi compte 49 tables. Les deux profils installent 22 nomenclatures totalisant 324 entrées, en plus du prestataire Indéfini.

| Référence | SHA-256 |
| --- | --- |
| [SQL source](schema.sql) | `ccbbf270cc5b42ee5c8048c2e5b8460d349a680a23d955175294160d6ff9a015` |
| [Catalogue installé](catalogue.sha256), SCR de référence EPSG:2154 | `cb20bca28c0c222cb2a2ec8c1b4e0c89dc3f072891f167ccf05f8a5c766f0632` |
| [Valeurs initiales](referentiels_926.csv) | `b450e092e369119f9f96ba2f2671c942413abbdad8b65bc87cc4ca246e678546` |
| [Correspondances 916 → 926](correspondances_916_926.csv) | `dd3d49836caa0a6153c28a59e3a430af360078d98bf7d9beeddd89268b234cf2` |
| [Prestations SIRS v2 documentées](correspondances_sirs_v2_926.csv) | `2446943e2ecd8c4985501241b6ed8329b23f5a2d4b0d86b74f87a76e77a8adb9` |

Le fichier `catalogue.sha256` lui-même a pour SHA-256 `edfaafa102e9463bff6a886d115c6fc0e9136e8e5c7bf61bea5330af150b9be7`. La valeur donnée dans le tableau est celle du catalogue **installé** en EPSG:2154. Les CSV utilisent UTF-8 et des clés textuelles.

Vérifier la révision source et les cinq empreintes, reconstruire une base vierge dans le SCR choisi et contrôler les référentiels, les clés étrangères et l’intégrité. Le [banc 926](../tests/model/test_referentiels_923.py) vérifie le catalogue et les références en EPSG:2154. Chaque constructeur externe valide sa propre provenance Git et qualifie son chargement sur des données fictives. Les règles de reprise de données relèvent du projet de migration.

Pour les trois domaines qualifiés au modèle 922 et maintenus en 926, contrôler les données source avant le chargement, en identifiant la table, l’UUID, le champ et la valeur en erreur. Les dates civiles sont au format AAAA-MM-JJ, les références photographiques sont conservées caractère par caractère selon la liste Unicode White_Space du contrat, et les acquisitions propres sont enregistrées en UTC ISO 8601 avec au plus six décimales. Convertir explicitement tout décalage non nul en UTC sans perdre la microseconde. Contrôler les bornes après cette conversion. Ne pas utiliser les fonctions SQLite de conversion d’un horodatage complet, qui travaillent avec une précision insuffisante. Aucune valeur historique non conforme ne doit être rectifiée sans arbitrage.

## Chargement externe

Pour reprendre le modèle 920 dans SQLite ou PostgreSQL, attribuer le mode PROPRE à toutes les prestations, même si la source actuelle coïncide avec la capture. Conserver intégralement le BLOB dans SQLite, les mesures calculées, les liens, les rôles, la provenance et la date. Entre moteurs, comparer les dimensions, le SCR, les composantes et les mesures. Les modes PARENT et ASSOCIATIONS portent des colonnes de forme, de provenance et d’acquisition NULL. Les désordres et observations conservent leurs dessins propres ou la valeur NULL. Contrôler la résolution effective à la fin de chaque transaction, y compris après un changement de source indirect. Les dates de suivi des tronçons sont supprimées à partir du modèle 923. Lors de la reprise, conserver la base source sauvegardée avec les éventuelles dates historiques. Conserver les UUID, rowid utiles à QGIS, désignations, rattachements, débuts métriques, versions, auteurs et instants techniques à l’identique. La longueur des digues est générée sur le tracé.

Pour le constructeur SQLite professionnel et GEMAPI-app, conserver chaque désordre et chaque observation dans sa table avec son UUID, son rattachement et sa traçabilité. Préserver les dessins propres existants des observations. Une absence de dessin reste NULL. Ne pas exploiter les EXIF pour inventer une localisation. Reprendre les anciens sites dans `milieux_naturels` et leurs clés de rattachement dans `milieu_naturel_id` à identité et géométrie constantes dans l’édition complète. Ce renommage ne déplace aucun fichier photographique.

Les quinze familles patrimoniales du profil complet et les quatorze du profil spécialisé exigent un début de suivi. Les seules exclusions sont les cours d’eau génériques et les tronçons. Contrôler chaque période séparément, sans imposer d’inclusion dans celle d’un parent. L’examen historique des patrimoines et désordres relève du chantier externe de correction des dates. Ne jamais fabriquer une date à partir de la construction, des métadonnées ou du jour du chargement.

Corriger en amont toute date de début absente, fin antérieure au début, date d’observation manquante ou observation antérieure au début de son désordre. Ne déduire aucune date métier d’un horodatage technique. Vérifier ces contraintes avant chargement et sur les données finales, y compris si les gardes de saisie sont installées après l’import. Une observation postérieure à la fin reste recevable. Pour PostgreSQL, reproduire l’exclusivité des dimensions et les contrôles chronologiques sur les deux tables, avec le SCR du projet. Le versionnement PostgreSQL relève de GEMAPI-app.

Pour SQLite professionnel et PostgreSQL, projeter les anciens flux des désordres et des composants dans **prestations_objets**. Vérifier au préalable les collisions d’UUID entre flux et les doublons par prestation et cible. Suspendre les cas ambigus sans réattribuer d’identité. Conserver intégralement les UUID de lien, la création, le rôle et la clé cible typée. Le flux des désordres renseigne uniquement desordre_id. Les huit autres clés restent réservées aux composants. Reproduire les neuf clés étrangères, l’exclusivité par ligne et les contraintes d’unicité partielles.

Les deux origines associatives deviennent **Objets associés**. Comparer octet par octet les captures SQLite et contrôler la géométrie transférée vers PostgreSQL, les mesures par dimension, quantités, unités et instants sans recalcul sur les objets actuels. Vérifier la continuité de la filiation historique séparément des conditions d’ajout et de promotion. Reproduire les garanties de fin de transaction et le mandat individuel de reclassement du contrat canonique. Pour cours_eau, examiner les anciennes dates de suivi hors chargement et ne renseigner source que sur provenance établie.


Pour SQLite et PostgreSQL, figer le SHA des sources, contrôler les empreintes ci-dessus et [celles des deux profils](catalogues_926.csv). Construire à neuf dans le SCR métrique retenu. Le SQL spécialisé est issu de `model.profils` et exclut le bassin hydrographique et les milieux naturels. Garder les identifiants d’application respectifs 1195724097 et 1397047624. Le [contrat métier](../docs/CONTRAT-METIER-CANONIQUE.md) s’applique aux deux moteurs.

- Inventorier par digue les intervalles historiques, notamment les lacunes, recouvrements, sens inversés, bornes dupliquées et extrémités manquantes. Faire arbitrer les écarts avant chargement. Supprimer une fin historique sans contrôle pourrait attribuer une lacune au mauvais tronçon. Conserver les UUID et débuts validés. Contrôler zéro et la stricte croissance dans [0, longueur[. `v_bornes_troncons` et `qgis_troncons_virtuels_carte` exposent les fins et la sous-ligne orientée. Reproduire les contrôles de fin de transaction, y compris lors de la restauration de données avant installation des gardes.
- Isoler toute observation patrimoniale avec urgence explicite pour examen avant chargement. Seul un désordre permet une urgence autre que `RefUrgence:99`. Conserver l’observation sans géométrie et ses photos.
- Revoir les bornes BRE des ouvrages particuliers (`RefOuvrageParticulier:15`) vers `reseaux_equipements`, nature BOR. Choisir AEP uniquement sur preuve de distribution d’eau potable, sinon IND. Les trois tables `natures_reseau`, `services_reseau` et `implantations_reseau` ont pour clé leur code. Distinguer une simple présence patrimoniale d’une anomalie réelle pour CAT, CAL, CHS et RUP. Conserver ces types et traiter chaque fiche individuellement sans reclassement automatique.
- Préserver UUID, désignations, dates de suivi, traçabilité, révisions et filiation unique. Contrôler toutes les clés dépendantes, observations, désordres, photographies et chemins, les deux catégories de liens, leurs UUID et rôles, ainsi que les captures historiques, instants et mesures sans recalcul. Contrôler les effectifs et les orphelins avant et après chargement.

## Reprise explicite de SQLite 925 vers 926

Fermer QGIS et vérifier les missions réintégrables avant la maintenance. Exécuter la commande depuis les sources de la candidate sur une copie de travail qualifiée, avec la base SQLite 925, un chemin neuf pour la sauvegarde et, si nécessaire, l’UUID du technicien actif.

```sh
python3 -m model.migrer_925_926 /chemin/base.sqlite /chemin/sauvegarde-925.sqlite --technicien UUID
```

Le script réserve l’écriture, vérifie le catalogue source et les clés étrangères, sauvegarde la base par l’API SQLite puis applique les ajouts du SQL canonique en une transaction. Il utilise un technicien actif pour l’insertion protégée dans le référentiel. Sans option, il choisit le premier UUID actif dans l’ordre du catalogue. Les lignes métier conservent leurs identités, révisions et références. Les six nouveaux états de validation démarrent à vérifier. Les liens historiques sont conservés même si leur filiation interdirait une nouvelle admission. Une désignation non portable ou une collision provoque le refus et l’annulation de la reprise, avec conservation du fichier de sauvegarde. Aucun renommage ni déplacement de média n’est effectué.

Le format terrain reste 16 et l’inode SQLite est conservé pendant la migration. Les missions 924 et 925 compatibles restent rattachées à ce fichier. Examiner leur bilan de retour avant intégration. Les nouvelles associations et promotions hors filiation sont refusées au retour. Pour restaurer un état antérieur, conserver l’état 926 à part, fermer les clients SQLite et restaurer le cliché validé avec l’API de sauvegarde SQLite dans le fichier d’origine si l’identité des missions doit être préservée. Rouvrir ensuite avec une extension compatible avec la version restaurée.
