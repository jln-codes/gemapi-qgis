# Modèle GEMAPI complet v0.8.0

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf)

Le SQL installe les 48 tables métier et territoriales, les référentiels, les vues et les déclencheurs dans une base neuve avec SpatiaLite 5. Les 22 référentiels sont installés avant les règles de traçabilité. Les sept fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. La colonne de provenance des données fictives conserve l’auteur historique de leur génération.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel ; les FID de QGIS sont locaux aux couches.
