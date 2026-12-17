# Modèle GEMAPI complet 917

Le [contrat métier canonique](../docs/CONTRAT-METIER-CANONIQUE.md) consolide les règles du modèle 917.

Les huit familles à géométrie simple ou multiple disposent d’une colonne MultiPoint, MultiLineString ou MultiPolygon par dimension autorisée. Une seule contient une forme. La colonne virtuelle `geometry` expose la géométrie métier, y compris les multiples à une seule partie explicitement enregistrés.

[Construire un projet depuis l’extension installée](../plugin/gemapi_qgis/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf) · [Signature du catalogue](catalogue.sha256)

Le SQL installe le catalogue 917 dans une base neuve avec SpatiaLite 5. Il comprend 48 tables, dont 46 tables métier et référentiels applicatifs et 2 tables techniques (`_ecriture` et `_qgis_types`), ainsi que les vues et déclencheurs associés. Les nomenclatures sont installées avant les règles de traçabilité. Les neuf fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. Les auteurs historiques de Montagny sont inconnus du référentiel et conservés comme NULL dans les clés étrangères. Leur provenance source figure dans le relevé de conversion.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel tandis que les FID de QGIS sont locaux aux couches.

Le catalogue installé possède une signature SHA-256 dans `catalogue.sha256`. Elle porte sur les lignes `type`, `name`, `tbl_name`, `sql` de `sqlite_schema`, triées par `type,name`, hors objets internes `sqlite_%` et les valeurs sont séparées par une tabulation et les lignes par `\n` en UTF-8. `tests/model/verifier_distribution.py` la contrôle sur une reconstruction neuve. Les tables `contour_administratif` et `bassin_hydrographique` ont chacune un `nom TEXT` facultatif, sans valeur par défaut.

## Profils SQL 917

Le profil par défaut `gemapi` conserve le modèle complet. Pour installer ou exporter le profil spécialisé, utiliser un chemin neuf. Voir les [ressources officielles du modèle 917](#ressources-officielles-du-modèle-917).

```sh
mkdir -p audits/seah-01a/exemple
python3 -m model.generer audits/seah-01a/exemple/base.sqlite --profil seah-suivi --srid 2154
python3 -m model.generer audits/seah-01a/exemple/schema.sql --profil seah-suivi --srid 2154 --sql
python3 -m model.dictionnaire audits/seah-01a/exemple/base.sqlite audits/seah-01a/exemple/dictionnaire.md
python3 -m model.diagrammes audits/seah-01a/exemple/base.sqlite --sortie audits/seah-01a/exemple
```

L’option `--demo` de ce générateur construit la démonstration GEMAPI. La chaîne de distribution prépare aussi une démonstration SEAH-Suivi dans son arbre de construction. Le [différentiel](profils.py) s'applique avant installation. Toute évolution du SQL exige de comparer les catalogues neufs et de contrôler les [empreintes par profil et SCR](catalogues_917.csv) avant de revoir leurs valeurs de référence. Ne pas régénérer les témoins automatiquement au cours des tests.

## Intégrité des écritures 917

La [note d’intégrité SQLite](../docs/GEMAPI-SQLITE-INTEGRITE-01.md) distingue les contrôles du catalogue SQL et ceux des connexions applicatives. La construction est qualifiée sous conditions avec SQLite 3.45.1, SpatiaLite 5.1.0 et les connexions protégées par `connect` et `transaction`. Ne jamais affecter `defer_foreign_keys`, même à OFF. L’écriture SQL native avec SQLite 3.53.4 reste non qualifiée sous Windows et sous Linux.

Les deux tables associatives exigent `contribue_emprise` (0 ou 1). Les liens peuvent coexister. Choisir les sources dans une seule catégorie. Conserver les UUID et réutiliser la capture historique tant que les sources et le mode restent identiques. La modification d’un lien informatif ne justifie aucun recalcul.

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

## Ressources officielles du modèle 917

Le constructeur externe crée une base neuve. Ces cinq ressources ont été vérifiées dans le [commit racine du dépôt actif](https://github.com/jln-codes/gemapi-qgis/commit/5278031da56d6463b1ce730005388f820edf70b4). Les chemins et les octets sont contractuels.

| Référence | SHA-256 |
| --- | --- |
| [SQL source](schema.sql) | `64a6afb4eb1b22d466ab7bc28d958edcb2b72ef6cb03d90eb9ea1d7110790165` |
| [Catalogue installé](catalogue.sha256), SCR de référence EPSG:2154 | `b23951276d239fb63ac016515783b4720fc02f066f33a175139b865abd782b58` |
| [Valeurs initiales](referentiels_917.csv) | `b00f30433dcab4a25b6c521fa18a96c050f4ed39214fac654987e08b14b06899` |
| [Correspondances 916 → 917](correspondances_916_917.csv) | `d5774aa0055be938d83687ad9b93171ac9672cfca190722b054aeab77211aa1d` |
| [Prestations SIRS v2 documentées](correspondances_sirs_v2_917.csv) | `2309419435cb2bb2087dd5e6ebf2e25eae236be65889076c8177ae1aa5661e57` |

Le fichier `catalogue.sha256` lui-même a pour SHA-256 `1a213117535d4cfe02482080d4b898c4cc05daeb3b7e3481725da105e6435c0b`. La valeur donnée dans le tableau est celle du catalogue **installé** en EPSG:2154. Les CSV utilisent UTF-8 et des clés textuelles.

Vérifier la révision source et les cinq empreintes, reconstruire une base vierge dans le SCR choisi et contrôler les référentiels, les clés étrangères et l’intégrité. Le [banc 917](../tests/model/test_referentiels_917.py) vérifie le catalogue et les références en EPSG:2154. Chaque constructeur externe valide sa propre provenance Git et qualifie son chargement sur des données fictives. Les règles de reprise de données relèvent du projet de migration.
