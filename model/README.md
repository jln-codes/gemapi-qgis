# Modèle GEMAPI complet v0.8.0

[Construire un projet depuis l’extension installée](../plugin/gemapi_app/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf)

Le SQL installe les 48 tables métier et territoriales, les référentiels, les vues et les déclencheurs dans une base neuve avec SpatiaLite 5. Les 22 référentiels sont installés avant les règles de traçabilité. Les sept fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. La colonne de provenance des données fictives conserve l’auteur historique de leur génération.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel ; les FID de QGIS sont locaux aux couches.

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
from plugin.gemapi_app.project_service import create_project

app = QgsApplication([], False)
app.initQgis()
try:
    print(create_project("Vallée CC46", "audits", 3946))
finally:
    app.exitQgis()
PYTHON
```

## Mettre à niveau les vues d’objets liés et les deux limites (INIT-02)

Installer l’extension de la nouvelle livraison. Depuis les sources de l’édition complète, utiliser le Python de QGIS. Fermer QGIS et les autres accès au dossier source, y compris les applications qui écrivent des photos. Choisir un projet autonome dont la base est référencée en relatif, avec les deux couches de limites et les douze couches des objets liés. Choisir un nom de dossier libre à côté du dossier d’origine.

```sh
python3 -m model.migrer_init02 "/projets/Ancien/projet.qgz" "/projets/Copie INIT-02"
```

Le script copie le dossier, adapte les neuf vues de lecture et les sources du QGZ et contrôle les clés étrangères et l’intégrité avant de publier la copie. Il refuse les vues métier divergentes, les filtres de site personnalisés à examiner, les destinations occupées et les journaux SQLite présents. Le schéma physique reste en version 800. L’éligibilité est vérifiée sur les définitions de vues. Les UUID, géométries, déclencheurs métier, images, identifiants de relation et styles du projet sont conservés. Une archive d’extension présente dans un ancien dossier reste un fichier de cette livraison historique. Installer le ZIP actuel séparément. Les données externes référencées par un projet personnalisé doivent être rendues portables en amont.

Ouvrir le QGZ de la copie, vérifier les couches et les relations, puis saisir une limite ou modifier une géométrie avec l’extension active. Pour conserver un état de travail, fermer le projet et les autres accès à la base, puis copier le dossier complet, photographies comprises.
