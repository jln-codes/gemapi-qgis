# GEMAPI-QGIS

Ce dépôt fournit le plugin QGIS **GEMAPI-App 0.8.9**, le modèle patrimonial **v0.8.0** et le projet fictif de Montagny. Le plugin utilise QGIS Desktop 3.44, SQLite et SpatiaLite.

1. Construire le ZIP avec `python3 plugin/tools/build_plugin.py`, puis installer `plugin/dist/gemapi-app-0.8.9.zip` dans le gestionnaire d’extensions QGIS. [Installation et utilisation](plugin/README.md)
2. Ouvrir `demo/prestations_demo.qgz`. Garder `montagny.sqlite` et le dossier `photos/` à côté du QGZ lors d’un déplacement. [Jeu de démonstration](demo/README.md)
3. Déclarer l’auteur des modifications dans **Extensions → GEMAPI-App → Auteur local…**. Les prestations continuent à désigner leur technicien métier dans un champ distinct.

Pour reconstruire la base de démonstration, utiliser le Python de QGIS avec le module chargeable SpatiaLite 5 et une destination neuve.

```sh
python -m model.spatialite.generer audits/montagny.sqlite --demo
```

[Schéma SpatiaLite](model/spatialite/schema.sql) · [Dictionnaire](model/spatialite/dictionnaire.md) · [Recette et contrat d’écriture SQLite-02](audits/GEMAPI-QGIS-SQLITE-02.md) · [Portage du plugin et du QGZ](audits/GEMAPI-QGIS-SQLITE-03.md)

Le lot réel `cabbalr/` et ses outils sont propres à ce dépôt. Son projet et ses exports ciblent le schéma historique `milieux`. La recette courante porte sur le projet fictif `demo/`. [Inventaire et qualification GEMAPI-QGIS-SYNC-01](audits/GEMAPI-QGIS-SYNC-01.md)

Les licences et attributions du socle, du plugin et des données territoriales accompagnent leurs sources. [Licence du socle](LICENSE) · [Notices](NOTICE) · [Licence du plugin](plugin/gemapi_app/LICENSE) · [Sources géographiques](demo/data/SOURCES.md)
