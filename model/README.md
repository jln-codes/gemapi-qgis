# Modèle GEMAPI complet 917

Le [contrat métier canonique](../docs/CONTRAT-METIER-CANONIQUE.md) consolide les règles du modèle 917. Les rapports numérotés gardent la trace des évolutions et des reprises propres à chaque version.

Les huit familles à géométrie simple ou multiple disposent d’une colonne MultiPoint, MultiLineString ou MultiPolygon par dimension autorisée. Une seule contient une forme. La colonne virtuelle `geometry` expose la géométrie métier, y compris les multiples à une seule partie explicitement enregistrés. [Édition native dans QGIS](../docs/historique.md)

[Construire un projet depuis l’extension installée](../plugin/gemapi_qgis/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf) · [Signature du catalogue](catalogue.sha256)

Le SQL installe le catalogue 917 dans une base neuve avec SpatiaLite 5. Il comprend 48 tables, dont 46 tables métier et référentiels applicatifs et 2 tables techniques (`_ecriture` et `_qgis_types`), ainsi que les vues et déclencheurs associés. Les nomenclatures sont installées avant les règles de traçabilité. Les neuf fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. Les auteurs historiques de Montagny sont inconnus du référentiel et conservés comme NULL dans les clés étrangères. Leur provenance source figure dans le relevé de conversion.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel ; les FID de QGIS sont locaux aux couches.

Le catalogue installé possède une signature SHA-256 dans `catalogue.sha256`. Elle porte sur les lignes `type`, `name`, `tbl_name`, `sql` de `sqlite_schema`, triées par `type,name`, hors objets internes `sqlite_%` ; les valeurs sont séparées par une tabulation et les lignes par `\n` en UTF-8. `tests/model/verifier_distribution.py` la contrôle sur une reconstruction neuve. Les tables `contour_administratif` et `bassin_hydrographique` ont chacune un `nom TEXT` facultatif, sans valeur par défaut. La version 903 ajoute les règles administratives et d’urgence décrites dans le [contrat des données](../docs/historique.md).

## Intégrité des écritures 917

La [qualification SQLite sous WSL](../docs/GEMAPI-SQLITE-INTEGRITE-01.md) distingue les contrôles du catalogue SQL et ceux des connexions applicatives. La construction est qualifiée sous conditions avec SQLite 3.45.1, SpatiaLite 5.1.0 et les connexions protégées par `connect` et `transaction`. Ne jamais affecter `defer_foreign_keys`, même à OFF. L’écriture SQL native avec SQLite 3.53.4 reste non qualifiée sous Windows et sous Linux.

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

## Installation 917

Construire une base neuve. Le [catalogue des valeurs](referentiels_917.csv) et les [correspondances](correspondances_916_917.csv) accompagnent la qualification des sources. Les procédures antérieures appartiennent à leurs versions respectives. Aucune conversion 916 → 917.
