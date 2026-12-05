# Modèle historique SpatiaLite
Le [schéma canonique](schema.sql) installe le modèle issu de f4b1bf9. Les six vues métier, les deux référentiels initiaux et les contrôles différés accompagnent les 16 tables. Une prestation possède un seul parent parmi sept à la validation de la transaction. Chaque digue possède un repère. Les sections et repères conservent leur instantané en EPSG:3950.

Pour créer un nouveau fichier, exécuter `python3 -m model.generer chemin/legacy.sqlite` depuis la racine. Ajouter `--demo` pour installer les données historiques fictives. Le générateur exige un nouveau chemin. Le Python de QGIS doit pouvoir charger mod_spatialite.

Consulter le [dictionnaire](dictionnaire.md), le [diagramme PDF](schema.pdf), sa [version SVG](schema.svg) ou le [Mermaid](schema.mmd).

Le rendu des diagrammes PDF et SVG utilise ReportLab 4.2.5 dans un environnement de documentation. Le catalogue et le dictionnaire peuvent être vérifiés avec le Python de QGIS.
