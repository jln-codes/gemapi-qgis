# GEMAPI-QGIS-GIT-CLEAN-01 · édition complète

Le point de comparaison est le tag annoté `archive/complete-dist-01` (7b64c4b). L’édition conserve le modèle v0.8.0, les 48 tables métier et territoriales, le plugin 0.8.9, les UUID, EPSG:2154 et les chemins photo.

## Construction et équivalence

`model/schema.sql` installe directement les tables, les géométries, les index, les 22 référentiels (298 lignes), les vues et les déclencheurs. Le générateur exécute ensuite sept lots natifs sous `demo/sql/`. Le dictionnaire et les trois représentations graphiques lisent les champs et relations sur le catalogue installé. Le libellé d’auteur historique dans le jeu reproductible est conservé. Les outils de génération géographique et de contrôle spatial utilisent les données sources de démonstration.

La comparaison au témoin reconstruit avant modification couvre les lignes des 48 tables dans les deux sens, y compris les UUID, les attributs, les valeurs calculées et les blobs géométriques, ainsi que les définitions de sqlite_schema. Les fichiers SQLite ont deux empreintes physiques différentes. Le SHA-256 du témoin qualifié est `30b0f1d4254bc2cc907bb22d5653fafbfd19d22954ebc5021346520ba4e326d6`, celui de la base reconstruite est `5e96d583490b75b5f587411afa639ef31592d48bad337480747e3f287fa5a0f2`.

## Qualification Linux

- QGIS 3.44.15, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1, PROJ 9.4.0.
- 261 tests du plugin sur 34 modules et 10 tests du modèle réussis. Les producteurs de territoires, cours d’eau et constats ont validé leurs sources. Le contrôle spatial des 100 prestations utilise la base locale.
- Deux constructions indépendantes, dont une sans les anciens outils, schémas ou exports serveur, donnent des ZIP identiques. La recette vérifie 33 couches métier, 71 relations et les photographies dans la distribution extraite.
- QGIS Desktop, profil vierge, pool de 16 connexions. Les refus transactionnels apparaissent dans la barre de messages. La recette relit la base depuis une autre connexion et contrôle la correction et l’abandon. Les 36 ouvertures et fermetures successives de formulaires ont pris 470,6 secondes.
- Les anomalies de FID et de retour de validation du fournisseur restent documentées dans les audits SQLITE-03 et DIST-01. Les vues cartographiques typées demeurent en lecture seule. La qualification Windows est reportée.

| Archive | SHA-256 |
| --- | --- |
| gemapi-app-0.8.9.zip | `d73e6ff22764e15dc6dc14f965ce2704b03b4e3a63a448fc6cad6685b9ac7bd6` |
| montagny-spatialite-v0.8.0.zip | `6705ef0cc0be893ae3b9119280531d49769f1ba6b21e0261caa6daff801506d2` |

## Reproduire sur Linux

Depuis la racine, utiliser le Python de QGIS. Pour régénérer les diagrammes, installer ReportLab 4.2.5 dans un environnement de documentation.

```sh
python3 -m model.generer audits/nouvelle.sqlite --demo
python3 -m model.dictionnaire audits/nouvelle.sqlite audits/dictionnaire.md
python3 -m model.diagrammes audits/nouvelle.sqlite --sortie audits
QT_QPA_PLATFORM=offscreen /usr/bin/python3 tests/model/test_spatialite.py
PYTHONPATH=. /usr/bin/python3 tests/model/test_demo_import.py
/usr/bin/python3 tests/model/test_demo_topologie.py
python3 plugin/tools/build_plugin.py --distribution dist
QT_QPA_PLATFORM=offscreen /usr/bin/python3 tests/model/verifier_distribution.py dist
QT_QPA_PLATFORM=xcb /usr/bin/python3 plugin/tests/test_ah_sections_desktop.py --distribution dist --connexions 16
```
