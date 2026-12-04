# GEMAPI-QGIS

Ce dépôt fournit le plugin QGIS **GEMAPI-App 0.8.8**, le modèle patrimonial **v0.8.0** et le projet de démonstration de Montagny. QGIS Desktop 3.44 ou ultérieur se connecte directement à PostgreSQL 16+ avec PostGIS 3.3+.

1. Reconstruire la base de démonstration sur une base dédiée vide, puis attribuer les droits au compte PostgreSQL individuel. [Données et import](demo/README.md) · [Installation et rôles](model/README.md)
2. Configurer le service libpq personnel `gemapi_demo` et ouvrir `demo/prestations_demo.qgz`. Garder le dossier `photos/` à côté du projet.
3. Depuis la racine du clone, construire le ZIP avec `python3 plugin/tools/build_plugin.py`. Dans le gestionnaire d’extensions QGIS, installer `plugin/dist/gemapi-app-0.8.8.zip`. [Plugin et génération de projet](plugin/README.md)

Le modèle canonique réunit le [SQL](model/schema.sql), le [diagramme](model/schema.mmd) et le [dictionnaire](model/schema_v0.8.0.pdf). L’installateur applique aussi le complément géographique des deux contours de démonstration.

La branche SpatiaLite fournit aussi Montagny en fichier autonome. Dans QGIS, ouvrir `demo/montagny.sqlite` comme base SpatiaLite et garder `demo/photos/` à côté. Depuis la racine du clone, le Python de QGIS peut reconstruire la base avec `python -m model.spatialite.generer audits/montagny.sqlite --demo`. Le projet QGZ et le plugin 0.8.8 utilisent encore PostgreSQL. [Base de démonstration](demo/montagny.sqlite) · [Dictionnaire SpatiaLite](model/spatialite/dictionnaire.md) · [Qualification et contrat d’écriture](audits/GEMAPI-QGIS-SQLITE-02.md)

Le lot réel `cabbalr/` et ses outils sont propres à ce dépôt. Son projet et ses exports ciblent le schéma historique `milieux`. La recette courante porte sur le projet fictif `demo/`. [Inventaire et qualification GEMAPI-QGIS-SYNC-01](audits/GEMAPI-QGIS-SYNC-01.md)

Les licences et attributions du socle, du plugin et des données territoriales accompagnent leurs sources. [Licence du socle](LICENSE) · [Notices](NOTICE) · [Licence du plugin](plugin/gemapi_app/LICENSE) · [Sources géographiques](demo/data/SOURCES.md)
