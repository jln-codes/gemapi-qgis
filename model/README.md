# Modèle GEMAPI complet 909

La [convention 905](../docs/GEMAPI-MODELE-905.md) définit les désignations, la filiation obligatoire et les FK de localisation. Le [complément 906](../docs/GEMAPI-MODELE-906-POSTGRESQL.md) unifie l’identification des sections AH et ajoute leur longueur virtuelle en mètres. Les surfaces générées et les liens de filiation sont documentés dans le [contrat du modèle 904](../docs/GEMAPI-PATRIMOINE-GLOBAL-01.md).

Les huit familles à géométrie simple ou multiple disposent d’une colonne MultiPoint, MultiLineString ou MultiPolygon par dimension autorisée. Une seule contient une forme. La colonne virtuelle `geometry` expose la géométrie métier, y compris les multiples à une seule partie explicitement enregistrés. [Édition native dans QGIS](../docs/GEMAPI-NATIVE-EDIT-01.md)

[Construire un projet depuis l’extension installée](../plugin/gemapi_qgis/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf) · [Signature du catalogue](catalogue.sha256)

Le SQL installe les 47 tables du modèle 909, les référentiels, les vues et les déclencheurs dans une base neuve avec SpatiaLite 5. Les nomenclatures sont installées avant les règles de traçabilité. Les sept fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. Les auteurs historiques de Montagny sont inconnus du référentiel et conservés comme NULL dans les clés étrangères. Leur provenance source figure dans le relevé de conversion.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel ; les FID de QGIS sont locaux aux couches.

Le catalogue installé possède une signature SHA-256 dans `catalogue.sha256`. Elle porte sur les lignes `type`, `name`, `tbl_name`, `sql` de `sqlite_schema`, triées par `type,name`, hors objets internes `sqlite_%` ; les valeurs sont séparées par une tabulation et les lignes par `\n` en UTF-8. `tests/model/verifier_distribution.py` la contrôle sur une reconstruction neuve. Les tables `contour_administratif` et `bassin_hydrographique` ont chacune un `nom TEXT` facultatif, sans valeur par défaut. La version 903 ajoute les règles administratives et d’urgence décrites dans le [contrat des données](../docs/GEMAPI-FORMULAIRES-02-POSTGRESQL.md).

Le comparateur de Montagny accepte les témoins distribués 901 à 904 et une reconstruction 905. Il compare dans les deux sens les données de 45 tables, y compris les géométries, les désignations reprises, les localisations, les urgences et les transferts de catégorie AH. Il vérifie aussi les surfaces calculées, les noms facultatifs des deux périmètres et la disparition de `typologies_troncon`. Les deux catalogues remaniés, `cotes` et `positions`, sont contrôlés par la qualification du modèle 905. Pour rejouer la comparaison historique depuis la racine du dépôt, utiliser le témoin versionné et le chemin de la base reconstruite.

```sh
git show e613acd:dist/montagny.sqlite > audits/temoin-901.sqlite
python3 tests/model/compare_native_montagny.py audits/temoin-901.sqlite audits/complet.sqlite
```

[Recette de la distribution Montagny avec les nouveaux champs](../docs/GEMAPI-NOM-TERRITOIRES-01.md)

## Construire un projet dans le SCR de son territoire

Avec le Python de QGIS, choisir EPSG:2154 (valeur par défaut) ou l’une des neuf zones CC42 à CC50 (EPSG:3942 à EPSG:3950). Depuis la racine des sources, l’exemple suivant crée un territoire vide en CC50. Utiliser des noms de sortie libres.

```sh
mkdir -p "audits/Territoire CC50/photos"
/usr/bin/python3 -m model.generer "audits/Territoire CC50/Patrimoine.sqlite" --srid EPSG:3950
/usr/bin/python3 plugin/tools/projet_qgis.py --generer --base "audits/Territoire CC50/Patrimoine.sqlite" "audits/Territoire CC50/Territoire.qgz"
```

Ouvrir le QGZ puis installer l’extension pour les opérations métier. Le QGZ utilise un chemin relatif à son dossier. Déplacer ensemble la base, le QGZ et `photos/` après fermeture des accès au projet. Le SCR d’affichage peut être choisi ensuite dans QGIS. Pour obtenir le SQL d’installation autonome du même modèle, utiliser `python3 -m model.generer installation-cc50.sql --sql --srid 3950`. L’exécution de ce SQL requiert une base neuve avec SpatiaLite chargé. La création de Montagny utilise `--demo` avec le stockage EPSG:2154. [Résultats de qualification](../docs/recette-init04.md)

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

## Bases personnelles 906 et 907

La [transition 908](../docs/GEMAPI-MEDIAS-01B.md#transition-depuis-906-ou-907) crée une base et des copies photo dans un dossier neuf. Conserver le projet d’origine avec son extension et générer un nouveau QGZ depuis la base convertie.

## Bases personnelles de version 800 ou 900

Les extensions 0.9.1 et 0.9.2 utilisent le même modèle SQLite 901. Les bases 800 et 900 restent utilisables avec leurs distributions historiques 0.8.16 et 0.9.0. Aucune migration automatique n’est réalisée. La reconstruction explicite de Montagny concerne uniquement ce scénario fictif et restaure les captures historiques avant l’installation des déclencheurs métier, en conservant les contraintes de structure et de géométrie. [Contrat, matrice et différences](../docs/GEMAPI-SIMPLIFICATION-01.md)

La [conversion 908 → 909](../docs/GEMAPI-IDENTITE-01-CONVERSION.md) installe le modèle 909 dans un dossier neuf et conserve les UUID, géométries, mesures et fichiers disponibles. Elle produit un relevé privé des identités historiques et des références photographiques à vérifier.
